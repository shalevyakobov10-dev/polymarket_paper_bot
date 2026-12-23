"""Backfill hourly Perps mark prices since launch from the public API (research data only).

Why it exists: the studies ran on ~15 days this project recorded itself. ``GET /v1/info/mark-history`` returns hourly
marks since each instrument launched (147..231 days in December 2026), oldest first and at most 1000 buckets per
response. This module stores them once and then extends them by a request or two per instrument per session.

Rules (all tested):

* A bucket ``[open_ms, last_mark_in_bucket]`` is stored at the hour it *closes*: that is the last mark at or before the
  boundary, the same meaning ``perps_hourly_archive`` gives its rows. The still-open hour is never stored.
* Settled (closed) perpetuals are included when the API lists them. On 2026-12-22 it listed none, so instruments that
  were removed from the venue may still be missing and slow studies may carry survivorship bias.
* Gaps stay gaps; malformed, unaligned or non-positive rows are skipped and counted.
* Inserts are ``INSERT OR IGNORE`` and committed per instrument, so a run that is cut short continues next time.
* ``agreement`` compares the overlap with the marks we recorded ourselves, so a unit or alignment error is visible.

Public GET requests only, bounded by a time budget. It has no credential or order code and writes one research table.
"""
from __future__ import annotations

import math
import sqlite3
import statistics
import time
from bisect import bisect_right
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider
from perps_structure_study import Series

HOUR_MS = 3_600_000
FAR_BACK_MS = 730 * 24 * HOUR_MS
MAX_PAGES = 24  # 1000 hourly buckets each: more than two years
MAX_SECONDS = 300.0
PAUSE_SECONDS = 0.15
RATE_LIMIT_WAITS = (5.0, 10.0, 20.0)  # the first real run (0.05 s pause) lost 12 of 89 instruments to HTTP 429
JUMP_RATIO = 1.25
AGREE_RATIO = 1.05
JUMPS_SHOWN = 20
SCHEMA = """
CREATE TABLE IF NOT EXISTS perps_hourly_marks (
    instrument_id INTEGER NOT NULL,
    hour_ts INTEGER NOT NULL,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL,
    mark_price TEXT NOT NULL,
    PRIMARY KEY (instrument_id, hour_ts)
);
"""


def select_instruments(raw: Any) -> list[dict[str, Any]]:
    """Every perpetual, settled ones included, in id order."""
    out = []
    for row in raw if isinstance(raw, list) else []:
        if not isinstance(row, dict) or str(row.get("instrument_type") or "perpetual").lower() != "perpetual":
            continue
        instrument_id = row.get("instrument_id", row.get("id"))
        if isinstance(instrument_id, bool) or not isinstance(instrument_id, int) or instrument_id < 0 or not row.get("symbol"):
            continue
        out.append({"instrument_id": instrument_id, "symbol": str(row["symbol"])[:60],
                    "category": str(row.get("category") or "missing").lower()[:40], "settled": row.get("settlement") is not None})
    return sorted(out, key=lambda item: item["instrument_id"])


def _bucket(row: Any) -> tuple[int, str] | None:
    try:
        open_ms, price = row[0], float(row[1])
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    if isinstance(open_ms, bool) or not isinstance(open_ms, int) or open_ms % HOUR_MS or not (math.isfinite(price) and price > 0):
        return None
    return open_ms, str(row[1])


def wait_out_rate_limits(request: Callable[[], Any], sleep: Callable[[float], None]) -> Any:
    """Repeat a request the API refused with HTTP 429 after each of ``RATE_LIMIT_WAITS``; other errors pass through."""
    for wait in RATE_LIMIT_WAITS:
        try:
            return request()
        except PerpsAPIError as exc:
            if "HTTP 429" not in str(exc):
                raise
            sleep(wait)
    return request()


def fetch_marks(provider: Any, instrument_id: int, start_ms: int, now_ms: int,
                sleep: Callable[[float], None]) -> tuple[list[tuple[int, str]], int, bool]:
    """``(closed buckets, skipped rows, reached the end)`` from ``start_ms`` on, following truncated pages."""
    buckets: list[tuple[int, str]] = []
    skipped, cursor = 0, start_ms
    for _ in range(MAX_PAGES):
        params = {"instrument_id": instrument_id, "interval": "1h", "start_timestamp": cursor}
        payload = wait_out_rate_limits(lambda: provider._get_json("/v1/info/mark-history", params), sleep)
        rows = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(rows, list):
            raise PerpsAPIError("Perps mark-history response has no data list")
        page = [bucket for bucket in map(_bucket, rows) if bucket is not None]
        skipped += len(rows) - len(page)
        page = [bucket for bucket in page if bucket[0] >= cursor]
        buckets.extend(bucket for bucket in page if bucket[0] + HOUR_MS <= now_ms)
        if payload.get("more") is not True:
            return buckets, skipped, True
        if not page:
            break
        cursor = max(bucket[0] for bucket in page) + HOUR_MS
        sleep(PAUSE_SECONDS)
    return buckets, skipped, False


