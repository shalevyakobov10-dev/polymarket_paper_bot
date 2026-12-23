from __future__ import annotations

import contextlib
import io
import random
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import binance_history
import crypto_factors_study as factors
import perps_factor_transfer as transfer
import perps_funding_backfill
import perps_history_backfill
from binance_history import Candle

HOUR = 3600
DAY = 24 * HOUR
END = transfer.LAST_DAY
FIRST_VENUE_DAY = END - 150


def exchanges(*, noise=0.0, coins=18, seed=1):
    """The same coins at two exchanges: a long history, and our venue since day ``FIRST_VENUE_DAY`` with prices that stray by ``noise``."""
    rng = random.Random(seed)
    history, history_rates, venue, venue_rates = {}, {}, {}, {}
    for index in range(coins):
        name = ("BTCUSDT", "ETHUSDT")[index] if index < 2 else f"C{index:02d}USDT"
        level, history[name] = 100.0, {}
        rate = (index - 8) * 1e-4  # a day
        for day in range(END - 420, END + 6):
            opened, level = level, level * (1 + rng.gauss(0.0004 * (index - 8), 0.03))
            history[name][day] = Candle(level, (opened + level) / 2, 1e6)
        stray = lambda value: value * (1 + rng.gauss(0, noise)) if noise else value  # noqa: E731
        venue[name] = {day: Candle(stray(candle.close), stray(candle.vwap), 1.0) for day, candle in history[name].items() if day >= FIRST_VENUE_DAY}
        history_rates[name] = [(day * DAY + hour * HOUR, rate / 3) for day in history[name] for hour in (0, 8, 16)]
        venue_rates[name] = [(day * DAY + hour * HOUR, rate / 24) for day in venue[name] for hour in range(24)]
    return venue, venue_rates, history, history_rates


def weeks(values, start=END - 7 * 20):
    return {start + 7 * index: value for index, value in enumerate(values)}


class DailyTests(unittest.TestCase):
    def test_the_mark_of_midnight_closes_the_day_and_24_marks_make_its_average(self):
        marks = {END * DAY + hour * HOUR: float(100 + hour) for hour in range(0, 49)}
        self.assertEqual(transfer.daily(marks), {END: Candle(124.0, 112.5, 1.0), END + 1: Candle(148.0, 136.5, 1.0)})

    def test_a_day_with_too_few_marks_is_left_out(self):
        marks = {END * DAY + hour * HOUR: 100.0 for hour in range(1, 25)}
        for hour in range(3, 3 + 24 - transfer.MIN_HOURS):
            del marks[END * DAY + hour * HOUR]
        self.assertEqual(list(transfer.daily(marks)), [END])
        del marks[END * DAY + 20 * HOUR]
        self.assertEqual(transfer.daily(marks), {})


class VenueTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "hourly.sqlite3"
        contracts = {1: ("BTC-USD", "crypto"), 2: ("KPEPE-USD", "crypto"), 3: ("LIT-USD", "crypto"), 4: ("PUMP-USD", "crypto"), 5: ("TSLA-USD", "equity"),
                     6: ("PRL-USD", "crypto"), 7: ("PONS-USD", "crypto"), 8: ("CASHCAT-USD", "crypto")}
        with contextlib.closing(sqlite3.connect(self.path)) as conn, conn:
            conn.executescript(perps_history_backfill.SCHEMA + perps_funding_backfill.SCHEMA)
            for number, (symbol, category) in contracts.items():
                conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,?,?)", [(number, END * DAY + hour * HOUR, symbol, category, str(number)) for hour in range(1, 25)])
                conn.execute("INSERT INTO perps_hourly_funding VALUES (?,?,?)", (number, END * DAY + HOUR, "0.0001"))

    def test_crypto_contracts_that_are_cheap_enough_under_the_names_of_the_archive(self):
        prices, rates = transfer.load_venue(self.path)
        self.assertEqual(sorted(prices), ["1000PEPEUSDT", "BTCUSDT", "LITUSDT#2", "PUMPUSDT#2"])
        self.assertEqual(prices["1000PEPEUSDT"], {END: Candle(2.0, 2.0, 1.0)})
        self.assertEqual(rates["LITUSDT#2"], [(END * DAY + HOUR, 0.0001)])

    def test_nothing_stored(self):
        self.assertEqual(transfer.load_venue(self.path.with_name("missing.sqlite3")), ({}, {}))


