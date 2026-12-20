"""Compact, long-lived hourly archive of the public Perps history (read-only on the source, research data only).

Why it exists: the full snapshot archive (30-second books, JSON levels) is kept for ``PERPS_HISTORY_RETENTION_DAYS``
(14 days) because it is large. Every study that looks at hours or days therefore sees at most two weeks, and the
hour-scale study (H11) cannot reach a useful number of 12-hour windows. This module copies, once per UTC hour and
instrument, the few numbers such studies need (mark, index, best bid/ask, open interest, funding rate) into a small
SQLite file in the data directory, which travels with the rest of the paper state and is never pruned. A year of
34 instruments is about 300 thousand rows (tens of MB).

Rules (all tested):

* The source archive is opened with ``mode=ro`` and is never written.
* For an instrument and a UTC hour boundary ``B`` the stored row is the last snapshot at or before ``B`` that is at
  most ``MAX_GAP_S`` older than ``B``. A boundary without such a snapshot (a data gap) is simply missing: nothing is
  interpolated or bridged.
* A boundary is written only after the instrument has been seen at or after it, so a half-finished hour is never frozen.
* Rows are inserted with ``INSERT OR IGNORE`` on ``(instrument_id, hour_ts)``: running twice, or re-reading an
  overlapping part of the source, never duplicates or changes a stored row.
* Invalid rows (non-finite or non-positive prices) are skipped.

It has no network, credential or order code.
"""
from __future__ import annotations

import json
import math
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from perps_structure_study import Series

HOUR = 3600
MAX_GAP_S = 180.0  # same freshness bound the studies use for a price at a boundary
OVERLAP_ROWS = 5000  # re-read this many source rows before the last processed id (idempotent, covers open boundaries)
SOURCE_TABLE = "perps_market_snapshots"

