from __future__ import annotations

import contextlib
import io
import json
import random
import sqlite3
import statistics
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import binance_history
import crypto_factors_study as factors
import perps_factor_book as book
import perps_funding_backfill
import perps_history_backfill
import perps_hourly_archive
from binance_history import Candle
from perps_market_data import PerpsPublicMarketDataProvider

HOUR = 3600
DAY = 24 * HOUR
START = book.START


def venue(*, coins=18, days=35, seed=3, half_spread_bps=2.0, flat=False):
    """Our venue from 40 days before the start: hourly marks, quotes around them and hourly funding."""
    rng = random.Random(seed)
    marks, quotes, rates = {}, {}, {}
    for index in range(coins):
        name = ("BTCUSDT", "ETHUSDT")[index] if index < 2 else f"C{index:02d}USDT"
        level = 100.0 * (index + 1)
        rate = (index - 8) * 1e-6
        marks[name], quotes[name], rates[name] = {}, {}, {}
        for hour in range((START - 40) * 24, (START + days) * 24 + 1):
            if not flat:
                level *= 1 + rng.gauss((index - 8) * 1e-5, 0.004)
            when = hour * HOUR
            marks[name][when] = level
            quotes[name][when] = (level * (1 - half_spread_bps / 1e4), level * (1 + half_spread_bps / 1e4))
            rates[name][when] = rate
    return book.Venue(marks, quotes, rates)


def history(*, days=400, step=0.0):
    """Daily closes of BTC and ETH that end where our venue's own marks take over; ``step`` is their daily drift."""
    rng = random.Random(1)
    out = {}
    for name in factors.TREND_COINS:
        level, out[name] = 100.0, {}
        for day in range(START - 28 - days, START - 28):
            level *= 1 + step + rng.gauss(0, 0.02)
            out[name][day] = level
    return out


def decided(weekly=None, trend=0.0, *, days=35):
    """Fixed decisions: ``weekly`` holds the momentum portfolio of every Monday, carry stays empty."""
    out = {}
    for day in range(START, START + days):
        out[(day, "trend")] = {name: trend / 2 for name in factors.TREND_COINS}
        if (day - START) % 7 == 0:
            out[(day, "momentum")], out[(day, "carry")] = dict(weekly or {}), {}
    return out


