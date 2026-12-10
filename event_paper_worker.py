"""Supervised continuous runner for the event-aware paper research engine.

This process reads public market/news data and records paper-only decisions. It
has no wallet credentials, signing, order-submission, deposit, or withdrawal code.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from offline_news_paper_bot import OfflineNewsPaperBot
from backup_paper_data import create_paper_data_backups

STATUS_SCHEMA_VERSION = 1


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _poll_seconds(value: Any = None) -> int:
    raw = value if value is not None else os.getenv("PAPER_POLL_SECONDS", "60")
    try:
        parsed = int(raw)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("PAPER_POLL_SECONDS must be an integer") from None
    if not 30 <= parsed <= 86_400:
        raise ValueError("PAPER_POLL_SECONDS must be between 30 and 86400")
    return parsed


def _backup_interval_seconds(value: Any = None) -> float:
    raw = value if value is not None else os.getenv("PAPER_BACKUP_INTERVAL_HOURS", "6")
    try:
        parsed = float(raw)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("PAPER_BACKUP_INTERVAL_HOURS must be a number") from None
    if not 1.0 <= parsed <= 168.0:
        raise ValueError("PAPER_BACKUP_INTERVAL_HOURS must be between 1 and 168")
    return parsed * 3600.0


def _backup_retain(value: Any = None) -> int:
    raw = value if value is not None else os.getenv("PAPER_BACKUP_RETAIN", "30")
    try:
        parsed = int(raw)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("PAPER_BACKUP_RETAIN must be an integer") from None
    if not 1 <= parsed <= 365:
        raise ValueError("PAPER_BACKUP_RETAIN must be between 1 and 365")
    return parsed


def _parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError, OverflowError):
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _write_status(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False)
    temp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=str(path.parent),
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temp_path = handle.name
            handle.write(serialized + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
        temp_path = None
    finally:
        if temp_path is not None:
            try:
                os.unlink(temp_path)
            except FileNotFoundError:
                pass


def _safe_performance_summary(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    import math
    numeric_fields = (
        "win_rate_pct", "total_net_pnl", "return_on_starting_cash_pct",
        "net_expectancy_per_trade", "average_win", "average_loss",
        "net_profit_factor", "gross_pnl_before_fees", "fees_paid",
        "average_hold_hours", "max_closed_trade_drawdown",
        "max_closed_trade_drawdown_pct",
    )
    integer_fields = (
        "closed_trades", "minimum_trades_required", "wins", "losses",
        "breakeven", "invalid_rows_excluded",
    )
    result: dict[str, Any] = {
        "evaluation_status": str(raw.get("evaluation_status") or "unknown")[:80],
        "out_of_sample_validated": False,
        "live_execution_eligible": False,
        "research_only": True,
        "execution": "none",
    }
    for field in numeric_fields:
        value = raw.get(field)
        if isinstance(value, bool):
            continue
        try:
            parsed = float(value)
        except (TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(parsed):
            result[field] = parsed
    for field in integer_fields:
        value = raw.get(field)
        if isinstance(value, bool):
            continue
        try:
            parsed = int(value)
        except (TypeError, ValueError, OverflowError):
            continue
        if parsed >= 0:
            result[field] = parsed
    interval = raw.get("win_rate_95pct_wilson_interval_pct")
    if isinstance(interval, list) and len(interval) == 2:
        parsed_interval = []
        for value in interval:
            try:
                number = float(value)
            except (TypeError, ValueError, OverflowError):
                break
            if not math.isfinite(number):
                break
            parsed_interval.append(number)
        if len(parsed_interval) == 2:
            result["win_rate_95pct_wilson_interval_pct"] = parsed_interval
    warnings = raw.get("warnings")
    if isinstance(warnings, list):
        result["warnings"] = [str(item)[:240] for item in warnings[:8]]
    return result


def _safe_tuning_result(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    import math

    result: dict[str, Any] = {
        "status": str(raw.get("status") or "unknown")[:80],
        "applied": raw.get("applied") is True,
        "research_only": True,
        "live_execution_eligible": False,
        "real_money_execution": "not_implemented",
        "execution": "none",
    }
    text_fields = (
        "reason", "input_dataset_sha256", "evaluation_run_sha256",
        "input_fingerprint_scope", "train_time_start", "train_time_end",
        "holdout_time_start", "holdout_time_end",
    )
    for field in text_fields:
        value = raw.get(field)
        if value is not None:
            result[field] = str(value)[:240]
    numeric_fields = (
        "current_threshold", "new_threshold", "candidate_threshold",
        "baseline_holdout_mean_roi", "candidate_holdout_mean_roi",
        "baseline_holdout_net_pnl", "candidate_holdout_net_pnl",
        "holdout_net_pnl_improvement", "holdout_mean_roi_improvement",
    )
    for field in numeric_fields:
        value = raw.get(field)
        if isinstance(value, bool):
            continue
        try:
            parsed = float(value)
        except (TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(parsed):
            result[field] = parsed
    integer_fields = (
        "closed_trade_count", "source_closed_trade_count", "eligible_unique_markets",
        "excluded_closed_trade_rows", "missing_trade_id_rows_excluded",
        "missing_market_id_rows_excluded", "invalid_timestamp_count",
        "invalid_metric_count", "duplicate_trade_ids_excluded",
        "duplicate_trade_rows_excluded", "duplicate_market_ids_excluded",
        "duplicate_market_rows_excluded", "train_trade_count", "holdout_trade_count",
        "holdout_folds_requested", "folds_scored",
    )
    for field in integer_fields:
        value = raw.get(field)
        if isinstance(value, bool):
            continue
        try:
            parsed = int(value)
        except (TypeError, ValueError, OverflowError):
            continue
        if parsed >= 0:
            result[field] = parsed

    candidate_scores = raw.get("training_candidate_scores")
    if isinstance(candidate_scores, list):
        safe_scores = []
        for row in candidate_scores[:8]:
            if not isinstance(row, dict):
                continue
            safe_row: dict[str, Any] = {}
            for field in ("threshold", "training_mean_net_roi", "training_net_pnl"):
                value = row.get(field)
                if isinstance(value, bool):
                    continue
                try:
                    parsed = float(value)
                except (TypeError, ValueError, OverflowError):
                    continue
                if math.isfinite(parsed):
                    safe_row[field] = parsed
            count = row.get("training_trade_count")
            if isinstance(count, int) and not isinstance(count, bool) and count >= 0:
                safe_row["training_trade_count"] = count
            if safe_row:
                safe_scores.append(safe_row)
        result["training_candidate_scores"] = safe_scores

    fold_reports = raw.get("fold_reports")
    if isinstance(fold_reports, list):
        safe_folds = []
        for row in fold_reports[:5]:
            if not isinstance(row, dict):
                continue
            safe_row = {
                "fold": row.get("fold") if isinstance(row.get("fold"), int) else None,
                "status": str(row.get("status") or "unknown")[:40],
                "reason": str(row.get("reason") or "")[:120] or None,
                "test_start": str(row.get("test_start") or "")[:80] or None,
                "test_end": str(row.get("test_end") or "")[:80] or None,
            }
            for field in (
                "test_trade_count", "baseline_trade_count", "candidate_trade_count",
            ):
                value = row.get(field)
                if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                    safe_row[field] = value
            for field in (
                "baseline_mean_net_roi", "candidate_mean_net_roi",
                "baseline_net_pnl", "candidate_net_pnl",
                "net_pnl_improvement", "net_roi_improvement",
            ):
                value = row.get(field)
                if isinstance(value, bool):
                    continue
                try:
                    parsed = float(value)
                except (TypeError, ValueError, OverflowError):
                    continue
                if math.isfinite(parsed):
                    safe_row[field] = parsed
            safe_folds.append(safe_row)
        result["fold_reports"] = safe_folds
    return result


def _safe_tuning_summary(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    ran_at = _parse_utc(raw.get("ran_at"))
    if "result" in raw:
        safe_result = _safe_tuning_result(raw.get("result"))
        if safe_result is None:
            return {
                "ran_at": ran_at.isoformat() if ran_at else None,
                "status": "unreadable_audit_record",
                "applied": False,
                "live_execution_eligible": False,
                "real_money_execution": "not_implemented",
                "execution": "none",
            }
        return {
            "ran_at": ran_at.isoformat() if ran_at else None,
            "result": safe_result,
            "research_only": True,
            "live_execution_eligible": False,
            "real_money_execution": "not_implemented",
            "execution": "none",
        }
    return {
        "ran_at": ran_at.isoformat() if ran_at else None,
        "status": "unreadable_audit_record",
        "applied": False,
        "live_execution_eligible": False,
        "real_money_execution": "not_implemented",
        "execution": "none",
    }


def _safe_portfolio_summary(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    import math
    numeric_fields = (
        "cash", "equity", "realized_pnl", "win_rate_pct",
        "active_event_evidence_threshold", "active_sentiment_threshold",
    )
    integer_fields = ("open_positions", "closed_positions")
    result: dict[str, Any] = {}
    for field in numeric_fields:
        value = raw.get(field)
        if isinstance(value, bool):
            continue
        try:
            parsed = float(value)
        except (TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(parsed):
            result[field] = parsed
    for field in integer_fields:
        value = raw.get(field)
        if isinstance(value, bool):
            continue
        try:
            parsed = int(value)
        except (TypeError, ValueError, OverflowError):
            continue
        if parsed >= 0:
            result[field] = parsed
    result["performance"] = _safe_performance_summary(raw.get("performance"))
    result["last_tuning"] = _safe_tuning_summary(raw.get("last_tuning"))
    policy = raw.get("risk_policy")
    if isinstance(policy, dict) and policy.get("capital_focus") == "event_secondary":
        safe_policy: dict[str, Any] = {
            "capital_focus": "event_secondary",
            "research_only": True,
            "execution": "none",
        }
        for field in (
            "max_position_usd",
            "max_position_equity_pct",
            "max_open_exposure_usd",
            "max_open_exposure_equity_pct",
        ):
            value = policy.get(field)
            if isinstance(value, bool):
                continue
            try:
                parsed = float(value)
            except (TypeError, ValueError, OverflowError):
                continue
            if math.isfinite(parsed) and parsed >= 0:
                safe_policy[field] = parsed
        positions = policy.get("max_open_positions")
        if isinstance(positions, int) and not isinstance(positions, bool) and 1 <= positions <= 10:
            safe_policy["max_open_positions"] = positions
        if all(field in safe_policy for field in (
            "max_position_usd",
            "max_position_equity_pct",
            "max_open_exposure_usd",
            "max_open_exposure_equity_pct",
            "max_open_positions",
        )):
            result["risk_policy"] = safe_policy
    return result


_SAFE_COVERAGE_LABEL = re.compile(r"^[a-z0-9_-]{1,48}$")


def _safe_coverage_labels(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    labels = set()
    for item in value[:40]:
        if not isinstance(item, str):
            continue
        normalized = item.strip().lower()
        if _SAFE_COVERAGE_LABEL.fullmatch(normalized):
            labels.add(normalized)
    return sorted(labels)


def _safe_nonnegative_int_or_none(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return None
    return value


def _safe_nonnegative_count(value: Any, *, maximum: int = 1_000_000) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= maximum:
        return 0
    return value


def read_event_paper_worker_status(
    path: str | Path,
    *,
    now: datetime | None = None,
    stale_after_seconds: float = 900.0,
) -> dict[str, Any]:
    """Read a strictly allowlisted status and report heartbeat freshness."""
    target = Path(path).expanduser()
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or raw.get("schema_version") != STATUS_SCHEMA_VERSION:
            raise ValueError("unsupported event paper worker status schema")
        state = raw.get("worker_state")
        if state not in {"starting", "running", "degraded", "failed", "stopped"}:
            raise ValueError("invalid event paper worker state")
        updated = datetime.fromisoformat(str(raw.get("updated_at") or ""))
        if updated.tzinfo is None or updated.utcoffset() is None:
            raise ValueError("worker heartbeat must be timezone-aware")
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None or current.utcoffset() is None:
            raise ValueError("now must be timezone-aware")
        age = (current.astimezone(timezone.utc) - updated.astimezone(timezone.utc)).total_seconds()
        allowed = {
            "schema_version": STATUS_SCHEMA_VERSION,
            "worker_state": state,
            "updated_at": updated.astimezone(timezone.utc).isoformat(),
            "started_at": raw.get("started_at"),
            "last_cycle_at": raw.get("last_cycle_at"),
            "last_success_at": raw.get("last_success_at"),
            "cycles": max(0, int(raw.get("cycles", 0))),
            "consecutive_failures": max(0, int(raw.get("consecutive_failures", 0))),
            "total_failures": max(0, int(raw.get("total_failures", 0))),
            "retry_delay_seconds": max(0.0, float(raw.get("retry_delay_seconds", 0.0))),
            "markets_loaded_last_cycle": max(0, int(raw.get("markets_loaded_last_cycle", 0))),
            "market_universe_discovered_last_cycle": _safe_nonnegative_count(raw.get("market_universe_discovered_last_cycle", 0)),
            "markets_selected_for_orderbooks_last_cycle": _safe_nonnegative_count(raw.get("markets_selected_for_orderbooks_last_cycle", 0)),
            "market_orderbook_token_requests_last_cycle": _safe_nonnegative_count(raw.get("market_orderbook_token_requests_last_cycle", 0)),
            "market_snapshots_usable_last_cycle": _safe_nonnegative_count(raw.get("market_snapshots_usable_last_cycle", raw.get("markets_loaded_last_cycle", 0))),
            "market_selected_categories_last_cycle": _safe_coverage_labels(raw.get("market_selected_categories_last_cycle")),
            "market_discovery_pages_attempted_last_cycle": _safe_nonnegative_count(raw.get("market_discovery_pages_attempted_last_cycle", 0)),
            "market_discovery_pages_succeeded_last_cycle": _safe_nonnegative_count(raw.get("market_discovery_pages_succeeded_last_cycle", 0)),
            "market_discovery_pages_failed_last_cycle": _safe_nonnegative_count(raw.get("market_discovery_pages_failed_last_cycle", 0)),
            "market_discovery_scan_complete_last_cycle": raw.get("market_discovery_scan_complete_last_cycle") is True,
            "market_category_quota": _safe_nonnegative_count(raw.get("market_category_quota", 0)),
            "opened_last_cycle": max(0, int(raw.get("opened_last_cycle", 0))),
            "closed_last_cycle": max(0, int(raw.get("closed_last_cycle", 0))),
            "close_blocked_last_cycle": max(0, int(raw.get("close_blocked_last_cycle", 0))),
            "last_error_type": str(raw.get("last_error_type") or "")[:80] or None,
            "last_cycle_warning": str(raw.get("last_cycle_warning") or "")[:120] or None,
            "news_feeds_configured_last_cycle": _safe_nonnegative_count(raw.get("news_feeds_configured_last_cycle", 0)),
            "news_feeds_succeeded_last_cycle": _safe_nonnegative_count(raw.get("news_feeds_succeeded_last_cycle", 0)),
            "news_feeds_failed_last_cycle": _safe_nonnegative_count(raw.get("news_feeds_failed_last_cycle", 0)),
            "news_poll_status_available_last_cycle": raw.get("news_poll_status_available_last_cycle") is True,
            "news_network_requests_made_last_cycle": _safe_nonnegative_count(raw.get("news_network_requests_made_last_cycle", 0)),
            "news_archive_items_total_recent_last_cycle": _safe_nonnegative_count(raw.get("news_archive_items_total_recent_last_cycle", 0)),
            "news_items_considered_last_cycle": _safe_nonnegative_count(raw.get("news_items_considered_last_cycle", 0)),
            "news_unique_articles_last_cycle": _safe_nonnegative_count(raw.get("news_unique_articles_last_cycle", 0)),
            "news_distinct_publishers_last_cycle": _safe_nonnegative_count(raw.get("news_distinct_publishers_last_cycle", 0)),
            "news_source_types_seen": _safe_coverage_labels(raw.get("news_source_types_seen")),
            "news_articles_with_publisher_time_last_cycle": _safe_nonnegative_count(raw.get("news_articles_with_publisher_time_last_cycle", 0)),
            "news_articles_with_index_time_only_last_cycle": _safe_nonnegative_count(raw.get("news_articles_with_index_time_only_last_cycle", 0)),
            "news_non_english_items_unscored_last_cycle": _safe_nonnegative_count(raw.get("news_non_english_items_unscored_last_cycle", 0)),
            "gdelt_topics_configured_last_cycle": _safe_nonnegative_count(raw.get("gdelt_topics_configured_last_cycle", 0)),
            "gdelt_topics_succeeded_last_cycle": _safe_nonnegative_count(raw.get("gdelt_topics_succeeded_last_cycle", 0)),
            "gdelt_topics_failed_last_cycle": _safe_nonnegative_count(raw.get("gdelt_topics_failed_last_cycle", 0)),
            "gdelt_items_added_last_cycle": _safe_nonnegative_count(raw.get("gdelt_items_added_last_cycle", 0)),
            "gdelt_items_total_recent_last_cycle": _safe_nonnegative_count(raw.get("gdelt_items_total_recent_last_cycle", 0)),
            "gdelt_topics_seen_in_archive_count": _safe_nonnegative_count(raw.get("gdelt_topics_seen_in_archive_count", 0)),
            "gdelt_network_requests_made_last_cycle": _safe_nonnegative_count(raw.get("gdelt_network_requests_made_last_cycle", 0)),
            "gdelt_poll_status_available_last_cycle": raw.get("gdelt_poll_status_available_last_cycle") is True,
            "gdelt_error_type": (
                str(raw.get("gdelt_error_type"))[:80]
                if isinstance(raw.get("gdelt_error_type"), str)
                and re.fullmatch(r"[A-Za-z0-9_]{1,80}", raw["gdelt_error_type"])
                else None
            ),
            "news_languages_seen": _safe_coverage_labels(raw.get("news_languages_seen")),
            "news_regions_seen": _safe_coverage_labels(raw.get("news_regions_seen")),
            "portfolio": _safe_portfolio_summary(raw.get("portfolio")),
            "last_backup_at": raw.get("last_backup_at"),
            "last_backup_attempt_at": raw.get("last_backup_attempt_at"),
            "backup_manifest_name": str(raw.get("backup_manifest_name") or "")[:200] or None,
            "backup_files_last_run": max(0, int(raw.get("backup_files_last_run", 0))),
            "backup_error_type": str(raw.get("backup_error_type") or "")[:80] or None,
            "event_order_journal_present": raw.get("event_order_journal_present") is True,
            "event_order_journal_path_valid": raw.get("event_order_journal_path_valid") is True,
            "event_order_journal_backup_mtime_ns": _safe_nonnegative_int_or_none(
                raw.get("event_order_journal_backup_mtime_ns")
            ),
            "event_order_journal_backed_up": raw.get("event_order_journal_backed_up") is True,
            "backup_consecutive_failures": max(0, int(raw.get("backup_consecutive_failures", 0))),
            "backup_retry_delay_seconds": max(0.0, float(raw.get("backup_retry_delay_seconds", 0.0))),
            "mode": "OFFLINE_NEWS_PAPER_ONLY",
            "research_only": True,
            "execution": "none",
        }
        allowed["heartbeat_age_seconds"] = round(max(0.0, age), 1) if age >= -5 else None
        allowed["heartbeat_fresh"] = -5 <= age <= stale_after_seconds
        return allowed
    except FileNotFoundError:
        return {
            "schema_version": STATUS_SCHEMA_VERSION,
            "worker_state": "unknown",
            "heartbeat_age_seconds": None,
            "heartbeat_fresh": False,
            "execution": "none",
            "status_error": "status_file_missing",
        }
    except (OSError, UnicodeError, TypeError, ValueError, json.JSONDecodeError):
        return {
            "schema_version": STATUS_SCHEMA_VERSION,
            "worker_state": "unknown",
            "heartbeat_age_seconds": None,
            "heartbeat_fresh": False,
            "execution": "none",
            "status_error": "status_file_invalid",
        }


def _wait_with_heartbeat(
    stopping: Any,
    seconds: float,
    *,
    path: Path,
    status: dict[str, Any],
) -> bool:
    remaining = max(0.0, float(seconds))
    while remaining > 0 and not stopping.is_set():
        chunk = min(30.0, remaining)
        if stopping.wait(chunk):
            return True
        status["updated_at"] = _utc_now()
        _write_status(path, status)
        remaining = max(0.0, remaining - chunk)
    return bool(stopping.is_set())


def run_worker(
    *,
    bot_factory: Callable[[], Any] = OfflineNewsPaperBot,
    stop_event: Any | None = None,
    status_path: str | Path | None = None,
    poll_seconds: int | None = None,
    max_consecutive_failures: int = 5,
    backup_function: Callable[..., dict[str, Any]] | None = create_paper_data_backups,
    backup_interval_hours: float | None = None,
    backup_directory: str | Path | None = None,
    backup_retain: int | None = None,
) -> int:
    """Run cycles continuously; retry transient faults and exit after bounded failures."""
    if isinstance(max_consecutive_failures, bool) or not isinstance(max_consecutive_failures, int) or max_consecutive_failures < 1:
        raise ValueError("max_consecutive_failures must be a positive integer")
    interval = _poll_seconds(poll_seconds)
    backup_interval = _backup_interval_seconds(backup_interval_hours)
    retain_backups = _backup_retain(backup_retain)
    stopping = stop_event or threading.Event()
    target = Path(status_path or os.getenv(
        "EVENT_PAPER_WORKER_STATUS_FILE", "./data/event_paper_worker_status.json"
    )).expanduser()
    data_dir = Path(os.getenv("DATA_DIR", str(target.parent))).expanduser()
    event_order_journal_database = Path(os.getenv(
        "ORDER_JOURNAL_DB", str(data_dir / "order_journal.sqlite3")
    )).expanduser()
    event_order_journal_present = (
        event_order_journal_database.exists()
        or event_order_journal_database.is_symlink()
    )
    event_order_journal_path_valid = (
        event_order_journal_database.is_file()
        and not event_order_journal_database.is_symlink()
    )
    try:
        event_order_journal_current_mtime_ns = (
            event_order_journal_database.stat().st_mtime_ns
            if event_order_journal_path_valid else None
        )
    except OSError:
        event_order_journal_path_valid = False
        event_order_journal_current_mtime_ns = None
    started = _utc_now()
    previous: dict[str, Any] = {}
    try:
        loaded = json.loads(target.read_text(encoding="utf-8"))
        if isinstance(loaded, dict) and loaded.get("schema_version") == STATUS_SCHEMA_VERSION:
            previous = loaded
    except (OSError, UnicodeError, TypeError, ValueError, json.JSONDecodeError):
        previous = {}
    last_backup_at = _parse_utc(previous.get("last_backup_at"))
    last_backup_attempt_at = _parse_utc(previous.get("last_backup_attempt_at"))
    backup_failures = max(0, int(previous.get("backup_consecutive_failures", 0) or 0))
    backup_retry_delay = max(0.0, float(previous.get("backup_retry_delay_seconds", 0.0) or 0.0))
    previous_event_journal_backup_mtime_ns = _safe_nonnegative_int_or_none(
        previous.get("event_order_journal_backup_mtime_ns")
    )
    previous_event_journal_backup_is_current = (
        event_order_journal_path_valid
        and previous.get("event_order_journal_backed_up") is True
        and previous_event_journal_backup_mtime_ns == event_order_journal_current_mtime_ns
    )
    status: dict[str, Any] = {
        "schema_version": STATUS_SCHEMA_VERSION,
        "worker_state": "starting",
        "started_at": started,
        "updated_at": started,
        "last_cycle_at": None,
        "last_success_at": None,
        "cycles": 0,
        "consecutive_failures": 0,
        "total_failures": 0,
        "retry_delay_seconds": 0.0,
        "markets_loaded_last_cycle": 0,
        "market_universe_discovered_last_cycle": 0,
        "markets_selected_for_orderbooks_last_cycle": 0,
        "market_orderbook_token_requests_last_cycle": 0,
        "market_snapshots_usable_last_cycle": 0,
        "market_selected_categories_last_cycle": [],
        "market_discovery_pages_attempted_last_cycle": 0,
        "market_discovery_pages_succeeded_last_cycle": 0,
        "market_discovery_pages_failed_last_cycle": 0,
        "market_discovery_scan_complete_last_cycle": False,
        "market_category_quota": 0,
        "opened_last_cycle": 0,
        "closed_last_cycle": 0,
        "close_blocked_last_cycle": 0,
        "last_error_type": None,
        "last_cycle_warning": None,
        "news_feeds_configured_last_cycle": 0,
        "news_feeds_succeeded_last_cycle": 0,
        "news_feeds_failed_last_cycle": 0,
        "news_poll_status_available_last_cycle": False,
        "news_network_requests_made_last_cycle": 0,
        "news_archive_items_total_recent_last_cycle": 0,
        "news_items_considered_last_cycle": 0,
        "news_unique_articles_last_cycle": 0,
        "news_distinct_publishers_last_cycle": 0,
        "news_source_types_seen": [],
        "news_articles_with_publisher_time_last_cycle": 0,
        "news_articles_with_index_time_only_last_cycle": 0,
        "news_non_english_items_unscored_last_cycle": 0,
        "gdelt_topics_configured_last_cycle": 0,
        "gdelt_topics_succeeded_last_cycle": 0,
        "gdelt_topics_failed_last_cycle": 0,
        "gdelt_items_added_last_cycle": 0,
        "gdelt_items_total_recent_last_cycle": 0,
        "gdelt_topics_seen_in_archive_count": 0,
        "gdelt_network_requests_made_last_cycle": 0,
        "gdelt_poll_status_available_last_cycle": False,
        "gdelt_error_type": None,
        "news_languages_seen": [],
        "news_regions_seen": [],
        "portfolio": None,
        "last_backup_at": last_backup_at.isoformat() if last_backup_at else None,
        "last_backup_attempt_at": last_backup_attempt_at.isoformat() if last_backup_attempt_at else None,
        "backup_manifest_name": previous.get("backup_manifest_name"),
        "backup_files_last_run": max(0, int(previous.get("backup_files_last_run", 0) or 0)),
        "backup_error_type": previous.get("backup_error_type"),
        "event_order_journal_present": event_order_journal_present,
        "event_order_journal_path_valid": event_order_journal_path_valid,
        "event_order_journal_backup_mtime_ns": (
            previous_event_journal_backup_mtime_ns
            if previous_event_journal_backup_is_current else None
        ),
        "event_order_journal_backed_up": (
            event_order_journal_present
            and previous_event_journal_backup_is_current
        ),
        "backup_consecutive_failures": backup_failures,
        "backup_retry_delay_seconds": backup_retry_delay,
        "mode": "OFFLINE_NEWS_PAPER_ONLY",
        "research_only": True,
        "execution": "none",
    }
    _write_status(target, status)
    bot = None
    exit_code = 0
    try:
        bot = bot_factory()
        while not stopping.is_set():
            cycle_started = _utc_now()
            try:
                result = bot.run_once()
                markets_loaded = max(0, int(result.get("markets_loaded", 0)))
                cycle_warning = None if markets_loaded > 0 else "no_usable_market_snapshots"
                status.update({
                    "worker_state": "degraded" if status.get("backup_error_type") or cycle_warning else "running",
                    "last_cycle_at": cycle_started,
                    "last_success_at": _utc_now(),
                    "cycles": status["cycles"] + 1,
                    "consecutive_failures": 0,
                    "retry_delay_seconds": 0.0,
                    "markets_loaded_last_cycle": markets_loaded,
                    "market_universe_discovered_last_cycle": _safe_nonnegative_count(result.get("market_universe_discovered", markets_loaded)),
                    "markets_selected_for_orderbooks_last_cycle": _safe_nonnegative_count(result.get("markets_selected_for_orderbooks", markets_loaded)),
                    "market_orderbook_token_requests_last_cycle": _safe_nonnegative_count(result.get("market_orderbook_token_requests", markets_loaded * 2)),
                    "market_snapshots_usable_last_cycle": _safe_nonnegative_count(result.get("market_snapshots_usable", markets_loaded)),
                    "market_selected_categories_last_cycle": _safe_coverage_labels(result.get("market_selected_categories")),
                    "market_discovery_pages_attempted_last_cycle": _safe_nonnegative_count(result.get("market_discovery_pages_attempted", 0)),
                    "market_discovery_pages_succeeded_last_cycle": _safe_nonnegative_count(result.get("market_discovery_pages_succeeded", 0)),
                    "market_discovery_pages_failed_last_cycle": _safe_nonnegative_count(result.get("market_discovery_pages_failed", 0)),
                    "market_discovery_scan_complete_last_cycle": result.get("market_discovery_scan_complete") is True,
                    "market_category_quota": _safe_nonnegative_count(result.get("market_category_quota", 0)),
                    "last_cycle_warning": cycle_warning,
                    "opened_last_cycle": len(result.get("opened") or []),
                    "closed_last_cycle": len(result.get("closed") or []),
                    "close_blocked_last_cycle": len(result.get("close_blocked") or []),
                    "last_error_type": None,
                    "news_feeds_configured_last_cycle": _safe_nonnegative_count(result.get("news_feeds_configured", 0)),
                    "news_feeds_succeeded_last_cycle": _safe_nonnegative_count(result.get("news_feeds_succeeded", 0)),
                    "news_feeds_failed_last_cycle": _safe_nonnegative_count(result.get("news_feeds_failed", 0)),
                    "news_poll_status_available_last_cycle": result.get("news_poll_status_available") is True,
                    "news_network_requests_made_last_cycle": _safe_nonnegative_count(result.get("news_network_requests_made", 0)),
                    "news_archive_items_total_recent_last_cycle": _safe_nonnegative_count(result.get("news_archive_items_total_recent", 0)),
                    "news_items_considered_last_cycle": _safe_nonnegative_count(result.get("news_items_considered", 0)),
                    "news_unique_articles_last_cycle": _safe_nonnegative_count((result.get("news_source_coverage") or {}).get("unique_article_count", result.get("news_items_considered", 0))),
                    "news_distinct_publishers_last_cycle": _safe_nonnegative_count(result.get("news_distinct_publishers", 0)),
                    "news_source_types_seen": _safe_coverage_labels(result.get("news_sources_used")),
                    "news_articles_with_publisher_time_last_cycle": _safe_nonnegative_count((result.get("news_source_coverage") or {}).get("articles_with_publisher_publication_time", 0)),
                    "news_articles_with_index_time_only_last_cycle": _safe_nonnegative_count((result.get("news_source_coverage") or {}).get("articles_with_index_time_only_or_unknown_publication_time", 0)),
                    "news_non_english_items_unscored_last_cycle": _safe_nonnegative_count(result.get("news_non_english_items_unscored", 0)),
                    "gdelt_topics_configured_last_cycle": _safe_nonnegative_count(result.get("gdelt_topics_configured", 0)),
                    "gdelt_topics_succeeded_last_cycle": _safe_nonnegative_count(result.get("gdelt_topics_succeeded", 0)),
                    "gdelt_topics_failed_last_cycle": _safe_nonnegative_count(result.get("gdelt_topics_failed", 0)),
                    "gdelt_items_added_last_cycle": _safe_nonnegative_count(result.get("gdelt_items_added", 0)),
                    "gdelt_items_total_recent_last_cycle": _safe_nonnegative_count(result.get("gdelt_items_total_recent", 0)),
                    "gdelt_topics_seen_in_archive_count": _safe_nonnegative_count(result.get("gdelt_topics_seen_in_archive_count", 0)),
                    "gdelt_network_requests_made_last_cycle": _safe_nonnegative_count(result.get("gdelt_network_requests_made", 0)),
                    "gdelt_poll_status_available_last_cycle": result.get("gdelt_poll_status_available") is True,
                    "gdelt_error_type": (
                        str(result.get("gdelt_error_type"))[:80]
                        if isinstance(result.get("gdelt_error_type"), str)
                        and re.fullmatch(r"[A-Za-z0-9_]{1,80}", result["gdelt_error_type"])
                        else None
                    ),
                    "news_languages_seen": _safe_coverage_labels(result.get("news_languages_seen")),
                    "news_regions_seen": _safe_coverage_labels(result.get("news_regions_seen")),
                    "portfolio": _safe_portfolio_summary(result.get("portfolio")),
                })

                bot_config = getattr(bot, "config", None)
                paper_database = getattr(bot_config, "database_path", None)
                history_database = getattr(bot_config, "market_history_database_path", None)
                backup_ready = (
                    backup_function is not None
                    and paper_database is not None
                    and history_database is not None
                    and Path(paper_database).is_file()
                    and Path(history_database).is_file()
                )
                current_backup_check = datetime.now(timezone.utc)
                event_order_journal_present = (
                    event_order_journal_database.exists()
                    or event_order_journal_database.is_symlink()
                )
                event_order_journal_path_valid = (
                    event_order_journal_database.is_file()
                    and not event_order_journal_database.is_symlink()
                )
                try:
                    event_order_journal_current_mtime_ns = (
                        event_order_journal_database.stat().st_mtime_ns
                        if event_order_journal_path_valid else None
                    )
                except OSError:
                    event_order_journal_path_valid = False
                    event_order_journal_current_mtime_ns = None
                status["event_order_journal_present"] = event_order_journal_present
                status["event_order_journal_path_valid"] = event_order_journal_path_valid
                event_journal_backup_current = (
                    event_order_journal_present
                    and event_order_journal_path_valid
                    and status.get("event_order_journal_backed_up") is True
                    and status.get("event_order_journal_backup_mtime_ns")
                    == event_order_journal_current_mtime_ns
                )
                if not event_order_journal_present or not event_order_journal_path_valid:
                    status["event_order_journal_backed_up"] = False
                    status["event_order_journal_backup_mtime_ns"] = None
                elif not event_journal_backup_current:
                    status["event_order_journal_backed_up"] = False
                backup_due = (
                    last_backup_at is None
                    or (current_backup_check - last_backup_at).total_seconds() >= backup_interval
                    or (
                        event_order_journal_present
                        and (
                            not event_order_journal_path_valid
                            or status.get("event_order_journal_backed_up") is not True
                        )
                    )
                )
                retry_ready = (
                    last_backup_attempt_at is None
                    or (current_backup_check - last_backup_attempt_at).total_seconds() >= backup_retry_delay
                )
                if backup_ready and backup_due and retry_ready:
                    last_backup_attempt_at = current_backup_check
                    status["last_backup_attempt_at"] = last_backup_attempt_at.isoformat()
                    try:
                        chosen_directory = Path(
                            backup_directory
                            or os.getenv(
                                "PAPER_BACKUP_DIRECTORY",
                                str(Path(paper_database).expanduser().parent / "backups"),
                            )
                        ).expanduser()
                        backup_paths: list[str | Path] = [
                            paper_database,
                            history_database,
                        ]
                        if event_order_journal_present:
                            if not event_order_journal_path_valid:
                                raise RuntimeError("Event order journal path is unsafe")
                            journal_mtime_before_backup = event_order_journal_database.stat().st_mtime_ns
                            backup_paths.append(event_order_journal_database)
                        else:
                            journal_mtime_before_backup = None
                        expected_source_names = {Path(path).name for path in backup_paths}
                        status["event_order_journal_backed_up"] = False
                        status["event_order_journal_backup_mtime_ns"] = None
                        backup_result = backup_function(
                            backup_paths,
                            chosen_directory,
                            retain=retain_backups,
                        )
                        backup_files = backup_result.get("files") or []
                        backed_up_source_names = {
                            str(item.get("source_name") or "")
                            for item in backup_files if isinstance(item, dict)
                        }
                        if (
                            backup_result.get("skipped_missing_sources")
                            or backed_up_source_names != expected_source_names
                            or len(backup_files) != len(expected_source_names)
                        ):
                            raise RuntimeError("every expected Event Paper database and journal must be included in the verified backup")
                        if event_order_journal_present:
                            journal_mtime_after_backup = event_order_journal_database.stat().st_mtime_ns
                            if journal_mtime_after_backup != journal_mtime_before_backup:
                                raise RuntimeError("Event order journal changed while backup was running")
                        else:
                            journal_mtime_after_backup = None
                        last_backup_at = _parse_utc(str(backup_result.get("created_at") or ""))
                        if last_backup_at is None:
                            raise RuntimeError("backup result did not contain a valid timestamp")
                        backup_failures = 0
                        backup_retry_delay = 0.0
                        status.update({
                            "last_backup_at": last_backup_at.isoformat(),
                            "backup_manifest_name": str(backup_result.get("manifest_name") or "")[:200],
                            "backup_files_last_run": len(backup_files),
                            "event_order_journal_present": event_order_journal_present,
                            "event_order_journal_backup_mtime_ns": journal_mtime_after_backup,
                            "event_order_journal_backed_up": (
                                event_order_journal_present
                                and event_order_journal_path_valid
                                and event_order_journal_database.name in backed_up_source_names
                            ),
                            "backup_error_type": None,
                            "backup_consecutive_failures": 0,
                            "backup_retry_delay_seconds": 0.0,
                            "worker_state": "degraded" if cycle_warning else "running",
                        })
                    except Exception as backup_exc:
                        backup_failures += 1
                        backup_retry_delay = min(3600.0, 60.0 * (2 ** min(backup_failures - 1, 6)))
                        status.update({
                            "worker_state": "degraded",
                            "event_order_journal_present": event_order_journal_present,
                            "event_order_journal_backup_mtime_ns": None,
                            "event_order_journal_backed_up": False,
                            "backup_error_type": type(backup_exc).__name__[:80],
                            "backup_consecutive_failures": backup_failures,
                            "backup_retry_delay_seconds": backup_retry_delay,
                        })
                if (
                    status.get("event_order_journal_present") is True
                    and (
                        status.get("event_order_journal_path_valid") is not True
                        or status.get("event_order_journal_backed_up") is not True
                    )
                ):
                    status["worker_state"] = "degraded"
                _write_status(target, {**status, "updated_at": _utc_now()})
                status["updated_at"] = _utc_now()
                if _wait_with_heartbeat(stopping, interval, path=target, status=status):
                    break
            except Exception as exc:
                failures = int(status["consecutive_failures"]) + 1
                total = int(status["total_failures"]) + 1
                delay = min(300.0, 5.0 * (2 ** min(failures - 1, 6)))
                status.update({
                    "worker_state": "degraded" if failures < max_consecutive_failures else "failed",
                    "last_cycle_at": cycle_started,
                    "consecutive_failures": failures,
                    "total_failures": total,
                    "retry_delay_seconds": delay,
                    # Store only the exception type, never URLs, response bodies, or secrets.
                    "last_error_type": type(exc).__name__[:80],
                    "last_cycle_warning": None,
                    "updated_at": _utc_now(),
                })
                _write_status(target, status)
                if failures >= max_consecutive_failures:
                    exit_code = 1
                    break
                if _wait_with_heartbeat(stopping, delay, path=target, status=status):
                    break
    except Exception as exc:
        exit_code = 1
        status.update({
            "worker_state": "failed",
            "last_error_type": type(exc).__name__[:80],
            "updated_at": _utc_now(),
        })
        _write_status(target, status)
    finally:
        if bot is not None:
            try:
                bot.close()
            except Exception:
                if exit_code == 0:
                    exit_code = 1
        if status["worker_state"] not in {"failed"}:
            status["worker_state"] = "stopped"
        status["updated_at"] = _utc_now()
        status["retry_delay_seconds"] = 0.0
        _write_status(target, status)
    return exit_code


def main() -> int:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    stopping = threading.Event()

    def request_shutdown(signum: int, _frame: Any) -> None:
        stopping.set()

    signal.signal(signal.SIGTERM, request_shutdown)
    signal.signal(signal.SIGINT, request_shutdown)
    return run_worker(stop_event=stopping)


if __name__ == "__main__":
    raise SystemExit(main())