class SharedTests(unittest.TestCase):
    def test_only_days_that_both_exchanges_have_up_to_the_end_of_the_sample(self):
        venue, _, history, _ = exchanges()
        del history["C05USDT"][END - 40]
        venue["ONLYHEREUSDT"] = dict(venue["C05USDT"])
        prices = transfer.shared(venue, history)
        self.assertNotIn("ONLYHEREUSDT", prices)
        self.assertNotIn(END - 40, prices["C05USDT"])
        self.assertEqual({max(series) for series in prices.values()}, {END})
        self.assertEqual(prices["C06USDT"][END - 40], venue["C06USDT"][END - 40])


class WeightsTests(unittest.TestCase):
    def setUp(self):
        self.venue, self.venue_rates, self.history, self.history_rates = exchanges(noise=0.002)

    def weights(self):
        return transfer.positions(transfer.shared(self.venue, self.history), self.venue_rates, self.history)

    def test_from_the_first_monday_with_enough_coins_to_the_week_that_ends_with_the_sample(self):
        chosen = self.weights()
        self.assertEqual(set(chosen), {"trend", "momentum", "carry"})
        self.assertEqual(sorted(chosen["momentum"]), sorted(chosen["carry"]))
        first, last = min(chosen["momentum"]), max(chosen["momentum"])
        self.assertTrue(FIRST_VENUE_DAY + 30 <= first < FIRST_VENUE_DAY + 37)
        self.assertEqual(datetime.fromtimestamp(last * DAY, timezone.utc).date().isoformat(), "2026-11-23")
        self.assertEqual(sorted(chosen["trend"]), list(range(first, last + 7)))

    def test_momentum_and_carry_read_our_venue_and_not_the_other_exchange(self):
        before = self.weights()
        day = max(before["momentum"])
        for name in ("C03USDT", "C16USDT"):
            self.history[name][day - 15] = self.history[name][day - 15]._replace(close=1.0)
            self.history_rates[name] = [(when, 1.0) for when, _ in self.history_rates[name]]
        after = self.weights()
        self.assertEqual((after["momentum"], after["carry"]), (before["momentum"], before["carry"]))
        self.venue["C03USDT"][day - 15] = self.venue["C03USDT"][day - 15]._replace(close=1.0)  # so it rose a hundredfold here
        self.venue_rates["C16USDT"] = [(when, -1.0) for when, _ in self.venue_rates["C16USDT"]]
        after = self.weights()
        self.assertEqual((after["momentum"][day]["C03USDT"], after["carry"][day]["C16USDT"]), (0.5 / 6, 0.5 / 6))

    def test_the_trend_reads_the_long_history(self):
        before = self.weights()["trend"]
        long = factors.trend_targets(self.history)
        self.assertEqual(before, {day: long[day] for day in before})
        for name in factors.TREND_COINS:
            self.venue[name] = {day: candle._replace(close=candle.close * (1 + day - END)) for day, candle in self.venue[name].items()}
        self.assertEqual(self.weights()["trend"], before)

    def test_all_three_begin_in_the_first_week_that_has_them_all(self):
        start = min(self.weights()["momentum"])
        self.venue_rates = {name: [row for row in rows if row[0] >= (start + 9) * DAY] for name, rows in self.venue_rates.items()}
        self.assertEqual({name: min(days) for name, days in self.weights().items()}, {"trend": start + 14, "momentum": start + 14, "carry": start + 14})

    def test_too_few_coins(self):
        keep = sorted(self.venue)[:factors.MIN_COINS - 1]
        self.venue = {name: self.venue[name] for name in keep}
        self.assertEqual(self.weights(), {})


