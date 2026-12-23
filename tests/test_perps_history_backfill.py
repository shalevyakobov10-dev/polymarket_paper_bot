from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

import perps_history_backfill as backfill
from perps_market_data import PerpsAPIError

HOUR = 3_600_000
T0 = 1_780_000_000_000 // HOUR * HOUR  # an hour-aligned bucket open (ms)


def inst(symbol, category, instrument_id, **extra):
    return {"instrument_id": instrument_id, "symbol": symbol, "category": category, "instrument_type": "perpetual",
            "settlement": None, **extra}


class StubApi:
    """Mark history as the real API returns it: oldest first, at most ``cap`` rows, ``more`` when it was cut."""

    def __init__(self, marks, *, cap=1000, instruments=None, fail_ids=()):
        self.marks, self.cap, self.fail_ids, self.calls = marks, cap, set(fail_ids), []
        self.instruments = instruments if instruments is not None else [inst(f"S{i}-USD", "crypto", i) for i in marks]

    def _get_json(self, path, params=None):
        if path == "/v1/info/instruments":
            return self.instruments
        assert path == "/v1/info/mark-history" and params["interval"] == "1h", (path, params)
        self.calls.append((params["instrument_id"], params["start_timestamp"]))
        if params["instrument_id"] in self.fail_ids:
            raise PerpsAPIError("Perps API returned HTTP 503")
        rows = [[stamp, price] for stamp, price in self.marks[params["instrument_id"]] if stamp >= params["start_timestamp"]]
        return {"data": rows[:self.cap], "more": len(rows) > self.cap}


def run(api, path, now_ms, **kwargs):
    return backfill.backfill(api, path, now_ms=now_ms, sleep=lambda _s: None, **kwargs)


def stored(path):
    with sqlite3.connect(path) as conn:
        return conn.execute("SELECT instrument_id, hour_ts, mark_price FROM perps_hourly_marks ORDER BY 1, 2").fetchall()


class BackfillTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "hourly.sqlite3"

    def test_a_bucket_is_stored_at_the_hour_it_closes_and_the_open_hour_is_left_out(self):
        api = StubApi({1: [(T0, "100"), (T0 + HOUR, "101"), (T0 + 2 * HOUR, "102")]})
        digest = run(api, self.path, T0 + 2 * HOUR + 5)
        self.assertEqual(stored(self.path), [(1, T0 // 1000 + 3600, "100"), (1, T0 // 1000 + 7200, "101")])
        self.assertEqual((digest["rows_added"], digest["complete"], digest["status"]), (2, 1, "ok"))

    def test_a_bucket_that_closes_exactly_now_is_complete(self):
        run(StubApi({1: [(T0, "100")]}), self.path, T0 + HOUR)
        self.assertEqual(len(stored(self.path)), 1)

    def test_truncated_pages_are_followed_to_the_end_without_repeats(self):
        marks = {1: [(T0 + k * HOUR, str(100 + k)) for k in range(7)]}
        api = StubApi(marks, cap=3)
        digest = run(api, self.path, T0 + 7 * HOUR)
        self.assertEqual([row[2] for row in stored(self.path)], [str(100 + k) for k in range(7)])
        self.assertEqual([start for _, start in api.calls][1:], [T0 + 3 * HOUR, T0 + 6 * HOUR])
        self.assertEqual(digest["rows_added"], 7)

    def test_a_second_run_continues_after_the_last_stored_hour(self):
        marks = {1: [(T0 + k * HOUR, str(100 + k)) for k in range(5)]}
        run(StubApi(marks), self.path, T0 + 3 * HOUR)
        api = StubApi(marks)
        digest = run(api, self.path, T0 + 5 * HOUR)
        self.assertEqual(api.calls, [(1, T0 + 3 * HOUR)])
        self.assertEqual((digest["rows_added"], len(stored(self.path))), (2, 5))

    def test_gaps_stay_gaps_and_bad_rows_are_skipped(self):
        marks = {1: [(T0, "100"), (T0 + HOUR, "-1"), (T0 + 2 * HOUR, "nan"), (T0 + 3 * HOUR + 5, "7"), (T0 + 4 * HOUR, "104")]}
        digest = run(StubApi(marks), self.path, T0 + 6 * HOUR)
        self.assertEqual([row[2] for row in stored(self.path)], ["100", "104"])
        self.assertEqual(digest["rows_skipped"], 3)

    def test_settled_instruments_are_included_and_dated_futures_are_not(self):
        raw = [inst("LIVE", "crypto", 1), inst("DEAD", "equity", 2, settlement={"price": "1"}), inst("FUT", "crypto", 3, instrument_type="future"),
               inst("BOOL", "crypto", True), "x"]
        api = StubApi({1: [(T0, "1")], 2: [(T0, "2")], 3: [(T0, "3")]}, instruments=raw)
        digest = run(api, self.path, T0 + HOUR)
        self.assertEqual([row[0] for row in stored(self.path)], [1, 2])
        self.assertEqual((digest["instruments"], digest["settled_instruments"]), (2, 1))

    def test_the_first_run_asks_from_two_years_back_and_counts_rows_over_all_instruments(self):
        api = StubApi({1: [(T0, "1"), (T0 + HOUR, "1")], 2: [(T0, "2")], 3: [(T0, "3")]})
        now = T0 + 2 * HOUR
        digest = run(api, self.path, now)
        self.assertEqual({start for _, start in api.calls}, {now - 730 * 24 * HOUR})
        self.assertEqual((digest["rows_added"], digest["rows"]), (4, 4))

    def test_one_failing_instrument_is_reported_and_the_others_are_kept(self):
        api = StubApi({1: [(T0, "1")], 2: [(T0, "2")]}, fail_ids={1})
        digest = run(api, self.path, T0 + HOUR)
        self.assertEqual([row[0] for row in stored(self.path)], [2])
        self.assertEqual((digest["status"], digest["complete"]), ("partial", 1))
        self.assertEqual(digest["failures"], ["S1-USD: PerpsAPIError: Perps API returned HTTP 503"])

    def test_rate_limiting_is_waited_out_and_the_same_page_is_asked_again(self):
        class Limited(StubApi):
            refusals = 2

            def _get_json(self, path, params=None):
                if params and self.refusals:
                    self.refusals -= 1
                    raise PerpsAPIError("Perps API returned HTTP 429")
                return super()._get_json(path, params)

        waits = []
        digest = backfill.backfill(Limited({1: [(T0, "1")]}), self.path, now_ms=T0 + HOUR, sleep=waits.append)
        self.assertEqual((digest["status"], digest["rows"], digest["failures"]), ("ok", 1, []))
        self.assertEqual([w for w in waits if w >= 1], [5.0, 10.0])

    def test_persistent_rate_limiting_gives_up_after_the_last_wait(self):
        class Always(StubApi):
            def _get_json(self, path, params=None):
                if params:
                    self.calls.append(params)
                    raise PerpsAPIError("Perps API returned HTTP 429")
                return super()._get_json(path, params)

        api = Always({1: [(T0, "1")]})
        digest = run(api, self.path, T0 + HOUR)
        self.assertEqual((len(api.calls), digest["status"]), (4, "partial"))

    def test_other_errors_are_not_retried(self):
        api = StubApi({1: [(T0, "1")]}, fail_ids={1})
        run(api, self.path, T0 + HOUR)
        self.assertEqual(len(api.calls), 1)

    def test_the_time_budget_stops_between_instruments_and_says_so(self):
        clock = iter([0.0, 0.0, 999.0, 999.0, 999.0]).__next__
        api = StubApi({1: [(T0, "1")], 2: [(T0, "2")]})
        digest = run(api, self.path, T0 + HOUR, max_seconds=10, clock=clock)
        self.assertEqual([row[0] for row in stored(self.path)], [1])
        self.assertEqual((digest["status"], digest["not_reached"]), ("partial", 1))

    def test_a_page_that_claims_more_but_does_not_advance_ends_the_instrument(self):
        class Stuck(StubApi):
            def _get_json(self, path, params=None):
                payload = super()._get_json(path, params)
                return payload if path.endswith("instruments") else {"data": [], "more": True}

        api = Stuck({1: [(T0, "1")]})
        digest = run(api, self.path, T0 + HOUR)
        self.assertEqual((len(api.calls), digest["status"], digest["failures"]), (1, "partial", ["S1-USD: history did not advance"]))

    def test_agreement_compares_the_backfill_with_our_own_snapshots(self):
        run(StubApi({1: [(T0, "100"), (T0 + HOUR, "200")]}), self.path, T0 + 2 * HOUR)
        import perps_hourly_archive
        with sqlite3.connect(self.path) as conn:
            conn.executescript(perps_hourly_archive.SCHEMA)
            for hour, mark in ((T0 // 1000 + 3600, "100.1"), (T0 // 1000 + 7200, "200"), (T0 // 1000 + 10800, "5")):
                conn.execute("INSERT INTO perps_hourly VALUES (1,?,'S1-USD','crypto',0,?,'1','1','1','1','0')", (hour, mark))
        facts = backfill.agreement(self.path)
        self.assertEqual(facts["n"], 2)
        self.assertAlmostEqual(facts["max_abs_diff_bps"], 10.0, places=1)
        self.assertAlmostEqual(facts["median_abs_diff_bps"], 5.0, places=1)

    def test_load_series_places_each_mark_on_its_hour_and_missing_file_is_empty(self):
        self.assertEqual(backfill.load_series(self.path), [])
        run(StubApi({2: [(T0, "2"), (T0 + HOUR, "3")]}), self.path, T0 + 2 * HOUR)
        series = backfill.load_series(self.path)
        self.assertEqual([(s.symbol, s.category, s.t, s.mark) for s in series],
                         [("S2-USD", "crypto", [T0 / 1000 + 3600, T0 / 1000 + 7200], [2.0, 3.0])])

    def test_large_moves_between_stored_hours_are_listed_largest_first(self):
        steady = [(T0 + index * HOUR, "100") for index in range(30)]
        spike = [(stamp, "100" if index != 4 else "130") for index, (stamp, _) in enumerate(steady)]
        opening = [(stamp, "1" if index < 2 else "57") for index, (stamp, _) in enumerate(steady)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "archive.sqlite3"
            digest = run(StubApi({1: steady, 2: spike, 3: opening}), path, T0 + 40 * HOUR)
            jumps = backfill.jumps(path)
        self.assertEqual(digest["jumps"], jumps)
        self.assertEqual([(row["symbol"], row["hours_since_first"], row["before"], row["after"], row["a_day_later"]) for row in jumps],
                         [("S3-USD", 2, 1.0, 57.0, 57.0), ("S2-USD", 4, 100.0, 130.0, 100.0), ("S2-USD", 5, 130.0, 100.0, 100.0)])
        text = "\n".join(backfill.render(digest))
        self.assertIn("moves of 25% or more between two stored hours: 3", text)
        self.assertIn("S3-USD", text)

    def series_of(self, values):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "archive.sqlite3"
            digest = run(StubApi({1: [(T0 + index * HOUR, str(value)) for index, value in enumerate(values)]}), path, T0 + 99 * HOUR)
            return digest, backfill.load_series(path)[0]

    def test_a_wrong_mark_between_two_that_agree_is_left_out_of_the_studies(self):
        digest, series = self.series_of([79.4, 79.624, 4576.56, 80.351, 80.2])  # SILVER on 2026-05-07 carried the price of gold for one hour
        self.assertEqual(series.mark, [79.4, 79.624, 80.351, 80.2])
        self.assertEqual([round((when - T0 / 1000) / 3600) for when in series.t], [1, 2, 4, 5])
        self.assertEqual(series.snapshot_ids, [0, 1, 2, 3])
        self.assertEqual(len(digest["jumps"]), 2, "the report still shows what the exchange published")
        self.assertIn("left out of the studies: 1", "\n".join(backfill.render(digest)))

    def test_real_moves_and_edges_stay(self):
        for values in ([100, 100, 130, 131, 130], [100, 130, 110, 111], [100, 124, 100], [130, 100, 100], [100, 100, 130]):
            self.assertEqual(self.series_of(values)[1].mark, [float(value) for value in values])

    def test_neighbours_further_than_an_hour_away_prove_nothing(self):
        marks = [(T0, "100"), (T0 + 5 * HOUR, "130"), (T0 + 6 * HOUR, "100")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "archive.sqlite3"
            run(StubApi({1: marks}), path, T0 + 99 * HOUR)
            self.assertEqual(backfill.load_series(path)[0].mark, [100.0, 130.0, 100.0])

    def test_a_long_list_of_jumps_is_cut_in_the_report_only(self):
        wild = [(T0 + index * HOUR, "100" if index % 2 else "200") for index in range(60)]
        with tempfile.TemporaryDirectory() as folder:
            digest = run(StubApi({1: wild}), Path(folder) / "archive.sqlite3", T0 + 70 * HOUR)
        self.assertEqual(len(digest["jumps"]), 59)
        shown = [line for line in backfill.render(digest) if "S1-USD" in line]
        self.assertEqual(len(shown), backfill.JUMPS_SHOWN)

    def test_a_missing_archive_has_no_jumps(self):
        self.assertEqual(backfill.jumps("/nonexistent/archive.sqlite3"), [])

    def test_render_states_span_and_agreement(self):
        text = "\n".join(backfill.render(run(StubApi({1: [(T0, "1"), (T0 + HOUR, "1")]}), self.path, T0 + 2 * HOUR)))
        self.assertIn("rows: 2 (1 instruments", text)
        self.assertIn("agreement with our own snapshots: n=0", text)


if __name__ == "__main__":
    unittest.main()
