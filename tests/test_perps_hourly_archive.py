from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path

import perps_hourly_archive as archive
import perps_horizon_study as horizon

START = 1_800_000_000 - (1_800_000_000 % 86400)  # a UTC midnight


def create_history(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE perps_market_snapshots (snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT, instrument_id INTEGER, "
        "symbol TEXT, category TEXT, book_timestamp_ms INTEGER, mark_price TEXT, index_price TEXT, best_bid TEXT, "
        "best_ask TEXT, open_interest TEXT, funding_rate TEXT)")
    return conn


def add(conn: sqlite3.Connection, instrument: int, t: float, mark: float, *, index: str | None = None,
        bid: str | None = None, ask: str | None = None) -> None:
    conn.execute(
        "INSERT INTO perps_market_snapshots (instrument_id, symbol, category, book_timestamp_ms, mark_price, index_price, "
        "best_bid, best_ask, open_interest, funding_rate) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (instrument, f"S{instrument}", "crypto", int(round(t * 1000)), str(mark), index or str(mark),
         bid or str(mark - 0.01), ask or str(mark + 0.01), "1000", "0.0001"))


def fill(conn: sqlite3.Connection, instruments: list[int], start: float, end: float, price, step: float = 30.0) -> None:
    t = start
    while t <= end:
        for instrument in instruments:
            add(conn, instrument, t, price(instrument, t))
        t += step
    conn.commit()


def rows(path: Path) -> list[tuple]:
    conn = sqlite3.connect(path)
    try:
        return conn.execute("SELECT instrument_id, hour_ts, book_timestamp_ms, mark_price FROM perps_hourly "
                            "ORDER BY instrument_id, hour_ts").fetchall()
    finally:
        conn.close()


class HourlyArchiveTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.history = Path(self.tmp.name) / "history.sqlite3"
        self.archive = Path(self.tmp.name) / "hourly.sqlite3"

    def test_takes_the_last_snapshot_at_or_before_each_hour_boundary(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1, 2], START + 5.0, START + 3 * 3600 + 100, lambda i, t: 100.0 + i + (t - START) / 1000.0)
        digest = archive.update(self.history, self.archive)
        self.assertEqual(digest["status"], "ok")
        stored = rows(self.archive)
        # three boundaries (1h, 2h, 3h) for two instruments; the one at START is before the first snapshot
        self.assertEqual([(i, h) for i, h, _, _ in stored],
                         [(i, int(START + k * 3600)) for i in (1, 2) for k in (1, 2, 3)])
        for instrument, hour, ts_ms, mark in stored:
            self.assertLessEqual(ts_ms / 1000.0, hour)
            self.assertGreaterEqual(ts_ms / 1000.0, hour - 30.0)  # the last 30-s snapshot before the boundary
            self.assertAlmostEqual(float(mark), 100.0 + instrument + (ts_ms / 1000.0 - START) / 1000.0, places=6)
        self.assertEqual(digest["rows"], 6)
        self.assertEqual(digest["instruments"], 2)
        self.assertEqual(digest["rows_added"], 6)

    def test_a_snapshot_exactly_on_the_boundary_is_used(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        add(conn, 1, START + 3500, 10.0)
        add(conn, 1, START + 3600, 11.0)
        add(conn, 1, START + 3601, 12.0)
        conn.commit()
        archive.update(self.history, self.archive)
        self.assertEqual([(h, m) for _, h, _, m in rows(self.archive)], [(int(START + 3600), "11.0")])

    def test_a_data_gap_leaves_the_boundary_missing_rather_than_bridged(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        add(conn, 1, START + 3000, 10.0)  # 600 s before the boundary: too old
        add(conn, 1, START + 3700, 11.0)
        add(conn, 1, START + 7100, 12.0)  # 100 s before the 2h boundary: fine
        add(conn, 1, START + 7300, 13.0)
        conn.commit()
        archive.update(self.history, self.archive)
        self.assertEqual([(h, m) for _, h, _, m in rows(self.archive)], [(int(START + 7200), "12.0")])

    def test_a_boundary_is_not_frozen_before_the_instrument_has_been_seen_past_it(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        add(conn, 1, START + 3570, 10.0)  # 30 s before the boundary, nothing after it yet
        conn.commit()
        archive.update(self.history, self.archive)
        self.assertEqual(rows(self.archive), [])
        add(conn, 1, START + 3630, 11.0)
        conn.commit()
        archive.update(self.history, self.archive)
        self.assertEqual([(h, m) for _, h, _, m in rows(self.archive)], [(int(START + 3600), "10.0")])

    def test_running_again_is_idempotent_and_incremental_runs_add_only_new_hours(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1], START, START + 2 * 3600 + 60, lambda i, t: 100.0 + (t - START) / 100.0)
        first = archive.update(self.history, self.archive)
        before = rows(self.archive)
        again = archive.update(self.history, self.archive)
        self.assertEqual(rows(self.archive), before)
        self.assertEqual(again["rows_added"], 0)
        fill(conn, [1], START + 2 * 3600 + 90, START + 5 * 3600 + 60, lambda i, t: 100.0 + (t - START) / 100.0)
        later = archive.update(self.history, self.archive)
        self.assertEqual(later["rows_added"], 3)
        self.assertEqual(rows(self.archive)[: len(before)], before)  # stored rows never change
        self.assertEqual(later["rows"], first["rows"] + 3)

    def test_an_hour_split_across_two_runs_is_still_captured(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1], START + 10, START + 3600 - 20, lambda i, t: 50.0)  # ends 20 s before the boundary
        archive.update(self.history, self.archive)
        self.assertEqual(rows(self.archive), [])
        fill(conn, [1], START + 3600 + 10, START + 3600 + 100, lambda i, t: 60.0)
        archive.update(self.history, self.archive)
        stored = rows(self.archive)
        self.assertEqual(len(stored), 1)
        self.assertEqual(stored[0][3], "50.0")  # the last snapshot before the boundary, read from the overlap

    def test_the_source_is_never_written(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1, 2], START, START + 3 * 3600, lambda i, t: 10.0 + i)
        conn.close()
        before = hashlib.sha256(self.history.read_bytes()).hexdigest()
        archive.update(self.history, self.archive)
        self.assertEqual(hashlib.sha256(self.history.read_bytes()).hexdigest(), before)

    def test_invalid_rows_are_skipped_even_when_they_are_the_latest_before_the_boundary(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        add(conn, 1, START + 3590, 11.0)  # the only valid snapshot before the boundary
        add(conn, 1, START + 3595, 10.0, index="nan")  # not finite
        add(conn, 1, START + 3597, 10.0, bid="0")  # not positive
        add(conn, 1, START + 3598, 10.0, ask="oops")  # not a number
        add(conn, 1, START + 3599, 0.0)  # a zero mark
        add(conn, 1, START + 3700, 12.0)
        conn.commit()
        archive.update(self.history, self.archive)
        self.assertEqual([m for _, _, _, m in rows(self.archive)], ["11.0"])

    def test_the_freshness_limit_is_inclusive(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        add(conn, 1, START + 3600 - 180, 10.0)  # exactly 180 s before: accepted
        add(conn, 2, START + 3600 - 181, 10.0)  # 181 s before: too old
        add(conn, 1, START + 3700, 11.0)
        add(conn, 2, START + 3700, 11.0)
        conn.commit()
        archive.update(self.history, self.archive)
        self.assertEqual([(i, h) for i, h, _, _ in rows(self.archive)], [(1, int(START + 3600))])

    def test_an_empty_source_and_a_new_archive_directory_are_handled(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        nested = Path(self.tmp.name) / "a" / "b" / "hourly.sqlite3"
        digest = archive.update(self.history, nested)
        self.assertEqual((digest["status"], digest["rows"], digest["rows_added"]), ("empty", 0, 0))
        self.assertTrue(nested.is_file())
        self.assertIn("rows: 0", "\n".join(archive.render(digest)))

    def test_a_second_run_only_scans_the_overlap(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1, 2], START, START + 3 * 3600, lambda i, t: 10.0 + i)
        first = archive.update(self.history, self.archive, overlap_rows=0)
        second = archive.update(self.history, self.archive, overlap_rows=0)
        self.assertGreater(first["source_rows_scanned"], 0)
        self.assertEqual(second["source_rows_scanned"], 0)
        third = archive.update(self.history, self.archive, overlap_rows=50)
        self.assertEqual(third["source_rows_scanned"], 50)

    def test_a_replaced_source_with_lower_ids_is_read_from_the_start(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1], START, START + 3 * 3600 + 60, lambda i, t: 10.0)
        archive.update(self.history, self.archive)
        conn.close()
        self.history.unlink()
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1], START + 10 * 3600, START + 11 * 3600 + 60, lambda i, t: 20.0)  # a new, much shorter epoch
        digest = archive.update(self.history, self.archive)
        self.assertEqual(digest["rows"], 6)  # 4 from the old epoch (0h..3h) + 2 from the new one (10h, 11h)
        self.assertEqual(rows(self.archive)[-1][3], "20.0")

    def test_describe_and_missing_or_unreadable_archives(self) -> None:
        self.assertEqual(archive.describe(self.archive)["status"], "missing")
        self.archive.write_bytes(b"not a database")
        self.assertEqual(archive.describe(self.archive)["status"], "unreadable")
        self.assertEqual(archive.load_series(self.archive), [])
        self.assertEqual(archive.load_series(Path(self.tmp.name) / "absent.sqlite3"), [])
        self.assertIn("unreadable", "\n".join(archive.render(archive.describe(self.archive))))

    def test_render_and_main(self) -> None:
        import contextlib
        import io

        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [1, 2, 3], START, START + 2 * 3600 + 60, lambda i, t: 10.0 + i)
        conn.close()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.assertEqual(archive.main(["--db", str(self.history), "--archive", str(self.archive)]), 0)
        digest = json.loads(buffer.getvalue())
        self.assertEqual(digest["rows"], 9)  # boundaries 0h, 1h, 2h for three instruments
        text = "\n".join(archive.render(digest))
        self.assertIn("rows: 9 (3 instruments)", text)
        self.assertIn("gaps stay gaps", text)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            archive.main([])

    def test_load_series_returns_ordered_series_with_all_prices(self) -> None:
        conn = create_history(self.history)
        self.addCleanup(conn.close)
        fill(conn, [2, 1], START, START + 3 * 3600 + 60, lambda i, t: 10.0 * i + (t - START) / 10000.0)
        archive.update(self.history, self.archive)
        series = archive.load_series(self.archive)
        self.assertEqual([s.instrument_id for s in series], [1, 2])
        for s in series:
            self.assertEqual(len(s.t), 4)  # boundaries 0h..3h
            self.assertEqual(s.t, sorted(s.t))
            self.assertEqual(len(s.mark), len(s.index) + 0)
            self.assertTrue(all(b < m < a for b, m, a in zip(s.bid, s.mark, s.ask)))
            self.assertEqual(s.category, "crypto")