class CostTests(unittest.TestCase):
    def quotes(self, half_spread_bps, hours=range(1, 25), start=START - 1):
        return {start * DAY + hour * HOUR: (100 * (1 - half_spread_bps / 1e4), 100 * (1 + half_spread_bps / 1e4)) for hour in hours}

    def test_fee_and_half_the_median_spread(self):
        self.assertAlmostEqual(book.one_way_cost_bps(self.quotes(6.0), START), 10.0, places=3)

    def test_only_quotes_of_the_14_days_before_the_day(self):
        quotes = self.quotes(6.0)
        quotes.update(self.quotes(500.0, start=START))  # the day itself is not known yet
        quotes.update(self.quotes(500.0, hours=range(-60, 0), start=START - 15))  # too old
        self.assertAlmostEqual(book.one_way_cost_bps(quotes, START), 10.0, places=3)

    def test_too_few_quotes_say_nothing(self):
        self.assertIsNone(book.one_way_cost_bps(self.quotes(1.0, hours=range(1, 24)), START))
        self.assertIsNone(book.one_way_cost_bps({}, START))


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.venue, self.history = venue(), history()
        self.now = (START + 1) * DAY

    def decide(self, day=START, where=None, now=None):
        return book.decide(where or self.venue, self.history, day, now or (day + 1) * DAY)

    def test_the_same_portfolios_as_the_study(self):
        prices = {name: book.daily(by_hour) for name, by_hour in self.venue.marks.items()}
        rates = {name: sorted(by_hour.items()) for name, by_hour in self.venue.rates.items()}
        for kind in ("momentum", "carry"):
            expected = factors.targets(prices, rates, kind)
            for day in (START, START + 7, START + 14):
                self.assertEqual(self.decide(day)[kind], expected[day], (kind, day))

    def test_weekly_portfolios_are_decided_on_mondays_only(self):
        self.assertEqual(set(self.decide()), {"momentum", "carry", "trend"})
        self.assertEqual(set(self.decide(START + 1)), {"trend"})

    def test_a_coin_that_costs_more_than_10_bps_is_left_out(self):
        self.venue.quotes["C17USDT"].update({when: (bid * 0.999, ask * 1.001) for when, (bid, ask) in self.venue.quotes["C17USDT"].items()})
        del self.venue.quotes["C16USDT"]  # its cost is not known
        chosen = self.decide()
        held = set(chosen["momentum"]) | set(chosen["carry"])
        self.assertFalse(held & {"C16USDT", "C17USDT"})
        self.assertEqual(len(chosen["carry"]), 10)  # 16 coins are left: five on each side

    def test_too_few_coins_hold_nothing(self):
        for name in ("C15USDT", "C16USDT", "C17USDT"):
            del self.venue.quotes[name]
        self.assertEqual((len(self.decide()["momentum"]), len(self.decide()["carry"])), (10, 10))  # 15 coins are enough
        del self.venue.quotes["C14USDT"]
        self.assertEqual((self.decide()["momentum"], self.decide()["carry"]), ({}, {}))

    def test_the_mark_and_the_settlement_of_midnight_itself_are_known(self):
        self.venue.marks["C05USDT"][START * DAY] *= 9
        self.venue.rates["C06USDT"][START * DAY] = 0.5
        self.venue.rates["C12USDT"][START * DAY] = -0.5
        chosen = self.decide()
        self.assertGreater(chosen["momentum"]["C05USDT"], 0)
        self.assertLess(chosen["carry"]["C06USDT"], 0)
        self.assertGreater(chosen["carry"]["C12USDT"], 0)

    def test_data_that_ends_at_midnight_is_enough(self):
        known = book.Venue(*({name: {when: value for when, value in by_hour.items() if when <= START * DAY} for name, by_hour in part.items()} for part in self.venue))
        self.assertEqual(self.decide(where=known, now=START * DAY), self.decide())

    def test_the_trend_continues_the_long_history_with_our_own_closes(self):
        rising, falling = venue(flat=True), venue(flat=True)
        for where, step in ((rising, 1.01), (falling, 0.99)):
            for name in factors.TREND_COINS:
                level = self.history[name][START - 29]
                for when in where.marks[name]:
                    where.marks[name][when] = level * step ** (when / DAY - START + 28)
        self.assertEqual(self.decide(where=rising)["trend"], {"BTCUSDT": 0.5, "ETHUSDT": 0.5})
        self.assertEqual(self.decide(where=falling)["trend"], {"BTCUSDT": 0.0, "ETHUSDT": 0.0})
        for name in factors.TREND_COINS:  # up to its last day the long history is the one that counts
            for when in falling.marks[name]:
                if when <= (START - 28) * DAY:
                    falling.marks[name][when] = 1.0
        self.assertEqual(self.decide(where=falling)["trend"], {"BTCUSDT": 0.0, "ETHUSDT": 0.0})

    def test_nothing_after_midnight_changes_a_decision(self):
        before = {day: self.decide(day) for day in (START, START + 7, START + 9)}
        rng = random.Random(5)
        for day, decision in before.items():
            later = book.Venue(*({name: {when: value for when, value in by_hour.items() if when <= day * DAY} for name, by_hour in part.items()} for part in self.venue))
            for name in later.marks:
                for hour in range(1, 48):
                    price = rng.uniform(1, 1000)
                    later.marks[name][day * DAY + hour * HOUR], later.rates[name][day * DAY + hour * HOUR] = price, rng.uniform(-1, 1)
                    later.quotes[name][day * DAY + hour * HOUR] = (price * 0.5, price * 1.5)
            self.assertEqual(self.decide(day, where=later), decision)

    def test_it_waits_two_days_for_a_coin_whose_data_is_late(self):
        for part in (self.venue.rates, self.venue.marks):
            late = book.Venue(*({name: dict(by_hour) for name, by_hour in part_.items()} for part_ in self.venue))
            target = late.rates if part is self.venue.rates else late.marks
            target["C12USDT"] = {when: value for when, value in target["C12USDT"].items() if when <= START * DAY - 9 * HOUR}
            self.assertIsNone(self.decide(where=late, now=START * DAY + 47 * HOUR))
            chosen = self.decide(where=late, now=START * DAY + 48 * HOUR)
            self.assertNotIn("C12USDT", chosen["carry"].keys() | chosen["momentum"].keys())

    def test_the_trend_waits_for_the_close_of_the_day_before(self):
        whole = self.venue.marks["ETHUSDT"]
        for missing in (9, 1):  # a day with 23 marks is long enough for a candle, but it is not over yet
            self.venue.marks["ETHUSDT"] = {when: mark for when, mark in whole.items() if when <= (START + 1) * DAY - missing * HOUR}
            self.assertIsNone(self.decide(START + 1, now=(START + 3) * DAY - HOUR))

    def test_a_day_of_the_trend_that_never_arrives_leaves_the_weight_as_it_was(self):
        for name in factors.TREND_COINS:
            for when in self.venue.marks[name]:
                self.venue.marks[name][when] = 100 * 1.01 ** (when / DAY - START)
        gone = {when: mark for when, mark in self.venue.marks["ETHUSDT"].items() if not (START + 1) * DAY < when <= (START + 2) * DAY - HOUR}
        self.venue.marks["ETHUSDT"] = gone
        self.assertEqual(self.decide(START + 1)["trend"], {"BTCUSDT": 0.5, "ETHUSDT": 0.5})
        self.assertIsNone(self.decide(START + 2, now=(START + 4) * DAY - HOUR))
        self.assertEqual(self.decide(START + 2, now=(START + 4) * DAY)["trend"], {"BTCUSDT": 0.5, "ETHUSDT": 0.5})

    def test_a_coin_that_left_the_venue_is_not_waited_for(self):
        self.venue.marks["C12USDT"] = {when: mark for when, mark in self.venue.marks["C12USDT"].items() if when <= (START - 5) * DAY}
        self.assertIsNotNone(self.decide(now=START * DAY + HOUR))


class RecordTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "hourly.sqlite3"
        self.venue, self.history = venue(days=16), history()

    def test_every_day_is_decided_once(self):
        now = (START + 8) * DAY + HOUR
        first = book.record_decisions(self.path, self.venue, self.history, now)
        self.assertEqual((first["stored"], first["recorded"], first["changed"]), (13, 9 + 2 * 2, 0))
        stored = book.load_decisions(self.path)
        self.assertEqual({day for day, sleeve in stored if sleeve == "trend"}, set(range(START, START + 9)))
        self.assertEqual({day for day, sleeve in stored if sleeve == "carry"}, {START, START + 7})
        self.assertEqual(stored[(START, "momentum")], book.decide(self.venue, self.history, START, now)["momentum"])
        again = book.record_decisions(self.path, self.venue, self.history, now)
        self.assertEqual((again["stored"], again["recorded"]), (13, 0))

    def test_a_later_correction_of_the_data_is_counted_and_does_not_rewrite_the_decision(self):
        now = START * DAY + HOUR
        book.record_decisions(self.path, self.venue, self.history, now)
        before = book.load_decisions(self.path)
        self.venue.rates["C02USDT"] = {when: 1e-3 for when in self.venue.rates["C02USDT"]}
        digest = book.record_decisions(self.path, self.venue, self.history, now)
        self.assertEqual((digest["recorded"], digest["changed"]), (0, 1))
        self.assertEqual(book.load_decisions(self.path), before)

    def test_a_decision_to_hold_nothing_is_a_decision(self):
        few = book.Venue(*({name: by_hour for name, by_hour in part.items() if name < "C05" or not name.startswith("C")} for part in self.venue))
        book.record_decisions(self.path, few, self.history, START * DAY + HOUR)
        self.assertEqual(book.load_decisions(self.path)[(START, "momentum")], {})

    def test_the_delay_is_measured(self):
        digest = book.record_decisions(self.path, self.venue, self.history, START * DAY + 5 * HOUR)
        self.assertEqual(digest["largest_delay_hours"], 5.0)

    def test_nothing_before_the_start(self):
        digest = book.record_decisions(self.path, self.venue, self.history, START * DAY - HOUR)
        self.assertEqual((digest["recorded"], book.load_decisions(self.path)), (0, {}))

    def test_no_file_yet(self):
        self.assertEqual(book.load_decisions(self.path.with_name("none.sqlite3")), {})


