"""Resilient public Perps market-history collector; no account or execution access."""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from backup_paper_data import create_paper_data_backups
from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider
from perps_market_history_store import PerpsMarketHistoryStore
from perps_paper_config import perps_engine_options_from_env
from perps_paper_engine import PerpsPaperEngine

# Resume an incremental funding-research fetch this long before the newest stored settlement (late rows, clock skew).
FUNDING_RESUME_OVERLAP_MS = 3 * 3_600_000


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _positive_int_env(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = os.getenv(name)
    try:
        value = int(raw) if raw is not None else default
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name} must be an integer") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean")


def _write_status(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, sort_keys=True, allow_nan=False)
    temp: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=str(path.parent),
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temp = handle.name
            handle.write(serialized + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        temp = None
    finally:
        if temp:
            try:
                os.unlink(temp)
            except FileNotFoundError:
                pass


def _status_count(value: Any, field: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{field} must be an integer >= {minimum}")
    return value


def _load_discovery_checkpoint(path: Path) -> tuple[int, int]:
    """Restore a bounded discovery cursor from the previous atomic status file."""
    try:
        if path.is_symlink() or not path.is_file():
            return 0, 0
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or raw.get("schema_version") != 1:
            return 0, 0
        offset = raw.get("discovery_next_offset", 0)
        pool_size = raw.get("discovery_pool_size", 0)
        if (
            isinstance(offset, bool) or not isinstance(offset, int)
            or not 0 <= offset <= 1_000_000_000
            or isinstance(pool_size, bool) or not isinstance(pool_size, int)
            or not 0 <= pool_size <= 1_000_000
        ):
            return 0, 0
        return (offset % pool_size if pool_size else offset), pool_size
    except (OSError, UnicodeError, ValueError, TypeError, json.JSONDecodeError):
        return 0, 0


def _activity_decimal(value: Any) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return result if result.is_finite() and result >= 0 else None


def _activity_distribution(values: list[Decimal]) -> dict[str, str | int | None]:
    ordered = sorted(values)
    if not ordered:
        return {"count": 0, "min": None, "median": None, "max": None}
    middle = len(ordered) // 2
    median = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
    return {
        "count": len(ordered),
        "min": str(ordered[0]),
        "median": str(median),
        "max": str(ordered[-1]),
    }


def _summarize_market_activity(snapshots: list[dict[str, Any]]) -> dict[str, Any]:
    volume_values: list[Decimal] = []
    open_interest_values: list[Decimal] = []
    both = missing_any = 0
    for snapshot in snapshots:
        ticker = snapshot.get("ticker") if isinstance(snapshot, dict) else None
        if not isinstance(ticker, dict):
            missing_any += 1
            continue
        volume = _activity_decimal(ticker.get("volume_24h"))
        open_interest = _activity_decimal(ticker.get("open_interest"))
        if volume is not None:
            volume_values.append(volume)
        if open_interest is not None:
            open_interest_values.append(open_interest)
        if volume is not None and open_interest is not None:
            both += 1
        else:
            missing_any += 1
    return {
        "markets_scanned": len(snapshots),
        "markets_with_volume_24h": len(volume_values),
        "markets_with_open_interest": len(open_interest_values),
        "markets_with_both": both,
        "markets_missing_any": missing_any,
        "source_units": "venue_reported_units; not normalized across instruments",
        "volume_24h": _activity_distribution(volume_values),
        "open_interest": _activity_distribution(open_interest_values),
    }

def _sanitize_fee_coverage_by_category(value: Any) -> dict[str, dict[str, int]]:
    if not isinstance(value, dict):
        return {}
    result: dict[str, dict[str, int]] = {}
    for category, counts in list(value.items())[:40]:
        if not isinstance(category, str) or not 1 <= len(category) <= 40 or not isinstance(counts, dict):
            continue
        parsed: dict[str, int] = {}
        valid = True
        for field in ("markets", "verified", "missing"):
            raw = counts.get(field)
            if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
                valid = False
                break
            parsed[field] = raw
        if valid and parsed["verified"] + parsed["missing"] == parsed["markets"]:
            result[category] = parsed
    return dict(sorted(result.items()))


def _sanitize_market_activity(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        value = {}
    result: dict[str, Any] = {
        "markets_scanned": 0,
        "markets_with_volume_24h": 0,
        "markets_with_open_interest": 0,
        "markets_with_both": 0,
        "markets_missing_any": 0,
        "source_units": "venue_reported_units; not normalized across instruments",
    }
    for field in (
        "markets_scanned", "markets_with_volume_24h",
        "markets_with_open_interest", "markets_with_both", "markets_missing_any",
    ):
        raw = value.get(field, 0)
        if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0:
            result[field] = raw
    for metric in ("volume_24h", "open_interest"):
        raw = value.get(metric)
        if not isinstance(raw, dict):
            raw = {}
        clean: dict[str, Any] = {"count": 0, "min": None, "median": None, "max": None}
        count = raw.get("count", 0)
        if isinstance(count, int) and not isinstance(count, bool) and count >= 0:
            clean["count"] = count
        for field in ("min", "median", "max"):
            parsed = _activity_decimal(raw.get(field))
            clean[field] = str(parsed) if parsed is not None else None
        result[metric] = clean
    return result

def _sanitize_missing_fee_markets(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        return []
    result: list[dict[str, str]] = []
    for item in value[:20]:
        if not isinstance(item, dict):
            continue
        symbol, category = item.get("symbol"), item.get("category")
        if (
            isinstance(symbol, str) and 1 <= len(symbol) <= 100
            and isinstance(category, str) and 1 <= len(category) <= 40
        ):
            result.append({"symbol": symbol, "category": category})
    return result


def _sanitize_paper_summary(value: Any) -> dict[str, Any] | None:
    """Allowlist paper portfolio telemetry and never expose raw database rows."""
    if not isinstance(value, dict):
        return None
    summary: dict[str, Any] = {
        "mode": "POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER",
        "research_only": True,
        "live_execution_enabled": False,
        "order_submission_allowed": False,
        "execution": "none",
        "margin_mode": "isolated",
        "cross_margin_supported": False,
        "maintenance_margin_rule": "0.5 / instrument_max_leverage",
        "liquidation_is_venue_exact": False,
        "liquidation_model_limitations": "no insurance-fund backstop or auto-deleveraging simulation",
    }
    amount_fields = (
        "cash", "equity", "peak_equity", "isolated_margin_reserved",
        "unrealized_pnl", "open_notional", "effective_leverage",
        "peak_drawdown_pct", "daily_pnl_pct", "closed_net_pnl", "daily_start_equity",
        "max_leverage", "max_position_notional", "max_total_notional",
        "max_entry_impact_bps", "taker_fee_rate_assumption", "liquidation_fee_rate_assumption",
    )
    for field in amount_fields:
        raw = value.get(field)
        if raw is None:
            continue
        text_value = str(raw).strip()
        if len(text_value) > 80:
            continue
        try:
            from decimal import Decimal, InvalidOperation
            parsed = Decimal(text_value)
            if parsed.is_finite():
                summary[field] = text_value
        except (InvalidOperation, ValueError, TypeError):
            continue
    for field in ("open_positions", "closed_positions"):
        raw = value.get(field)
        if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0:
            summary[field] = raw
    if value.get("halted") in (True, False):
        summary["halted"] = value["halted"]
    if value.get("halt_reason") is None or isinstance(value.get("halt_reason"), str):
        summary["halt_reason"] = str(value.get("halt_reason"))[:120] if value.get("halt_reason") else None
    if isinstance(value.get("utc_day"), str):
        summary["utc_day"] = value["utc_day"][:10]
    performance = value.get("performance")
    if isinstance(performance, dict):
        safe_performance: dict[str, Any] = {
            "descriptive_only": True,
            "out_of_sample_validated": False,
            "live_execution_eligible": False,
        }
        for field in (
            "closed_trades", "winning_trades", "losing_trades", "breakeven_trades",
        ):
            raw = performance.get(field)
            if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0:
                safe_performance[field] = raw
        decimal_fields = (
            "win_rate_pct", "gross_closed_pnl", "net_closed_pnl_after_fees_and_funding",
            "net_expectancy_per_closed_trade", "profit_factor", "entry_fees_paid",
            "exit_fees_paid", "liquidation_fees_paid", "total_fees_paid", "funding_paid",
        )
        for field in decimal_fields:
            raw = performance.get(field)
            if raw is None:
                safe_performance[field] = None
                continue
            text_value = str(raw).strip()
            if len(text_value) > 80:
                continue
            try:
                from decimal import Decimal, InvalidOperation
                parsed = Decimal(text_value)
                if parsed.is_finite():
                    safe_performance[field] = text_value
            except (InvalidOperation, ValueError, TypeError):
                continue
        if performance.get("profit_factor_status") in {
            "calculated", "undefined_without_closed_losses", "no_closed_trades",
        }:
            safe_performance["profit_factor_status"] = performance["profit_factor_status"]
        summary["performance"] = safe_performance
    if isinstance(value.get("event_counts"), dict):
        counts = {}
        for key, count in list(value["event_counts"].items())[:30]:
            if isinstance(key, str) and isinstance(count, int) and not isinstance(count, bool) and count >= 0:
                counts[key[:80]] = count
        summary["event_counts"] = counts
    reasons = value.get("entry_blocked_reasons")
    if isinstance(reasons, dict):
        safe_reasons: dict[str, int] = {}
        for key, count in list(reasons.items())[:12]:
            if isinstance(key, str) and isinstance(count, int) and not isinstance(count, bool) and count >= 0:
                safe_reasons[key[:80]] = count
        summary["entry_blocked_reasons"] = safe_reasons
    return summary


def _sanitize_funding_research(raw: Any) -> dict[str, Any]:
    """Allowlist aggregate funding-archive coverage; never expose raw rows or IDs."""
    if not isinstance(raw, dict):
        raw = {}
    enabled = raw.get("enabled") is True
    status = raw.get("status")
    if status not in {"disabled", "starting", "healthy", "partial", "unavailable", "unknown"}:
        status = "unknown" if enabled else "disabled"
    result = {
        "enabled": enabled,
        "status": status,
        "lookback_days": _status_count(raw.get("lookback_days", 0), "funding_research.lookback_days"),
        "poll_interval_seconds": _status_count(
            raw.get("poll_interval_seconds", 0),
            "funding_research.poll_interval_seconds",
        ),
        "instruments_attempted": _status_count(
            raw.get("instruments_attempted", 0),
            "funding_research.instruments_attempted",
        ),
        "instruments_succeeded": _status_count(
            raw.get("instruments_succeeded", 0),
            "funding_research.instruments_succeeded",
        ),
        "instruments_failed": _status_count(
            raw.get("instruments_failed", 0),
            "funding_research.instruments_failed",
        ),
        "instruments_with_settlements": _status_count(
            raw.get("instruments_with_settlements", 0),
            "funding_research.instruments_with_settlements",
        ),
        "instruments_without_settlements": _status_count(
            raw.get("instruments_without_settlements", 0),
            "funding_research.instruments_without_settlements",
        ),
        "settlements_received_last_run": _status_count(
            raw.get("settlements_received_last_run", 0),
            "funding_research.settlements_received_last_run",
        ),
        "settlements_inserted_last_run": _status_count(
            raw.get("settlements_inserted_last_run", 0),
            "funding_research.settlements_inserted_last_run",
        ),
        "settlements_duplicates_last_run": _status_count(
            raw.get("settlements_duplicates_last_run", 0),
            "funding_research.settlements_duplicates_last_run",
        ),
        "settlements_conflicts_last_run": _status_count(
            raw.get("settlements_conflicts_last_run", 0),
            "funding_research.settlements_conflicts_last_run",
        ),
        "last_attempt_at": (
            str(raw.get("last_attempt_at"))[:80]
            if isinstance(raw.get("last_attempt_at"), str) else None
        ),
        "last_success_at": (
            str(raw.get("last_success_at"))[:80]
            if isinstance(raw.get("last_success_at"), str) else None
        ),
        "last_error": (
            str(raw.get("last_error"))[:200]
            if isinstance(raw.get("last_error"), str) else None
        ),
        "research_only": True,
        "execution": "none",
    }
    if result["instruments_succeeded"] > result["instruments_attempted"]:
        raise ValueError("funding_research success count exceeds attempts")
    if result["instruments_failed"] > result["instruments_attempted"]:
        raise ValueError("funding_research failure count exceeds attempts")
    if result["instruments_with_settlements"] + result["instruments_without_settlements"] > result["instruments_succeeded"]:
        raise ValueError("funding_research settlement-coverage counts exceed successes")
    return result


def read_perps_worker_status(path: str | Path) -> dict[str, Any]:
    """Return a fixed allowlisted status view; discard unknown fields."""
    target = Path(path).expanduser()
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
        if (
            not isinstance(raw, dict)
            or isinstance(raw.get("schema_version"), bool)
            or raw.get("schema_version") != 1
        ):
            raise ValueError("invalid Perps worker status schema")
        missing_open_ids = raw.get("open_position_instruments_missing", [])
        if (
            not isinstance(missing_open_ids, list)
            or len(missing_open_ids) > 10
            or any(
                isinstance(value, bool) or not isinstance(value, int) or value < 0
                for value in missing_open_ids
            )
        ):
            raise ValueError("invalid missing open-position instrument IDs")
        selected_ids = raw.get("discovery_selected_instrument_ids", [])
        if (
            not isinstance(selected_ids, list)
            or len(selected_ids) > 50
            or any(
                isinstance(value, bool) or not isinstance(value, int) or value < 0
                for value in selected_ids
            )
        ):
            raise ValueError("invalid Perps discovery instrument IDs")
        coverage_pct = raw.get("universe_coverage_pct")
        if coverage_pct is not None and (
            isinstance(coverage_pct, bool)
            or not isinstance(coverage_pct, (int, float))
            or not 0 <= float(coverage_pct) <= 100
        ):
            raise ValueError("invalid Perps universe coverage percentage")
        status = {
            "schema_version": 1,
            "enabled": raw.get("enabled") is True,
            "worker_state": raw.get("worker_state") if raw.get("worker_state") in {
                "starting", "healthy", "degraded", "stopped"
            } else "unknown",
            "last_heartbeat_at": raw.get("last_heartbeat_at"),
            "last_success_at": raw.get("last_success_at"),
            "last_error": str(raw.get("last_error"))[:240] if raw.get("last_error") else None,
            "consecutive_failures": _status_count(raw.get("consecutive_failures", 0), "consecutive_failures"),
            "markets_in_last_snapshot": _status_count(raw.get("markets_in_last_snapshot", 0), "markets_in_last_snapshot"),
            "markets_with_fee_schedule": _status_count(raw.get("markets_with_fee_schedule", 0), "markets_with_fee_schedule"),
            "funding_research": _sanitize_funding_research(raw.get("funding_research")),
            "fee_coverage_by_category": _sanitize_fee_coverage_by_category(raw.get("fee_coverage_by_category", {})),
            "market_activity": _sanitize_market_activity(raw.get("market_activity", {})),
            "markets_missing_fee_schedule": _sanitize_missing_fee_markets(raw.get("markets_missing_fee_schedule", [])),
            "universe_instrument_count": _status_count(raw.get("universe_instrument_count", 0), "universe_instrument_count"),
            "discovery_pool_size": _status_count(raw.get("discovery_pool_size", 0), "discovery_pool_size"),
            "discovery_offset": _status_count(raw.get("discovery_offset", 0), "discovery_offset"),
            "discovery_next_offset": _status_count(raw.get("discovery_next_offset", 0), "discovery_next_offset"),
            "discovery_selected_instrument_ids": list(selected_ids),
            "discovery_rotation_enabled": raw.get("discovery_rotation_enabled") is True,
            "discovery_selection_order": (
                raw.get("discovery_selection_order")
                if raw.get("discovery_selection_order") == "volume_24h_then_open_interest"
                else "unknown"
            ),
            "historical_instruments_covered": _status_count(raw.get("historical_instruments_covered", 0), "historical_instruments_covered"),
            "universe_coverage_pct": round(float(coverage_pct), 3) if coverage_pct is not None else None,
            "snapshots_inserted_total": _status_count(raw.get("snapshots_inserted_total", 0), "snapshots_inserted_total"),
            "history_rows": _status_count(raw.get("history_rows", 0), "history_rows"),
            "poll_interval_seconds": _status_count(raw.get("poll_interval_seconds", 30), "poll_interval_seconds", minimum=1),
            "heartbeat_timeout_seconds": _status_count(
                raw.get("heartbeat_timeout_seconds", 180),
                "heartbeat_timeout_seconds",
                minimum=60,
            ),
            "history_retention_days": _status_count(raw.get("history_retention_days", 14), "history_retention_days", minimum=1),
            "expired_rows_pruned_total": _status_count(raw.get("expired_rows_pruned_total", 0), "expired_rows_pruned_total"),
            "paper_engine_enabled": raw.get("paper_engine_enabled") is True,
            "paper_engine_state": raw.get("paper_engine_state") if raw.get("paper_engine_state") in {
                "disabled", "starting", "healthy", "halted", "degraded"
            } else "unknown",
            "paper_engine_degraded_reason": (
                str(raw.get("paper_engine_degraded_reason"))[:120]
                if isinstance(raw.get("paper_engine_degraded_reason"), str)
                else None
            ),
            "open_position_instruments_missing": sorted(set(missing_open_ids)),
            "paper_engine": _sanitize_paper_summary(raw.get("paper_engine")),
            "last_backup_at": raw.get("last_backup_at"),
            "last_backup_manifest_name": str(raw.get("last_backup_manifest_name") or "")[:200] or None,
            "backup_files_last_run": _status_count(raw.get("backup_files_last_run", 0), "backup_files_last_run"),
            "backup_files_expected_last_run": _status_count(
                raw.get("backup_files_expected_last_run", 2),
                "backup_files_expected_last_run",
                minimum=2,
            ),
            "perps_order_journal_present": raw.get("perps_order_journal_present") is True,
            "perps_order_journal_backed_up": raw.get("perps_order_journal_backed_up") is True,
            "backup_error_type": str(raw.get("backup_error_type") or "")[:80] or None,
            "backup_consecutive_failures": _status_count(raw.get("backup_consecutive_failures", 0), "backup_consecutive_failures"),
            "backup_retry_delay_seconds": _status_count(raw.get("backup_retry_delay_seconds", 0), "backup_retry_delay_seconds"),
            "backup_interval_hours": _status_count(raw.get("backup_interval_hours", 6), "backup_interval_hours", minimum=1),
            "research_only": True,
            "live_execution_enabled": False,
            "execution": "none",
        }
        return status
    except FileNotFoundError:
        return {
            "schema_version": 1, "enabled": False, "worker_state": "unknown",
            "last_heartbeat_at": None, "last_success_at": None,
            "last_error": "status_file_missing", "consecutive_failures": 0,
            "markets_in_last_snapshot": 0, "markets_with_fee_schedule": 0,
            "funding_research": _sanitize_funding_research({"status": "unknown"}),
            "fee_coverage_by_category": {}, "markets_missing_fee_schedule": [], "market_activity": _sanitize_market_activity({}),
            "universe_instrument_count": 0, "discovery_pool_size": 0,
            "discovery_offset": 0, "discovery_next_offset": 0,
            "discovery_selected_instrument_ids": [], "discovery_rotation_enabled": False,
            "discovery_selection_order": "unknown", "historical_instruments_covered": 0,
            "universe_coverage_pct": None,
            "snapshots_inserted_total": 0,
            "history_rows": 0, "poll_interval_seconds": None,
            "heartbeat_timeout_seconds": 180,
            "history_retention_days": None, "expired_rows_pruned_total": 0,
            "paper_engine_enabled": False, "paper_engine_state": "unknown",
            "paper_engine_degraded_reason": None, "open_position_instruments_missing": [],
            "paper_engine": None,
            "research_only": True, "live_execution_enabled": False, "execution": "none",
        }
    except (OSError, UnicodeError, ValueError, TypeError, json.JSONDecodeError):
        return {
            "schema_version": 1, "enabled": False, "worker_state": "unknown",
            "last_heartbeat_at": None, "last_success_at": None,
            "last_error": "status_file_invalid", "consecutive_failures": 0,
            "markets_in_last_snapshot": 0, "markets_with_fee_schedule": 0,
            "funding_research": _sanitize_funding_research({"status": "unknown"}),
            "fee_coverage_by_category": {}, "markets_missing_fee_schedule": [],
            "market_activity": _sanitize_market_activity({}),
            "universe_instrument_count": 0, "discovery_pool_size": 0,
            "discovery_offset": 0, "discovery_next_offset": 0,
            "discovery_selected_instrument_ids": [], "discovery_rotation_enabled": False,
            "discovery_selection_order": "unknown", "historical_instruments_covered": 0,
            "universe_coverage_pct": None,
            "snapshots_inserted_total": 0,
            "history_rows": 0, "poll_interval_seconds": None,
            "heartbeat_timeout_seconds": 180,
            "history_retention_days": None, "expired_rows_pruned_total": 0,
            "paper_engine_enabled": False, "paper_engine_state": "unknown",
            "paper_engine_degraded_reason": None, "open_position_instruments_missing": [],
            "paper_engine": None,
            "research_only": True, "live_execution_enabled": False, "execution": "none",
        }


def run_worker(
    *,
    provider: Any | None = None,
    store: Any | None = None,
    stop_event: Any | None = None,
    status_path: str | Path | None = None,
    poll_interval_seconds: int | None = None,
    history_retention_days: int | None = None,
    paper_engine: Any | None = None,
    paper_engine_enabled: bool | None = None,
    backup_function: Any | None = create_paper_data_backups,
    backup_interval_hours: int | None = None,
    backup_directory: str | Path | None = None,
    backup_retain: int | None = None,
    max_consecutive_failures: int | None = None,
    max_cycles: int | None = None,
) -> int:
    """Poll read-only Perps market data, archive it, and retry with bounded backoff."""
    stopping = stop_event or threading.Event()
    interval = poll_interval_seconds or _positive_int_env(
        "PERPS_POLL_INTERVAL_SECONDS", 30, 15, 300
    )
    if not 15 <= interval <= 300:
        raise ValueError("poll_interval_seconds must be between 15 and 300")
    retention_days = history_retention_days or _positive_int_env(
        "PERPS_HISTORY_RETENTION_DAYS", 14, 1, 365
    )
    if not 1 <= retention_days <= 365:
        raise ValueError("history_retention_days must be between 1 and 365")
    funding_research_enabled = _bool_env("PERPS_FUNDING_RESEARCH_ENABLED", False)
    funding_research_interval = _positive_int_env(
        "PERPS_FUNDING_RESEARCH_INTERVAL_SECONDS", 3600, 300, 86_400
    )
    funding_research_lookback_days = _positive_int_env(
        "PERPS_FUNDING_RESEARCH_LOOKBACK_DAYS", 14, 1, 30
    )
    if funding_research_lookback_days > retention_days:
        raise ValueError(
            "PERPS_FUNDING_RESEARCH_LOOKBACK_DAYS must not exceed PERPS_HISTORY_RETENTION_DAYS"
        )
    failure_limit = (
        _positive_int_env("PERPS_WORKER_MAX_CONSECUTIVE_FAILURES", 10, 1, 50)
        if max_consecutive_failures is None else max_consecutive_failures
    )
    if isinstance(failure_limit, bool) or not isinstance(failure_limit, int) or not 1 <= failure_limit <= 50:
        raise ValueError("max_consecutive_failures must be an integer between 1 and 50")
    market_limit = _positive_int_env("PERPS_MARKET_LIMIT", 20, 1, 50)
    # Extra contracts sampled in rotation on top of the stable, activity-ranked slice (0 = off).
    rotating_slots = _positive_int_env("PERPS_ROTATING_SLOTS", 0, 0, 30)
    if market_limit + rotating_slots > 50:
        raise ValueError("PERPS_MARKET_LIMIT plus PERPS_ROTATING_SLOTS must not exceed 50")
    # Open positions are polled in addition to the regular discovery slice.
    # Reserve the provider's maximum of ten prioritized open instruments.
    maximum_prioritized_open_positions = 10
    minimum_heartbeat_timeout = max(
        180,
        interval * 3
        + (market_limit + rotating_slots + maximum_prioritized_open_positions) * 8
        + 80,
    )
    heartbeat_timeout = _positive_int_env(
        "PERPS_WORKER_HEARTBEAT_TIMEOUT_SECONDS",
        minimum_heartbeat_timeout,
        minimum_heartbeat_timeout,
        7200,
    )
    current_provider = provider or PerpsPublicMarketDataProvider(
        market_limit=market_limit,
        rotating_slots=rotating_slots,
        max_age_seconds=10.0,
        depth=10,
    )
    database = Path(os.getenv("PERPS_MARKET_HISTORY_DB", "data/perps_market_history.sqlite3")).expanduser()
    paper_database = Path(os.getenv(
        "PERPS_PAPER_DB",
        str(Path(os.getenv("DATA_DIR", "data")) / "perps_paper.sqlite3"),
    )).expanduser()
    perps_order_journal_database = Path(os.getenv(
        "PERPS_ORDER_JOURNAL_DB",
        str(Path(os.getenv("DATA_DIR", "data")) / "perps_order_journal.sqlite3"),
    )).expanduser()
    backup_interval = (
        _positive_int_env("PERPS_BACKUP_INTERVAL_HOURS", 6, 1, 168)
        if backup_interval_hours is None else backup_interval_hours
    )
    if isinstance(backup_interval, bool) or not isinstance(backup_interval, int) or not 1 <= backup_interval <= 168:
        raise ValueError("backup_interval_hours must be an integer between 1 and 168")
    retain_backups = (
        _positive_int_env("PERPS_BACKUP_RETAIN", 30, 1, 365)
        if backup_retain is None else backup_retain
    )
    if isinstance(retain_backups, bool) or not isinstance(retain_backups, int) or not 1 <= retain_backups <= 365:
        raise ValueError("backup_retain must be an integer between 1 and 365")
    chosen_backup_directory = Path(backup_directory or os.getenv(
        "PERPS_BACKUP_DIRECTORY",
        str(Path(os.getenv("DATA_DIR", "data")) / "perps_backups"),
    )).expanduser()
    current_store = store or PerpsMarketHistoryStore(database)
    status_file = Path(status_path or os.getenv(
        "PERPS_MARKET_WORKER_STATUS_FILE", "data/perps_market_worker_status.json"
    ))
    discovery_offset, previous_discovery_pool_size = _load_discovery_checkpoint(status_file)
    if paper_engine_enabled is None:
        paper_raw = str(os.getenv("ENABLE_PERPS_PAPER_ENGINE", "false")).strip().lower()
        if paper_raw not in {"true", "false"}:
            raise ValueError("ENABLE_PERPS_PAPER_ENGINE must be exactly true or false")
        engine_enabled = paper_raw == "true"
    else:
        if not isinstance(paper_engine_enabled, bool):
            raise ValueError("paper_engine_enabled must be a boolean")
        engine_enabled = paper_engine_enabled
    # A planned shutdown (the end of a CI session) creates this file a few minutes ahead: the paper engine
    # then closes its positions and stops opening new ones, so none is held across the restart gap.
    flatten_request_value = str(os.getenv("PERPS_PAPER_FLATTEN_REQUEST_FILE", "")).strip()
    flatten_request_file = Path(flatten_request_value).expanduser() if flatten_request_value else None
    current_engine = paper_engine
    engine_created = False
    if engine_enabled and current_engine is None:
        current_engine = PerpsPaperEngine(
            os.getenv("PERPS_PAPER_DB", str(Path(os.getenv("DATA_DIR", "data")) / "perps_paper.sqlite3")),
            **perps_engine_options_from_env(),
        )
        engine_created = True
    if current_engine is not None and not engine_enabled:
        raise ValueError("paper_engine was supplied while paper_engine_enabled is false")
    initial_paper_summary = current_engine.summary() if current_engine is not None else None
    state: dict[str, Any] = {
        "schema_version": 1, "enabled": True, "worker_state": "starting",
        "last_heartbeat_at": _utc_now(), "last_success_at": None,
        "last_error": None, "consecutive_failures": 0,
        "markets_in_last_snapshot": 0,
        "universe_instrument_count": 0,
        "discovery_pool_size": previous_discovery_pool_size,
        "discovery_offset": discovery_offset,
        "discovery_next_offset": discovery_offset,
        "discovery_selected_instrument_ids": [],
        "discovery_rotation_enabled": rotating_slots > 0 and previous_discovery_pool_size > 0,
        "discovery_selection_order": "volume_24h_then_open_interest",
        "historical_instruments_covered": 0,
        "universe_coverage_pct": None,
        "snapshots_inserted_total": 0,
        "history_rows": current_store.count(), "poll_interval_seconds": interval,
        "heartbeat_timeout_seconds": heartbeat_timeout,
        "history_retention_days": retention_days, "expired_rows_pruned_total": 0,
        "paper_engine_enabled": engine_enabled,
        "paper_engine_state": (
            "halted" if initial_paper_summary and initial_paper_summary.get("halted")
            else "starting" if current_engine is not None else "disabled"
        ),
        "paper_engine_degraded_reason": None,
        "markets_with_fee_schedule": 0,
        "funding_research": {
            "enabled": funding_research_enabled,
            "status": "starting" if funding_research_enabled else "disabled",
            "lookback_days": funding_research_lookback_days,
            "poll_interval_seconds": funding_research_interval,
            "instruments_attempted": 0,
            "instruments_succeeded": 0,
            "instruments_failed": 0,
            "instruments_with_settlements": 0,
            "instruments_without_settlements": 0,
            "settlements_received_last_run": 0,
            "settlements_inserted_last_run": 0,
            "settlements_duplicates_last_run": 0,
            "settlements_conflicts_last_run": 0,
            "last_attempt_at": None,
            "last_success_at": None,
            "last_error": None,
        },
        "fee_coverage_by_category": {},
        "market_activity": _summarize_market_activity([]),
        "markets_missing_fee_schedule": [],
        "paper_engine": initial_paper_summary,
        "last_backup_at": None,
        "last_backup_manifest_name": None,
        "backup_files_last_run": 0,
        "backup_files_expected_last_run": 2,
        "perps_order_journal_present": perps_order_journal_database.is_file(),
        "perps_order_journal_backed_up": False,
        "backup_error_type": None,
        "backup_consecutive_failures": 0,
        "backup_retry_delay_seconds": 0,
        "backup_interval_hours": backup_interval,
        "research_only": True, "live_execution_enabled": False, "execution": "none",
    }
    cycles = 0
    last_prune_monotonic: float | None = None
    last_funding_research_monotonic: float | None = None
    last_funding_research_started = False
    last_backup_attempt_at: datetime | None = None
    last_backup_monotonic: float | None = None
    try:
        _write_status(status_file, state)
        while not stopping.is_set():
            state["last_heartbeat_at"] = _utc_now()
            journal_present_now = perps_order_journal_database.is_file()
            state["perps_order_journal_present"] = journal_present_now
            if not journal_present_now:
                state["perps_order_journal_backed_up"] = False
            try:
                open_position_ids: list[int] = []
                if current_engine is not None:
                    get_open_ids = getattr(current_engine, "open_instrument_ids", None)
                    if callable(get_open_ids):
                        raw_open_ids = get_open_ids()
                        if not isinstance(raw_open_ids, (list, tuple, set)):
                            raise RuntimeError("paper engine returned an invalid open-position ID list")
                        if len(raw_open_ids) > 10 or any(
                            isinstance(value, bool) or not isinstance(value, int) or value < 0
                            for value in raw_open_ids
                        ):
                            raise RuntimeError("paper engine returned invalid open-position instrument IDs")
                        open_position_ids = sorted(set(raw_open_ids))
                snapshots = current_provider.load(
                    priority_instrument_ids=open_position_ids,
                    discovery_offset=discovery_offset,
                )
                if not snapshots:
                    raise RuntimeError("provider returned zero usable Perps snapshots")
                snapshot_instrument_ids = {
                    row.get("instrument", {}).get("instrument_id")
                    for row in snapshots
                    if isinstance(row, dict) and isinstance(row.get("instrument"), dict)
                }
                discovery_metadata = next(
                    (
                        row.get("discovery")
                        for row in snapshots
                        if isinstance(row, dict) and isinstance(row.get("discovery"), dict)
                    ),
                    None,
                )
                if discovery_metadata is not None:
                    universe_count = _status_count(
                        discovery_metadata.get("universe_instrument_count"),
                        "universe_instrument_count",
                    )
                    pool_size = _status_count(
                        discovery_metadata.get("discovery_pool_size"),
                        "discovery_pool_size",
                    )
                    used_offset = _status_count(
                        discovery_metadata.get("discovery_offset"),
                        "discovery_offset",
                    )
                    next_offset = _status_count(
                        discovery_metadata.get("discovery_next_offset"),
                        "discovery_next_offset",
                    )
                    selected = discovery_metadata.get("discovery_selected_instrument_ids")
                    if (
                        not isinstance(selected, list) or len(selected) > 50
                        or any(isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in selected)
                    ):
                        raise RuntimeError("provider returned invalid Perps discovery IDs")
                    if pool_size > universe_count or (
                        pool_size and (used_offset >= pool_size or next_offset >= pool_size)
                    ):
                        raise RuntimeError("provider returned inconsistent Perps discovery metadata")
                    discovery_offset = next_offset
                    previous_discovery_pool_size = pool_size
                    state.update({
                        "universe_instrument_count": universe_count,
                        "discovery_pool_size": pool_size,
                        "discovery_offset": used_offset,
                        "discovery_next_offset": next_offset,
                        "discovery_selected_instrument_ids": list(selected),
                        "discovery_rotation_enabled": discovery_metadata.get("rotation_enabled") is True,
                        "discovery_selection_order": (
                            "volume_24h_then_open_interest"
                            if discovery_metadata.get("selection_order") == "volume_24h_then_open_interest"
                            else "unknown"
                        ),
                    })
                else:
                    discovery_offset = (
                        (discovery_offset + rotating_slots) % previous_discovery_pool_size
                        if previous_discovery_pool_size else min(1_000_000_000, discovery_offset + rotating_slots)
                    )
                    state["discovery_offset"] = state["discovery_next_offset"] = discovery_offset
                    state["discovery_selected_instrument_ids"] = []
                missing_open_ids = sorted(
                    set(open_position_ids) - snapshot_instrument_ids
                )
                state["open_position_instruments_missing"] = missing_open_ids
                recorded = current_store.record_snapshots(snapshots)
                if int(recorded["inserted"]) < 0:
                    raise RuntimeError("history store returned an invalid insert count")
                if current_engine is not None:
                    funding_requirements = current_engine.funding_requirements(snapshots)
                    unique_funding_requirements = {}
                    for requirement in funding_requirements:
                        key = (
                            requirement.get("instrument_id"),
                            requirement.get("start_timestamp_ms"),
                            requirement.get("end_timestamp_ms"),
                        )
                        unique_funding_requirements[key] = requirement
                    for requirement in unique_funding_requirements.values():
                        try:
                            settlements = current_provider.load_funding_history(
                                requirement["instrument_id"],
                                start_timestamp_ms=requirement["start_timestamp_ms"],
                                end_timestamp_ms=requirement["end_timestamp_ms"],
                            )
                            current_store.record_funding_history(
                                requirement["instrument_id"],
                                settlements,
                                received_at=datetime.now(timezone.utc),
                            )
                        except Exception:
                            # The engine detects missing/ambiguous published
                            # settlements and halts new entries; exits still run.
                            continue
                    if flatten_request_file is not None:
                        set_flatten = getattr(current_engine, "set_flatten_requested", None)
                        if callable(set_flatten):
                            set_flatten(flatten_request_file.is_file())
                    for market_snapshot in snapshots:
                        current_engine.process_snapshot(
                            market_snapshot,
                            current_store,
                            allow_new_entries=not bool(missing_open_ids),
                        )
                    paper_summary = current_engine.summary()
                    state["paper_engine"] = paper_summary
                    state["paper_engine_state"] = (
                        "halted" if paper_summary.get("halted") else "starting"
                    )
                # Research-only funding coverage: sample every discovered Perps
                # instrument, not just those with open positions. Its failures
                # never change entry permissions or prevent position management.
                research_now_monotonic = time.monotonic()
                funding_state = state["funding_research"]
                funding_due = (
                    last_funding_research_monotonic is None
                    or research_now_monotonic - last_funding_research_monotonic
                    >= funding_research_interval
                )
                if funding_research_enabled and funding_due:
                    funding_captured = datetime.now(timezone.utc)
                    funding_end_ms = int(funding_captured.timestamp() * 1000)
                    funding_start_ms = funding_end_ms - funding_research_lookback_days * 86_400_000
                    funding_instruments: dict[int, str] = {}
                    for market_snapshot in snapshots:
                        instrument = market_snapshot.get("instrument") if isinstance(market_snapshot, dict) else None
                        if not isinstance(instrument, dict):
                            continue
                        instrument_id = instrument.get("instrument_id")
                        symbol = instrument.get("symbol")
                        if (
                            isinstance(instrument_id, bool)
                            or not isinstance(instrument_id, int)
                            or instrument_id < 0
                        ):
                            continue
                        funding_instruments[instrument_id] = (
                            str(symbol)[:80] if isinstance(symbol, str) else str(instrument_id)
                        )
                    attempted = succeeded = failed = received_count = inserted_count = 0
                    with_settlements = without_settlements = 0
                    duplicates_count = conflicts_count = 0
                    failures: list[str] = []
                    funding_state["last_attempt_at"] = funding_captured.isoformat()
                    # Stamp the attempt before I/O so an upstream outage cannot
                    # turn the 30-second market poll into a funding API hammer.
                    last_funding_research_monotonic = research_now_monotonic
                    # The first run after a start re-reads the whole lookback (fills any gap); later runs resume a few
                    # hours before the newest stored settlement, so an hourly run is one request per instrument.
                    full_backfill = last_funding_research_started is False
                    last_funding_research_started = True
                    latest_funding_lookup = getattr(current_store, "latest_funding_timestamp_ms", None)
                    for instrument_id, symbol in sorted(funding_instruments.items()):
                        attempted += 1
                        try:
                            request_start_ms = funding_start_ms
                            if not full_backfill and callable(latest_funding_lookup):
                                latest_ms = latest_funding_lookup(instrument_id)
                                if isinstance(latest_ms, int) and not isinstance(latest_ms, bool):
                                    request_start_ms = min(
                                        funding_end_ms,
                                        max(funding_start_ms, latest_ms - FUNDING_RESUME_OVERLAP_MS),
                                    )
                            settlements = current_provider.load_funding_history(
                                instrument_id,
                                start_timestamp_ms=request_start_ms,
                                end_timestamp_ms=funding_end_ms,
                            )
                            persisted = current_store.record_funding_history(
                                instrument_id,
                                settlements,
                                received_at=funding_captured,
                            )
                            received_for_instrument = int(persisted.get("received", len(settlements)))
                            received_count += received_for_instrument
                            if received_for_instrument > 0:
                                with_settlements += 1
                            else:
                                without_settlements += 1
                            inserted_count += int(persisted.get("inserted", 0))
                            duplicates_count += int(persisted.get("duplicates", 0))
                            conflicts_count += int(persisted.get("conflicts", 0))
                            succeeded += 1
                        except Exception as funding_error:
                            failed += 1
                            if len(failures) < 5:
                                # Only the public-API error class carries our own fixed messages (HTTP status,
                                # "truncated", ...); any other exception stays type-only so no detail leaks.
                                detail = (
                                    ":" + str(funding_error)[:48]
                                    if isinstance(funding_error, PerpsAPIError) else ""
                                )
                                failures.append(f"{symbol}:{type(funding_error).__name__}{detail}")
                    funding_error_parts = list(failures)
                    if conflicts_count:
                        funding_error_parts.append(f"funding_conflicts:{conflicts_count}")
                    funding_state.update({
                        "status": (
                            "unavailable" if attempted == 0 or succeeded == 0
                            else "partial" if failed or conflicts_count or without_settlements else "healthy"
                        ),
                        "instruments_attempted": attempted,
                        "instruments_succeeded": succeeded,
                        "instruments_failed": failed,
                        "instruments_with_settlements": with_settlements,
                        "instruments_without_settlements": without_settlements,
                        "settlements_received_last_run": received_count,
                        "settlements_inserted_last_run": inserted_count,
                        "settlements_duplicates_last_run": duplicates_count,
                        "settlements_conflicts_last_run": conflicts_count,
                        "last_error": "; ".join(funding_error_parts) if funding_error_parts else None,
                    })
                    if succeeded:
                        funding_state["last_success_at"] = funding_captured.isoformat()
                elif not funding_research_enabled:
                    funding_state["status"] = "disabled"

                monotonic_now = time.monotonic()
                prune_before = getattr(current_store, "prune_before", None)
                if callable(prune_before) and (
                    last_prune_monotonic is None
                    or monotonic_now - last_prune_monotonic >= 21_600
                ):
                    cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)
                    pruned = prune_before(cutoff)
                    deleted = int(pruned.get("deleted", 0))
                    if deleted < 0:
                        raise RuntimeError("history retention returned an invalid delete count")
                    state["expired_rows_pruned_total"] += deleted
                    state["history_rows"] = int(pruned.get("remaining", current_store.count()))
                    last_prune_monotonic = monotonic_now
                state["worker_state"] = "healthy"
                state["last_success_at"] = _utc_now()
                state["last_error"] = None
                state["consecutive_failures"] = 0
                state["markets_in_last_snapshot"] = len(snapshots)
                fee_market_count = sum(
                    1 for row in snapshots
                    if isinstance(row.get("fees"), dict)
                    and row["fees"].get("source") == "public_perps_fee_schedule"
                )
                fee_coverage_by_category: dict[str, dict[str, int]] = {}
                markets_missing_fee_schedule: list[dict[str, str]] = []
                for row in snapshots:
                    instrument = row.get("instrument")
                    if not isinstance(instrument, dict):
                        continue
                    category = str(instrument.get("category") or "unknown").strip().lower()[:40] or "unknown"
                    bucket = fee_coverage_by_category.setdefault(
                        category, {"markets": 0, "verified": 0, "missing": 0}
                    )
                    bucket["markets"] += 1
                    fees = row.get("fees")
                    if (
                        isinstance(fees, dict)
                        and fees.get("source") == "public_perps_fee_schedule"
                    ):
                        bucket["verified"] += 1
                    else:
                        bucket["missing"] += 1
                        symbol = str(instrument.get("symbol") or "")[:100]
                        if symbol:
                            markets_missing_fee_schedule.append({
                                "symbol": symbol,
                                "category": category,
                            })
                state["markets_with_fee_schedule"] = fee_market_count
                state["market_activity"] = _summarize_market_activity(snapshots)
                state["fee_coverage_by_category"] = dict(sorted(fee_coverage_by_category.items()))
                state["markets_missing_fee_schedule"] = sorted(
                    markets_missing_fee_schedule,
                    key=lambda item: (item["category"], item["symbol"]),
                )[:20]
                if current_engine is not None:
                    paper_summary = state.get("paper_engine") or {}
                    if paper_summary.get("halted"):
                        state["paper_engine_state"] = "halted"
                        state["paper_engine_degraded_reason"] = paper_summary.get("halt_reason")
                    elif missing_open_ids:
                        # Continue managing any available positions, but do not
                        # create fresh exposure while even one open instrument
                        # is missing a fresh, usable snapshot.
                        state["paper_engine_state"] = "degraded"
                        state["paper_engine_degraded_reason"] = "open_position_market_data_missing"
                    elif fee_market_count == 0:
                        # Market data ingestion remains healthy, but the paper
                        # engine cannot open new risk without verified fees.
                        state["paper_engine_state"] = "degraded"
                        state["paper_engine_degraded_reason"] = "no_verified_fee_schedule"
                    else:
                        state["paper_engine_state"] = "healthy"
                        state["paper_engine_degraded_reason"] = None
                state["snapshots_inserted_total"] += int(recorded["inserted"])
                state["history_rows"] = int(current_store.count())
                instrument_counter = getattr(current_store, "instrument_count", None)
                if callable(instrument_counter):
                    covered = _status_count(
                        instrument_counter(), "historical_instruments_covered"
                    )
                    state["historical_instruments_covered"] = covered
                    universe_count = int(state.get("universe_instrument_count") or 0)
                    state["universe_coverage_pct"] = (
                        round(min(100.0, covered / universe_count * 100.0), 3)
                        if universe_count else None
                    )
                state["last_heartbeat_at"] = _utc_now()

                # Back up the position ledger and its matching market/funding
                # history together after a successful paper-engine cycle.
                if (
                    current_engine is not None
                    and backup_function is not None
                    and paper_database.is_file()
                    and database.is_file()
                ):
                    backup_now = datetime.now(timezone.utc)
                    journal_backup_required = (
                        perps_order_journal_database.is_file()
                        and state.get("perps_order_journal_backed_up") is not True
                    )
                    backup_due = (
                        last_backup_monotonic is None
                        or time.monotonic() - last_backup_monotonic >= backup_interval * 3600
                        or journal_backup_required
                    )
                    retry_delay = int(state["backup_retry_delay_seconds"])
                    retry_ready = (
                        last_backup_attempt_at is None
                        or (backup_now - last_backup_attempt_at).total_seconds() >= retry_delay
                    )
                    if backup_due and retry_ready:
                        last_backup_attempt_at = backup_now
                        try:
                            backup_paths = [paper_database, database]
                            journal_present = perps_order_journal_database.is_file()
                            if journal_present:
                                backup_paths.append(perps_order_journal_database)
                            expected_source_names = {path.name for path in backup_paths}
                            state["perps_order_journal_present"] = journal_present
                            state["perps_order_journal_backed_up"] = False
                            state["backup_files_expected_last_run"] = len(backup_paths)
                            backup_result = backup_function(
                                backup_paths,
                                chosen_backup_directory,
                                retain=retain_backups,
                            )
                            files = backup_result.get("files") or []
                            manifest_name = str(backup_result.get("manifest_name") or "").strip()
                            backed_up_source_names = {
                                item.get("source_name")
                                for item in files
                                if isinstance(item, dict) and isinstance(item.get("source_name"), str)
                            }
                            if (
                                backup_result.get("skipped_missing_sources")
                                or len(files) != len(backup_paths)
                                or backed_up_source_names != expected_source_names
                                or not manifest_name
                            ):
                                raise RuntimeError("all expected Perps databases and their verified manifest must be backed up")
                            manifest_time = datetime.fromisoformat(
                                str(backup_result.get("created_at") or "").replace("Z", "+00:00")
                            )
                            if manifest_time.tzinfo is None or manifest_time.utcoffset() is None:
                                raise RuntimeError("Perps backup returned a timezone-naive timestamp")
                            state.update({
                                "last_backup_at": manifest_time.astimezone(timezone.utc).isoformat(),
                                "last_backup_manifest_name": manifest_name[:200],
                                "backup_files_last_run": len(files),
                                "backup_files_expected_last_run": len(backup_paths),
                                "perps_order_journal_present": journal_present,
                                "perps_order_journal_backed_up": (
                                    journal_present
                                    and perps_order_journal_database.name in backed_up_source_names
                                ),
                                "backup_error_type": None,
                                "backup_consecutive_failures": 0,
                                "backup_retry_delay_seconds": 0,
                            })
                            last_backup_monotonic = time.monotonic()
                        except Exception as backup_exc:
                            failures = int(state["backup_consecutive_failures"]) + 1
                            delay = min(3600, 60 * (2 ** min(failures - 1, 6)))
                            state.update({
                                "backup_error_type": type(backup_exc).__name__[:80],
                                "backup_consecutive_failures": failures,
                                "backup_retry_delay_seconds": delay,
                            })
                _write_status(status_file, state)
                cycles += 1
                if max_cycles is not None and cycles >= max_cycles:
                    return 0
                if stopping.wait(interval):
                    break
            except Exception as exc:
                discovery_offset = (
                    (discovery_offset + rotating_slots) % previous_discovery_pool_size
                    if previous_discovery_pool_size else min(1_000_000_000, discovery_offset + rotating_slots)
                )
                state["discovery_next_offset"] = discovery_offset
                failures = int(state["consecutive_failures"]) + 1
                delay = min(300.0, 2.0 * (2 ** min(failures - 1, 7)))
                state["worker_state"] = "degraded"
                state["last_error"] = f"{type(exc).__name__}: {str(exc)[:180]}"
                state["consecutive_failures"] = failures
                state["last_heartbeat_at"] = _utc_now()
                if current_engine is not None:
                    state["paper_engine_state"] = "degraded"
                    try:
                        state["paper_engine"] = current_engine.summary()
                    except Exception:
                        state["paper_engine"] = None
                _write_status(status_file, state)
                if max_cycles is not None or failures >= failure_limit:
                    print(
                        f"Perps worker exiting after {failures} consecutive failures: {state['last_error']}",
                        file=sys.stderr,
                        flush=True,
                    )
                    return 1
                if stopping.wait(delay):
                    break
        state["worker_state"] = "stopped"
        state["last_heartbeat_at"] = _utc_now()
        _write_status(status_file, state)
        return 0
    finally:
        if engine_created and current_engine is not None:
            current_engine.close()
        if store is None:
            current_store.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect public Polymarket Perps market data")
    parser.add_argument("--once", action="store_true", help="collect one snapshot cycle and exit")
    args = parser.parse_args()
    stop_event = threading.Event()

    def stop(_signum: int, _frame: Any) -> None:
        stop_event.set()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    return run_worker(stop_event=stop_event, max_cycles=1 if args.once else None)


if __name__ == "__main__":
    raise SystemExit(main())