class StudyFromArchiveTests(unittest.TestCase):
    def test_the_hour_scale_study_gives_the_same_answer_from_the_archive_and_from_the_full_history(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            history, hourly = Path(tmp) / "history.sqlite3", Path(tmp) / "hourly.sqlite3"
            conn = create_history(history)
            self.addCleanup(conn.close)
            rng = random.Random(5)
            levels = {i: 100.0 for i in range(1, 6)}

            def price(instrument: int, t: float) -> float:
                levels[instrument] *= math.exp(rng.gauss(0.0, 0.0006))
                return levels[instrument]

            fill(conn, [1, 2, 3, 4, 5], START, START + 6 * 86400, price, step=60.0)
            conn.close()
            archive.update(history, hourly)
            full = horizon.run(history)
            compact = horizon.run(history, archive_db=hourly)
        self.assertEqual(full["source"], "snapshot_history")
        self.assertEqual(compact["source"], "hourly_archive")
        for name in ("1", "4", "12"):
            h = int(name)
            a = next(r for r in full["horizons"] if r["horizon_h"] == h)
            b = next(r for r in compact["horizons"] if r["horizon_h"] == h)
            self.assertEqual(a["windows"], b["windows"])
            for signal in ("momentum", "contrarian"):
                self.assertEqual(a["signals"][signal]["gross_bps"], b["signals"][signal]["gross_bps"])
                self.assertEqual(a["signals"][signal]["net_on_flips_9bps"], b["signals"][signal]["net_on_flips_9bps"])
        self.assertIn("source: hourly_archive", "\n".join(horizon.render(compact)))

    def test_an_empty_or_missing_archive_falls_back_to_the_snapshot_history(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            history = Path(tmp) / "history.sqlite3"
            conn = create_history(history)
            self.addCleanup(conn.close)
            fill(conn, [1, 2, 3], START, START + 86400, lambda i, t: 10.0 + (t - START) / 1e6, step=300.0)
            conn.close()
            for missing in (None, Path(tmp) / "none.sqlite3"):
                digest = horizon.run(history, archive_db=missing)
                self.assertEqual(digest["source"], "snapshot_history")
                self.assertEqual(digest["instruments"], 3)
            empty = Path(tmp) / "empty.sqlite3"
            empty_conn = sqlite3.connect(empty)
            empty_conn.executescript(archive.SCHEMA)
            empty_conn.close()
            self.assertEqual(horizon.run(history, archive_db=empty)["source"], "snapshot_history")


if __name__ == "__main__":
    unittest.main()
