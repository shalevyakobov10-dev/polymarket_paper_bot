"""Backfill every hourly Perps funding settlement since launch from the public API (research data only).

Why it exists: the funding study (H8) saw 14 days. Funding is a real cash flow that can be large (H100 longs paid about
167% a year in December 2026, B200 longs received about 171%), so any profit estimate for a Perps position needs the
settlements that were actually published, over the whole life of the contract.

Rules (all tested):

* The start of each instrument is its first hour in ``perps_hourly_marks`` (run the mark backfill first). Contracts a
  study is waiting for (``first``) come first, then the youngest, so a run that is cut short completes most of them.
* A request spans at most ``CHUNK_HOURS``, because the endpoint cuts a response at 100 rows. The provider rejects a cut
  response, so a missing settlement is never hidden.
* A settlement is stored at the hour it belongs to; one that is more than a minute off any hour is counted, not stored.
* Progress is committed per request. An instrument is asked again once ``REFRESH_HOURS`` new hours have ended, together
  with its last ``OVERLAP_HOURS`` (a settlement can be published late), and never for old hours the API no longer has.

Public GET requests only, bounded by a time budget. It has no credential or order code and writes two research tables.
"""
from __future__ import annotations

import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from perps_history_backfill import PAUSE_SECONDS, wait_out_rate_limits
from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider

HOUR = 3600
CHUNK_HOURS = 96
OVERLAP_HOURS = 6
REFRESH_HOURS = 24  # a request takes about half a second, so 89 instruments per session would use up most of the budget
PUBLISH_DELAY_S = 300  # an hour counts as settled this long after it ends
TOLERANCE_MS = 60_000
MAX_SECONDS = 120.0
SCHEMA = """
CREATE TABLE IF NOT EXISTS perps_hourly_funding (
    instrument_id INTEGER NOT NULL,
    hour_ts INTEGER NOT NULL,
    funding_rate TEXT NOT NULL,
    PRIMARY KEY (instrument_id, hour_ts)
);
CREATE TABLE IF NOT EXISTS perps_hourly_funding_cursor (instrument_id INTEGER PRIMARY KEY, next_hour_ts INTEGER NOT NULL);
"""


def _targets(conn: sqlite3.Connection) -> list[tuple[int, str, int]]:
    """``(instrument_id, symbol, first hour)`` for every instrument with stored marks, youngest first."""
    try:
        return conn.execute("SELECT instrument_id, MAX(symbol), MIN(hour_ts) FROM perps_hourly_marks GROUP BY instrument_id "
                            "ORDER BY MIN(hour_ts) DESC, instrument_id").fetchall()
    except sqlite3.OperationalError:  # the mark backfill has not run yet
        return []