class VerdictTests(unittest.TestCase):
    theirs = [0.01, -0.02, 0.03, 0.0, -0.01, 0.02, 0.01, -0.03, 0.02, 0.01]

    def test_the_same_returns_pass(self):
        self.assertEqual(transfer.verdict(weeks(self.theirs), weeks(self.theirs)), "transfers")

    def test_eight_weeks_are_needed(self):
        for count, expected in ((8, "transfers"), (7, "insufficient")):
            self.assertEqual(transfer.verdict(weeks(self.theirs[:count]), weeks(self.theirs[:count])), expected)

    def test_a_shortfall_of_more_than_15_bps_a_week_fails_and_a_gain_does_not(self):
        for change, expected in ((-0.00149, "transfers"), (-0.00151, "does_not_transfer"), (0.01, "transfers")):
            self.assertEqual(transfer.verdict(weeks([value + change for value in self.theirs]), weeks(self.theirs)), expected)

    def test_weeks_that_do_not_move_together_fail(self):
        mixed = [value + wobble for value, wobble in zip(self.theirs, (0.02, -0.02) * 5)]
        self.assertEqual(transfer.verdict(weeks(mixed), weeks(self.theirs)), "does_not_transfer")

    def test_the_constants_match_the_registered_rule(self):
        row = next(line for line in Path("research/hypotheses-registry-he.md").read_text(encoding="utf-8").splitlines() if line.startswith("| H20 |"))
        for text in (f"לפחות {transfer.MIN_WEEKS} שבועות", f"לפחות {transfer.MIN_CORRELATION}", f"−{transfer.MAX_SHORTFALL_BPS:g} bps לשבוע", "30.11.2026", "ממוצע 24 המחירים השעתיים",
                     f"{factors.MIN_COINS} מטבעות", f"בעלות של {factors.COST_BPS:g} bps", *transfer.TOO_DEAR):
            self.assertIn(text, row)
        self.assertEqual(datetime.fromtimestamp(transfer.LAST_DAY * DAY, timezone.utc).date().isoformat(), "2026-11-30")


class EvaluateTests(unittest.TestCase):
    def test_equal_exchanges_transfer(self):
        digest = transfer.evaluate(*exchanges())
        self.assertEqual(digest["verdict"], "transfers")
        together = next(cell for cell in digest["cells"] if cell["name"] == "together")
        self.assertEqual(together["correlation"], 1.0)
        self.assertGreaterEqual(together["weeks"], transfer.MIN_WEEKS)
        self.assertAlmostEqual(together["difference_bps"], 0.0, places=1)
        self.assertEqual(digest["same_position"], {"momentum": 1.0, "carry": 1.0})

    def test_prices_that_go_their_own_way_do_not(self):
        digest = transfer.evaluate(*exchanges(noise=0.05))
        self.assertEqual(digest["verdict"], "does_not_transfer")
        self.assertLess(digest["same_position"]["momentum"], 0.95)

    def test_the_verdict_is_read_from_the_three_together(self):
        with mock.patch.object(transfer, "verdict", side_effect=lambda ours, theirs: (sorted(ours) == sorted(theirs), round(sum(ours.values()), 9))) as judge:
            digest = transfer.evaluate(*exchanges(noise=0.01))
        together = next(cell for cell in digest["cells"] if cell["name"] == "together")
        judge.assert_called_once()
        self.assertAlmostEqual(digest["verdict"][1] / together["weeks"] * 1e4, together["ours_bps"], places=0)

    def test_the_difference_is_made_of_price_funding_and_cost(self):
        venue, venue_rates, history, history_rates = exchanges(noise=0.01)
        venue_rates = {name: [(when, rate + (2e-6 if name < "C09" else -1e-6)) for when, rate in rows] for name, rows in venue_rates.items()}
        for cell in transfer.evaluate(venue, venue_rates, history, history_rates)["cells"]:
            self.assertAlmostEqual(cell["ours_bps"] - cell["theirs_bps"], cell["difference_bps"], delta=0.11)
            self.assertAlmostEqual(cell["price_bps"] + cell["funding_bps"] + cell["cost_bps"], cell["difference_bps"], delta=0.2)

    def test_both_exchanges_value_the_same_positions(self):
        venue, venue_rates, history, history_rates = exchanges(noise=0.01)
        prices = transfer.shared(venue, history)
        chosen = transfer.positions(prices, venue_rates, history)
        carry = next(cell for cell in transfer.evaluate(venue, venue_rates, history, history_rates)["cells"] if cell["name"] == "carry")
        for side, (where, rates) in (("ours_bps", (prices, venue_rates)), ("theirs_bps", (history, history_rates))):
            held = factors.hold(chosen["carry"], where, rates)
            self.assertAlmostEqual(carry[side], sum(row.net for row in held.values()) / len(held) * 1e4, places=0)

    def test_how_much_of_the_position_both_would_have_chosen(self):
        chosen = {1: {"A": 0.5, "B": -0.5}, 8: {"A": 0.5, "B": -0.5}, 15: {"A": 1.0}}
        self.assertEqual(transfer._same_position(chosen, {1: {"A": 0.5, "C": -0.5}, 8: {"A": -0.5, "B": 0.5}}), 0.25)

    def test_the_report_names_the_first_week(self):
        world = exchanges()
        first = min(transfer.positions(transfer.shared(world[0], world[2]), world[1], world[2])["momentum"])
        date = datetime.fromtimestamp(first * DAY, timezone.utc).date().isoformat()
        self.assertEqual({cell["since"] for cell in transfer.evaluate(*world)["cells"]}, {date})
        self.assertEqual(transfer.quality(*world)["since"], date)

    def test_nothing_to_compare(self):
        venue, venue_rates, history, history_rates = exchanges()
        few = {name: venue[name] for name in sorted(venue)[:5]}
        self.assertEqual(transfer.evaluate(few, venue_rates, history, history_rates)["verdict"], "insufficient")


