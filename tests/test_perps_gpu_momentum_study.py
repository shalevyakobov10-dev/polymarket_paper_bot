from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

import perps_gpu_momentum_study as gpu
import perps_hourly_archive

HOUR = 3600
START = gpu.FORWARD_START_TS
IDS = {"H100-USD": 1, "H200-USD": 2, "B200-USD": 3, "B300-USD": 4, "BTC-USD": 5}


def archive(directory, rows):
    """rows: (symbol, hour_ts, mark, bid, ask)"""
    path = Path(directory) / "hourly.sqlite3"
    with sqlite3.connect(path) as conn:
        conn.executescript(perps_hourly_archive.SCHEMA)
        for symbol, hour, mark, bid, ask in rows:
            conn.execute("INSERT INTO perps_hourly VALUES (?,?,?,'commodity',?,?,?,?,?,'1','0')",
                         (IDS[symbol], hour, symbol, hour * 1000, str(mark), str(mark), str(bid), str(ask)))
    return path


def path_rows(symbol, start_ts, marks, half_spread=0.0):
    return [(symbol, start_ts + 4 * HOUR * k, m, m - half_spread, m + half_spread) for k, m in enumerate(marks)]


class RuleTests(unittest.TestCase):
    def test_constants_match_the_registered_hypothesis(self):
        self.assertEqual(gpu.SYMBOLS, ("H100-USD", "H200-USD", "B200-USD", "B300-USD"))
        self.assertEqual((gpu.HORIZON_H, gpu.FEE_BPS, gpu.LONG_FUNDING_BPS_PER_H, gpu.FORWARD_WINDOWS, gpu.FLAG_T), (4, 5.0, 0.125, 126, 3.0))
        self.assertEqual(START, 1_797_940_800)  # 2026-12-22T12:00:00Z
        self.assertEqual(START % (4 * HOUR), 0)

    def run_rows(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            return gpu.run(archive(directory, rows))

    def test_a_long_buys_the_ask_sells_the_bid_and_pays_fees_and_funding(self):
        digest = self.run_rows(path_rows("H100-USD", START - 4 * HOUR, [100, 101, 102], half_spread=0.1))
        forward = digest["forward"]
        self.assertEqual(forward["mark_gross_bps"]["mean"], round((102 / 101 - 1) * 1e4, 3))
        self.assertEqual(forward["net_bps"]["mean"], round((101.9 / 101.1 - 1) * 1e4 - 10 - 0.5, 3))

    def test_a_short_sells_the_bid_buys_the_ask_and_pays_no_funding(self):
        digest = self.run_rows(path_rows("H100-USD", START - 4 * HOUR, [102, 101, 100], half_spread=0.1))
        self.assertEqual(digest["forward"]["net_bps"]["mean"], round((100.9 - 100.1) / 100.9 * 1e4 - 10, 3))
        self.assertLess(digest["forward"]["always_long_mark_bps"]["mean"], 0)

    def test_windows_before_the_start_are_in_sample_and_other_symbols_are_ignored(self):
        rows = path_rows("H100-USD", START - 16 * HOUR, [100, 101, 102, 103, 104, 105]) + path_rows("BTC-USD", START - 16 * HOUR, [1, 2, 3, 4, 5, 6])
        digest = self.run_rows(rows)
        # entries at -12h, -8h, -4h are in sample; the entry exactly at the start is forward
        self.assertEqual((digest["in_sample"]["windows"], digest["forward"]["windows"]), (3, 1))

    def test_a_missing_hour_removes_every_window_that_needs_it(self):
        rows = path_rows("H100-USD", START - 4 * HOUR, [100, 101, 102, 103, 104, 105])
        self.assertEqual(self.run_rows(rows)["forward"]["windows"], 4)
        self.assertEqual(self.run_rows(rows[:3] + rows[4:])["forward"]["windows"], 1)

    def test_instruments_in_one_window_count_once(self):
        rows = path_rows("H100-USD", START - 4 * HOUR, [100, 101, 102]) + path_rows("B200-USD", START - 4 * HOUR, [100, 99, 98])
        digest = self.run_rows(rows)
        self.assertEqual((digest["forward"]["windows"], digest["forward"]["instrument_windows"]), (1, 2))

    def test_verdict_waits_for_the_registered_number_of_windows_and_then_uses_only_those(self):
        good, bad = [20.0, 21.0], [-500.0]
        self.assertEqual(gpu.verdict(good * 62), "pending (124/126)")
        self.assertEqual(gpu.verdict(good * 63), "candidate")
        self.assertEqual(gpu.verdict(good * 63 + bad * 50), "candidate")  # later windows cannot change a decided test
        self.assertEqual(gpu.verdict([60.0, 61.0] * 32 + [-1.0] * 62), "not_supported")
        self.assertEqual(gpu.verdict([10.0, -9.9] * 63), "not_supported")

    def test_missing_archive_and_render(self):
        self.assertEqual(gpu.run("/nonexistent/x.sqlite3")["status"], "no_data")
        self.assertIn("no_data", "\n".join(gpu.render(gpu.run("/nonexistent/x.sqlite3"))))
        text = "\n".join(gpu.render(self.run_rows(path_rows("H100-USD", START - 4 * HOUR, [100, 101, 102]))))
        self.assertIn("verdict: pending (1/126)", text)


if __name__ == "__main__":
    unittest.main()