def backfill(provider: Any, archive_db: str | Path, *, now_ms: int | None = None, max_seconds: float = MAX_SECONDS,
             sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic) -> dict[str, Any]:
    """Extend ``perps_hourly_marks`` for every perpetual; one failing instrument never stops the others."""
    now = int(now_ms if now_ms is not None else time.time() * 1000)
    started = clock()
    targets = select_instruments(provider._get_json("/v1/info/instruments"))
    path = Path(archive_db)
    path.parent.mkdir(parents=True, exist_ok=True)
    added = skipped = complete = reached = 0
    failures: list[str] = []
    conn = sqlite3.connect(path, timeout=20)
    try:
        conn.executescript(SCHEMA)
        for target in targets:
            if clock() - started > max_seconds:
                break
            reached += 1
            last = conn.execute("SELECT MAX(hour_ts) FROM perps_hourly_marks WHERE instrument_id = ?",
                                (target["instrument_id"],)).fetchone()[0]
            start_ms = int(last) * 1000 if last is not None else now - FAR_BACK_MS
            try:
                buckets, bad, done = fetch_marks(provider, target["instrument_id"], start_ms, now, sleep)
            except (PerpsAPIError, ValueError, OSError) as exc:
                failures.append(f"{target['symbol']}: {type(exc).__name__}: {str(exc)[:80]}")
                continue
            before = conn.total_changes
            conn.executemany("INSERT OR IGNORE INTO perps_hourly_marks VALUES (?,?,?,?,?)",
                             [(target["instrument_id"], (open_ms + HOUR_MS) // 1000, target["symbol"], target["category"], price)
                              for open_ms, price in buckets])
            conn.commit()
            added += conn.total_changes - before
            skipped += bad
            if done:
                complete += 1
            else:
                failures.append(f"{target['symbol']}: history did not advance")
            sleep(PAUSE_SECONDS)
        rows, stored, first, last_hour = conn.execute(
            "SELECT COUNT(*), COUNT(DISTINCT instrument_id), MIN(hour_ts), MAX(hour_ts) FROM perps_hourly_marks").fetchone()
    finally:
        conn.close()
    iso = lambda value: None if value is None else datetime.fromtimestamp(value, timezone.utc).isoformat()  # noqa: E731
    return {
        "status": "ok" if complete == len(targets) and targets else "partial",
        "instruments": len(targets), "settled_instruments": sum(1 for t in targets if t["settled"]),
        "complete": complete, "not_reached": len(targets) - reached, "failures": failures[:20],
        "rows_added": added, "rows_skipped": skipped, "rows": rows, "stored_instruments": stored,
        "first": iso(first), "last": iso(last_hour), "days": round((last_hour - first) / 86400.0, 1) if rows else 0.0,
        "agreement": agreement(path), "jumps": jumps(path),
        "wrong_marks": rows - sum(len(series.t) for series in load_series(path)),
    }


def agreement(archive_db: str | Path) -> dict[str, Any]:
    """Absolute difference in bps between backfilled marks and our own snapshots at the same instrument and hour."""
    conn = sqlite3.connect(f"file:{Path(archive_db)}?mode=ro", uri=True)
    try:
        pairs = conn.execute("SELECT m.mark_price, h.mark_price FROM perps_hourly_marks m JOIN perps_hourly h "
                             "ON h.instrument_id = m.instrument_id AND h.hour_ts = m.hour_ts").fetchall()
    except sqlite3.OperationalError:  # no snapshot archive yet
        pairs = []
    finally:
        conn.close()
    diffs = sorted(abs(float(theirs) / float(ours) - 1.0) * 1e4 for theirs, ours in pairs if float(ours) > 0)
    if not diffs:
        return {"n": 0}
    return {"n": len(diffs), "median_abs_diff_bps": round(statistics.median(diffs), 3),
            "p95_abs_diff_bps": round(diffs[min(len(diffs) - 1, int(0.95 * len(diffs)))], 3), "max_abs_diff_bps": round(diffs[-1], 3)}


def load_series(archive_db: str | Path) -> list[Series]:
    """Backfilled marks as study series (one point exactly on each stored hour); empty if there are none.

    A mark that is ``JUMP_RATIO`` or more away from both the hour before and the hour after, while those two agree within
    ``AGREE_RATIO``, is left out. Of 255,298 marks up to 2026-12-23 that is one: SILVER at 2026-05-07T10:00Z carried the
    price of gold. It alone made the 1-hour rule of H11 look 20 bps worse than it was.
    """
    return [_without_wrong_marks(series) for series in _stored_series(archive_db)]


def _ratio(one: float, other: float) -> float:
    return max(one / other, other / one)


def _without_wrong_marks(series: Series) -> Series:
    t, mark = series.t, series.mark
    kept = [index for index in range(len(t)) if not (
        0 < index < len(t) - 1 and t[index + 1] - t[index - 1] <= 2 * 3600 and _ratio(mark[index - 1], mark[index + 1]) < AGREE_RATIO
        and min(_ratio(mark[index], mark[index - 1]), _ratio(mark[index], mark[index + 1])) >= JUMP_RATIO)]
    return series if len(kept) == len(t) else Series(series.instrument_id, series.symbol, series.category, snapshot_ids=list(range(len(kept))),
                                                    t=[t[index] for index in kept], mark=[mark[index] for index in kept])


def _stored_series(archive_db: str | Path) -> list[Series]:
    path = Path(archive_db)
    if not path.is_file():
        return []
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = conn.execute("SELECT instrument_id, symbol, category, hour_ts, mark_price FROM perps_hourly_marks "
                            "ORDER BY instrument_id, hour_ts").fetchall()
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()
    by_id: dict[int, Series] = {}
    for instrument_id, symbol, category, hour_ts, mark in rows:
        series = by_id.setdefault(instrument_id, Series(instrument_id, symbol, category))
        series.snapshot_ids.append(len(series.t))
        series.t.append(float(hour_ts))
        series.mark.append(float(mark))
    return list(by_id.values())


def jumps(archive_db: str | Path) -> list[dict[str, Any]]:
    """Moves of ``JUMP_RATIO`` or more from one stored hour to the next, largest first.

    H16 met one of 57 times in GOLD/SILVER. A wrong mark looks like this and so does real news, so everything the exchange
    published is listed with what followed, the marks that ``load_series`` leaves out included.
    """
    found = []
    for series in _stored_series(archive_db):
        for index in range(1, len(series.t)):
            before, after, when = series.mark[index - 1], series.mark[index], series.t[index]
            ratio = _ratio(after, before)
            if ratio >= JUMP_RATIO:
                found.append({"symbol": series.symbol, "hour": datetime.fromtimestamp(when, timezone.utc).isoformat(), "ratio": round(ratio, 2),
                              "hours_since_first": round((when - series.t[0]) / 3600), "hours_between": round((when - series.t[index - 1]) / 3600),
                              "before": before, "after": after, "a_day_later": series.mark[bisect_right(series.t, when + 86400) - 1]})
    return sorted(found, key=lambda row: -row["ratio"])


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps hourly mark backfill (public API history since launch, research data)"]
    if "rows" not in digest:
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- {digest['status']}: rows: {digest['rows']} ({digest['stored_instruments']} instruments), {digest['first']} .. "
                 f"{digest['last']} ({digest['days']} days); added now: {digest['rows_added']}, skipped: {digest['rows_skipped']}")
    lines.append(f"- complete: {digest['complete']}/{digest['instruments']} instruments ({digest['settled_instruments']} settled), "
                 f"not reached in the time budget: {digest['not_reached']}")
    agree = digest["agreement"]
    lines.append(f"- agreement with our own snapshots: n={agree['n']}" + ("" if not agree["n"] else
                 f", |difference| median {agree['median_abs_diff_bps']} / p95 {agree['p95_abs_diff_bps']} / max {agree['max_abs_diff_bps']} bps"))
    lines.extend(f"  - {failure}" for failure in digest["failures"])
    lines.append(f"- moves of {JUMP_RATIO - 1:.0%} or more between two stored hours: {len(digest['jumps'])} (a wrong mark looks like this, and so does real news); "
                 f"wrong marks left out of the studies: {digest['wrong_marks']}")
    lines.extend(f"  - {row['symbol']} {row['hour']}, {row['hours_since_first']} h after its first mark: {row['before']:g} -> {row['after']:g} "
                 f"(x{row['ratio']:g}, {row['hours_between']} h apart), a day later {row['a_day_later']:g}" for row in digest["jumps"][:JUMPS_SHOWN])
    return lines


def run(archive_db: str | Path) -> dict[str, Any]:
    return backfill(PerpsPublicMarketDataProvider(), archive_db)