class EngineTests(unittest.TestCase):
    """Prices are flat at 100 for BTC, 200 for ETH, 300 for C02 and so on, unless a test moves them."""

    def setUp(self):
        self.venue = venue(flat=True, days=16)

    def run_book(self, decisions, days=16, **kwargs):
        return book.simulate(self.venue, decisions, end=START + days, **kwargs)

    def move(self, name, after, price, until=START + 99):
        """The price of ``name`` from midnight after ``after`` days on."""
        for when in self.venue.marks[name]:
            if (START + after) * DAY < when <= until * DAY:
                self.venue.marks[name][when], self.venue.quotes[name][when] = price, (price * (1 - 2e-4), price * (1 + 2e-4))

    def test_a_purchase_pays_the_average_ask_and_the_fee(self):
        for hour in range(1, 25):  # a sample whose average differs from its middle
            self.venue.quotes["C04USDT"][START * DAY + hour * HOUR] = (499.0, 502.0 if hour > 2 else 526.0)
        self.venue.rates["C04USDT"] = {}
        run = self.run_book(decided({"C04USDT": 0.5}), days=1)
        trade, = run["trades"]
        self.assertEqual((trade["coin"], trade["day"], trade["recorded"]), ("C04USDT", START, True))
        self.assertAlmostEqual(trade["units"], book.CAPITAL * 0.5 / 3 / 500)
        self.assertAlmostEqual(trade["price"], 504.0)
        self.assertAlmostEqual(trade["fee"], trade["units"] * 504 * 4e-4)
        self.assertAlmostEqual(run["days"][0]["equity"], book.CAPITAL - trade["units"] * 4 - trade["fee"])

    def test_a_sale_gets_the_average_bid(self):
        run = self.run_book(decided({"C04USDT": -0.5}), days=1)
        self.assertAlmostEqual(run["trades"][0]["price"], 500 * (1 - 2e-4))
        self.assertLess(run["trades"][0]["units"], 0)

    def test_a_day_with_fewer_than_six_quotes_is_estimated_from_the_mark(self):
        quotes = self.venue.quotes["C04USDT"]
        for hour in range(6, 25):
            del quotes[START * DAY + hour * HOUR]
        trade, = self.run_book(decided({"C04USDT": 0.5}), days=1)["trades"]
        self.assertFalse(trade["recorded"])
        self.assertAlmostEqual(trade["price"], 500 * (1 + 2e-4), places=6)
        quotes[START * DAY + 6 * HOUR] = (490.0, 512.0)
        trade, = self.run_book(decided({"C04USDT": 0.5}), days=1)["trades"]
        self.assertTrue(trade["recorded"])
        self.assertAlmostEqual(trade["price"], (5 * 500 * (1 + 2e-4) + 512) / 6)

    def test_funding_is_paid_on_the_old_position_until_noon_and_on_the_new_one_after(self):
        self.venue.rates["C04USDT"] = {START * DAY + hour * HOUR: 1e-3 for hour in range(0, 36)}
        run = self.run_book(decided({"C04USDT": 0.6}), days=2)
        units = run["trades"][0]["units"]
        self.assertAlmostEqual(run["days"][0]["funding"], units * 500 * 1e-3 * 12)
        self.assertAlmostEqual(run["days"][1]["funding"], units * 500 * 1e-3 * 11)
        short = self.run_book(decided({"C04USDT": -0.6}), days=1)
        self.assertLess(short["days"][0]["funding"], 0)  # a short is paid

    def test_equity_follows_the_marks_of_what_is_held(self):
        self.move("C04USDT", 2, 550.0)
        self.venue.rates["C04USDT"] = {}
        run = self.run_book(decided({"C04USDT": 0.6}), days=3)
        units = run["trades"][0]["units"]
        self.assertAlmostEqual(run["days"][2]["equity"] - run["days"][1]["equity"], units * 50)

    def test_a_missing_mark_leaves_the_last_one_of_the_same_day(self):
        self.move("C04USDT", 0.5, 550.0)
        self.venue.marks["C04USDT"] = {when: mark for when, mark in self.venue.marks["C04USDT"].items() if when <= START * DAY + 20 * HOUR}
        self.venue.rates["C04USDT"] = {}
        run = self.run_book(decided({"C04USDT": 0.6}), days=1)
        trade, = run["trades"]
        self.assertAlmostEqual(run["days"][0]["equity"], book.CAPITAL + trade["units"] * (550 - trade["price"]) - trade["fee"])

    def test_opposite_views_of_two_strategies_are_not_traded_twice(self):
        decisions = decided({"C04USDT": 0.3, "C05USDT": -0.3})
        for day in range(START, START + 16, 7):
            decisions[(day, "carry")] = {"C04USDT": -0.3, "C05USDT": 0.1}
        run = self.run_book(decisions, days=1)
        self.assertEqual([trade["coin"] for trade in run["trades"]], ["C05USDT"])
        self.assertAlmostEqual(run["trades"][0]["units"], -0.2 / 3 * book.CAPITAL / 600)

    def test_orders_below_the_venue_minimum_are_not_sent_but_a_position_can_always_be_closed(self):
        decisions = decided({"C04USDT": 0.5}, days=16)
        decisions[(START + 7, "momentum")] = {"C04USDT": 0.5 + 0.8 * book.MIN_ORDER_USD * 3 / book.CAPITAL}
        self.venue.rates["C04USDT"] = {}
        run = self.run_book(decisions, days=8)
        self.assertEqual([trade["day"] for trade in run["trades"]], [START])
        decisions[(START + 7, "momentum")] = {"C04USDT": 0.5 + 1.8 * book.MIN_ORDER_USD * 3 / book.CAPITAL}
        self.assertEqual([trade["day"] for trade in self.run_book(decisions, days=8)["trades"]], [START, START + 7])
        decisions = decided({"C04USDT": 1.5 * book.MIN_ORDER_USD * 3 / book.CAPITAL}, days=16)
        decisions[(START + 7, "momentum")] = {}
        self.move("C04USDT", 3, 250.0)
        run = self.run_book(decisions, days=8)
        self.assertEqual([trade["day"] for trade in run["trades"]], [START, START + 7])
        self.assertEqual(run["days"][-1]["positions"], {})

    def test_the_trend_trades_when_its_weight_changes_and_on_mondays(self):
        decisions = decided(trend=0.4)
        for day in range(START + 3, START + 16):
            decisions[(day, "trend")] = {name: 0.3 for name in factors.TREND_COINS}
        self.move("BTCUSDT", 5, 110.0)
        run = self.run_book(decisions, days=9, min_order=0.0)
        self.assertEqual([trade["day"] for trade in run["trades"] if trade["coin"] == "BTCUSDT"], [START, START + 3, START + 7])
        self.assertAlmostEqual(run["trades"][0]["units"], 0.2 / 3 * book.CAPITAL / 100)

    def test_a_week_is_sized_by_what_the_account_is_worth_at_its_start(self):
        self.move("C04USDT", 2, 1000.0)
        run = self.run_book(decided({"C04USDT": 0.6}), days=8)
        equity = run["days"][6]["equity"]
        self.assertGreater(equity, 1.15 * book.CAPITAL)
        self.assertAlmostEqual(run["days"][7]["positions"]["C04USDT"], 0.6 / 3 * equity / 1000)

    def test_a_fall_of_15_percent_closes_everything_for_good(self):
        self.move("C04USDT", 2, 75.0, until=START + 8)
        run = self.run_book(decided({"C04USDT": 0.6}), days=16)
        self.assertEqual(run["stopped_on"], START + 2)
        self.assertEqual(run["trades"][-1]["day"], START + 3)
        self.assertTrue(all(not day["positions"] for day in run["days"][3:]))
        smaller = self.run_book(decided({"C04USDT": 0.5}), days=16)
        self.assertIsNone(smaller["stopped_on"])  # 14.2%

    def test_it_stops_at_the_first_day_without_a_decision(self):
        decisions = decided({"C04USDT": 0.5})
        del decisions[(START + 4, "trend")]
        self.assertEqual([day["day"] for day in self.run_book(decisions)["days"]], list(range(START, START + 4)))

    def test_a_position_whose_marks_stop_keeps_its_last_price(self):
        self.venue.marks["C04USDT"] = {when: mark for when, mark in self.venue.marks["C04USDT"].items() if when <= (START + 2) * DAY}
        self.venue.quotes["C04USDT"] = {when: quote for when, quote in self.venue.quotes["C04USDT"].items() if when <= (START + 2) * DAY}
        self.venue.rates["C04USDT"] = {}
        decisions = decided({"C04USDT": 0.5})
        decisions[(START + 7, "momentum")] = {}
        run = self.run_book(decisions, days=9)
        self.assertAlmostEqual(run["days"][-1]["equity"], run["days"][0]["equity"])
        self.assertIn("C04USDT", run["days"][-1]["positions"])  # it cannot be sold

    def test_the_book_earns_what_the_study_computes_when_costs_are_the_same(self):
        where = venue(half_spread_bps=4.0, days=50, seed=8)  # with the fee: the 8 bps of the study
        past = history(step=-0.002)
        decisions = {(day, sleeve): weights for day in range(START, START + 50) for sleeve, weights in book.decide(where, past, day, (day + 1) * DAY).items()}
        self.assertTrue(any(decisions[(day, "trend")]["BTCUSDT"] for day in range(START, START + 50)))
        run = book.simulate(where, decisions, end=START + 50, min_order=0.0)
        earned = run["days"][48]["equity"] / book.CAPITAL - 1
        prices = {name: book.daily(by_hour) for name, by_hour in where.marks.items()}
        rates = {name: sorted(by_hour.items()) for name, by_hour in where.rates.items()}
        joined = {**prices, **{name: {**{day: Candle(close, close, 0) for day, close in past[name].items()}, **prices[name]} for name in factors.TREND_COINS}}
        weights = {day: weight for day, weight in factors.trend_targets(joined).items() if day >= START}
        held = {"trend": factors.hold_trend(weights, prices, rates),
                **{kind: factors.hold({day: chosen for day, chosen in factors.targets(prices, rates, kind).items() if day >= START}, prices, rates) for kind in ("momentum", "carry")}}
        together = factors.combine(held)["together"]
        self.assertEqual(len(together), 7)
        self.assertGreater(abs(sum(together.values())), 0.02)
        self.assertAlmostEqual(earned, sum(together.values()), delta=0.006)