def _by_hour(rows: list[Mapping[str, Any]]) -> tuple[dict[int, str], int]:
    """``({hour_ts: rate}, settlements that belong to no hour)``."""
    out: dict[int, str] = {}
    irregular = 0
    for row in rows:
        hour_ms = round(row["timestamp_ms"] / (HOUR * 1000)) * HOUR * 1000
        if abs(row["timestamp_ms"] - hour_ms) > TOLERANCE_MS:
            irregular += 1
        else:
            out[hour_ms // 1000] = row["funding_rate"]
    return out, irregular


def backfill(provider: Any, archive_db: str | Path, *, now_s: float | None = None, max_seconds: float = MAX_SECONDS, first: Sequence[str] = (), only_first: bool = False,
             sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic) -> dict[str, Any]:
    """Extend ``perps_hourly_funding`` for every instrument with marks (or only those in ``first``); one failure never stops the others."""
    now = now_s if now_s is not None else time.time()
    last_hour = int(now - PUBLISH_DELAY_S) // HOUR * HOUR
    started = clock()
    path = Path(archive_db)
    path.parent.mkdir(parents=True, exist_ok=True)
    complete = irregular = 0
    failures: list[str] = []
    conn = sqlite3.connect(path, timeout=20)
    try:
        targets = sorted((target for target in _targets(conn) if not only_first or target[1] in first), key=lambda target: target[1] not in first)
        if not targets:
            return {"status": "no_marks", "reason": "no hourly marks stored yet"}
        conn.executescript(SCHEMA)
        cursors = dict(conn.execute("SELECT instrument_id, next_hour_ts FROM perps_hourly_funding_cursor"))
        before = conn.execute("SELECT COUNT(*) FROM perps_hourly_funding").fetchone()[0]
        out_of_time = False
        for instrument_id, symbol, first_hour in targets:
            cursor = cursors.get(instrument_id, first_hour)
            if instrument_id in cursors and last_hour + HOUR - cursor < REFRESH_HOURS * HOUR:
                complete += 1
                continue
            start = max(first_hour, cursor - OVERLAP_HOURS * HOUR)
            try:
                while start <= last_hour:
                    if clock() - started > max_seconds:
                        out_of_time = True
                        break
                    end = min(start + CHUNK_HOURS * HOUR, last_hour)
                    rows = wait_out_rate_limits(lambda: provider._load_funding_chunk(
                        instrument_id, start * 1000 - TOLERANCE_MS, end * 1000 + TOLERANCE_MS), sleep)
                    settlements, odd = _by_hour(rows)
                    irregular += odd
                    conn.executemany("INSERT OR IGNORE INTO perps_hourly_funding VALUES (?,?,?)",
                                     [(instrument_id, hour, rate) for hour, rate in settlements.items()])
                    conn.execute("INSERT OR REPLACE INTO perps_hourly_funding_cursor VALUES (?,?)", (instrument_id, end + HOUR))
                    conn.commit()
                    start = end + HOUR
                    sleep(PAUSE_SECONDS)
            except (PerpsAPIError, ValueError, OSError) as exc:
                failures.append(f"{symbol}: {type(exc).__name__}: {str(exc)[:80]}")
                continue
            if out_of_time:
                break
            complete += 1
        rows, stored, first, last = conn.execute("SELECT COUNT(*), COUNT(DISTINCT instrument_id), MIN(hour_ts), MAX(hour_ts) "
                                                 "FROM perps_hourly_funding").fetchone()
        mark_hours = conn.execute("SELECT COUNT(*) FROM perps_hourly_marks").fetchone()[0]
    finally:
        conn.close()
    iso = lambda value: None if value is None else datetime.fromtimestamp(value, timezone.utc).isoformat()  # noqa: E731
    return {"status": "ok" if complete == len(targets) else "partial", "instruments": len(targets), "complete": complete,
            "failures": failures[:20], "irregular": irregular, "rows_added": rows - before, "rows": rows, "mark_hours": mark_hours,
            "stored_instruments": stored, "first": iso(first), "last": iso(last)}


def load_funding(archive_db: str | Path) -> dict[int, dict[int, float]]:
    """``{instrument_id: {hour_ts: rate paid by longs, as a fraction}}``; empty when nothing is stored."""
    path = Path(archive_db)
    if not path.is_file():
        return {}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = conn.execute("SELECT instrument_id, hour_ts, funding_rate FROM perps_hourly_funding").fetchall()
    except sqlite3.OperationalError:
        return {}
    finally:
        conn.close()
    out: dict[int, dict[int, float]] = {}
    for instrument_id, hour_ts, rate in rows:
        out.setdefault(instrument_id, {})[hour_ts] = float(rate)
    return out


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps hourly funding backfill (public settlements since launch, research data)"]
    if "rows" not in digest:
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- {digest['status']}: {digest['rows']} hourly settlements for {digest['stored_instruments']} instruments, "
                 f"{digest['first']} .. {digest['last']}; added now: {digest['rows_added']}, off the hour: {digest['irregular']}")
    lines.append(f"- complete: {digest['complete']}/{digest['instruments']} instruments; hours with a stored mark: {digest['mark_hours']}")
    lines.extend(f"  - {failure}" for failure in digest["failures"])
    return lines


def run(archive_db: str | Path, *, max_seconds: float = MAX_SECONDS, first: Sequence[str] = ()) -> dict[str, Any]:
    return backfill(PerpsPublicMarketDataProvider(), archive_db, max_seconds=max_seconds, first=first)