class ReportTests(unittest.TestCase):
    def test_quality_shows_the_coins_and_no_result(self):
        venue, venue_rates, history, history_rates = exchanges(noise=0.001)
        del venue["C04USDT"][END - 50]
        del history["C05USDT"][END - 40]
        venue["C06USDT"] = {day: candle._replace(close=candle.close * 1.5) for day, candle in venue["C06USDT"].items()}
        venue["NOWHEREUSDT"] = dict(venue["C07USDT"])
        venue_rates["C08USDT"] = venue_rates["C08USDT"][240:]
        history_rates["C09USDT"] = [row for row in history_rates["C09USDT"] if row[0] // DAY not in (END - 20, END - 10)]
        del history_rates["C10USDT"]
        facts = transfer.quality(venue, venue_rates, history, history_rates)
        rows = {row["coin"]: row for row in facts["coins"]}
        self.assertEqual((rows["C04USDT"]["missing_here"], rows["C05USDT"]["missing_there"], rows["NOWHEREUSDT"]["days"]), (1, 1, 0))
        self.assertAlmostEqual(rows["C06USDT"]["median_gap_bps"], 5000, delta=50)
        self.assertLess(rows["C07USDT"]["median_gap_bps"], 20)
        self.assertEqual((rows["C07USDT"]["hours_without_funding"], rows["C08USDT"]["hours_without_funding"]), (0, 240))
        self.assertEqual([rows[name]["days_without_funding_there"] for name in ("C07USDT", "C09USDT", "C10USDT")], [0, 2, 151])
        self.assertGreater(facts["weeks"], 10)
        text = "\n".join(transfer.render_quality(facts))
        for word in ("C06", "NOWHERE", f"{facts['weeks']} weeks"):
            self.assertIn(word, text)
        for word in ("correlation", "transfers", "net"):
            self.assertNotIn(word, text)

    def test_the_stages(self):
        world = exchanges(noise=0.001)
        with mock.patch.object(transfer, "load_venue", return_value=world[:2]), mock.patch.object(binance_history, "load", return_value=world[2:]):
            printed = {}
            for stage in ("quality", "study"):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(transfer.main([stage, "--archive", "a", "--history", "h"]), 0)
                printed[stage] = output.getvalue()
        self.assertNotIn("correlation", printed["quality"])
        for word in ("H20", "correlation", "together", "transfers"):
            self.assertIn(word, printed["study"])

    def test_collecting_asks_for_the_funding_of_the_same_coins_at_both_exchanges(self):
        contracts = [mock.Mock(symbol=symbol, category=category) for symbol, category in (("BTC-USD", "crypto"), ("TSLA-USD", "equity"), ("LIT-USD", "crypto"), ("PRL-USD", "crypto"))]
        with mock.patch.object(perps_history_backfill, "backfill", return_value={"status": "ok", "reason": "marks"}) as marks, \
                mock.patch.object(perps_funding_backfill, "backfill", return_value={"status": "ok", "reason": "funding"}) as funding, \
                mock.patch.object(binance_history, "collect_candles", return_value={"files": 1}) as candles, \
                mock.patch.object(binance_history, "collect_funding", return_value={"files": 2}) as other_funding, \
                mock.patch.object(perps_history_backfill, "load_series", return_value=contracts), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(transfer.main(["collect", "--archive", "a", "--history", "h"]), 0)
        self.assertEqual((funding.call_args.kwargs["first"], funding.call_args.kwargs["only_first"]), (["BTC-USD", "LIT-USD"], True))
        self.assertGreaterEqual(marks.call_args.kwargs["max_seconds"], 600)
        self.assertEqual((candles.call_args.args[1], *other_funding.call_args.args[1:]), ("h", "h", ["BTCUSDT", "LITUSDT"]))
        self.assertIn("{'files': 2}", output.getvalue())

    def test_no_data(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(transfer.main(["study", "--archive", "/nonexistent/a", "--history", "/nonexistent/h"]), 0)
        self.assertIn("no_data", output.getvalue())


if __name__ == "__main__":
    unittest.main()
