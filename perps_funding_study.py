"""Read-only funding carry and directionality study for Polymarket Perps.

Funding observations are settlements, not ticker estimates. The study reads the
archived funding and mark-price tables with SQLite mode=ro and never contacts a
venue, accesses credentials, writes a database, or submits orders.

Forward samples use the local received_at clock: a settlement becomes a signal
only when this process actually received it. When a poll backfills several
settlements in one batch, only the newest settlement in that receipt batch is
used as a predictive signal. This avoids pretending older settlements were
known earlier. Forward windows are non-overlapping per instrument and horizon.
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
import re
import sqlite3
import statistics
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence


BPS = 10_000.0
SECONDS_PER_YEAR = 365.0 * 24.0 * 60.0 * 60.0

# Reference costs from the Perps structure study (#77). They are round-trip
# sensitivity points, not a claim that every instrument/fill has this cost.
ROUND_TRIP_COST_BPS: tuple[float, ...] = (9.0, 16.0)
FORWARD_HORIZONS_MIN: tuple[int, ...] = (60, 8 * 60)
MIN_FUNDING_OBSERVATIONS = 30
MIN_FORWARD_OBSERVATIONS = 5
MAX_SIGNAL_SNAPSHOT_DELAY_SECONDS = 180.0
MAX_TARGET_SNAPSHOT_DELAY_SECONDS: Mapping[int, float] = {
    60: 180.0,
    8 * 60: 900.0,
}
MAX_SNAPSHOT_AGE_SECONDS = 180.0
FUTURE_CLOCK_SKEW_MS = 2_000


@dataclass(frozen=True)
class FundingStudyConfig:
    min_funding_observations: int = MIN_FUNDING_OBSERVATIONS
    min_forward_observations: int = MIN_FORWARD_OBSERVATIONS
    round_trip_cost_bps: tuple[float, ...] = ROUND_TRIP_COST_BPS
    forward_horizons_min: tuple[int, ...] = FORWARD_HORIZONS_MIN
    max_signal_snapshot_delay_seconds: float = MAX_SIGNAL_SNAPSHOT_DELAY_SECONDS
    max_snapshot_age_seconds: float = MAX_SNAPSHOT_AGE_SECONDS

    def __post_init__(self) -> None:
        for name, value, minimum in (
            ("min_funding_observations", self.min_funding_observations, 1),
            ("min_forward_observations", self.min_forward_observations, 3),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")

        if (
            not isinstance(self.forward_horizons_min, tuple)
            or not self.forward_horizons_min
            or any(
                isinstance(value, bool) or not isinstance(value, int) or value <= 0
                for value in self.forward_horizons_min
            )
            or len(set(self.forward_horizons_min)) != len(self.forward_horizons_min)
        ):
            raise ValueError("forward_horizons_min must be a non-empty tuple of unique positive integers")

        if (
            not isinstance(self.round_trip_cost_bps, tuple)
            or not self.round_trip_cost_bps
        ):
            raise ValueError("round_trip_cost_bps must be a non-empty tuple")
        for value in self.round_trip_cost_bps:
            if isinstance(value, bool):
                raise ValueError("round_trip_cost_bps values must be finite nonnegative numbers")
            try:
                cost = float(value)
            except (TypeError, ValueError, OverflowError):
                raise ValueError("round_trip_cost_bps values must be finite nonnegative numbers") from None
            if not math.isfinite(cost) or cost < 0:
                raise ValueError("round_trip_cost_bps values must be finite nonnegative numbers")

        for name, value in (
            ("max_signal_snapshot_delay_seconds", self.max_signal_snapshot_delay_seconds),
            ("max_snapshot_age_seconds", self.max_snapshot_age_seconds),
        ):
            if isinstance(value, bool):
                raise ValueError(f"{name} must be a finite positive number")
            try:
                seconds = float(value)
            except (TypeError, ValueError, OverflowError):
                raise ValueError(f"{name} must be a finite positive number") from None
            if not math.isfinite(seconds) or seconds <= 0:
                raise ValueError(f"{name} must be a finite positive number")


def _parse_utc(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}_invalid")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{field}_invalid") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_must_be_timezone_aware")
    return parsed.astimezone(timezone.utc)


def _finite_float(value: Any) -> float:
    if isinstance(value, bool) or value is None:
        raise ValueError("number_invalid")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("number_invalid") from None
    if not math.isfinite(result):
        raise ValueError("number_invalid")
    return result


def _funding_interval_seconds(value: Any) -> float | None:
    """Parse common metadata forms such as 8h, 30m, 28800s or PT8H."""
    if not isinstance(value, str):
        return None
    raw = value.strip().lower()
    if not raw:
        return None
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(ms|s|sec|secs|m|min|mins|h|hr|hrs|d|day|days)", raw)
    if match:
        amount = float(match.group(1))
        unit = match.group(2)
        multiplier = {
            "ms": 0.001,
            "s": 1.0, "sec": 1.0, "secs": 1.0,
            "m": 60.0, "min": 60.0, "mins": 60.0,
            "h": 3600.0, "hr": 3600.0, "hrs": 3600.0,
            "d": 86400.0, "day": 86400.0, "days": 86400.0,
        }[unit]
        seconds = amount * multiplier
        return seconds if math.isfinite(seconds) and seconds > 0 else None
    iso = re.fullmatch(
        r"pt(?:(\d+(?:\.\d+)?)h)?(?:(\d+(?:\.\d+)?)m)?(?:(\d+(?:\.\d+)?)s)?",
        raw,
    )
    if iso and any(part is not None for part in iso.groups()):
        seconds = (
            float(iso.group(1) or 0) * 3600.0
            + float(iso.group(2) or 0) * 60.0
            + float(iso.group(3) or 0)
        )
        return seconds if math.isfinite(seconds) and seconds > 0 else None
    return None


def _mean(values: Sequence[float]) -> float | None:
    return statistics.fmean(values) if values else None


def _median(values: Sequence[float]) -> float | None:
    return statistics.median(values) if values else None


def _correlation_summary(signs: Sequence[float], returns_bps: Sequence[float]) -> dict[str, Any]:
    """Point-biserial/Pearson correlation; t is descriptive for non-overlapping windows."""
    n = len(signs)
    if n != len(returns_bps) or n < 3:
        return {
            "n": n,
            "correlation": None,
            "t_statistic_non_overlapping": None,
            "mean_forward_return_bps": _round(_mean(returns_bps), 4),
            "mean_sign_adjusted_return_bps": _round(
                _mean([sign * value for sign, value in zip(signs, returns_bps)]), 4
            ),
            "status": "insufficient_forward_sample",
        }
    mean_x = statistics.fmean(signs)
    mean_y = statistics.fmean(returns_bps)
    sxx = sum((x - mean_x) ** 2 for x in signs)
    syy = sum((y - mean_y) ** 2 for y in returns_bps)
    if sxx <= 0 or syy <= 0:
        correlation = None
        t_stat = None
    else:
        covariance = sum(
            (x - mean_x) * (y - mean_y)
            for x, y in zip(signs, returns_bps)
        )
        correlation = covariance / math.sqrt(sxx * syy)
        correlation = max(-1.0, min(1.0, correlation))
        if abs(correlation) >= 1.0:
            t_stat = None
        else:
            t_stat = correlation * math.sqrt((n - 2) / (1.0 - correlation * correlation))
    return {
        "n": n,
        "correlation": _round(correlation, 5),
        "t_statistic_non_overlapping": _round(t_stat, 3),
        "mean_forward_return_bps": _round(mean_y, 4),
        "mean_sign_adjusted_return_bps": _round(
            statistics.fmean(sign * value for sign, value in zip(signs, returns_bps)), 4
        ),
        "status": "descriptive",
    }


def _round(value: float | None, digits: int = 4) -> float | None:
    if value is None or not math.isfinite(value):
        return None
    return round(value, digits)


def _readonly_connection(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path).expanduser()
    if path.is_symlink() or not path.is_file():
        raise FileNotFoundError("database_missing_or_unsafe")
    uri = path.resolve(strict=True).as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=5.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only=ON")
    connection.execute("PRAGMA busy_timeout=5000")
    return connection


def _table_columns(connection: sqlite3.Connection, table: str) -> set[str]:
    rows = connection.execute(f"PRAGMA table_info({table})").fetchall()
    return {str(row["name"]) for row in rows}


def _snapshot_record(row: sqlite3.Row, config: FundingStudyConfig) -> dict[str, Any] | None:
    try:
        received = _parse_utc(row["received_at"], "snapshot_received_at")
        received_ts = received.timestamp()
        ticker_ms = int(row["ticker_timestamp_ms"])
        mark = _finite_float(row["mark_price"])
        received_ms = received_ts * 1000.0
        age_ms = received_ms - ticker_ms
        if (
            ticker_ms <= 0
            or mark <= 0
            or age_ms < -FUTURE_CLOCK_SKEW_MS
            or age_ms > config.max_snapshot_age_seconds * 1000.0
        ):
            return None
    except (ValueError, TypeError, OverflowError, KeyError):
        return None
    return {
        "received_at": received.isoformat(),
        "received_ts": received_ts,
        "ticker_timestamp_ms": ticker_ms,
        "mark_price": mark,
    }


def _load_archive(db_path: str | Path, config: FundingStudyConfig) -> dict[str, Any]:
    connection = _readonly_connection(db_path)
    try:
        tables = {
            str(row["name"])
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        required = {"perps_funding_history", "perps_funding_conflicts", "perps_market_snapshots"}
        missing = sorted(required - tables)
        if missing:
            return {
                "status": "schema_incomplete",
                "reason": "missing_table:" + ",".join(missing),
                "instruments": [],
                "summary": {"funding_rows": 0, "conflicted_rows": 0, "invalid_rows": 0},
            }

        schemas = {
            "perps_funding_history": {
                "instrument_id", "funding_timestamp_ms", "funding_rate", "received_at"
            },
            "perps_funding_conflicts": {
                "instrument_id", "funding_timestamp_ms"
            },
            "perps_market_snapshots": {
                "snapshot_id", "instrument_id", "symbol", "category",
                "received_at", "ticker_timestamp_ms", "mark_price", "instrument_json"
            },
        }
        for table, required_columns in schemas.items():
            absent = sorted(required_columns - _table_columns(connection, table))
            if absent:
                return {
                    "status": "schema_incomplete",
                    "reason": f"missing_columns:{table}:{','.join(absent)}",
                    "instruments": [],
                    "summary": {"funding_rows": 0, "conflicted_rows": 0, "invalid_rows": 0},
                }

        funding_rows = connection.execute(
            """
            SELECT instrument_id, funding_timestamp_ms, funding_rate, received_at
            FROM perps_funding_history
            ORDER BY instrument_id, funding_timestamp_ms, received_at
            """
        ).fetchall()
        conflicts = connection.execute(
            """
            SELECT instrument_id, funding_timestamp_ms
            FROM perps_funding_conflicts
            """
        ).fetchall()
        conflict_keys = {
            (int(row["instrument_id"]), int(row["funding_timestamp_ms"]))
            for row in conflicts
        }

        valid_funding: dict[int, list[dict[str, Any]]] = {}
        invalid_rows = 0
        conflicted_rows = 0
        for row in funding_rows:
            try:
                instrument_id = int(row["instrument_id"])
                timestamp_ms = int(row["funding_timestamp_ms"])
                rate = _finite_float(row["funding_rate"])
                received = _parse_utc(row["received_at"], "funding_received_at")
                if instrument_id < 0 or timestamp_ms <= 0:
                    raise ValueError("funding_identity_invalid")
                if timestamp_ms > received.timestamp() * 1000.0 + FUTURE_CLOCK_SKEW_MS:
                    raise ValueError("funding_timestamp_after_receipt")
            except (ValueError, TypeError, OverflowError, KeyError):
                invalid_rows += 1
                continue
            if (instrument_id, timestamp_ms) in conflict_keys:
                conflicted_rows += 1
                continue
            valid_funding.setdefault(instrument_id, []).append({
                "instrument_id": instrument_id,
                "funding_timestamp_ms": timestamp_ms,
                "funding_rate": rate,
                "received_at": received.isoformat(),
                "received_ts": received.timestamp(),
            })

        snapshots: dict[int, list[dict[str, Any]]] = {}
        metadata: dict[int, dict[str, Any]] = {}
        instrument_ids = sorted(valid_funding)
        if instrument_ids:
            # IDs originate from the local SQLite archive. Chunk parameters to
            # stay below SQLite's variable limit for large research databases.
            for offset in range(0, len(instrument_ids), 500):
                chunk = instrument_ids[offset:offset + 500]
                placeholders = ",".join("?" for _ in chunk)
                query = (
                    "SELECT snapshot_id,instrument_id,symbol,category,received_at,"
                    "ticker_timestamp_ms,mark_price,instrument_json "
                    "FROM perps_market_snapshots "
                    f"WHERE instrument_id IN ({placeholders}) "
                    "ORDER BY instrument_id,received_at,ticker_timestamp_ms,snapshot_id"
                )
                for row in connection.execute(query, chunk).fetchall():
                    try:
                        instrument_id = int(row["instrument_id"])
                    except (TypeError, ValueError, OverflowError):
                        continue
                    symbol = str(row["symbol"] or f"instrument-{instrument_id}")
                    category = str(row["category"] or "unknown")
                    if instrument_id not in metadata:
                        interval = None
                        try:
                            decoded = json.loads(row["instrument_json"])
                            if isinstance(decoded, dict):
                                interval = _funding_interval_seconds(decoded.get("funding_interval"))
                        except (TypeError, ValueError, json.JSONDecodeError):
                            pass
                        metadata[instrument_id] = {
                            "instrument_id": instrument_id,
                            "symbol": symbol,
                            "category": category,
                            "funding_interval_seconds_metadata": interval,
                        }
                    snapshot = _snapshot_record(row, config)
                    if snapshot is not None:
                        snapshots.setdefault(instrument_id, []).append(snapshot)

        for rows in snapshots.values():
            rows.sort(key=lambda item: (item["received_ts"], item["ticker_timestamp_ms"]))
        for rows in valid_funding.values():
            rows.sort(key=lambda item: (item["funding_timestamp_ms"], item["received_ts"]))

        return {
            "status": "ok",
            "funding": valid_funding,
            "snapshots": snapshots,
            "metadata": metadata,
            "summary": {
                "funding_rows": len(funding_rows),
                "usable_funding_rows": sum(len(rows) for rows in valid_funding.values()),
                "conflicted_rows": conflicted_rows,
                "invalid_rows": invalid_rows,
                "instruments_with_funding": len(valid_funding),
            },
        }
    finally:
        connection.close()


def _latest_per_receipt_batch(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Use only the newest settlement from each ingestion batch for prediction."""
    by_received: dict[float, dict[str, Any]] = {}
    for row in rows:
        current = by_received.get(row["received_ts"])
        if current is None or row["funding_timestamp_ms"] > current["funding_timestamp_ms"]:
            by_received[row["received_ts"]] = row
    return [by_received[key] for key in sorted(by_received)]