SCHEMA = """
CREATE TABLE IF NOT EXISTS perps_hourly (
    instrument_id INTEGER NOT NULL,
    hour_ts INTEGER NOT NULL,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL,
    book_timestamp_ms INTEGER NOT NULL,
    mark_price TEXT NOT NULL,
    index_price TEXT NOT NULL,
    best_bid TEXT NOT NULL,
    best_ask TEXT NOT NULL,
    open_interest TEXT NOT NULL,
    funding_rate TEXT NOT NULL,
    PRIMARY KEY (instrument_id, hour_ts)
);
CREATE TABLE IF NOT EXISTS perps_hourly_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


def _positive(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > 0 else None


def _iso(seconds: float) -> str:
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def _meta_int(conn: sqlite3.Connection, key: str) -> int:
    row = conn.execute("SELECT value FROM perps_hourly_meta WHERE key = ?", (key,)).fetchone()
    try:
        return int(row[0]) if row else 0
    except (TypeError, ValueError):
        return 0


def update(history_db: str | Path, archive_db: str | Path, *, overlap_rows: int = OVERLAP_ROWS,
           max_gap_s: float = MAX_GAP_S) -> dict[str, Any]:
    """Copy new hourly boundary rows from the source archive into ``archive_db``; returns a small digest."""
    history_path, archive_path = Path(history_db), Path(archive_db)
    source = sqlite3.connect(f"file:{history_path}?mode=ro", uri=True)
    archive = None
    try:
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        archive = sqlite3.connect(archive_path, timeout=20)
        archive.executescript(SCHEMA)
        last_id = _meta_int(archive, "last_snapshot_id")
        newest = source.execute(f"SELECT MAX(snapshot_id) FROM {SOURCE_TABLE}").fetchone()
        newest_id = int(newest[0]) if newest and newest[0] is not None else 0
        if newest_id < last_id:
            last_id = 0  # the source was replaced by a newer epoch: start over (inserts are idempotent)
        start_id = max(0, last_id - max(0, int(overlap_rows)))
        candidates: dict[tuple[int, int], tuple[float, tuple[Any, ...]]] = {}
        latest_seen: dict[int, float] = {}
        scanned = 0
        cursor = source.execute(
            "SELECT snapshot_id, instrument_id, symbol, category, book_timestamp_ms, mark_price, index_price, "
            f"best_bid, best_ask, open_interest, funding_rate FROM {SOURCE_TABLE} WHERE snapshot_id > ? "
            "ORDER BY snapshot_id", (start_id,))
        for (sid, iid, symbol, category, ts_ms, mark, index, bid, ask, oi, funding) in cursor:
            scanned += 1
            try:
                seconds = int(ts_ms) / 1000.0
                instrument = int(iid)
            except (TypeError, ValueError):
                continue
            if not all(_positive(v) is not None for v in (mark, index, bid, ask)):
                continue
            if seconds > latest_seen.get(instrument, -1.0):
                latest_seen[instrument] = seconds
            boundary = math.ceil(seconds / HOUR) * HOUR
            if boundary - seconds > max_gap_s:
                continue
            key = (instrument, int(boundary))
            if key not in candidates or seconds > candidates[key][0]:
                candidates[key] = (seconds, (instrument, int(boundary), str(symbol), str(category), int(ts_ms),
                                             str(mark), str(index), str(bid), str(ask), str(oi), str(funding)))
        rows = [row for (instrument, boundary), (_, row) in sorted(candidates.items())
                if boundary <= latest_seen.get(instrument, -1.0)]
        before = archive.execute("SELECT COUNT(*) FROM perps_hourly").fetchone()[0]
        archive.executemany("INSERT OR IGNORE INTO perps_hourly VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
        if newest_id:
            archive.execute("INSERT OR REPLACE INTO perps_hourly_meta VALUES ('last_snapshot_id', ?)", (str(newest_id),))
        archive.commit()
        after = archive.execute("SELECT COUNT(*) FROM perps_hourly").fetchone()[0]
    finally:
        source.close()
        if archive is not None:
            archive.close()
    digest = describe(archive_path)
    digest["rows_added"] = after - before
    digest["source_rows_scanned"] = scanned
    return digest


def describe(archive_db: str | Path) -> dict[str, Any]:
    """Row count, instruments and time span of the archive (read-only)."""
    path = Path(archive_db)
    if not path.is_file():
        return {"status": "missing", "rows": 0, "instruments": 0, "first": None, "last": None, "days": 0.0}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows, instruments, first, last = conn.execute(
            "SELECT COUNT(*), COUNT(DISTINCT instrument_id), MIN(hour_ts), MAX(hour_ts) FROM perps_hourly").fetchone()
    except sqlite3.DatabaseError as exc:
        return {"status": "unreadable", "reason": f"{type(exc).__name__}: {str(exc)[:120]}", "rows": 0,
                "instruments": 0, "first": None, "last": None, "days": 0.0}
    finally:
        conn.close()
    return {"status": "ok" if rows else "empty", "rows": int(rows), "instruments": int(instruments),
            "first": _iso(first) if first is not None else None, "last": _iso(last) if last is not None else None,
            "days": round((last - first) / 86400.0, 2) if rows else 0.0}


def load_series(archive_db: str | Path) -> list[Series]:
    """Read the archive (read-only) into per-instrument series for the studies; empty if it is missing or unreadable."""
    path = Path(archive_db)
    if not path.is_file():
        return []
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT instrument_id, symbol, category, book_timestamp_ms, mark_price, index_price, best_bid, best_ask "
            "FROM perps_hourly ORDER BY instrument_id, hour_ts").fetchall()
    except sqlite3.DatabaseError:
        return []
    finally:
        conn.close()
    by_id: dict[int, Series] = {}
    for iid, symbol, category, ts_ms, mark, index, bid, ask in rows:
        values = [_positive(v) for v in (mark, index, bid, ask)]
        if any(v is None for v in values):
            continue
        series = by_id.setdefault(int(iid), Series(int(iid), str(symbol), str(category)))
        seconds = int(ts_ms) / 1000.0
        if series.t and seconds <= series.t[-1]:
            continue
        series.snapshot_ids.append(len(series.t))
        series.t.append(seconds)
        series.mark.append(values[0])
        series.index.append(values[1])
        series.bid.append(values[2])
        series.ask.append(values[3])
    return [by_id[k] for k in sorted(by_id)]


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps hourly archive (compact, kept beyond the 14-day snapshot retention; read-only source)"]
    if digest.get("status") not in {"ok", "empty"}:
        lines.append(f"- {digest.get('status', 'not_available')}: {digest.get('reason', 'no archive')}")
        return lines
    lines.append(f"- rows: {digest['rows']} ({digest['instruments']} instruments), {digest['first']} .. {digest['last']} "
                 f"({digest['days']} days); added this session: {digest.get('rows_added', 0)}; "
                 f"source rows scanned: {digest.get('source_rows_scanned', 0)}")
    lines.append("- one row per instrument and UTC hour (last snapshot at most 180 s before the boundary); gaps stay gaps")
    return lines


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Copy hourly boundary rows from the Perps history into a compact archive")
    parser.add_argument("--db", required=True, help="source snapshot archive (opened read-only)")
    parser.add_argument("--archive", required=True, help="compact hourly archive to create/extend")
    args = parser.parse_args(argv)
    digest = update(args.db, args.archive)
    print(json.dumps(digest, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
