from __future__ import annotations

import contextlib
import math
import random
import sqlite3
import statistics
import tempfile
import unittest
import unittest.mock
from pathlib import Path

import perps_funding_backfill
import perps_history_backfill
import perps_pairs_study as pairs

HOUR = 3600
DAY = 24 * HOUR
D0 = 20_000 * DAY  # a UTC midnight
WARM = 200  # hours of ordinary noise before anything happens


def leg_a(hours, shift=lambda hour: 0.0, noise=0.001):
    """Prices of A; B is flat at 100, so the log ratio is the noise (+-0.1%) plus ``shift(hour)``."""
    return {D0 + h * HOUR: 100.0 * math.exp((noise if h % 2 else -noise) + shift(h)) for h in range(hours)}


def flat(hours):
    return {D0 + h * HOUR: 100.0 for h in range(hours)}


def trades(a, b, funding_a=None, funding_b=None):
    result = pairs.trade_pair(a, b, funding_a or {}, funding_b or {})
    return [{**row, "entry": (row["entry"] - D0) // HOUR, "exit": (row["exit"] - D0) // HOUR} for row in result["trades"]]


class RuleTests(unittest.TestCase):
    def test_constants_match_the_registered_hypothesis(self):
        self.assertEqual((pairs.LOOKBACK_H, pairs.MIN_LOOKBACK_H, pairs.ENTRY_Z, pairs.MAX_HOLD_H, pairs.COST_BPS), (168, 150, 2.0, 72, 32.0))
        self.assertEqual((pairs.MIN_DAYS, pairs.MIN_TRADES, pairs.FLAG_T, pairs.FIRST_SHARE), (60, 20, 3.0, 0.6))
        self.assertEqual(pairs.SAMPLE_END, 1_797_984_000)  # 2026-12-23T00:00:00Z
        self.assertEqual(pairs.SAME_COMPANY, ("SKHYNIX-USD", "SKHY-USD"))
        registry = (Path(__file__).resolve().parents[1] / "research" / "hypotheses-registry-he.md").read_text(encoding="utf-8")
        row = next(line for line in registry.splitlines() if line.startswith("| H16 |"))
        for a, b in pairs.PAIRS:
            self.assertIn(f"{a.removesuffix('-USD')}/{b.removesuffix('-USD')}", row)
        self.assertEqual(len(pairs.PAIRS), 8)
        for fact in ("8 זוגות", "168 השעות", "לפחות 150", "לפחות 2", "72 שעות", "32 bps", "60 ימים", "20 עסקאות", "t ≥ 3", "60%", "40%"):
            self.assertIn(fact, row)

    def test_a_gap_that_closes_is_sold_an_hour_after_it_opens_and_bought_back_an_hour_after_it_closes(self):
        a = leg_a(WARM + 60, lambda hour: 0.05 if WARM <= hour < WARM + 10 else 0.0)
        first = trades(a, flat(WARM + 60))[0]
        self.assertEqual((first["side"], first["entry"], first["exit"]), (-1, WARM + 1, WARM + 11))
        self.assertAlmostEqual(first["gross_bps"], (1 - a[D0 + (WARM + 11) * HOUR] / a[D0 + (WARM + 1) * HOUR]) * 1e4, places=6)
        self.assertGreater(first["gross_bps"], 450)
        self.assertAlmostEqual(first["net_bps"], first["gross_bps"] - 32.0)

    def test_a_cheap_first_leg_is_bought(self):
        first = trades(leg_a(WARM + 60, lambda hour: -0.05 if WARM <= hour < WARM + 10 else 0.0), flat(WARM + 60))[0]
        self.assertEqual(first["side"], 1)
        self.assertGreater(first["gross_bps"], 450)

    def test_a_blip_of_one_hour_earns_nothing(self):
        first = trades(leg_a(WARM + 60, lambda hour: 0.05 if hour == WARM else 0.0), flat(WARM + 60))[0]
        self.assertEqual(first["entry"], WARM + 1)
        self.assertLess(abs(first["gross_bps"]), 25)

    def test_a_gap_that_stays_open_is_closed_after_72_hours_and_not_reopened(self):
        result = trades(leg_a(WARM + 160, lambda hour: 0.05 if hour >= WARM else 0.0), flat(WARM + 160))
        self.assertEqual([(row["entry"], row["exit"]) for row in result], [(WARM + 1, WARM + 73)])

    def test_a_new_position_needs_the_gap_to_have_narrowed_first(self):
        # the gap keeps widening, so z is still far above 2 when the time stop closes the position
        widening = leg_a(WARM + 100, lambda hour: 0.0 if hour < WARM else 0.05 * 1.03 ** (hour - WARM))
        ratio = {hour: math.log(price / 100.0) for hour, price in widening.items()}
        self.assertGreater(min(pairs.z_scores(ratio)[D0 + hour * HOUR] for hour in range(WARM, WARM + 100)), 2.0)
        result = pairs.trade_pair(widening, flat(WARM + 100), {}, {})
        self.assertEqual((len(result["trades"]), result["open_at_end"]), (1, False))

    def test_z_compares_an_hour_with_exactly_its_last_168_hours(self):
        rng, level, ratio = random.Random(1), 3.0, {}
        for hour in range(400):
            level += rng.gauss(0, 0.01)
            if hour not in (190, 191, 250):
                ratio[D0 + hour * HOUR] = level
        scores = pairs.z_scores(ratio)
        self.assertEqual(min(scores), D0 + 149 * HOUR)
        for hour in (149, 167, 168, 169, 260, 399):
            window = [ratio[D0 + k * HOUR] for k in range(hour - 167, hour + 1) if D0 + k * HOUR in ratio]
            self.assertAlmostEqual(scores[D0 + hour * HOUR], (window[-1] - statistics.fmean(window)) / statistics.stdev(window), places=6)

    def test_150_known_hours_are_needed(self):
        start = 149  # the shock arrives when 149 earlier hours are known, so the hour itself is the 150th
        a = leg_a(start + 40, lambda hour: 0.05 if start <= hour < start + 10 else 0.0)
        self.assertEqual(trades(a, flat(start + 40))[0]["entry"], start + 1)
        del a[D0]
        self.assertNotEqual([row["entry"] for row in trades(a, flat(start + 40))][:1], [start + 1])

    def test_the_paid_funding_of_both_legs_is_counted_while_the_position_is_open(self):
        a, b = leg_a(WARM + 60, lambda hour: 0.05 if WARM <= hour < WARM + 10 else 0.0), flat(WARM + 60)
        longs_pay_a = {hour: 2.0 / 1e4 for hour in a}
        longs_pay_b = {hour: 0.5 / 1e4 for hour in b}
        del longs_pay_b[D0 + (WARM + 5) * HOUR]
        first = trades(a, b, longs_pay_a, longs_pay_b)[0]  # short A receives 2 bps, long B pays 0.5, for ten settlements
        self.assertAlmostEqual(first["funding_bps"], 10 * 2.0 - 9 * 0.5, places=6)
        self.assertEqual(first["missing_settlements"], 1)
        self.assertAlmostEqual(first["net_bps"], first["gross_bps"] + first["funding_bps"] - 32.0)

    def test_a_missing_price_skips_the_entry_and_delays_the_exit(self):
        a, b = leg_a(WARM + 60, lambda hour: 0.05 if WARM <= hour < WARM + 10 else 0.0), flat(WARM + 60)
        late = dict(a)
        del late[D0 + (WARM + 11) * HOUR], late[D0 + (WARM + 12) * HOUR]
        self.assertEqual(trades(late, b)[0]["exit"], WARM + 13)
        no_entry = dict(b)
        del no_entry[D0 + (WARM + 1) * HOUR]
        self.assertEqual(trades(a, no_entry)[0]["entry"], WARM + 3)  # the signal at hour 201 is lost, the next one is at 202

    def test_daily_results_add_up_to_the_trades_and_midnight_belongs_to_the_day_before(self):
        # enters at hour 215 (day 8) and leaves at hour 229 (day 9); hour 216 is midnight
        a = leg_a(WARM + 80, lambda hour: 0.05 if 214 <= hour < 228 else 0.0)
        result = pairs.trade_pair(a, flat(WARM + 80), {}, {})
        by_day = {day - D0 // DAY: value for day, value in result["daily"].items() if value}
        self.assertAlmostEqual(sum(by_day.values()), sum(row["net_bps"] for row in result["trades"]), places=6)
        self.assertEqual((result["trades"][0]["entry"] - D0) // HOUR, 215)
        step = -(a[D0 + 216 * HOUR] - a[D0 + 215 * HOUR]) / a[D0 + 215 * HOUR] * 1e4
        self.assertAlmostEqual(by_day[8], step - 32.0, places=6)

    def test_an_open_position_at_the_end_is_marked_and_not_counted_as_a_trade(self):
        a = leg_a(WARM + 5, lambda hour: 0.05 if hour >= WARM else 0.0)
        result = pairs.trade_pair(a, flat(WARM + 5), {}, {})
        self.assertEqual((result["trades"], result["open_at_end"]), ([], True))
        self.assertNotEqual(sum(result["daily"].values()), 0.0)


class VerdictTests(unittest.TestCase):
    def test_the_registered_rule(self):
        good = [10.0, 11.0] * 30
        self.assertEqual(pairs.verdict(good, 20), "candidate")
        self.assertEqual(pairs.verdict(good, 19), "insufficient")
        self.assertEqual(pairs.verdict(good[:59], 40), "insufficient")
        self.assertEqual(pairs.verdict([10.0, -9.0] * 30, 40), "not_supported")
        self.assertEqual(pairs.verdict([30.0, 31.0] * 36 + [-1.0] * 48, 40), "not_supported")
        self.assertEqual(pairs.verdict([-1.0] * 72 + [30.0, 31.0] * 24, 40), "not_supported")


class StudyTests(unittest.TestCase):
    def archive(self, prices, funding=None):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "hourly.sqlite3"
        with contextlib.closing(sqlite3.connect(path)) as conn, conn:
            conn.executescript(perps_history_backfill.SCHEMA + perps_funding_backfill.SCHEMA)
            for instrument_id, (symbol, by_hour) in enumerate(prices.items(), 1):
                conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,'equity',?)", [(instrument_id, hour, symbol, repr(price)) for hour, price in by_hour.items()])
                conn.executemany("INSERT INTO perps_hourly_funding VALUES (?,?,?)", [(instrument_id, hour, str(rate)) for hour, rate in (funding or {}).get(symbol, {}).items()])
        return path

    def random_pair(self, days, pull, seed=5):
        """A common random walk; the gap between the two is pulled back by ``pull`` an hour (0: it is a random walk too)."""
        rng, common, gap, a, b = random.Random(seed), 0.0, 0.0, {}, {}
        for hour in range(days * 24):
            common += rng.gauss(0, 0.006)
            gap += -pull * gap + rng.gauss(0, 0.004)
            a[D0 + hour * HOUR], b[D0 + hour * HOUR] = 100 * math.exp(common + gap), 50 * math.exp(common)
        return a, b

    def test_a_gap_that_really_closes_is_a_candidate_and_a_random_one_is_not(self):
        a, b = self.random_pair(160, pull=0.08)
        digest = pairs.run(self.archive({"SKHYNIX-USD": a, "SKHY-USD": b}))
        self.assertEqual([cell["verdict"] for cell in digest["cells"]], ["candidate", "candidate"])
        a, b = self.random_pair(160, pull=0.0)
        digest = pairs.run(self.archive({"SKHYNIX-USD": a, "SKHY-USD": b}))
        self.assertGreater(digest["cells"][0]["trades"], 20)
        self.assertEqual([cell["verdict"] for cell in digest["cells"]], ["not_supported", "not_supported"])

    def test_the_portfolio_averages_the_pairs_that_have_data_that_day(self):
        shock = lambda hour: 0.05 if WARM <= hour < WARM + 10 else 0.0
        both = {"SKHYNIX-USD": leg_a(WARM + 60, shock), "SKHY-USD": flat(WARM + 60), "GOLD-USD": leg_a(WARM + 60), "SILVER-USD": flat(WARM + 60)}
        digest = pairs.run(self.archive(both))
        same, everything = digest["cells"]
        self.assertEqual((same["pairs"], everything["pairs"], same["trades"], everything["trades"]), (1, 2, same["trades"], same["trades"]))
        self.assertAlmostEqual(everything["net_bps"]["mean"], same["net_bps"]["mean"] / 2, places=2)
        self.assertEqual({row["pair"]: row["trades"] for row in digest["pairs"]}["GOLD/SILVER"], 0)
        self.assertEqual(digest["missing_pairs"][0], "SAMSUNG/SKHYNIX")
        text = "\n".join(pairs.render(digest))
        self.assertIn("GOLD/SILVER: no finished trades", text)
        self.assertIn("SKHYNIX/SKHY: 1 trades of", text)

    def test_later_days_are_shown_and_never_change_the_verdict(self):
        a, b = self.random_pair(200, pull=0.08)
        path = self.archive({"SKHYNIX-USD": a, "SKHY-USD": b})
        with unittest.mock.patch.object(pairs, "SAMPLE_END", D0 + 160 * DAY):
            digest = pairs.run(path)
            cut = pairs.run(self.archive({"SKHYNIX-USD": {h: p for h, p in a.items() if h <= D0 + 160 * DAY}, "SKHY-USD": b}))
        cell = digest["cells"][0]
        self.assertEqual((cell["days"] + cell["later"]["days"], cell["later"]["days"]), (len(range(6, 200)), 40))
        self.assertEqual([cell[key] for key in ("days", "net_bps", "verdict")], [cut["cells"][0][key] for key in ("days", "net_bps", "verdict")])
        self.assertIn("since then, for information only: 40 days", "\n".join(pairs.render(digest)))

    def test_missing_data_and_render(self):
        self.assertEqual(pairs.run("/nonexistent/x.sqlite3")["status"], "no_data")
        self.assertIn("no_data", "\n".join(pairs.render(pairs.run("/nonexistent/x.sqlite3"))))
        a, b = self.random_pair(160, pull=0.08)
        text = "\n".join(pairs.render(pairs.run(self.archive({"SKHYNIX-USD": a, "SKHY-USD": b}))))
        for fact in ("(H16;", "SKHYNIX/SKHY", "all 1 pairs", "-> candidate", "largest hourly move", "no data yet: SAMSUNG/SKHYNIX"):
            self.assertIn(fact, text)


if __name__ == "__main__":
    unittest.main()