class VerdictTests(unittest.TestCase):
    def run_of(self, *, weeks=8, half_spread_bps=2.0, thin=0, stopped=None, dear_from=None):
        where = venue(flat=True, days=weeks * 7 + 1, half_spread_bps=half_spread_bps)
        decisions = decided({"C04USDT": 0.5}, days=weeks * 7 + 1)
        for week in range(weeks):
            decisions[(START + 7 * week, "momentum")] = {("C04USDT", "C05USDT")[week % 2]: 0.5}
        for week in range(thin):
            for name in ("C04USDT", "C05USDT"):
                for hour in range(1, 25):
                    del where.quotes[name][(START + 7 * week) * DAY + hour * HOUR]
        if dear_from is not None:
            for name in ("C04USDT", "C05USDT"):
                for when, (bid, ask) in where.quotes[name].items():
                    if when > (START + 7 * dear_from) * DAY:
                        where.quotes[name][when] = (bid * 0.99, ask * 1.01)
        run = book.simulate(where, decisions, end=START + weeks * 7)
        if stopped:
            run["stopped_on"] = stopped
        return book.judge(run)

    def test_the_actual_cost_and_the_recorded_share_are_measured(self):
        facts = self.run_of()
        self.assertEqual((facts["weeks"], facts["recorded_share"], facts["verdict"]), (8, 1.0, "passes"))
        self.assertAlmostEqual(facts["cost_bps"], 6.0, places=2)
        # a third of half the capital is traded in the first week and twice that later; 2 bps below the assumed 8
        self.assertAlmostEqual(facts["weekly_difference_bps"], 2.0 * (0.5 / 3) * 15 / 8, places=2)

    def test_eight_full_weeks_are_needed(self):
        self.assertEqual(self.run_of(weeks=7)["verdict"], "running")

    def test_too_dear(self):
        facts = self.run_of(half_spread_bps=4.5)
        self.assertEqual((facts["verdict"], facts["failed"]), ("fails", ["cost"]))
        self.assertAlmostEqual(facts["cost_bps"], 8.5, places=2)

    def test_too_many_estimated_trades(self):
        facts = self.run_of(thin=1)  # one of 15 legs
        self.assertEqual((facts["verdict"], facts["failed"]), ("fails", ["recorded"]))
        self.assertAlmostEqual(facts["recorded_share"], 14 / 15, places=3)

    def test_worse_than_the_same_positions_at_the_mark(self):
        facts = self.run_of(half_spread_bps=40)
        self.assertEqual(facts["failed"], ["cost", "difference"])
        self.assertLess(facts["weekly_difference_bps"], -5)

    def test_a_stopped_book(self):
        self.assertEqual(self.run_of(stopped=START + 3)["verdict"], "stopped")
        self.assertEqual(self.run_of(weeks=9, stopped=START + 55)["verdict"], "stopped")

    def test_the_decision_reads_the_first_eight_weeks_and_no_later_one(self):
        self.assertEqual(self.run_of(weeks=10, dear_from=8, stopped=START + 60), self.run_of())
        self.assertEqual(self.run_of(weeks=10, dear_from=7)["verdict"], "fails")

    def test_a_book_that_never_traded_shows_nothing(self):
        for weeks, expected in ((7, "running"), (8, "insufficient")):
            run = book.simulate(venue(flat=True, days=weeks * 7 + 1), decided(days=weeks * 7 + 1), end=START + weeks * 7)
            self.assertEqual((book.judge(run)["verdict"], run["trades"]), (expected, []))

    def test_the_constants_match_the_registered_rule(self):
        row = next(line for line in Path("research/hypotheses-registry-he.md").read_text(encoding="utf-8").splitlines() if line.startswith("| H21 |"))
        for text in (f"הון של {book.CAPITAL:,.0f} דולר", f"פחות מ-{book.MIN_QUOTES} ציטוטים", f"לפחות {book.MIN_RECORDED_SHARE:.0%} מהמחזור", f"עד {book.MAX_ACTUAL_COST_BPS:g} bps מהמחזור",
                     f"בעלות של {factors.COST_BPS:g} bps", f"מ-−{book.MAX_WEEKLY_SHORTFALL_BPS:g} bps", f"ירידה של {book.STOP_FALL:.0%} מהשיא", f"אחרי {book.MIN_WEEKS} שבועות מלאים", "28.12.2026", "22.2.2027",
                     f"פקודה מתחת ל-{book.MIN_ORDER_USD:g} דולר", f"{book.SPREAD_DAYS} הימים"):
            self.assertIn(text, row)
        date = lambda day: datetime.fromtimestamp(day * DAY, timezone.utc).date().isoformat()  # noqa: E731
        self.assertEqual((date(START), date(START + 7 * book.MIN_WEEKS)), ("2026-12-28", "2027-02-22"))
        self.assertTrue(factors.is_monday(START))
        row = next(line for line in Path("research/hypotheses-registry-he.md").read_text(encoding="utf-8").splitlines() if line.startswith("| H20 |"))
        self.assertIn(f"היא עד {book.MAX_COST_BPS:g} bps", row)
        self.assertIn(f"עמלת {book.FEE_BPS:g} bps", row)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "hourly.sqlite3"

    def store(self, where):
        with contextlib.closing(sqlite3.connect(self.path)) as conn, conn:
            conn.executescript(perps_history_backfill.SCHEMA + perps_funding_backfill.SCHEMA + perps_hourly_archive.SCHEMA)
            for number, name in enumerate(sorted(where.marks), 1):
                symbol = name.replace("USDT", "-USD")
                conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,'crypto',?)", [(number, when, symbol, str(mark)) for when, mark in where.marks[name].items()])
                conn.executemany("INSERT INTO perps_hourly VALUES (?,?,?,'crypto',?,'1','1',?,?,'1','0')",
                                 [(number, when, symbol, when * 1000 - 20_000, str(bid), str(ask)) for when, (bid, ask) in where.quotes[name].items()])
                conn.executemany("INSERT INTO perps_hourly_funding VALUES (?,?,?)", [(number, when, str(rate)) for when, rate in where.rates[name].items()])
            conn.execute("INSERT INTO perps_hourly_marks VALUES (99, ?, 'TSLA-USD', 'equity', '1')", (START * DAY,))

    def test_what_was_stored_is_read(self):
        where = venue(days=2, coins=3)
        self.store(where)
        read = book.load(self.path)
        self.assertEqual(sorted(read.marks), sorted(where.marks))
        self.assertEqual(read.marks["C02USDT"], where.marks["C02USDT"])
        self.assertEqual(read.quotes["C02USDT"], where.quotes["C02USDT"])
        self.assertEqual(read.rates["C02USDT"], where.rates["C02USDT"])

    def test_the_whole_book_from_the_archive(self):
        self.store(venue(days=9))
        digest = book.run(self.path, history=history(), now=(START + 9) * DAY + HOUR)
        self.assertEqual((digest["status"], digest["days"], digest["weeks"], digest["verdict"]), ("running", 9, 1, "running"))
        self.assertEqual(digest["decisions"]["changed"], 0)
        self.assertGreater(len(digest["positions"]), 5)
        json.dumps(digest)
        last = book.simulate(book.load(self.path), book.load_decisions(self.path), end=START + 9)["days"][-1]
        marks = book.load(self.path).marks
        self.assertEqual(digest["equity"], round(last["equity"], 2))
        self.assertEqual(digest["positions"], {book.coin(name): round(units * marks[name][(START + 9) * DAY], 2) for name, units in last["positions"].items()})
        free = book.simulate(book.load(self.path), book.load_decisions(self.path), end=START + 9, min_order=0.0)
        self.assertGreater(len(free["trades"]), digest["trades"])
        self.assertEqual(digest["equity_without_minimum"], round(free["days"][-1]["equity"], 2))
        text = "\n".join(book.render(digest))
        for word in ("H21", "2026-12-28", "1 of 8", "equity", "never approval"):
            self.assertIn(word, text)

    def test_the_report_says_which_coins_could_be_chosen(self):
        where = venue(days=9, coins=20)
        where.quotes["C15USDT"] = {when: (bid * 0.99, ask * 1.01) for when, (bid, ask) in where.quotes["C15USDT"].items()}
        where.quotes["C16USDT"] = {when: quote for when, quote in where.quotes["C16USDT"].items() if when > (START + 6) * DAY + 4 * HOUR}
        where.marks["C17USDT"] = {when: mark for when, mark in where.marks["C17USDT"].items() if when > (START - 20) * DAY}
        where.rates["C18USDT"] = {when: rate for when, rate in where.rates["C18USDT"].items() if when < (START + 6) * DAY}
        self.store(where)
        digest = book.run(self.path, history=history(), now=(START + 9) * DAY + HOUR)
        self.assertEqual(digest["weekly"], [{"week": "2026-12-28", "return_pct": digest["weekly"][0]["return_pct"]}])
        self.assertEqual(digest["coins"], {"day": "2027-01-04", "eligible": 16, "too_dear": ["C15"], "cost_unknown": ["C16"], "too_young": ["C17"], "late": ["C18"]})
        text = "\n".join(book.render(digest))
        self.assertIn("2027-01-04: 16 coins could be chosen; too dear: C15; cost not known: C16; less than 30 days of prices: C17; data late: C18", text)

    def test_a_day_counts_when_its_last_hour_was_recorded(self):
        self.store(venue(days=9))
        with contextlib.closing(sqlite3.connect(self.path)) as conn, conn:
            conn.execute("DELETE FROM perps_hourly WHERE hour_ts > ?", ((START + 8) * DAY + 5 * HOUR,))
        self.assertEqual(book.run(self.path, history=history(), now=(START + 9) * DAY + HOUR)["days"], 8)

    def test_every_full_week_is_listed_also_after_the_decision(self):
        with mock.patch.object(book, "MIN_WEEKS", 1):
            self.store(venue(days=15))
            digest = book.run(self.path, history=history(), now=(START + 15) * DAY + HOUR)
        self.assertEqual((digest["weeks"], [week["week"] for week in digest["weekly"]]), (1, ["2026-12-28", "2027-01-04"]))
        days = book.simulate(book.load(self.path), book.load_decisions(self.path), end=START + 15)["days"]
        self.assertAlmostEqual(digest["weekly"][1]["return_pct"], (days[13]["equity"] / days[6]["equity"] - 1) * 100, places=2)

    def test_coins_are_called_by_their_names_at_our_venue(self):
        self.assertEqual([book.coin(name) for name in ("BTCUSDT", "1000PEPEUSDT", "LITUSDT#2", "PUMPUSDT#2")], ["BTC", "KPEPE", "LIT", "PUMP"])

    def test_before_the_start(self):
        self.store(book.Venue(*({name: {when: value for when, value in by_hour.items() if when <= START * DAY - 5 * HOUR} for name, by_hour in part.items()} for part in venue(days=1))))
        digest = book.run(self.path, history=history(), now=START * DAY - 4 * HOUR)
        self.assertEqual((digest["status"], digest["days"]), ("not_started", 0))
        self.assertIn("2026-12-28", "\n".join(book.render(digest)))

    def test_a_rehearsal_starts_earlier_and_stores_nothing(self):
        self.store(venue(days=1))
        digest = book.run(self.path, history=history(), now=START * DAY + HOUR, start=START - 7)
        self.assertEqual((digest["status"], digest["days"], digest["weeks"]), ("rehearsal", 8, 1))
        self.assertEqual(book.load_decisions(self.path), {})
        self.assertIn("rehearsal", "\n".join(book.render(digest)))

    def test_no_data(self):
        digest = book.run(self.path, history=history(), now=START * DAY)
        self.assertEqual(digest["status"], "no_data")
        self.assertIn("no_data", "\n".join(book.render(digest)))