def _forward_samples(
    funding_rows: Sequence[dict[str, Any]],
    snapshots: Sequence[dict[str, Any]],
    horizon_min: int,
    config: FundingStudyConfig,
) -> dict[str, Any]:
    if not funding_rows or not snapshots:
        return {
            "n": 0,
            "correlation": None,
            "t_statistic_non_overlapping": None,
            "mean_forward_return_bps": None,
            "mean_sign_adjusted_return_bps": None,
            "status": "insufficient_forward_sample",
            "overlap_candidates_skipped": 0,
            "missing_signal_marks": 0,
            "missing_target_marks": 0,
        }

    receipt_times = [row["received_ts"] for row in snapshots]
    horizon_seconds = horizon_min * 60.0
    target_delay = MAX_TARGET_SNAPSHOT_DELAY_SECONDS.get(horizon_min, 900.0)
    next_allowed_signal_ts = float("-inf")
    signs: list[float] = []
    returns_bps: list[float] = []
    overlap_skipped = 0
    missing_signal = 0
    missing_target = 0

    for signal in _latest_per_receipt_batch(funding_rows):
        signal_ts = signal["received_ts"]
        if signal_ts < next_allowed_signal_ts:
            overlap_skipped += 1
            continue

        baseline_index = bisect.bisect_left(receipt_times, signal_ts)
        while baseline_index < len(snapshots):
            candidate = snapshots[baseline_index]
            delay = candidate["received_ts"] - signal_ts
            if delay > config.max_signal_snapshot_delay_seconds:
                break
            if (
                0 <= delay
                and candidate["ticker_timestamp_ms"]
                >= signal["funding_timestamp_ms"] - FUTURE_CLOCK_SKEW_MS
            ):
                break
            baseline_index += 1
        if baseline_index >= len(snapshots):
            missing_signal += 1
            continue
        baseline = snapshots[baseline_index]
        if baseline["received_ts"] - signal_ts > config.max_signal_snapshot_delay_seconds:
            missing_signal += 1
            continue

        target_due = signal_ts + horizon_seconds
        target_index = bisect.bisect_left(receipt_times, target_due)
        if target_index >= len(snapshots):
            missing_target += 1
            continue
        target = snapshots[target_index]
        target_delay_seconds = target["received_ts"] - target_due
        if (
            target_delay_seconds < 0
            or target_delay_seconds > target_delay
            or target["ticker_timestamp_ms"] < baseline["ticker_timestamp_ms"]
        ):
            missing_target += 1
            continue

        sign = 1.0 if signal["funding_rate"] > 0 else -1.0 if signal["funding_rate"] < 0 else 0.0
        if sign == 0:
            continue
        forward_return_bps = (
            target["mark_price"] / baseline["mark_price"] - 1.0
        ) * BPS
        if not math.isfinite(forward_return_bps):
            missing_target += 1
            continue
        signs.append(sign)
        returns_bps.append(forward_return_bps)
        # The next signal cannot start until the selected target observation;
        # sharing a target price with the next baseline is allowed at a boundary.
        next_allowed_signal_ts = target["received_ts"]

    result = _correlation_summary(signs, returns_bps)
    result.update({
        "overlap_candidates_skipped": overlap_skipped,
        "missing_signal_marks": missing_signal,
        "missing_target_marks": missing_target,
        "horizon_minutes": horizon_min,
        "sampling": "non_overlapping_received_at_windows",
    })
    return result


