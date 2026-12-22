from __future__ import annotations

import contextlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import perps_carry_study as carry
import perps_funding_backfill
import perps_history_backfill

HOUR = 3600
DAY = 24 * HOUR
D0 = 20_000 * DAY  # a UTC midnight


def marks(days, price=lambda hour: 100.0):
    return {D0 + k * HOUR: price(k) for k in range(days * 24 + 1)}


def funding(days, bps=lambda hour: 1.0):
    """Hourly settlements in bps per hour (positive: longs pay), stored as fractions like the API's."""
    return {D0 + k * HOUR: bps(k) / 1e4 for k in range(days * 24 + 1)}


def held(marks_by_hour, funding_by_hour, threshold=0.25):
    days = carry.position_days(marks_by_hour, funding_by_hour, threshold)
    return {day - D0 // DAY: row for day, row in days.items()}


class PositionTests(unittest.TestCase):
    def test_the_short_is_paid_when_longs_pay_and_the_first_day_carries_the_cost(self):
        days = held(marks(6), funding(6))
        self.assertEqual(sorted(days), [2, 3, 4, 5])  # 48 settlements are needed before the first position
        self.assertEqual({row["side"] for row in days.values()}, {-1})
        self.assertEqual([round(row["funding_bps"], 6) for row in days.values()], [24.0] * 4)
        self.assertEqual([row["opened"] for row in days.values()], [True, False, False, False])
        self.assertEqual([round(carry.net_bps(row), 6) for row in days.values()], [8.0, 24.0, 24.0, 24.0])

    def test_the_long_is_paid_when_shorts_pay(self):
        days = held(marks(4), funding(4, lambda _h: -1.0))
        self.assertEqual({(row["side"], round(row["funding_bps"], 6)) for row in days.values()}, {(1, 24.0)})

    def test_a_price_rise_costs_the_short_and_pays_the_long(self):
        rising = marks(4, lambda hour: 100.0 * 1.01 ** (hour / 24))
        self.assertAlmostEqual(held(rising, funding(4))[3]["price_bps"], -100.0)
        self.assertAlmostEqual(held(rising, funding(4, lambda _h: -1.0))[3]["price_bps"], 100.0)

    def test_no_position_below_the_threshold_and_one_exactly_at_it(self):
        self.assertEqual(held(marks(5), funding(5, lambda _h: 0.24)), {})
        self.assertEqual(len(held(marks(5), funding(5, lambda _h: 0.25))), 3)
        self.assertEqual(held(marks(5), funding(5, lambda _h: 0.25), threshold=0.5), {})

    def test_a_few_extreme_hours_are_not_a_signal(self):
        self.assertEqual(held(marks(5), funding(5, lambda hour: 300.0 if hour % 24 < 10 else 0.0625)), {})

    def test_the_position_uses_only_the_past_and_receives_what_is_actually_published(self):
        turned = funding(4, lambda hour: 1.0 if hour <= 72 else -1.0)  # turns against the short right after the entry
        row = held(marks(4), turned)[3]
        self.assertEqual((row["side"], round(row["funding_bps"], 6)), (-1, -24.0))

    def test_the_settlement_at_the_entry_hour_is_a_signal_and_not_income(self):
        only_entry = funding(4, lambda hour: 1.0 if hour <= 72 else 0.0)
        self.assertEqual(held(marks(4), only_entry)[3]["funding_bps"], 0.0)

    def test_the_first_position_needs_48_known_settlements(self):
        rates = funding(4)
        del rates[D0]  # 48 are left at the start of day 2
        self.assertIn(2, held(marks(4), rates))
        del rates[D0 + HOUR]
        self.assertEqual(sorted(held(marks(4), rates)), [3])

    def test_nothing_is_held_without_marks_or_without_funding(self):
        self.assertEqual((held({}, funding(4)), held(marks(4), {})), ({}, {}))

    def test_a_turn_pays_the_cost_again(self):
        days = held(marks(12), funding(12, lambda hour: 1.0 if hour <= 144 else -1.0))
        self.assertEqual([(day, row["side"]) for day, row in days.items() if row["opened"]], [(2, -1), (8, 1)])

    def test_missing_settlements_close_the_position_and_reentry_pays_again(self):
        rates = funding(8)
        for hour in (4 * 24 + 5, 4 * 24 + 6, 4 * 24 + 7):  # 21 of 24 settlements on day 4
            del rates[D0 + hour * HOUR]
        days = held(marks(8), rates)
        self.assertNotIn(4, days)
        self.assertEqual([day for day, row in days.items() if row["opened"]], [2, 5])
        rates[D0 + (4 * 24 + 5) * HOUR] = 1.0 / 1e4  # 22 of 24 are enough
        self.assertIn(4, held(marks(8), rates))

    def test_a_missing_boundary_mark_means_no_position_on_either_side(self):
        prices = marks(8)
        del prices[D0 + 5 * DAY]
        self.assertEqual(sorted(held(prices, funding(8))), [2, 3, 6, 7])


class VerdictTests(unittest.TestCase):
    def test_the_registered_rule(self):
        self.assertEqual(carry.verdict([30.0, 31.0] * 29), "insufficient")
        self.assertEqual(carry.verdict([30.0, 31.0] * 30), "candidate")
        self.assertEqual(carry.verdict([90.0, 91.0] * 36 + [-1.0] * 48), "not_supported")  # dies in the last 40%
        self.assertEqual(carry.verdict([-1.0] * 72 + [90.0] * 48), "not_supported")
        self.assertEqual(carry.verdict([10.0, -9.0] * 60), "not_supported")

    def test_the_hedged_rule_needs_ten_percent_a_year_in_both_parts(self):
        self.assertEqual(carry.hedged_verdict([5.0] * 59), "insufficient")
        self.assertEqual(carry.hedged_verdict([2.8] * 60), "worth_a_paper_model")  # 10.2% a year
        self.assertEqual(carry.hedged_verdict([2.7] * 60), "not_supported")
        self.assertEqual(carry.hedged_verdict([9.0] * 60 + [-1.0] * 40), "not_supported")

    def test_constants_match_the_registered_hypothesis(self):
        self.assertEqual(carry.THRESHOLDS_BPS_H, (0.25, 0.5))
        self.assertEqual((carry.SIGNAL_HOURS, carry.MIN_SIGNAL_HOURS, carry.MIN_SETTLEMENTS), (72, 48, 22))
        self.assertEqual((carry.COST_BPS, carry.MIN_DAYS, carry.FLAG_T, carry.FIRST_SHARE), (16.0, 60, 3.0, 0.6))
        self.assertEqual((carry.HEDGED_THRESHOLD_BPS_H, carry.HEDGED_COST_BPS, carry.HEDGED_MIN_ANNUAL_PCT, len(carry.HEDGEABLE)), (0.25, 26.0, 10.0, 39))
        registry = (Path(__file__).resolve().parents[1] / "research" / "hypotheses-registry-he.md").read_text(encoding="utf-8")
        row = next(line for line in registry.splitlines() if line.startswith("| H14 |"))
        for fact in ("0.25 ו-0.5 bps", "72 השעות", "לפחות 48", "22 מתוך 24", "16 bps", "60 ימים", "t ≥ 3", "60%", "40%", "26 bps", "39 נכסים", "לפחות 10%"):
            self.assertIn(fact, row)


class StudyTests(unittest.TestCase):
    def archive(self, instruments):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "hourly.sqlite3"
        with contextlib.closing(sqlite3.connect(path)) as conn, conn:
            conn.executescript(perps_history_backfill.SCHEMA + perps_funding_backfill.SCHEMA)
            for instrument_id, (symbol, prices, rates) in enumerate(instruments, 1):
                conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,'equity',?)", [(instrument_id, hour, symbol, str(price)) for hour, price in prices.items()])
                conn.executemany("INSERT INTO perps_hourly_funding VALUES (?,?,?)", [(instrument_id, hour, f"{rate:.10f}") for hour, rate in rates.items()])
        return path

    def test_the_portfolio_is_the_mean_position_of_each_day(self):
        flat, falling = marks(5), marks(5, lambda hour: 100.0 * 0.99 ** (hour / 24))
        digest = carry.run(self.archive([("AAA-USD", flat, funding(5)), ("BBB-USD", falling, funding(5)), ("CCC-USD", flat, funding(5, lambda _h: 0.0))]))
        cell = digest["cells"][0]
        self.assertEqual((cell["threshold_bps_h"], cell["days"], cell["positions_per_day"]), (0.25, 3, 2.0))
        self.assertAlmostEqual(cell["price_bps"]["mean"], 50.0, places=2)
        self.assertAlmostEqual(cell["funding_bps"]["mean"], 24.0, places=2)
        self.assertAlmostEqual(cell["net_bps"]["mean"], 50.0 + 24.0 - 16.0 / 3, places=2)
        self.assertEqual(cell["verdict"], "insufficient")
        self.assertEqual([row["symbol"] for row in cell["by_instrument"]], ["AAA-USD", "BBB-USD"])

    def test_the_hedged_version_counts_only_payments_to_shorts_of_listed_assets(self):
        wild = marks(70, lambda hour: 100.0 + hour)
        digest = carry.run(self.archive([("NVDA-USD", wild, funding(70)), ("H100-USD", wild, funding(70, lambda _h: 9.0)), ("AAPL-USD", wild, funding(70, lambda _h: -9.0))]))
        hedged = digest["hedged"]
        self.assertEqual(hedged["days"], 68)
        self.assertAlmostEqual(hedged["net_bps"]["mean"], 24.0 - 26.0 / 68, places=2)
        self.assertAlmostEqual(hedged["annual_pct"], (24.0 - 26.0 / 68) * 3.65, places=1)
        self.assertEqual((hedged["verdict"], [row["symbol"] for row in hedged["by_instrument"]]), ("worth_a_paper_model", ["NVDA-USD"]))

    def test_days_after_the_first_reading_are_reported_and_never_change_the_verdict(self):
        self.assertEqual(carry.SAMPLE_END_DAY * DAY, 1_797_984_000)  # 2026-12-23T00:00:00Z, the day after the rule was read
        paid_then_not = funding(80, lambda hour: 1.0 if hour <= 70 * 24 else -9.0)
        path = self.archive([("NVDA-USD", marks(80), paid_then_not)])
        with mock.patch.object(carry, "SAMPLE_END_DAY", D0 // DAY + 70):
            digest = carry.run(path)
        self.assertEqual([(cell["days"], cell["later"]["days"]) for cell in digest["cells"]], [(68, 10), (68, 10)])
        self.assertEqual((digest["cells"][0]["verdict"], digest["hedged"]["verdict"]), ("candidate", "worth_a_paper_model"))
        # two days on the wrong side (-216 each) until the median turns, then eight paid days and one more round trip
        self.assertAlmostEqual(digest["cells"][0]["later"]["net_bps"]["mean"], (-2 * 216 + 8 * 216 - 16) / 10, places=2)
        self.assertAlmostEqual(digest["hedged"]["later"]["net_bps"]["mean"], -216.0, places=2)
        text = "\n".join(carry.render(digest))
        self.assertIn("days after the first reading, for information only", text)
        self.assertIn(">= 0.25 bps/h: 10 days", text)

    def test_the_table_reports_the_yearly_rate_longs_paid(self):
        digest = carry.run(self.archive([("NVDA-USD", marks(40), funding(40, lambda hour: 0.5 if hour > 10 * 24 else -0.5))]))
        row = digest["instruments"][0]
        self.assertAlmostEqual(row["annual_last_30d_pct"], 43.8, places=1)
        self.assertAlmostEqual(row["annual_pct"], 21.8, delta=0.2)
        self.assertEqual(row["since"], "2024-10-04")
        fading = carry.run(self.archive([("NVDA-USD", marks(40), funding(40, lambda hour: 0.5 if 20 * 24 < hour <= 30 * 24 else 0.0))]))
        self.assertAlmostEqual(fading["instruments"][0]["annual_last_30d_pct"], 43.8 / 3, places=1)
        self.assertAlmostEqual(row["longs_paid_share"], 0.75, delta=0.01)

    def test_missing_data_and_render(self):
        self.assertEqual(carry.run("/nonexistent/x.sqlite3")["status"], "no_data")
        self.assertIn("no_data", "\n".join(carry.render(carry.run("/nonexistent/x.sqlite3"))))
        text = "\n".join(carry.render(carry.run(self.archive([("NVDA-USD", marks(70), funding(70))]))))
        for fact in ("(H14;", "NVDA-USD", ">= 0.25 bps/h", ">= 0.5 bps/h", "-> candidate", "worth_a_paper_model", "87.6%"):
            self.assertIn(fact, text)


if __name__ == "__main__":
    unittest.main()