class HistoryTests(unittest.TestCase):
    def test_the_stored_closes_reach_the_end_of_november(self):
        closes = book.load_history()
        self.assertEqual(sorted(closes), ["BTCUSDT", "ETHUSDT"])
        for name, series in closes.items():
            days = sorted(series)
            self.assertEqual(days, list(range(days[0], days[-1] + 1)), name)
            self.assertEqual(datetime.fromtimestamp(days[-1] * DAY, timezone.utc).date().isoformat(), "2026-11-30")
            self.assertGreater(len(days), 2400)
            self.assertLess(max(abs(series[day + 1] / series[day] - 1) for day in days[:-1]), 0.6)

    def test_the_text_format(self):
        closes = {"BTCUSDT": {10: 1.5, 11: 2.0}, "ETHUSDT": {10: 0.25, 11: 0.5}}
        text = book.history_text(closes)
        self.assertEqual(text.splitlines()[0], "day,BTCUSDT,ETHUSDT")
        self.assertEqual(book.parse_history(text), closes)

    def test_the_file_can_be_made_again_from_the_archive(self):
        prices = {name: {day: Candle(100000.0 + day / 3, 1.0, 1.0) for day in range(START - 60, START + 3)} for name in (*factors.TREND_COINS, "SOLUSDT")}
        with mock.patch.object(binance_history, "load", return_value=(prices, {})), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(book.main(["export", "--history", "x"]), 0)
        closes = book.parse_history(output.getvalue())
        self.assertEqual(sorted(closes), ["BTCUSDT", "ETHUSDT"])
        self.assertEqual((min(closes["BTCUSDT"]), max(closes["BTCUSDT"])), (START - 60, book.HISTORY_END))
        self.assertAlmostEqual(closes["ETHUSDT"][START - 60] / prices["ETHUSDT"][START - 60].close, 1, places=5)

    def test_the_limits_of_the_contracts_are_read_from_the_venue(self):
        rows = [{"symbol": "BTC-USD", "category": "crypto", "min_notional": "1", "quantity_decimals": 5}, {"symbol": "PEPE-USD", "category": "crypto", "min_notional": "5", "quantity_decimals": 0},
                {"symbol": "TSLA-USD", "category": "equity", "min_notional": "9", "quantity_decimals": 2}]
        with mock.patch.object(PerpsPublicMarketDataProvider, "_get_json", return_value=rows), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(book.main(["limits"]), 0)
        text = output.getvalue()
        self.assertIn("BTC-USD: at least 1 dollars, 5 decimals", text)
        self.assertIn("PEPE-USD: at least 5 dollars, 0 decimals", text)
        self.assertNotIn("TSLA", text)
        self.assertIn("largest minimum: 5", text)


if __name__ == "__main__":
    unittest.main()