def _instrument_summary(
    instrument_id: int,
    funding_rows: Sequence[dict[str, Any]],
    snapshots: Sequence[dict[str, Any]],
    metadata: Mapping[str, Any],
    config: FundingStudyConfig,
) -> dict[str, Any]:
    rows = list(funding_rows)
    rates = [row["funding_rate"] for row in rows]
    rates_bps = [rate * BPS for rate in rates]
    abs_rates_bps = [abs(rate) * BPS for rate in rates]
    timestamp_ms = [row["funding_timestamp_ms"] for row in rows]
    intervals = [
        (current - previous) / 1000.0
        for previous, current in zip(timestamp_ms, timestamp_ms[1:])
        if current > previous
    ]
    median_gap = _median(intervals)
    metadata_interval = metadata.get("funding_interval_seconds_metadata")
    period_seconds = (
        float(metadata_interval)
        if isinstance(metadata_interval, (int, float))
        and math.isfinite(float(metadata_interval))
        and float(metadata_interval) > 0
        else median_gap
    )
    period_source = "instrument_metadata" if period_seconds and metadata_interval else (
        "median_observed_interval" if period_seconds else "unavailable"
    )

    symbol = str(metadata.get("symbol") or f"instrument-{instrument_id}")
    category = str(metadata.get("category") or "unknown")
    result: dict[str, Any] = {
        "instrument_id": instrument_id,
        "symbol": symbol,
        "category": category,
        "status": "ok" if len(rows) >= config.min_funding_observations else "insufficient_sample",
        "funding_observations": len(rows),
        "snapshot_observations": len(snapshots),
        "first_funding_timestamp_ms": timestamp_ms[0] if timestamp_ms else None,
        "last_funding_timestamp_ms": timestamp_ms[-1] if timestamp_ms else None,
        "coverage_days": _round(
            (timestamp_ms[-1] - timestamp_ms[0]) / 86_400_000.0, 3
        ) if len(timestamp_ms) >= 2 else None,
        "median_observed_interval_seconds": _round(median_gap, 2),
        "funding_period_seconds_estimate": _round(period_seconds, 2),
        "funding_period_source": period_source,
        "mean_rate_bps": None,
        "median_rate_bps": None,
        "mean_absolute_rate_bps": None,
        "median_absolute_rate_bps": None,
        "annualized_mean_rate_pct_simple": None,
        "annualized_median_rate_pct_simple": None,
        "sign_reversal_share": None,
        "sign_pairs": 0,
        "cost_coverage": {},
        "forward": {},
        "forward_signal_batches": len(_latest_per_receipt_batch(rows)),
    }

    if len(rows) < config.min_funding_observations:
        result["forward"] = {
            f"{horizon}m": {
                "n": 0,
                "correlation": None,
                "t_statistic_non_overlapping": None,
                "mean_forward_return_bps": None,
                "mean_sign_adjusted_return_bps": None,
                "status": "insufficient_sample",
            }
            for horizon in config.forward_horizons_min
        }
        result["insufficient_sample_reason"] = (
            f"requires_at_least_{config.min_funding_observations}_unconflicted_funding_observations"
        )
        return result

    for horizon in config.forward_horizons_min:
        result["forward"][f"{horizon}m"] = _forward_samples(
            rows, snapshots, horizon, config
        )

    mean_bps = statistics.fmean(rates_bps)
    median_bps = statistics.median(rates_bps)
    mean_abs_bps = statistics.fmean(abs_rates_bps)
    median_abs_bps = statistics.median(abs_rates_bps)
    result.update({
        "mean_rate_bps": _round(mean_bps, 5),
        "median_rate_bps": _round(median_bps, 5),
        "mean_absolute_rate_bps": _round(mean_abs_bps, 5),
        "median_absolute_rate_bps": _round(median_abs_bps, 5),
    })
    if period_seconds and period_seconds > 0:
        periods_per_year = SECONDS_PER_YEAR / period_seconds
        result["annualized_mean_rate_pct_simple"] = _round(
            mean_bps / BPS * periods_per_year * 100.0, 4
        )
        result["annualized_median_rate_pct_simple"] = _round(
            median_bps / BPS * periods_per_year * 100.0, 4
        )

    signs = [1 if rate > 0 else -1 if rate < 0 else 0 for rate in rates]
    sign_pairs = [
        (left, right)
        for left, right in zip(signs, signs[1:])
        if left != 0 and right != 0
    ]
    reversals = sum(left != right for left, right in sign_pairs)
    result["sign_pairs"] = len(sign_pairs)
    result["sign_reversal_share"] = (
        _round(reversals / len(sign_pairs), 4) if sign_pairs else None
    )
    result["sign_persistence_share"] = (
        _round(1.0 - reversals / len(sign_pairs), 4) if sign_pairs else None
    )

    for cost in config.round_trip_cost_bps:
        key = f"{cost:g}"
        result["cost_coverage"][key] = {
            "round_trip_cost_bps": cost,
            "periods_at_median_absolute_funding": (
                _round(cost / median_abs_bps, 3) if median_abs_bps > 0 else None
            ),
            "share_single_periods_covering_cost": _round(
                sum(value >= cost for value in abs_rates_bps) / len(abs_rates_bps), 4
            ),
        }

    return result


