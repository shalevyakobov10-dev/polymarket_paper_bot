from __future__ import annotations

import contextlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

import perps_funding_backfill as backfill
import perps_history_backfill
from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider

HOUR = 3600
T0 = 1_780_000_000 // HOUR * HOUR  # an hour boundary, in seconds


class StubApi(PerpsPublicMarketDataProvider):
    """The real provider (its parsing and completeness checks run) over a fake endpoint that cuts at 100 rows."""

    def __init__(self, rates, *, offset_ms=15, fail_ids=(), refusals=0):
        super().__init__()
        self.rates, self.offset_ms, self.fail_ids, self.refusals, self.asked = rates, offset_ms, set(fail_ids), refusals, []

    def _get_json(self, path, params=None):
        assert path == "/v1/info/funding", path
        instrument_id = params["instrument_id"]
        if self.refusals:
            self.refusals -= 1
            raise PerpsAPIError("Perps API returned HTTP 429")
        self.asked.append((instrument_id, params["start_timestamp"], params["end_timestamp"]))
        if instrument_id in self.fail_ids:
            raise PerpsAPIError("Perps API returned HTTP 503")
        rows = [{"timestamp": hour * 1000 + self.offset_ms, "funding_rate": rate} for hour, rate in sorted(self.rates.get(instrument_id, {}).items())
                if params["start_timestamp"] <= hour * 1000 + self.offset_ms <= params["end_timestamp"]]
        return {"data": rows[:100], "more": len(rows) > 100}


def hourly(count, rate="0.00001", start=T0):
    return {start + k * HOUR: rate for k in range(count)}


class FundingBackfillTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "hourly.sqlite3"

    def marks(self, first_hours):
        """One stored mark per hour from each instrument's first hour (only the first one matters to the backfill)."""
        with contextlib.closing(sqlite3.connect(self.path)) as conn, conn:
            conn.executescript(perps_history_backfill.SCHEMA)
            conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,'crypto','1')",
                             [(instrument_id, hour, f"S{instrument_id}-USD") for instrument_id, hour in first_hours.items()])

    def run_backfill(self, api, now, **kwargs):
        return backfill.backfill(api, self.path, now_s=now, sleep=kwargs.pop("sleep", lambda _s: None), **kwargs)

    def stored(self, instrument_id=1):
        return backfill.load_funding(self.path).get(instrument_id, {})

    def test_a_long_history_is_asked_in_pieces_the_api_never_cuts(self):
        self.marks({1: T0})
        api = StubApi({1: hourly(500)})
        digest = self.run_backfill(api, T0 + 499 * HOUR + 600)
        self.assertEqual(sorted(self.stored()), [T0 + k * HOUR for k in range(500)])
        self.assertEqual((digest["status"], digest["complete"], digest["rows_added"], digest["rows"]), ("ok", 1, 500, 500))
        self.assertEqual(len(api.asked), 6)

    def test_settlements_land_on_their_hour_when_the_stamp_is_milliseconds_early_or_late(self):
        for offset in (-1, 15):
            with self.subTest(offset=offset):
                self.path.unlink(missing_ok=True)
                self.marks({1: T0})
                self.run_backfill(StubApi({1: hourly(3, "0.0002")}, offset_ms=offset), T0 + 2 * HOUR + 600)
                self.assertEqual(self.stored(), {T0: 0.0002, T0 + HOUR: 0.0002, T0 + 2 * HOUR: 0.0002})

    def test_a_settlement_far_from_any_hour_is_counted_and_not_stored(self):
        self.marks({1: T0})
        digest = self.run_backfill(StubApi({1: hourly(2)}, offset_ms=20 * 60_000), T0 + 3 * HOUR)
        self.assertEqual((self.stored(), digest["irregular"]), ({}, 2))

    def test_a_single_new_hour_is_fetched(self):
        self.marks({1: T0})
        self.run_backfill(StubApi({1: hourly(1)}), T0 + 600)
        self.assertEqual(sorted(self.stored()), [T0])

    def test_the_hour_that_just_ended_waits_for_its_settlement(self):
        self.marks({1: T0})
        api = StubApi({1: hourly(3)})
        self.run_backfill(api, T0 + 2 * HOUR + 60)  # one minute after the hour: too early to rely on it
        self.assertEqual(sorted(self.stored()), [T0, T0 + HOUR])

    def test_the_next_day_asks_only_for_the_recent_hours_and_picks_up_a_late_settlement(self):
        self.marks({1: T0})
        rates = hourly(200)
        late = rates.pop(T0 + 197 * HOUR)
        self.run_backfill(StubApi({1: rates}), T0 + 199 * HOUR + 600)
        rates.update(hourly(230))
        rates[T0 + 197 * HOUR] = late
        api = StubApi({1: rates})
        digest = self.run_backfill(api, T0 + 229 * HOUR + 600)
        self.assertEqual(api.asked, [(1, (T0 + 194 * HOUR) * 1000 - 60_000, (T0 + 229 * HOUR) * 1000 + 60_000)])
        self.assertEqual((digest["rows_added"], len(self.stored())), (31, 230))

    def test_an_instrument_that_is_less_than_a_day_behind_is_not_asked(self):
        self.marks({1: T0})
        rates = {1: hourly(300)}
        self.run_backfill(StubApi(rates), T0 + 199 * HOUR + 600)
        api = StubApi(rates)
        digest = self.run_backfill(api, T0 + 222 * HOUR + 600)
        self.assertEqual((api.asked, digest["status"], digest["complete"]), ([], "ok", 1))
        self.run_backfill(api, T0 + 223 * HOUR + 600)
        self.assertEqual((len(api.asked), len(self.stored())), (1, 224))

    def test_the_time_budget_stops_between_requests_and_the_next_run_continues(self):
        self.marks({1: T0})
        ticks = iter([0.0, 0.0, 5.0, 999.0, 999.0, 999.0]).__next__
        rates = {1: hourly(500)}
        digest = self.run_backfill(StubApi(rates), T0 + 499 * HOUR + 600, max_seconds=10, clock=ticks)
        self.assertEqual((digest["status"], digest["complete"], digest["rows"]), ("partial", 0, 194))
        self.assertEqual(digest["failures"], [])
        digest = self.run_backfill(StubApi(rates), T0 + 499 * HOUR + 600)
        self.assertEqual((digest["status"], len(self.stored())), ("ok", 500))

    def test_the_youngest_instruments_come_first(self):
        self.marks({1: T0, 2: T0 + 90 * HOUR, 3: T0 + 50 * HOUR})
        api = StubApi({i: hourly(100) for i in (1, 2, 3)})
        self.run_backfill(api, T0 + 95 * HOUR + 600)
        self.assertEqual([instrument_id for instrument_id, _, _ in api.asked], [2, 3, 1])

    def test_contracts_a_study_is_waiting_for_come_before_the_rest(self):
        self.marks({1: T0, 2: T0 + 90 * HOUR, 3: T0 + 50 * HOUR})
        api = StubApi({i: hourly(100) for i in (1, 2, 3)})
        self.run_backfill(api, T0 + 95 * HOUR + 600, first=("S1-USD", "S3-USD", "UNKNOWN-USD"))
        self.assertEqual([instrument_id for instrument_id, _, _ in api.asked], [3, 1, 2])

    def test_a_study_can_ask_for_its_own_contracts_and_nothing_else(self):
        self.marks({1: T0, 2: T0 + 90 * HOUR, 3: T0 + 50 * HOUR})
        api = StubApi({i: hourly(100) for i in (1, 2, 3)})
        digest = self.run_backfill(api, T0 + 95 * HOUR + 600, first=("S1-USD", "S3-USD"), only_first=True)
        self.assertEqual([instrument_id for instrument_id, _, _ in api.asked], [3, 1])
        self.assertEqual((digest["status"], digest["instruments"], digest["complete"]), ("ok", 2, 2))

    def test_hours_the_api_no_longer_has_are_not_asked_again(self):
        self.marks({1: T0})
        rates = {1: hourly(10, start=T0 + 490 * HOUR)}
        self.run_backfill(StubApi(rates), T0 + 499 * HOUR + 600)
        api = StubApi(rates)
        self.run_backfill(api, T0 + 530 * HOUR + 600)
        self.assertEqual((len(api.asked), len(self.stored())), (1, 10))

    def test_one_failing_instrument_is_reported_and_the_others_are_kept(self):
        self.marks({1: T0, 2: T0})
        digest = self.run_backfill(StubApi({1: hourly(5), 2: hourly(5)}, fail_ids={1}), T0 + 4 * HOUR + 600)
        self.assertEqual((digest["status"], digest["complete"], len(self.stored(2))), ("partial", 1, 5))
        self.assertEqual(digest["failures"], ["S1-USD: PerpsAPIError: Perps API returned HTTP 503"])

    def test_rate_limiting_is_waited_out(self):
        self.marks({1: T0})
        waits = []
        digest = self.run_backfill(StubApi({1: hourly(3)}, refusals=2), T0 + 2 * HOUR + 600, sleep=waits.append)
        self.assertEqual((digest["status"], digest["rows"], [w for w in waits if w >= 1]), ("ok", 3, [5.0, 10.0]))

    def test_without_stored_marks_nothing_is_asked(self):
        api = StubApi({1: hourly(3)})
        self.assertEqual(self.run_backfill(api, T0 + 9 * HOUR)["status"], "no_marks")
        self.assertEqual(api.asked, [])
        self.assertEqual(backfill.load_funding(self.path.with_name("missing.sqlite3")), {})

    def test_render_reports_progress(self):
        self.marks({1: T0})
        text = "\n".join(backfill.render(self.run_backfill(StubApi({1: hourly(3)}), T0 + 2 * HOUR + 600)))
        self.assertIn("ok: 3 hourly settlements for 1 instruments", text)
        self.assertIn("complete: 1/1", text)
        self.assertIn("no_marks", "\n".join(backfill.render({"status": "no_marks", "reason": "x"})))


if __name__ == "__main__":
    unittest.main()
