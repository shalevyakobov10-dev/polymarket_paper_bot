"""News-driven paper simulator using public read-only market data.

The default provider discovers Gamma markets and reads public CLOB order books.
A local JSON replay provider remains available for deterministic research. This
module has no wallet integration, signer, or order-submission code.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from adaptive_paper_risk import (
    daily_drawdown_breached,
    dynamic_exit_levels,
    size_position_by_risk,
)
from market_snapshot_provider import JsonMarketSnapshotProvider
from live_market_snapshot_provider import LiveClobMarketSnapshotProvider
from market_history_store import MarketHistoryStore
from paper_orderbook_execution import simulate_buy, simulate_sell
from event_outcome import aggregate_event_outcome_evidence, classify_event_outcome
from news_monitor import DEFAULT_FEEDS, NewsCollector, match_news_to_markets
from global_news import GDELTCollector
from news_fusion import merge_news_sources, summarize_news_source_coverage
from news_sentiment import aggregate_market_news_sentiment, analyze_news_sentiment
from paper_parameter_tuner import tune_sentiment_threshold
from risk_manager import evaluate_paper_entry
from paper_performance import evaluate_paper_performance

DRY_RUN = True
LIVE_EXECUTION_ENABLED = False
ENGINE_MODE = "OFFLINE_NEWS_PAPER_ONLY"


def _bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean")


def _float_env(name: str, default: float, minimum: float, maximum: float) -> float:
    raw = os.getenv(name)
    try:
        value = float(raw) if raw is not None else default
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name} must be a number") from None
    if not math.isfinite(value) or value < minimum or value > maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


def _int_env(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = os.getenv(name)
    try:
        value = int(raw) if raw is not None else default
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name} must be an integer") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


def _parse_published_epoch(value: Any) -> float | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        parsed = parsedate_to_datetime(raw)
    except (TypeError, ValueError, OverflowError):
        try:
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except (TypeError, ValueError, OverflowError):
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).timestamp()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(value: datetime | None = None) -> str:
    current = value or _utc_now()
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    return current.astimezone(timezone.utc).isoformat()


class PaperConfig:
    def __init__(self) -> None:
        if not _bool_env("DRY_RUN", True):
            raise ValueError("This research build requires DRY_RUN=true")
        if _bool_env("LIVE_EXECUTION_ENABLED", False):
            raise ValueError("Live execution is not part of this offline research build")
        self.starting_cash = _float_env("PAPER_STARTING_CASH", 25.0, 1.0, 1_000_000.0)
        # Event markets are the secondary research arm: hard dollar limits are
        # additionally bounded by a small fraction of this account's equity.
        # This is an event-account cap, not a cross-venue portfolio allocation.
        self.max_position_usd = _float_env("PAPER_MAX_POSITION_USD", 1.0, 0.1, 100_000.0)
        self.max_open_exposure_usd = _float_env("PAPER_MAX_OPEN_EXPOSURE_USD", 2.5, 0.1, 1_000_000.0)
        self.max_position_equity_pct = _float_env(
            "PAPER_MAX_POSITION_EQUITY_PCT", 0.025, 0.005, 0.05
        )
        self.max_open_exposure_equity_pct = _float_env(
            "PAPER_MAX_OPEN_EXPOSURE_EQUITY_PCT", 0.05, 0.01, 0.10
        )
        if self.max_position_equity_pct > self.max_open_exposure_equity_pct:
            raise ValueError(
                "PAPER_MAX_POSITION_EQUITY_PCT must not exceed PAPER_MAX_OPEN_EXPOSURE_EQUITY_PCT"
            )
        self.max_open_positions = _int_env("PAPER_MAX_OPEN_POSITIONS", 2, 1, 10)
        self.risk_per_trade_pct = _float_env("PAPER_RISK_PER_TRADE_PCT", 0.0025, 0.0005, 0.01)
        self.max_daily_drawdown_pct = _float_env("PAPER_MAX_DAILY_DRAWDOWN_PCT", 0.02, 0.005, 0.10)
        self.max_portfolio_drawdown_pct = _float_env("PAPER_MAX_PORTFOLIO_DRAWDOWN_PCT", 0.05, 0.01, 0.10)
        self.daily_loss_limit_usd = _float_env("PAPER_DAILY_LOSS_LIMIT_USD", 1.25, 0.05, 100_000.0)
        self.fee_rate = _float_env("PAPER_FEE_RATE", 0.01, 0.0, 0.20)
        self.min_event_evidence_threshold = _float_env("PAPER_EVENT_EVIDENCE_THRESHOLD", 0.75, 0.51, 1.0)
        self.minimum_publishers = _int_env("NEWS_MINIMUM_PUBLISHERS", 2, 1, 20)
        self.minimum_event_consensus_ratio = _float_env("PAPER_MIN_EVENT_CONSENSUS_RATIO", 0.75, 0.51, 1.0)
        self.maximum_news_age_hours = _float_env("NEWS_MAXIMUM_AGE_HOURS", 24.0, 1.0, 168.0)
        self.half_life_hours = _float_env("NEWS_SENTIMENT_HALF_LIFE_HOURS", 6.0, 0.5, 72.0)
        self.maximum_spread_bps = _float_env("PAPER_MAX_SPREAD_BPS", 500.0, 10.0, 5000.0)
        self.maximum_entry_impact_bps = _float_env("PAPER_MAX_ENTRY_IMPACT_BPS", 100.0, 1.0, 5000.0)
        self.maximum_market_age_seconds = _float_env("MARKET_SNAPSHOT_MAX_AGE_SECONDS", 180.0, 10.0, 3600.0)
        self.fallback_volatility = _float_env("PAPER_FALLBACK_VOLATILITY", 0.02, 0.001, 0.20)
        self.stop_volatility_multiplier = _float_env("PAPER_STOP_VOLATILITY_MULTIPLIER", 2.0, 0.5, 5.0)
        self.take_profit_r_multiple = _float_env("PAPER_TAKE_PROFIT_R_MULTIPLE", 2.0, 0.5, 5.0)
        self.minimum_stop_distance = _float_env("PAPER_MINIMUM_STOP_DISTANCE", 0.02, 0.005, 0.20)
        self.maximum_stop_distance = _float_env("PAPER_MAXIMUM_STOP_DISTANCE", 0.15, 0.02, 0.40)
        if self.maximum_stop_distance < self.minimum_stop_distance:
            raise ValueError("PAPER_MAXIMUM_STOP_DISTANCE must be >= PAPER_MINIMUM_STOP_DISTANCE")
        self.max_hold_hours = _float_env("PAPER_MAX_HOLD_HOURS", 24.0, 1.0, 720.0)
        self.auto_tune_enabled = _bool_env("PAPER_AUTO_TUNE_ENABLED", False)
        self.auto_tune_minimum_trades = _int_env("PAPER_AUTO_TUNE_MINIMUM_TRADES", 60, 30, 10_000)
        self.auto_tune_interval_hours = _float_env("PAPER_AUTO_TUNE_INTERVAL_HOURS", 24.0, 1.0, 720.0)
        self.market_snapshot_file = Path(os.getenv("MARKET_SNAPSHOT_FILE", "./data/market_snapshots.json"))
        self.market_data_source = os.getenv("PAPER_MARKET_DATA_SOURCE", "live_clob").strip().lower()
        if self.market_data_source not in {"live_clob", "local_json"}:
            raise ValueError("PAPER_MARKET_DATA_SOURCE must be live_clob or local_json")
        self.database_path = Path(os.getenv("PAPER_DATABASE_PATH", "./data/offline_news_paper.sqlite3"))
        self.market_history_database_path = Path(
            os.getenv("MARKET_HISTORY_DATABASE_PATH", "./data/market_history.sqlite3")
        )
        self.news_log_path = Path(os.getenv(
            "NEWS_LOG_PATH",
            str(Path(os.getenv("DATA_DIR", "data")) / "news_events.jsonl"),
        ))
        self.gdelt_log_path = Path(os.getenv(
            "GDELT_LOG_PATH",
            str(self.news_log_path.with_name("gdelt_news.jsonl")),
        ))
        self.poll_seconds = _int_env("PAPER_POLL_SECONDS", 900, 30, 86_400)

    def entry_limits(self, equity: float) -> tuple[float, float]:
        """Return event-arm position/exposure caps bounded by current equity."""
        if not math.isfinite(float(equity)):
            raise ValueError("event paper equity must be finite")
        if float(equity) <= 0:
            # Zero/negative equity is a hard no-new-risk state, but summary and
            # worker health reporting must remain available for diagnosis.
            return 0.0, 0.0
        max_position = min(
            self.max_position_usd,
            float(equity) * self.max_position_equity_pct,
        )
        max_exposure = min(
            self.max_open_exposure_usd,
            float(equity) * self.max_open_exposure_equity_pct,
        )
        return max_position, max_exposure


class OfflineNewsPaperBot:
    def __init__(
        self,
        config: PaperConfig | None = None,
        *,
        news_collector: NewsCollector | None = None,
        gdelt_collector: GDELTCollector | None = None,
        snapshot_provider: JsonMarketSnapshotProvider | None = None,
    ) -> None:
        self.config = config or PaperConfig()
        self.config.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.news_log_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.gdelt_log_path.parent.mkdir(parents=True, exist_ok=True)
        self.config.market_history_database_path.parent.mkdir(parents=True, exist_ok=True)
        self.market_history_store = MarketHistoryStore(self.config.market_history_database_path)
        self.db = sqlite3.connect(self.config.database_path, timeout=20)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self._create_schema()
        self.news_collector = news_collector or NewsCollector(self.config.news_log_path, DEFAULT_FEEDS)
        # Keep injected test/replay collectors deterministic. Production default
        # combines attributed RSS with the rotating multilingual GDELT index.
        self.gdelt_collector = (
            gdelt_collector
            if gdelt_collector is not None
            else (GDELTCollector(self.config.gdelt_log_path) if news_collector is None else None)
        )
        if snapshot_provider is not None:
            self.snapshot_provider = snapshot_provider
        elif self.config.market_data_source == "live_clob":
            self.snapshot_provider = LiveClobMarketSnapshotProvider(
                max_age_seconds=min(self.config.maximum_market_age_seconds, 30.0),
            )
        else:
            self.snapshot_provider = JsonMarketSnapshotProvider(
                self.config.market_snapshot_file,
                max_age_seconds=self.config.maximum_market_age_seconds,
            )
        self._ensure_account()

    def close(self) -> None:
        self.db.close()
        self.market_history_store.close()

    def _create_schema(self) -> None:
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS account_state (
                singleton_id INTEGER PRIMARY KEY CHECK(singleton_id = 1),
                cash REAL NOT NULL,
                starting_cash REAL NOT NULL,
                equity_peak REAL NOT NULL,
                day_key TEXT NOT NULL,
                day_start_equity REAL NOT NULL,
                active_sentiment_threshold REAL NOT NULL,
                last_tune_at TEXT
            );
            CREATE TABLE IF NOT EXISTS observations (
                observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                token_id TEXT NOT NULL,
                market_id TEXT NOT NULL,
                observed_at TEXT NOT NULL,
                midpoint REAL NOT NULL,
                bid REAL NOT NULL,
                ask REAL NOT NULL,
                UNIQUE(token_id, observed_at)
            );
            CREATE INDEX IF NOT EXISTS idx_observations_token_time
                ON observations(token_id, observed_at DESC);
            CREATE TABLE IF NOT EXISTS trades (
                trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                market_id TEXT NOT NULL,
                question TEXT NOT NULL,
                direction TEXT NOT NULL CHECK(direction IN ('YES','NO')),
                token_id TEXT NOT NULL,
                opened_at TEXT NOT NULL,
                entry_price REAL NOT NULL,
                shares REAL NOT NULL,
                notional REAL NOT NULL,
                entry_fee REAL NOT NULL,
                stop_loss_price REAL NOT NULL,
                take_profit_price REAL NOT NULL,
                signal_score REAL NOT NULL,
                signal_strength REAL NOT NULL,
                sentiment_confidence REAL NOT NULL,
                publisher_count INTEGER NOT NULL,
                entry_threshold REAL NOT NULL,
                last_mark_price REAL NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('OPEN','CLOSED')),
                closed_at TEXT,
                exit_price REAL,
                exit_fee REAL,
                pnl REAL,
                net_roi REAL,
                exit_reason TEXT,
                exit_reason_placeholder TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_trades_status ON trades(status, market_id);
            CREATE INDEX IF NOT EXISTS idx_trades_closed_at ON trades(closed_at);
            CREATE TABLE IF NOT EXISTS decisions (
                decision_id INTEGER PRIMARY KEY AUTOINCREMENT,
                observed_at TEXT NOT NULL,
                market_id TEXT NOT NULL,
                sentiment_score REAL,
                sentiment_confidence REAL,
                publisher_count INTEGER NOT NULL,
                article_count INTEGER NOT NULL,
                selected_direction TEXT,
                decision TEXT NOT NULL,
                reason TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tuning_runs (
                tuning_id INTEGER PRIMARY KEY AUTOINCREMENT,
                ran_at TEXT NOT NULL,
                result_json TEXT NOT NULL
            );
        """)
        trade_columns = {
            row[1] for row in self.db.execute("PRAGMA table_info(trades)").fetchall()
        }
        if "admission_id" not in trade_columns:
            self.db.execute("ALTER TABLE trades ADD COLUMN admission_id TEXT")
        self.db.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_trades_admission_id "
            "ON trades(admission_id) WHERE admission_id IS NOT NULL"
        )
        self.db.commit()

    def _ensure_account(self, now: datetime | None = None) -> None:
        current = now or _utc_now()
        row = self.db.execute("SELECT singleton_id FROM account_state WHERE singleton_id=1").fetchone()
        if row:
            return
        self.db.execute(
            "INSERT INTO account_state VALUES (1, ?, ?, ?, ?, ?, ?, NULL)",
            (
                self.config.starting_cash, self.config.starting_cash,
                self.config.starting_cash, current.date().isoformat(),
                self.config.starting_cash, self.config.min_event_evidence_threshold,
            ),
        )
        self.db.commit()

    def _account(self) -> sqlite3.Row:
        return self.db.execute("SELECT * FROM account_state WHERE singleton_id=1").fetchone()

    def _open_trades(self) -> list[sqlite3.Row]:
        return self.db.execute("SELECT * FROM trades WHERE status='OPEN' ORDER BY trade_id").fetchall()

    def _equity(self) -> float:
        account = self._account()
        marked = self.db.execute(
            "SELECT COALESCE(SUM(shares * last_mark_price),0) AS value FROM trades WHERE status='OPEN'"
        ).fetchone()["value"]
        return float(account["cash"]) + float(marked or 0.0)

    def _roll_day(self, now: datetime) -> None:
        account = self._account()
        today = now.date().isoformat()
        if account["day_key"] != today:
            equity = self._equity()
            self.db.execute(
                "UPDATE account_state SET day_key=?, day_start_equity=? WHERE singleton_id=1",
                (today, equity),
            )

    def _history(self, token_id: str, *, limit: int = 30) -> list[float]:
        rows = self.db.execute(
            "SELECT midpoint FROM observations WHERE token_id=? ORDER BY observed_at DESC LIMIT ?",
            (token_id, limit),
        ).fetchall()
        return [float(row["midpoint"]) for row in reversed(rows)]

    @staticmethod
    def _book_values(snapshot: dict[str, Any], direction: str) -> tuple[str, float, float, float]:
        suffix = "yes" if direction == "YES" else "no"
        token_id = str(snapshot[f"{suffix}_token_id"])
        bid = float(snapshot[f"{suffix}_bid"])
        ask = float(snapshot[f"{suffix}_ask"])
        mid = float(snapshot[f"{suffix}_price"])
        return token_id, bid, ask, mid

    def _insert_observations(self, snapshots: list[dict[str, Any]]) -> None:
        for snapshot in snapshots:
            for direction in ("YES", "NO"):
                token_id, bid, ask, mid = self._book_values(snapshot, direction)
                self.db.execute(
                    "INSERT OR IGNORE INTO observations(token_id,market_id,observed_at,midpoint,bid,ask) "
                    "VALUES(?,?,?,?,?,?)",
                    (token_id, snapshot["market_id"], snapshot["observed_at"], mid, bid, ask),
                )

    def _close_due_trades(
        self,
        snapshots: dict[str, dict[str, Any]],
        now: datetime,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        closed: list[dict[str, Any]] = []
        blocked: list[dict[str, Any]] = []
        for trade in self._open_trades():
            snapshot = snapshots.get(str(trade["market_id"]))
            if snapshot is None:
                continue
            direction = str(trade["direction"])
            suffix = "yes" if direction == "YES" else "no"
            _token, bid, _ask, _mid = self._book_values(snapshot, direction)
            self.db.execute(
                "UPDATE trades SET last_mark_price=? WHERE trade_id=?",
                (bid, trade["trade_id"]),
            )
            opened = datetime.fromisoformat(str(trade["opened_at"]).replace("Z", "+00:00"))
            age_hours = (now - opened.astimezone(timezone.utc)).total_seconds() / 3600.0
            reason = None
            if bid <= float(trade["stop_loss_price"]):
                reason = "dynamic_stop_loss"
            elif bid >= float(trade["take_profit_price"]):
                reason = "dynamic_take_profit"
            elif age_hours >= self.config.max_hold_hours:
                reason = "time_limit"
            if reason is None:
                continue

            book = snapshot.get(f"{suffix}_book")
            bids = book.get("bids_top5") if isinstance(book, dict) else None
            try:
                fill = simulate_sell(bids, shares=float(trade["shares"]))
            except ValueError:
                fill = None
            if fill is None:
                blocked.append({
                    "trade_id": trade["trade_id"], "market_id": trade["market_id"],
                    "direction": direction, "reason": "visible_bid_depth_unavailable",
                    "execution": "none",
                })
                continue
            if abs(float(fill["best_price"]) - bid) > 1e-8:
                blocked.append({
                    "trade_id": trade["trade_id"], "market_id": trade["market_id"],
                    "direction": direction, "reason": "visible_bid_depth_mismatch",
                    "execution": "none",
                })
                continue
            if fill["complete"] is not True:
                blocked.append({
                    "trade_id": trade["trade_id"], "market_id": trade["market_id"],
                    "direction": direction, "reason": "insufficient_visible_bid_depth",
                    "unfilled_shares": fill["unfilled_shares"],
                    "execution": "none",
                })
                continue

            exit_price = float(fill["average_price"])
            gross_proceeds = float(fill["quote_proceeds"])
            exit_fee = gross_proceeds * self.config.fee_rate
            net_proceeds = gross_proceeds - exit_fee
            pnl = net_proceeds - float(trade["notional"]) - float(trade["entry_fee"])
            cost = float(trade["notional"]) + float(trade["entry_fee"])
            net_roi = pnl / cost if cost > 0 else 0.0
            self.db.execute(
                "UPDATE trades SET status='CLOSED',closed_at=?,exit_price=?,exit_fee=?,pnl=?,"
                "net_roi=?,exit_reason=?,last_mark_price=? WHERE trade_id=?",
                (_iso(now), exit_price, exit_fee, pnl, net_roi, reason, bid, trade["trade_id"]),
            )
            self.db.execute(
                "UPDATE account_state SET cash=cash+? WHERE singleton_id=1",
                (net_proceeds,),
            )
            closed.append({
                "trade_id": trade["trade_id"], "market_id": trade["market_id"],
                "direction": direction, "pnl": round(pnl, 8),
                "net_roi": round(net_roi, 8), "exit_reason": reason,
                "exit_price": exit_price, "best_bid": bid,
                "price_impact_bps": fill["price_impact_bps"],
                "levels_used": fill["levels_used"],
                "execution": "simulated_only",
            })
        return closed, blocked

    def _open_trade(
        self,
        snapshot: dict[str, Any],
        signal: dict[str, Any],
        now: datetime,
    ) -> tuple[dict[str, Any] | None, str]:
        if len(self._open_trades()) >= self.config.max_open_positions:
            return None, "maximum_open_positions_reached"
        if self.db.execute(
            "SELECT 1 FROM trades WHERE status='OPEN' AND market_id=?",
            (snapshot["market_id"],),
        ).fetchone():
            return None, "market_already_has_open_position"
        direction = str(signal.get("direction") or "").upper()
        if direction not in {"YES", "NO"}:
            return None, "event_direction_unverified"
        token_id, bid, ask, _mid = self._book_values(snapshot, direction)
        spread_bps = (ask - bid) / ((ask + bid) / 2.0) * 10_000.0
        if spread_bps > self.config.maximum_spread_bps:
            return None, "spread_above_limit"

        suffix = "yes" if direction == "YES" else "no"
        book = snapshot.get(f"{suffix}_book")
        asks = book.get("asks_top5") if isinstance(book, dict) else None
        if not isinstance(asks, list) or not asks:
            return None, "visible_ask_depth_unavailable"
        history = self._history(token_id)
        account = self._account()
        equity = self._equity()
        max_position_usd, max_open_exposure_usd = self.config.entry_limits(equity)
        exposure = sum(float(row["notional"]) for row in self._open_trades())
        remaining_capacity = max(0.0, max_open_exposure_usd - exposure)

        initial_levels = dynamic_exit_levels(
            entry_price=ask,
            price_history=history,
            volatility_multiplier=self.config.stop_volatility_multiplier,
            reward_to_risk=self.config.take_profit_r_multiple,
            fallback_volatility=self.config.fallback_volatility,
            minimum_stop_distance=self.config.minimum_stop_distance,
            maximum_stop_distance=self.config.maximum_stop_distance,
        )
        initial_sizing = size_position_by_risk(
            equity=equity,
            available_cash=float(account["cash"]),
            remaining_exposure_capacity=remaining_capacity,
            entry_price=ask,
            stop_distance=initial_levels.stop_distance,
            risk_per_trade_pct=self.config.risk_per_trade_pct,
            max_position_usd=max_position_usd,
        )
        if not initial_sizing["approved"]:
            return None, "risk_sizing_rejected"

        candidate_notional = float(initial_sizing["notional_usd"])
        fill = None
        levels = None
        sizing = None
        entry_price = ask
        for _attempt in range(4):
            try:
                candidate_fill = simulate_buy(asks, quote_budget=candidate_notional)
            except ValueError:
                return None, "visible_ask_depth_unavailable"
            if abs(float(candidate_fill["best_price"]) - ask) > 1e-8:
                return None, "visible_ask_depth_mismatch"
            if float(candidate_fill["price_impact_bps"] or 0.0) > self.config.maximum_entry_impact_bps:
                return None, "entry_impact_above_limit"
            if candidate_fill["complete"] is not True:
                return None, "insufficient_visible_ask_depth"

            candidate_entry = float(candidate_fill["average_price"])
            candidate_levels = dynamic_exit_levels(
                entry_price=candidate_entry,
                price_history=history,
                volatility_multiplier=self.config.stop_volatility_multiplier,
                reward_to_risk=self.config.take_profit_r_multiple,
                fallback_volatility=self.config.fallback_volatility,
                minimum_stop_distance=self.config.minimum_stop_distance,
                maximum_stop_distance=self.config.maximum_stop_distance,
            )
            candidate_sizing = size_position_by_risk(
                equity=equity,
                available_cash=float(account["cash"]),
                remaining_exposure_capacity=remaining_capacity,
                entry_price=candidate_entry,
                stop_distance=candidate_levels.stop_distance,
                risk_per_trade_pct=self.config.risk_per_trade_pct,
                max_position_usd=max_position_usd,
            )
            if not candidate_sizing["approved"]:
                return None, "depth_adjusted_risk_sizing_rejected"
            allowed_notional = min(
                candidate_notional, float(candidate_sizing["notional_usd"])
            )
            if allowed_notional >= candidate_notional - 1e-7:
                fill = candidate_fill
                levels = candidate_levels
                sizing = candidate_sizing
                entry_price = candidate_entry
                break
            candidate_notional = allowed_notional

        if fill is None or levels is None or sizing is None:
            return None, "depth_adjusted_risk_sizing_unstable"
        notional = float(fill["quote_filled"])
        shares = float(fill["shares_filled"])
        entry_fee = notional * self.config.fee_rate
        if notional + entry_fee > float(account["cash"]) + 1e-9:
            return None, "insufficient_paper_cash_after_fees"

        # Independent final hard-risk check. The daily equity change is split
        # into realized PnL and its residual mark-to-market component so the
        # second gate sees the same total daily loss basis as the primary gate.
        latest_account = self._account()
        current_equity = self._equity()
        day_realized = float(self.db.execute(
            "SELECT COALESCE(SUM(pnl),0) AS pnl FROM trades "
            "WHERE status='CLOSED' AND closed_at>=?",
            (str(latest_account["day_key"]),),
        ).fetchone()["pnl"] or 0.0)
        day_equity_change = current_equity - float(latest_account["day_start_equity"])
        residual_unrealized = day_equity_change - day_realized
        equity_peak = max(float(latest_account["equity_peak"]), current_equity)
        current_drawdown_pct = (
            max(0.0, (equity_peak - current_equity) / equity_peak * 100.0)
            if equity_peak > 0 else 100.0
        )
        latest_equity = self._equity()
        latest_max_position_usd, latest_max_open_exposure_usd = self.config.entry_limits(latest_equity)
        risk_decision = evaluate_paper_entry(
            price=entry_price,
            requested_notional=notional,
            cash=float(latest_account["cash"]),
            open_exposure=sum(float(row["notional"]) for row in self._open_trades()),
            open_positions=len(self._open_trades()),
            max_position_usd=latest_max_position_usd,
            max_open_exposure_usd=latest_max_open_exposure_usd,
            max_open_positions=self.config.max_open_positions,
            daily_realized_pnl=day_realized,
            open_unrealized_pnl=residual_unrealized,
            daily_loss_limit_usd=min(
                self.config.daily_loss_limit_usd,
                max(
                    0.01,
                    float(latest_account["day_start_equity"]) * self.config.max_daily_drawdown_pct,
                ),
            ),
            fee_rate=self.config.fee_rate,
            current_drawdown_pct=current_drawdown_pct,
            max_portfolio_drawdown_pct=self.config.max_portfolio_drawdown_pct * 100.0,
        )
        if not risk_decision.approved:
            return None, f"independent_risk_gate:{risk_decision.reason}"

        self.db.execute(
            "INSERT INTO trades(market_id,question,direction,token_id,opened_at,entry_price,shares,"
            "notional,entry_fee,stop_loss_price,take_profit_price,signal_score,signal_strength,"
            "sentiment_confidence,publisher_count,entry_threshold,last_mark_price,status) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'OPEN')",
            (
                snapshot["market_id"], snapshot["question"], direction, token_id, _iso(now),
                entry_price, shares, notional, entry_fee, levels.stop_loss_price,
                levels.take_profit_price, float(signal["score"]), abs(float(signal["score"])),
                float(signal.get("sentiment_confidence") or 0.0), int(signal["publisher_count"]),
                float(signal["threshold"]), bid,
            ),
        )
        self.db.execute(
            "UPDATE account_state SET cash=cash-? WHERE singleton_id=1",
            (notional + entry_fee,),
        )
        return {
            "market_id": snapshot["market_id"], "direction": direction,
            "entry_price": entry_price, "best_ask": ask,
            "price_impact_bps": fill["price_impact_bps"],
            "levels_used": fill["levels_used"],
            "notional": notional, "shares": shares,
            "stop_loss_price": levels.stop_loss_price,
            "take_profit_price": levels.take_profit_price,
            "estimated_loss_at_stop_usd": sizing["estimated_loss_at_stop_usd"],
            "independent_risk_gate": risk_decision.as_dict(),
            "execution": "simulated_only",
        }, ""

    def _update_equity_and_gates(self, now: datetime) -> dict[str, Any]:
        self._roll_day(now)
        equity = self._equity()
        account = self._account()
        peak = max(float(account["equity_peak"]), equity)
        self.db.execute("UPDATE account_state SET equity_peak=? WHERE singleton_id=1", (peak,))
        daily_loss = daily_drawdown_breached(
            day_start_equity=float(account["day_start_equity"]),
            current_equity=equity,
            max_daily_drawdown_pct=self.config.max_daily_drawdown_pct,
        )
        portfolio_dd = max(0.0, (peak - equity) / peak) if peak > 0 else 1.0
        portfolio_loss = portfolio_dd >= self.config.max_portfolio_drawdown_pct
        return {
            "equity": round(equity, 8), "cash": round(float(account["cash"]), 8),
            "equity_peak": round(peak, 8), "portfolio_drawdown_pct": round(portfolio_dd * 100.0, 4),
            "daily_drawdown_breached": daily_loss, "portfolio_drawdown_breached": portfolio_loss,
            "new_entries_allowed": not daily_loss and not portfolio_loss,
        }

    def _build_signals(
        self,
        news_items: list[dict[str, Any]],
        snapshots: list[dict[str, Any]],
        now: datetime,
    ) -> dict[str, dict[str, Any]]:
        """Build event-proposition signals; VADER is diagnostic only, never directional."""
        markets = [
            {"market_id": row["market_id"], "question": row["question"], "volume_24h": row.get("volume_24h")}
            for row in snapshots
        ]
        by_market: dict[str, list[dict[str, Any]]] = {}
        for news in news_items:
            # The event-cue classifier and VADER model are English-only. Preserve
            # other languages for research/coverage telemetry, but never infer a
            # YES/NO direction from untranslated text or accidental Latin overlap.
            languages = news.get("source_languages")
            if isinstance(languages, (list, tuple, set)):
                normalized_languages = {
                    str(value).strip().lower() for value in languages if str(value).strip()
                }
            else:
                single_language = str(
                    news.get("source_language") or news.get("language") or ""
                ).strip().lower()
                normalized_languages = {single_language} if single_language else set()
            if news.get("directional_analysis_supported") is False:
                continue
            if normalized_languages and not normalized_languages.issubset({"en", "eng", "english"}):
                continue
            title = str(news.get("title") or "")
            candidates = match_news_to_markets(news, markets, max_matches=3)
            sentiment = analyze_news_sentiment(
                title + ". " + str(news.get("summary") or "")
            )
            published_epoch = _parse_published_epoch(news.get("published_at"))
            for candidate in candidates:
                relevance = candidate.get("relevance_score")
                if not isinstance(relevance, (int, float)) or not math.isfinite(float(relevance)) or float(relevance) < 0.40:
                    continue
                event = classify_event_outcome(
                    str(candidate.get("question") or ""),
                    title,
                )
                by_market.setdefault(str(candidate["market_id"]), []).append({
                    **candidate,
                    "event_direction": event.get("direction"),
                    "event_evidence_status": event.get("status"),
                    "event_evidence_reason": event.get("reason"),
                    "event_family": event.get("family"),
                    "event_matched_cues": event.get("matched_cues", []),
                    "sentiment_score": sentiment.get("score"),
                    "sentiment_supported": sentiment.get("supported") is True,
                    "publisher_id": str(news.get("publisher_id") or news.get("source") or ""),
                    "source": str(news.get("source") or ""),
                    "published_at_epoch": published_epoch,
                })

        results: dict[str, dict[str, Any]] = {}
        now_epoch = now.timestamp()
        for market_id, matches in by_market.items():
            event_signal = aggregate_event_outcome_evidence(
                matches,
                now_epoch=now_epoch,
                max_age_hours=self.config.maximum_news_age_hours,
                minimum_publishers=self.config.minimum_publishers,
                minimum_consensus_ratio=self.config.minimum_event_consensus_ratio,
            )
            sentiment = aggregate_market_news_sentiment(
                matches,
                now_epoch=now_epoch,
                max_age_hours=self.config.maximum_news_age_hours,
                half_life_hours=self.config.half_life_hours,
                minimum_publishers=self.config.minimum_publishers,
            )
            event_signal.update({
                "matches": len(matches),
                "event_families": sorted({
                    str(row.get("event_family"))
                    for row in matches
                    if row.get("event_family")
                }),
                "sentiment_score": sentiment.get("score"),
                "sentiment_confidence": sentiment.get("confidence", 0.0),
                "sentiment_publisher_count": sentiment.get("publisher_count", 0),
                "sentiment_article_count": sentiment.get("article_count", 0),
                "sentiment_interpretation": "diagnostic_only_not_used_for_yes_no_direction",
            })
            results[market_id] = event_signal
        return results

    def maybe_tune(self, now: datetime) -> dict[str, Any] | None:
        if not self.config.auto_tune_enabled:
            return None
        account = self._account()
        last = account["last_tune_at"]
        if last:
            parsed = datetime.fromisoformat(str(last).replace("Z", "+00:00"))
            if (now - parsed.astimezone(timezone.utc)) < timedelta(hours=self.config.auto_tune_interval_hours):
                return None
        rows = self.db.execute(
            "SELECT trade_id,market_id,status,signal_strength,entry_threshold,pnl,net_roi,closed_at,exit_reason "
            "FROM trades WHERE status='CLOSED' ORDER BY closed_at,trade_id"
        ).fetchall()
        trades = [dict(row) for row in rows]
        result = tune_sentiment_threshold(
            trades,
            current_threshold=float(account["active_sentiment_threshold"]),
            minimum_closed_trades=self.config.auto_tune_minimum_trades,
        )
        self.db.execute(
            "INSERT INTO tuning_runs(ran_at,result_json) VALUES(?,?)",
            (_iso(now), json.dumps(result, ensure_ascii=False, allow_nan=False)),
        )
        self.db.execute(
            "UPDATE account_state SET last_tune_at=?,active_sentiment_threshold=? WHERE singleton_id=1",
            (_iso(now), float(result["new_threshold"])),
        )
        return result

    def run_once(self, *, now: datetime | None = None, fetch_news: bool = True) -> dict[str, Any]:
        current = now or _utc_now()
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        current = current.astimezone(timezone.utc)
        snapshots = self.snapshot_provider.load(now=current)
        market_universe_discovered = max(
            0,
            int(getattr(self.snapshot_provider, "last_discovered_market_count", len(snapshots)) or 0),
        )
        markets_selected_for_orderbooks = max(
            0,
            int(getattr(self.snapshot_provider, "last_selected_market_count", len(snapshots)) or 0),
        )
        market_orderbook_token_requests = max(
            0,
            int(getattr(self.snapshot_provider, "last_orderbook_token_requests", len(snapshots) * 2) or 0),
        )
        # Persist the observation set before any paper decision is evaluated. A
        # storage error aborts this cycle rather than silently losing its audit trail.
        market_history = self.market_history_store.append_snapshots(snapshots, captured_at=current)
        news_result: dict[str, Any] = {
            "source": "shared_rss_archive",
            "poll_status_available": False,
            "network_requests_made": 0,
            "feeds_configured": len(getattr(self.news_collector, "feeds", ()) or ()),
            "feeds_succeeded": 0,
            "feeds_failed": 0,
            "items_added": 0,
            "items_total_recent": len(getattr(self.news_collector, "items", []) or []),
        }
        if fetch_news:
            archive_reader = getattr(self.news_collector, "read_archive_snapshot", None)
            fetcher = getattr(self.news_collector, "fetch_once", None)
            if callable(archive_reader):
                # Production Paper consumes the API-owned shared RSS archive.
                # It must never issue a second set of requests for the same feeds.
                news_result = archive_reader()
            elif callable(fetcher):
                # Injected one-shot collectors are retained for deterministic
                # tests/research; report their poll path explicitly.
                news_result = fetcher()
                news_result.setdefault("poll_status_available", True)
                news_result.setdefault(
                    "network_requests_made",
                    int(news_result.get("feeds_configured") or 0),
                )
            else:
                # Minimal injected collectors can still contribute their current
                # in-memory archive without any implicit network side effects.
                news_result["items_total_recent"] = len(
                    getattr(self.news_collector, "items", []) or []
                )
        gdelt_result: dict[str, Any] = {
            "topics_configured": 0,
            "topics_succeeded": 0,
            "topics_failed": 0,
            "items_added": 0,
            "items_total_recent": 0,
            "topics_attempted": [],
            "topic_errors": [],
            "topics_seen_in_archive": [],
            "network_requests_made": 0,
            "poll_status_available": False,
        }
        gdelt_error_type: str | None = None
        if fetch_news and self.gdelt_collector is not None:
            try:
                archive_reader = getattr(self.gdelt_collector, "read_archive_snapshot", None)
                if callable(archive_reader):
                    # Production Paper consumes the app-owned shared archive; it
                    # must not open a second GDELT request stream of its own.
                    gdelt_result = archive_reader()
                else:
                    # Deterministic injected test/research collectors may provide
                    # their own one-shot source without the shared archive API.
                    gdelt_result = self.gdelt_collector.fetch_once()
            except Exception as exc:
                # A GDELT archive outage must not discard working RSS sources or
                # stop the Paper cycle. Record only the exception type.
                gdelt_error_type = type(exc).__name__[:80]

        rss_items = list(self.news_collector.items[-500:])
        gdelt_items = (
            list(self.gdelt_collector.items[-500:])
            if self.gdelt_collector is not None else []
        )
        # URL canonicalization merges the same article across RSS/GDELT lanes,
        # removes tracking-only URL variants and keeps GDELT index time separate
        # from verified publisher publication time.
        news_items = merge_news_sources(rss_items, gdelt_items, max_items=500)
        news_items.sort(
            key=lambda item: _parse_published_epoch(item.get("published_at"))
            or _parse_published_epoch(item.get("indexed_at"))
            or _parse_published_epoch(item.get("fetched_at"))
            or 0.0,
            reverse=True,
        )
        news_source_coverage = summarize_news_source_coverage(news_items)
        news_languages = list(news_source_coverage["source_languages_observed"])
        news_regions = list(news_source_coverage["coverage_regions_observed"])
        news_non_english = sum(
            1 for item in news_items
            if item.get("directional_analysis_supported") is not True
        )
        signals = self._build_signals(news_items, snapshots, current)
        by_market = {row["market_id"]: row for row in snapshots}

        with self.db:
            closed, close_blocked = self._close_due_trades(by_market, current)
            gates = self._update_equity_and_gates(current)
            opened = []
            decisions = []
            account = self._account()
            threshold = float(account["active_sentiment_threshold"])
            for snapshot in snapshots:
                signal = signals.get(snapshot["market_id"])
                if (
                    not signal
                    or signal.get("qualified") is not True
                    or signal.get("direction") not in {"YES", "NO"}
                    or signal.get("score") is None
                ):
                    continue
                score = float(signal["score"])
                threshold_now = float(self._account()["active_sentiment_threshold"])
                direction = str(signal["direction"])
                eligible = abs(score) >= threshold_now
                reason = "signal_threshold_not_met"
                if eligible:
                    gates = self._update_equity_and_gates(current)
                if eligible and not gates["new_entries_allowed"]:
                    eligible = False
                    reason = "daily_or_portfolio_drawdown_limit"
                elif eligible:
                    result, skip_reason = self._open_trade(
                        snapshot,
                        {**signal, "threshold": threshold_now},
                        current,
                    )
                    if result:
                        opened.append(result)
                        reason = "paper_position_opened"
                    else:
                        eligible = False
                        reason = skip_reason
                self.db.execute(
                    "INSERT INTO decisions(observed_at,market_id,sentiment_score,sentiment_confidence,"
                    "publisher_count,article_count,selected_direction,decision,reason) "
                    "VALUES(?,?,?,?,?,?,?,?,?)",
                    (
                        _iso(current), snapshot["market_id"], signal.get("sentiment_score"),
                        float(signal.get("sentiment_confidence") or 0.0),
                        int(signal["publisher_count"]), int(signal["article_count"]),
                        direction, "ENTERED" if reason == "paper_position_opened" else "SKIPPED",
                        reason,
                    ),
                )
            self._insert_observations(snapshots)
            tuning = self.maybe_tune(current)
            final_gates = self._update_equity_and_gates(current)
            self.db.commit()

        summary = self.summary()
        discovery_pages_attempted = getattr(
            self.snapshot_provider, "last_discovery_pages_attempted", None
        )
        discovery_pages_succeeded = getattr(
            self.snapshot_provider, "last_discovery_pages_succeeded", None
        )
        discovery_pages_failed = getattr(
            self.snapshot_provider, "last_discovery_pages_failed", None
        )
        return {
            "mode": ENGINE_MODE, "dry_run": DRY_RUN, "live_execution_enabled": LIVE_EXECUTION_ENABLED,
            "markets_loaded": len(snapshots),
            "market_universe_discovered": market_universe_discovered,
            "markets_selected_for_orderbooks": markets_selected_for_orderbooks,
            "market_orderbook_token_requests": market_orderbook_token_requests,
            "market_snapshots_usable": len(snapshots),
            "market_selected_categories": list(
                getattr(self.snapshot_provider, "last_selected_categories", []) or []
            ),
            "market_discovery_pages_attempted": discovery_pages_attempted,
            "market_discovery_pages_succeeded": discovery_pages_succeeded,
            "market_discovery_pages_failed": discovery_pages_failed,
            "market_discovery_scan_complete": (
                discovery_pages_succeeded is not None
                and discovery_pages_succeeded > 0
                and discovery_pages_failed == 0
            ),
            "market_category_quota": getattr(self.snapshot_provider, "max_markets_per_category", None),
            "market_sampling_policy": "top_24h_volume_bounded_multi_page_gamma_sample_with_category_diversity",
            "market_data_source": self.config.market_data_source,
            "market_history": market_history,
            "news_feeds_configured": int(news_result.get("feeds_configured") or 0),
            "news_feeds_succeeded": int(news_result.get("feeds_succeeded") or 0),
            "news_feeds_failed": int(news_result.get("feeds_failed") or 0),
            "news_poll_status_available": news_result.get("poll_status_available") is True,
            "news_network_requests_made": int(news_result.get("network_requests_made") or 0),
            "news_archive_items_total_recent": int(news_result.get("items_total_recent") or len(news_items)),
            "news_languages_seen": news_languages,
            "news_regions_seen": news_regions,
            "news_non_english_items_unscored": news_non_english,
            "news_items_considered": len(news_items),
            "news_source_coverage": news_source_coverage,
            "news_sources_used": news_source_coverage["source_types"],
            "news_distinct_publishers": news_source_coverage["distinct_publisher_count"],
            "gdelt_enabled": self.gdelt_collector is not None,
            "gdelt_topics_configured": int(gdelt_result.get("topics_configured") or 0),
            "gdelt_topics_succeeded": int(gdelt_result.get("topics_succeeded") or 0),
            "gdelt_topics_failed": int(gdelt_result.get("topics_failed") or 0),
            "gdelt_topics_seen_in_archive": list(
                gdelt_result.get("topics_seen_in_archive")
                or gdelt_result.get("topic_categories_seen")
                or []
            ),
            "gdelt_topics_seen_in_archive_count": len(
                gdelt_result.get("topics_seen_in_archive")
                or gdelt_result.get("topic_categories_seen")
                or []
            ),
            "gdelt_network_requests_made": int(gdelt_result.get("network_requests_made", 0) or 0),
            "gdelt_poll_status_available": gdelt_result.get("poll_status_available", True) is True,
            "gdelt_items_added": int(gdelt_result.get("items_added") or 0),
            "gdelt_items_total_recent": int(gdelt_result.get("items_total_recent") or 0),
            "gdelt_error_type": gdelt_error_type,
            "market_signals": len(signals),
            "qualified_event_signals": sum(1 for signal in signals.values() if signal.get("qualified") is True),
            "event_signal_method": "explicit_event_cue_publisher_consensus_v1",
            "opened": opened, "closed": closed, "close_blocked": close_blocked,
            "tuning": tuning, "risk_gates": final_gates, "portfolio": summary,
            "research_only": True, "execution": "none",
        }

    def summary(self) -> dict[str, Any]:
        account = self._account()
        equity = self._equity()
        open_count = self.db.execute("SELECT COUNT(*) AS n FROM trades WHERE status='OPEN'").fetchone()["n"]
        closed_count = self.db.execute("SELECT COUNT(*) AS n FROM trades WHERE status='CLOSED'").fetchone()["n"]
        win_count = self.db.execute("SELECT COUNT(*) AS n FROM trades WHERE status='CLOSED' AND pnl>0").fetchone()["n"]
        realized = self.db.execute("SELECT COALESCE(SUM(pnl),0) AS pnl FROM trades WHERE status='CLOSED'").fetchone()["pnl"]
        closed_rows = self.db.execute(
            "SELECT trade_id,pnl,entry_fee,exit_fee,opened_at,closed_at "
            "FROM trades WHERE status='CLOSED' ORDER BY closed_at,trade_id"
        ).fetchall()
        performance = evaluate_paper_performance(
            [dict(row) for row in closed_rows],
            starting_cash=float(account["starting_cash"]),
        )
        tuning_row = self.db.execute(
            "SELECT ran_at,result_json FROM tuning_runs ORDER BY tuning_id DESC LIMIT 1"
        ).fetchone()
        last_tuning = None
        if tuning_row is not None:
            try:
                tuning_result = json.loads(str(tuning_row["result_json"]))
                if not isinstance(tuning_result, dict):
                    raise ValueError("tuning result must be an object")
                last_tuning = {
                    "ran_at": str(tuning_row["ran_at"]),
                    "result": tuning_result,
                }
            except (TypeError, ValueError, json.JSONDecodeError):
                last_tuning = {
                    "ran_at": str(tuning_row["ran_at"]),
                    "status": "unreadable_audit_record",
                    "applied": False,
                }
        max_position_usd, max_open_exposure_usd = self.config.entry_limits(equity)
        return {
            "cash": round(float(account["cash"]), 8), "equity": round(equity, 8),
            "realized_pnl": round(float(realized or 0.0), 8),
            "open_positions": int(open_count), "closed_positions": int(closed_count),
            "risk_policy": {
                "capital_focus": "event_secondary",
                "max_position_usd": round(max_position_usd, 8),
                "max_position_equity_pct": self.config.max_position_equity_pct * 100.0,
                "max_open_exposure_usd": round(max_open_exposure_usd, 8),
                "max_open_exposure_equity_pct": self.config.max_open_exposure_equity_pct * 100.0,
                "max_open_positions": self.config.max_open_positions,
                "research_only": True,
                "execution": "none",
            },
            "win_rate_pct": round(100.0 * int(win_count) / int(closed_count), 4) if closed_count else None,
            "active_event_evidence_threshold": float(account["active_sentiment_threshold"]),
            "active_sentiment_threshold": float(account["active_sentiment_threshold"]),  # backward-compatible API alias
            "performance": performance,
            "last_tuning": last_tuning,
            "mode": ENGINE_MODE, "execution": "none",
        }


def main() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    parser = argparse.ArgumentParser(description="News-driven paper simulator using public read-only Polymarket market data")
    parser.add_argument("--once", action="store_true", help="Run one snapshot/news cycle and exit")
    args = parser.parse_args()
    bot = OfflineNewsPaperBot()
    try:
        while True:
            result = bot.run_once()
            print(json.dumps(result, ensure_ascii=False, indent=2))
            if args.once:
                break
            time.sleep(bot.config.poll_seconds)
    finally:
        bot.close()


if __name__ == "__main__":
    main()