def analyze(
    funding_by_instrument: Mapping[int, Sequence[dict[str, Any]]],
    snapshots_by_instrument: Mapping[int, Sequence[dict[str, Any]]],
    metadata_by_instrument: Mapping[int, Mapping[str, Any]],
    config: FundingStudyConfig | None = None,
) -> dict[str, Any]:
    config = config or FundingStudyConfig()
    instruments = [
        _instrument_summary(
            instrument_id,
            funding_by_instrument[instrument_id],
            snapshots_by_instrument.get(instrument_id, ()),
            metadata_by_instrument.get(instrument_id, {}),
            config,
        )
        for instrument_id in sorted(funding_by_instrument)
    ]
    sufficient = [row for row in instruments if row["status"] == "ok"]
    forward_cells = [
        block
        for row in sufficient
        for block in row["forward"].values()
        if block.get("n", 0) >= config.min_forward_observations
    ]
    return {
        "status": "ok" if instruments else "no_data",
        "method": "read_only_funding_carry_and_forward_mark_study",
        "instruments": instruments,
        "summary": {
            "instruments_with_funding": len(instruments),
            "instruments_meeting_minimum_sample": len(sufficient),
            "total_unconflicted_funding_observations": sum(
                row["funding_observations"] for row in instruments
            ),
            "forward_cells_reported": sum(len(row["forward"]) for row in instruments),
            "forward_cells_meeting_minimum_sample": len(forward_cells),
            "forward_horizons_minutes": list(config.forward_horizons_min),
            "minimum_funding_observations_per_instrument": config.min_funding_observations,
            "minimum_forward_observations_per_cell": config.min_forward_observations,
            "round_trip_cost_sensitivity_bps": list(config.round_trip_cost_bps),
            "multiple_testing_adjustment": "not_applied_descriptive_only",
        },
        "interpretation": (
            "Funding coverage is selection-biased: the worker requests settlement history for instruments with "
            "open Paper positions, not a complete point-in-time universe. Annualized rates are simple estimates "
            "using instrument metadata when available, otherwise the median observed settlement interval; they "
            "are not compounded returns and do not include price PnL, execution costs, margin, liquidation or "
            "capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held "
            "for that period; it is a gross threshold comparison, not net profitability. Predictive samples use "
            "the newest settlement in each receipt batch, start only when the funding row was actually received, "
            "use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no "
            "multiple-testing adjustment is applied and no result is a validated trading edge."
        ),
    }


def run(db_path: str | Path, config: FundingStudyConfig | None = None) -> dict[str, Any]:
    config = config or FundingStudyConfig()
    try:
        archive = _load_archive(db_path, config)
    except FileNotFoundError as exc:
        return {
            "status": "database_missing",
            "reason": str(exc),
            "instruments": [],
            "summary": {"funding_rows": 0, "conflicted_rows": 0, "invalid_rows": 0},
        }
    except (sqlite3.Error, OSError, ValueError) as exc:
        return {
            "status": "read_failed",
            "reason": type(exc).__name__,
            "instruments": [],
            "summary": {"funding_rows": 0, "conflicted_rows": 0, "invalid_rows": 0},
        }
    if archive["status"] != "ok":
        return archive
    digest = analyze(
        archive["funding"],
        archive["snapshots"],
        archive["metadata"],
        config,
    )
    digest["summary"].update(archive["summary"])
    return digest


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = [
        "",
        "## Perps funding carry and directionality study (read-only)",
    ]
    status = digest.get("status")
    if status != "ok":
        lines.append(f"- status: {status}; reason: {digest.get('reason', 'no archived observations')}")
        return lines
    summary = digest.get("summary", {})
    lines.append(
        "- scope: public published settlements and archived Mark Price; "
        "funding rows are selection-biased toward instruments with open Paper positions."
    )
    lines.append(
        f"- instruments: {summary.get('instruments_with_funding', 0)}; "
        f"unconflicted funding observations: {summary.get('total_unconflicted_funding_observations', 0)}; "
        f"meeting n>={summary.get('minimum_funding_observations_per_instrument', MIN_FUNDING_OBSERVATIONS)}: "
        f"{summary.get('instruments_meeting_minimum_sample', 0)}."
    )
    lines.append(
        f"- forward cells: {summary.get('forward_cells_meeting_minimum_sample', 0)} with at least "
        f"{summary.get('minimum_forward_observations_per_cell', MIN_FORWARD_OBSERVATIONS)} non-overlapping samples "
        f"out of {summary.get('forward_cells_reported', 0)} reported cells; "
        "t statistics are descriptive and not multiplicity-adjusted."
    )
    for row in digest.get("instruments", []):
        label = f"{row.get('symbol')}#{row.get('instrument_id')}"
        if row.get("status") != "ok":
            lines.append(
                f"- {label}: insufficient_sample ({row.get('funding_observations', 0)} funding observations; "
                f"need {MIN_FUNDING_OBSERVATIONS}); no rate or annualized estimates shown."
            )
            continue
        costs = []
        for cost, item in row.get("cost_coverage", {}).items():
            costs.append(
                f"{cost}bps: {item.get('periods_at_median_absolute_funding')} periods at median |funding|; "
                f"{100 * (item.get('share_single_periods_covering_cost') or 0):.1f}% of periods cover one cost"
            )
        forward_parts = []
        for horizon, item in row.get("forward", {}).items():
            forward_parts.append(
                f"{horizon}: r={item.get('correlation')} t={item.get('t_statistic_non_overlapping')} "
                f"n={item.get('n', 0)}"
            )
        lines.append(
            f"- {label} [{row.get('category')}]: n={row.get('funding_observations')}, "
            f"mean/median={row.get('mean_rate_bps')} / {row.get('median_rate_bps')} bps per period, "
            f"simple annualized mean={row.get('annualized_mean_rate_pct_simple')}%, "
            f"sign reversals={row.get('sign_reversal_share')}; "
            + "; ".join(costs)
            + "; forward sign-vs-mark: "
            + (", ".join(forward_parts) if forward_parts else "not available")
        )
    lines.append(f"- interpretation: {digest.get('interpretation', '')}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only funding cost and forward-mark study for Polymarket Perps"
    )
    parser.add_argument("--db", required=True, help="Perps market-history SQLite archive")
    args = parser.parse_args(argv)
    digest = run(args.db)
    print(json.dumps(digest, indent=2, sort_keys=True, allow_nan=False))
    print("\n".join(render(digest)))
    return 0 if digest.get("status") in {"ok", "no_data"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
