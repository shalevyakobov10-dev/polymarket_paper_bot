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
import crypto_factors_study as study
from binance_history import Candle

DAY = 86_400
D0 = 18_263  # 2020-01-02, a Thursday
MONDAY = D0 + 4


def candles(closes, *, start=D0, money=1e6, vwap=None):
    return {start + index: Candle(close, vwap(index, close) if vwap else close, money) for index, close in enumerate(closes)}


def noon(day, hours=0):
    return day * DAY + DAY // 2 + hours * 3600


class CalendarTests(unittest.TestCase):
    def test_weeks_start_on_mondays(self):
        self.assertTrue(study.is_monday(MONDAY))
        for day in range(MONDAY, MONDAY + 30):
            self.assertEqual(study.is_monday(day), datetime.fromtimestamp(day * DAY, timezone.utc).weekday() == 0)


class TrendTests(unittest.TestCase):
    def test_the_signal_needs_a_history_and_the_top_third_of_it(self):
        rising = [float(value) for value in range(200)]
        signals = study.top_third(rising)
        self.assertEqual((signals[:179], set(signals[179:])), ([None] * 179, {True}))
        history = [float(value) for value in range(180)]
        self.assertEqual(study.top_third(history + [120.5])[-1], True)
        self.assertEqual(study.top_third(history + [119.5])[-1], False)

    def test_weights_are_the_share_of_the_last_five_signals(self):
        self.assertEqual(study.tranches({1: True, 2: False, 3: True, 4: True, 5: True, 6: False, 7: False}), {5: 0.8, 6: 0.6, 7: 0.6})

    def trend(self, last=260, funding=0.0):
        """Falls a little faster every day, so no 28-day return is in the top third; from day 215 it climbs 1% a day."""
        closes, level = [], 100.0
        for day in range(last):
            level *= 1 - 1e-6 * day if day < 215 else 1.01
            closes.append(level)
        prices = {"BTCUSDT": candles(closes, vwap=lambda _index, close: close * 1.001), "ETHUSDT": candles(closes)}
        rates = {name: [(noon(D0 + day, 4), funding) for day in range(last)] for name in prices}
        return prices, study.trend(prices, rates)

    def test_positions_open_in_fifths_a_day_after_the_signal(self):
        _, days = self.trend()
        weights = [days[D0 + index].weight for index in range(212, 232)]
        self.assertEqual(sorted(set(weights[weights.index(0.2):])), [0.2, 0.4, 0.6, 0.8, 1.0])
        self.assertEqual(weights[-1], 1.0)

    def test_a_day_earns_the_average_move_minus_funding_and_the_cost_of_the_change(self):
        prices, days = self.trend(funding=0.0002)
        day = next(index for index in sorted(days) if days[index].weight == 0.4)
        move = sum(series[day + 1].vwap / series[day].vwap - 1 for series in prices.values()) / 2
        self.assertAlmostEqual(days[day].gross, 0.4 * move)
        self.assertAlmostEqual(days[day].funding, 0.4 * 0.0002)
        self.assertAlmostEqual(days[day].cost, 0.2 * study.COST_BPS / 1e4)
        self.assertAlmostEqual(days[day].net, 0.4 * move - 0.4 * 0.0002 - 0.2 * study.COST_BPS / 1e4)

    def test_every_weight_equals_a_plain_reading_of_the_rule(self):
        rng = random.Random(7)
        closes = {name: [100.0] for name in study.TREND_COINS}
        for _ in range(299):
            for series in closes.values():
                series.append(series[-1] * (1 + rng.gauss(0.0005, 0.03)))
        index = [1.0]
        for day in range(1, 300):
            index.append(index[-1] * (1 + sum(series[day] / series[day - 1] - 1 for series in closes.values()) / 2))
        returns = {day: index[day] / index[day - 28] - 1 for day in range(28, 300)}
        long = {day: sum(returns[past] < returns[day] for past in range(28, day + 1)) * 3 >= 2 * (day - 27) for day in range(28 + 179, 300)}
        expected = {D0 + day + 1: sum(long[day - back] for back in range(5)) / 5 for day in range(28 + 179 + 4, 298)}
        held = study.trend({name: candles(series) for name, series in closes.items()}, {})
        self.assertEqual({day: row.weight for day, row in held.items()}, expected)
        self.assertGreater(len(set(expected.values())), 3)

    def test_later_prices_do_not_change_a_weight(self):
        prices, days = self.trend()
        day = D0 + 225
        cut = {name: {when: candle if when < day else candle._replace(close=1.0) for when, candle in series.items()} for name, series in prices.items()}
        self.assertEqual(study.trend(cut, {})[day].weight, days[day].weight)


class UniverseTests(unittest.TestCase):
    def test_the_largest_coins_that_traded_every_day(self):
        prices = {f"C{index:02d}USDT": candles([1.0] * 40, money=float(index)) for index in range(40)}
        prices["NEWUSDT"] = candles([1.0] * 35, start=D0 + 5, money=1e9)  # 29 days before day 34
        prices["GAPUSDT"] = {day: candle for day, candle in candles([1.0] * 40, money=1e9).items() if day != D0 + 20}
        prices["ENDUSDT"] = candles([1.0] * 34, money=1e9)
        coins = study.universe(prices, D0 + 34)
        self.assertEqual(coins, sorted(f"C{index:02d}USDT" for index in range(10, 40)))

    def test_volume_of_the_trading_day_itself_is_not_used(self):
        prices = {f"C{index:02d}USDT": candles([1.0] * 40, money=float(index)) for index in range(40)}
        prices["C00USDT"][D0 + 34] = Candle(1.0, 1.0, 1e12)
        self.assertNotIn("C00USDT", study.universe(prices, D0 + 34))


class TercileTests(unittest.TestCase):
    def test_a_third_long_a_third_short_with_gross_one(self):
        weights = study.terciles({f"C{index}": float(index) for index in range(10)})
        self.assertEqual(weights, {"C9": 0.5 / 3, "C8": 0.5 / 3, "C7": 0.5 / 3, "C0": -0.5 / 3, "C1": -0.5 / 3, "C2": -0.5 / 3})
        self.assertAlmostEqual(sum(map(abs, weights.values())), 1.0)


def market(coins=18, days=70, drift=lambda index: 0.0, seed=3, noise=0.0):
    rng = random.Random(seed)
    prices = {}
    for index in range(coins):
        level, closes = 100.0, []
        for _ in range(days):
            level *= 1 + drift(index) + (rng.gauss(0, noise) if noise else 0.0)
            closes.append(level)
        prices[f"C{index:02d}USDT"] = candles(closes)
    return prices


class FundingTests(unittest.TestCase):
    def test_a_span_includes_its_start_and_not_its_end(self):
        funding = study.Funding([(10, 1.0), (20, 2.0), (30, 4.0)])
        self.assertEqual([funding.between(*span) for span in ((10, 30), (11, 31), (0, 100), (21, 30))], [3.0, 6.0, 7.0, None])

    def test_a_week_pays_from_noon_of_its_monday_to_noon_of_the_next(self):
        prices = market()
        day = next(when for when in range(D0 + 30, D0 + 60) if study.is_monday(when))
        base = {name: [(day * DAY - DAY, 0.0)] for name in prices}
        for hours, counted in ((-4, 0.0), (4, 1.0), (7 * 24 - 4, 1.0), (7 * 24 + 4, 0.0)):
            rates = {**base, "C17USDT": sorted(base["C17USDT"] + [(noon(day, hours), 0.001)])}  # C17 is long: equal scores go by name
            self.assertAlmostEqual(study.cross_section(prices, rates, "momentum")[day].funding, counted * 0.5 / 6 * 0.001)

    def test_the_carry_signal_reads_seven_days_up_to_this_midnight(self):
        day = D0 + 40
        rates = {"AUSDT": [((day - 7) * DAY, 1.0), ((day - 7) * DAY + 1, 0.25), (day * DAY, 0.5), (day * DAY + 1, 8.0)], "BUSDT": [((day - 7) * DAY, 1.0)]}
        self.assertEqual(study.carry_scores(rates, ["AUSDT", "BUSDT", "CUSDT"], day), {"AUSDT": -0.75})


class CrossSectionTests(unittest.TestCase):
    def test_the_momentum_score_is_the_return_of_the_last_fourteen_days(self):
        prices = {"AUSDT": candles([float(100 + index) for index in range(40)])}
        self.assertEqual(study.momentum_scores(prices, ["AUSDT"], D0 + 30), {"AUSDT": 129.0 / 115.0 - 1})

    def test_exactly_enough_coins_are_enough(self):
        self.assertGreater(len(study.cross_section(market(coins=study.MIN_COINS), {}, "momentum")), 3)

    def test_the_second_week_pays_for_the_drift_of_the_first(self):
        prices = market(drift=lambda index: (index - 8.5) * 0.002)
        weeks = study.cross_section(prices, {}, "momentum")
        first = min(weeks)
        moves = {index: (1 + (index - 8.5) * 0.002) ** 7 - 1 for index in (*range(6), *range(12, 18))}
        gross = sum((0.5 if index > 8 else -0.5) / 6 * move for index, move in moves.items())
        traded = sum(abs(0.5 / 6 - 0.5 / 6 * (1 + move) / (1 + gross)) for move in moves.values())
        self.assertAlmostEqual(weeks[first].gross, gross)
        self.assertAlmostEqual(weeks[first + 7].cost, traded * study.COST_BPS / 1e4)

    def test_momentum_buys_what_rose_and_sells_what_fell(self):
        prices = market(drift=lambda index: (index - 8.5) * 0.001)
        weeks = study.cross_section(prices, {}, "momentum")
        first = min(weeks)
        self.assertTrue(study.is_monday(first))
        self.assertGreaterEqual(first, D0 + study.UNIVERSE_DAYS)
        self.assertGreater(weeks[first].gross, 0)
        self.assertAlmostEqual(weeks[first].cost, study.COST_BPS / 1e4)
        self.assertLess(weeks[first + 7].cost, 0.1 * study.COST_BPS / 1e4)  # the same coins stay: only the drift is traded

    def test_the_signal_ends_at_midnight_and_the_trade_is_at_the_next_days_average(self):
        prices = market()
        day = next(when for when in range(D0 + 30, D0 + 60) if study.is_monday(when))
        prices["C05USDT"][day - 1] = Candle(200.0, 100.0, 1e6)  # rose on Sunday: bought on Monday at Monday's average
        prices["C05USDT"][day] = Candle(100.0, 150.0, 1e6)
        prices["C05USDT"][day + 7] = Candle(100.0, 165.0, 1e6)
        week = study.cross_section(prices, {}, "momentum")[day]
        self.assertAlmostEqual(week.gross, 0.5 / 6 * 0.1)

    def test_a_coin_that_stops_trading_is_closed_at_its_last_price(self):
        prices = market(drift=lambda index: (index - 8.5) * 0.001)
        day = next(when for when in range(D0 + 30, D0 + 60) if study.is_monday(when))
        whole = study.cross_section(prices, {}, "momentum")[day].gross
        prices["C00USDT"] = {when: candle for when, candle in prices["C00USDT"].items() if when <= day + 3}
        prices["C00USDT"][day + 3] = Candle(prices["C00USDT"][day].vwap * 0.4, 1.0, 1e6)
        ended = study.cross_section(prices, {}, "momentum")[day].gross
        self.assertAlmostEqual(ended - whole, 0.5 / 6 * (0.6 - (1 - (1 - 0.0085) ** 7)))

    def test_carry_buys_low_funding_and_is_paid_by_it(self):
        prices = market()
        rates = {name: [(noon(D0 + day, hour), (int(name[1:3]) - 8.5) * 1e-5) for day in range(70) for hour in (-12, -4, 4)] for name in prices}
        weeks = study.cross_section(prices, rates, "carry")
        week = weeks[min(weeks)]
        self.assertAlmostEqual(week.gross, 0.0)
        paid = 21 * (sum(0.5 / 6 * (index - 8.5) for index in range(6)) - sum(0.5 / 6 * (index - 8.5) for index in range(12, 18))) * 1e-5
        self.assertAlmostEqual(week.funding, paid)
        self.assertLess(week.funding, 0)

    def test_a_coin_without_funding_is_not_ranked_by_it(self):
        prices = market(coins=20)
        rates = {name: [(noon(D0 + day), (int(name[1:3]) - 8.5) * 1e-5) for day in range(70)] for name in prices if name not in ("C00USDT", "C19USDT")}
        day = min(study.cross_section(prices, rates, "carry"))
        scores = study.carry_scores(rates, sorted(prices), day)
        self.assertEqual((len(scores), "C00USDT" in scores), (18, False))
        self.assertGreater(scores["C01USDT"], scores["C18USDT"])

    def test_too_few_coins_give_no_week(self):
        self.assertEqual(study.cross_section(market(coins=study.MIN_COINS - 1), {}, "momentum"), {})

    def test_the_last_week_ends_inside_the_data(self):
        prices = market(days=70)
        last = D0 + 69
        self.assertLessEqual(max(study.cross_section(prices, {}, "momentum")) + 7, last)


class RuleTests(unittest.TestCase):
    def test_the_constants_match_the_registered_rule(self):
        row = next(line for line in Path("research/hypotheses-registry-he.md").read_text(encoding="utf-8").splitlines() if line.startswith("| H18 |"))
        for text in (f"התשואה ל-{study.TREND_LOOKBACK} ימים", f"לפחות {study.TREND_MIN_HISTORY}", f"החזקה {study.TREND_HOLD} ימים בחמישיות", "בשליש העליון",
                     f"{study.UNIVERSE} המטבעות", f"ב-{study.UNIVERSE_DAYS} הימים הקודמים", f"ל-{study.MOMENTUM_LOOKBACK} ימים",
                     f"ב-{study.CARRY_LOOKBACK} הימים הקודמים", f"לפחות {study.MIN_COINS} מטבעות", f"{study.COST_BPS:g} bps על כל שינוי במשקל",
                     f"לפחות {study.MIN_WEEKS} שבועות", f"t ≥ {study.FLAG_T:g}", f"ב-{study.FIRST_SHARE:.0%} הראשונים", "ינואר 2020 עד נובמבר 2026"):
            self.assertIn(text, row)
        self.assertEqual((binance_history.FIRST_MONTH, binance_history.LAST_MONTH), ("2020-01", "2026-11"))

    def test_the_verdict(self):
        good = [0.01 + (0.01 if index % 2 else -0.01) for index in range(160)]
        self.assertEqual(study.verdict(good), "candidate")
        self.assertEqual(study.verdict(good[:study.MIN_WEEKS]), "candidate")
        self.assertEqual(study.verdict(good[:study.MIN_WEEKS - 1]), "insufficient")
        self.assertEqual(study.verdict([value - 0.0099 for value in good]), "not_supported")
        self.assertEqual(study.verdict([value + 0.05 for value in good[:96]] + [value - 0.011 for value in good[96:]]), "not_supported")

    def test_buying_and_holding_earns_the_average_move_and_pays_funding(self):
        prices = {"BTCUSDT": candles([100.0 * 1.01 ** day for day in range(21)]), "ETHUSDT": candles([50.0 * 1.03 ** day for day in range(21)])}
        rates = {"BTCUSDT": [(noon(D0 + day), 0.001) for day in range(21)], "ETHUSDT": [(noon(D0 + day), 0.003) for day in range(21)]}
        weeks = study.buy_and_hold(prices, rates)
        self.assertEqual(sorted(weeks), [MONDAY, MONDAY + 7])
        self.assertAlmostEqual(weeks[MONDAY], 7 * (0.02 - 0.002))

    def test_statistics_of_a_cell(self):
        weeks = {MONDAY + 7 * index: value for index, value in enumerate([0.01, -0.03, 0.02, 0.01])}
        facts = study.statistics_of(weeks)
        self.assertEqual((facts["weeks"], facts["annual_pct"], facts["max_drawdown_pct"]), (4, 13.0, 3.0))
        self.assertEqual(facts["by_year_pct"], {"2020": 1.0})
        self.assertEqual((facts["since"], facts["volatility_pct"], facts["sharpe"], facts["t"]), ("2020-01-06", 16.0, 0.81, 0.23))
        self.assertEqual(study.statistics_of({MONDAY: 0.1}), {"weeks": 1})


def world(*, momentum: float, days=1300, coins=24, seed=5):
    """Coins whose drift changes slowly; ``momentum`` scales how much of it there is."""
    rng = random.Random(seed)
    prices = {}
    for index in range(coins):
        level, drift, closes = 100.0, 0.0, []
        for _ in range(days):
            drift = 0.97 * drift + rng.gauss(0, momentum)
            level *= max(0.2, 1 + drift + rng.gauss(0, 0.03))
            closes.append(level)
        prices[("BTCUSDT", "ETHUSDT")[index] if index < 2 else f"C{index:02d}USDT"] = candles(closes)
    rates = {name: [(noon(D0 + day), rng.gauss(0.0001, 0.0001)) for day in range(days)] for name in prices}
    return prices, rates


class SetupTests(unittest.TestCase):
    """The variations of H19 change one thing each; without one, the registered rule is untouched."""

    @classmethod
    def setUpClass(cls):
        cls.prices, cls.rates = world(momentum=0.002, days=420)
        cls.base = study.weekly_cells(cls.prices, cls.rates)

    def test_the_default_is_the_registered_rule(self):
        self.assertEqual(study.weekly_cells(self.prices, self.rates, study.Setup()), self.base)
        self.assertEqual(study.Setup(), (4, 0, study.COST_BPS, study.UNIVERSE, None))

    def test_another_weekday_moves_every_week(self):
        cells = study.weekly_cells(self.prices, self.rates, study.Setup(weekday=0))
        for name, weeks in cells.items():
            self.assertEqual({day % 7 for day in weeks}, {0}, name)
        self.assertGreater(len(cells["together"]), 20)

    def test_a_delay_keeps_the_signal_and_trades_a_day_later(self):
        plain = study.cross_section(self.prices, self.rates, "momentum")
        late = study.cross_section(self.prices, self.rates, "momentum", study.Setup(delay=1))
        self.assertEqual({day - 1 for day in late}, set(plain) - ({max(plain)} - {day - 1 for day in late}))
        day = min(plain)
        weights = study.terciles(study.momentum_scores(self.prices, study.universe(self.prices, day), day))
        expected = sum(weight * (self.prices[name][day + 8].vwap / self.prices[name][day + 1].vwap - 1) for name, weight in weights.items())
        self.assertAlmostEqual(late[day + 1].gross, expected)
        trend, later = study.trend(self.prices, self.rates), study.trend(self.prices, self.rates, study.Setup(delay=1))
        when = min(trend)
        self.assertEqual(later[when + 1].weight, trend[when].weight)
        together = study.weekly_cells(self.prices, self.rates, study.Setup(delay=1))["together"]
        self.assertEqual({day % 7 for day in together}, {5})

    def test_a_double_cost_doubles_only_the_cost(self):
        for held, dear in ((study.cross_section(self.prices, self.rates, "carry"), study.cross_section(self.prices, self.rates, "carry", study.Setup(cost_bps=16.0))),
                           (study.trend(self.prices, self.rates), study.trend(self.prices, self.rates, study.Setup(cost_bps=16.0)))):
            for day, row in held.items():
                self.assertAlmostEqual(dear[day].cost, 2 * row.cost)
                self.assertAlmostEqual(dear[day].gross, row.gross)

    def test_the_number_of_coins(self):
        self.assertEqual(len(study.universe(self.prices, D0 + 100, 20)), 20)

    def test_a_capped_move(self):
        prices = market()
        day = next(when for when in range(D0 + 30, D0 + 60) if study.is_monday(when))
        prices["C17USDT"][day + 7] = Candle(1000.0, 1000.0, 1e6)  # ten times in a week, and C17 is long
        self.assertAlmostEqual(study.cross_section(prices, {}, "momentum")[day].gross, 0.5 / 6 * 9)
        self.assertAlmostEqual(study.cross_section(prices, {}, "momentum", study.Setup(cap=0.5))[day].gross, 0.5 / 6 * 0.5)


class SeparationTests(unittest.TestCase):
    """What to hold is decided from one market and can be valued at the prices of another (H20)."""

    @classmethod
    def setUpClass(cls):
        cls.prices, cls.rates = world(momentum=0.002, days=420)
        rng = random.Random(11)
        cls.elsewhere = {name: {day: candle._replace(vwap=candle.vwap * (1 + rng.gauss(0, 0.01))) for day, candle in series.items()} for name, series in cls.prices.items()}
        cls.fees = {name: [(when, 2 * rate) for when, rate in rows] for name, rows in cls.rates.items()}

    def test_a_strategy_is_its_targets_valued_at_its_own_prices(self):
        self.assertEqual(study.hold_trend(study.trend_targets(self.prices), self.prices, self.rates), study.trend(self.prices, self.rates))
        for kind in ("momentum", "carry"):
            self.assertEqual(study.hold(study.targets(self.prices, self.rates, kind), self.prices, self.rates), study.cross_section(self.prices, self.rates, kind))

    def test_targets_of_a_week_are_the_outer_thirds(self):
        chosen = study.targets(self.prices, self.rates, "momentum")
        day = min(chosen)
        self.assertEqual(chosen[day], study.terciles(study.momentum_scores(self.prices, study.universe(self.prices, day), day)))

    def test_the_same_targets_at_other_prices(self):
        chosen = study.targets(self.prices, self.rates, "carry")
        held = study.hold(chosen, self.elsewhere, self.fees)
        self.assertEqual(set(held), set(chosen))
        day = min(chosen)
        self.assertAlmostEqual(held[day].gross, sum(weight * (self.elsewhere[name][day + 7].vwap / self.elsewhere[name][day].vwap - 1) for name, weight in chosen[day].items()))
        self.assertAlmostEqual(held[day].funding, 2 * study.cross_section(self.prices, self.rates, "carry")[day].funding)
        weights = study.trend_targets(self.prices)
        trend = study.hold_trend(weights, self.elsewhere, self.fees)
        day = next(when for when in sorted(trend) if weights[when])
        self.assertAlmostEqual(trend[day].gross, weights[day] * sum(self.elsewhere[name][day + 1].vwap / self.elsewhere[name][day].vwap - 1 for name in study.TREND_COINS) / 2)

    def test_after_a_missing_week_the_whole_position_is_bought_again(self):
        chosen = study.targets(self.prices, self.rates, "momentum")
        days = sorted(chosen)
        held = study.hold({day: chosen[day] for day in days if day != days[2]}, self.prices, self.rates)
        self.assertAlmostEqual(held[days[3]].cost, study.COST_BPS / 1e4)
        self.assertLess(held[days[1]].cost, study.COST_BPS / 1e4 * 2)

    def test_weeks_can_be_read_in_parts(self):
        held = study.strategies(self.prices, self.rates)
        self.assertEqual(study.combine(held), study.weekly_cells(self.prices, self.rates))
        gross, funding, cost, net = (study.combine(held, part=part)["together"] for part in ("gross", "funding", "cost", "net"))
        for day, value in net.items():
            self.assertAlmostEqual(value, gross[day] - funding[day] - cost[day])


class StressTests(unittest.TestCase):
    good = {"annual_pct": 20.0, "t": 2.5, "weeks": 300}

    def test_every_check_has_to_hold(self):
        self.assertTrue(study.passes_weekdays([self.good] * 5 + [{**self.good, "t": 0.5}] * 2))
        self.assertFalse(study.passes_weekdays([self.good] * 4 + [{**self.good, "t": 1.9}] * 3))
        self.assertFalse(study.passes_weekdays([self.good] * 6 + [{**self.good, "annual_pct": -0.1}]))
        self.assertTrue(study.passes([{**self.good, "t": 2.0}] * 2, study.STRESS_T))
        self.assertFalse(study.passes([self.good, {**self.good, "t": 1.99}], study.STRESS_T))
        self.assertFalse(study.passes([{"weeks": 1}], study.STRESS_T))

    def test_the_best_year_is_the_one_with_the_largest_sum(self):
        weeks = {MONDAY: 0.01, MONDAY + 7: 0.02, MONDAY + 7 * 60: 0.05, MONDAY + 7 * 61: -0.01, MONDAY + 7 * 120: 0.03}
        self.assertEqual(study.without_best_year(weeks), {MONDAY: 0.01, MONDAY + 7: 0.02, MONDAY + 7 * 120: 0.03})

    def test_weeks_after_the_papers_sample(self):
        start = study.AFTER_PAPER
        self.assertEqual(study.since({start - 7: 1.0, start: 2.0, start + 7: 3.0}, start), {start: 2.0, start + 7: 3.0})
        self.assertEqual(study._date(start), "2023-09-04")
        self.assertTrue(study.is_monday(start))

    def test_the_constants_match_the_registered_checks(self):
        row = next(line for line in Path("research/hypotheses-registry-he.md").read_text(encoding="utf-8").splitlines() if line.startswith("| H19 |"))
        for text in ("יום אחד מאוחר יותר", f"{study.STRESS_COST_BPS:g} bps על כל שינוי במשקל", f"{study.STRESS_COINS[0]} ו-{study.STRESS_COINS[1]} מטבעות", f"±{study.STRESS_CAP:.0%}",
                     "4.9.2023", f"t ≥ {study.STRESS_T:g} לפחות ב-{study.WEEKDAYS_NEEDED} מהם", f"נטו חיובי ו-t ≥ {study.AFTER_PAPER_T:g}"):
            self.assertIn(text, row)


class StudyTests(unittest.TestCase):
    def test_a_world_with_momentum_has_it_and_a_random_one_does_not(self):
        found = {cell["name"]: cell["verdict"] for cell in study.evaluate(*world(momentum=0.004))["cells"]}
        self.assertEqual(found["momentum"], "candidate")
        self.assertEqual({cell["verdict"] for cell in study.evaluate(*world(momentum=0.0))["cells"]}, {"not_supported"})

    def test_the_combination_is_the_average_of_the_three_where_all_exist(self):
        prices, rates = world(momentum=0.002, days=400)
        cells = study.weekly_cells(prices, rates)
        self.assertEqual(set(cells), {"trend", "momentum", "carry", "together"})
        shared = set(cells["trend"]) & set(cells["momentum"]) & set(cells["carry"])
        self.assertEqual(set(cells["together"]), shared)
        week = max(shared)
        self.assertAlmostEqual(cells["together"][week], (cells["trend"][week] + cells["momentum"][week] + cells["carry"][week]) / 3)

    def test_each_strategy_is_shown_as_price_funding_and_cost(self):
        prices, rates = world(momentum=0.002, days=400)
        digest = study.evaluate(prices, rates)
        held = study.cross_section(prices, rates, "carry")
        carry = next(cell for cell in digest["cells"] if cell["name"] == "carry")
        self.assertAlmostEqual(carry["funding_pct"], -sum(row.funding for row in held.values()) / len(held) * study.WEEKS_A_YEAR * 100, delta=0.051)
        self.assertGreater(carry["funding_pct"], 0)  # carry is paid for what it holds
        for cell in digest["cells"]:
            self.assertAlmostEqual(cell["price_pct"] + cell["funding_pct"] + cell["cost_pct"], cell["annual_pct"], delta=0.2)
            self.assertLess(cell["cost_pct"], 0)
        self.assertIn(f"price {carry['price_pct']:+g}%, funding {carry['funding_pct']:+g}%, cost {carry['cost_pct']:+g}%", "\n".join(study.render({"status": "ok", "coins": 24, **digest})))

    def test_quality_names_members_and_wild_days_but_no_result(self):
        prices, rates = world(momentum=0.0, days=120)
        prices["C05USDT"][D0 + 60] = Candle(100.0, prices["C05USDT"][D0 + 59].vwap * 4, 1e6)
        text = "\n".join(study.render_quality(study.quality(prices, rates)))
        self.assertIn("C05USDT", text)
        self.assertIn("x4", text)
        self.assertNotIn("net", text)

    def test_quality_lists_new_names_so_that_stocks_can_be_told_from_coins(self):
        prices = {"OLDUSDT": candles([1.0] * 40), "TSLAUSDT": candles([1.0] * 40, start=study.REVIEW_FROM), "LITUSDT#2": candles([1.0] * 40, start=study.REVIEW_FROM - 9)}
        text = "\n".join(study.render_quality(study.quality(prices, {})))
        self.assertIn("listed since 2025-09-01, to tell coins from stocks: TSLA", text)
        self.assertIn("symbols handed to another contract: LIT#2 (2025-08-23)", text)

    def test_quality_lists_missing_days_of_members(self):
        prices, rates = world(momentum=0.0, days=120)
        for day in (D0 + 60, D0 + 61, D0 + 90):
            del prices["C07USDT"][day]
        text = "\n".join(study.render_quality(study.quality(prices, rates)))
        self.assertIn("missing days of coins that were among the 30: C07 2020-03-02 (2), C07 2020-04-01 (1)", text)

    def test_the_report_and_the_two_stages(self):
        prices, rates = world(momentum=0.004, days=700)
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "history.sqlite3"
            with contextlib.closing(sqlite3.connect(db)) as conn, conn:
                conn.executescript(binance_history.SCHEMA)
                conn.executemany("INSERT INTO candles VALUES (?,?,?,?,?,?)",
                                 [(name, day, series.get(day - 1, candle).close, *candle) for name, series in prices.items() for day, candle in series.items()])
                conn.executemany("INSERT INTO funding VALUES (?,?,?)", [(name, ts, rate) for name, rows in rates.items() for ts, rate in rows])
            candle_digest = {"status": "ok", "symbols": 24, "files": 1, "rows": 1, "bad_rows": 0, "failed": [], "without_files": [], "days_filled": 0, "days_not_published": 0}
            with mock.patch.object(binance_history, "collect_candles", return_value=candle_digest), \
                    mock.patch.object(binance_history, "collect_funding", return_value=candle_digest) as funding, \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(study.main(["collect", "--db", str(db)]), 0)
            self.assertEqual(sorted(funding.call_args.args[2]), sorted(prices))
            self.assertNotIn("candidate", output.getvalue())
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(study.main(["study", "--db", str(db)]), 0)
        for text in ("trend", "momentum", "carry", "together", "buy and hold", "Sharpe", "2020"):
            self.assertIn(text, output.getvalue())

    def test_the_stress_stage_prints_only_the_checks(self):
        prices, rates = world(momentum=0.003, days=500)
        with mock.patch.object(binance_history, "load", return_value=(prices, rates)), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(study.main(["stress", "--db", "x"]), 0)
        text = output.getvalue()
        self.assertIn("H19", text)
        for number in range(1, 8):
            self.assertIn(f"({number})", text)
        self.assertRegex(text, r"-> (robust|broken by check)")

    def test_no_data(self):
        self.assertEqual(study.run("/nonexistent/history.sqlite3")["status"], "no_data")
        self.assertIn("no_data", "\n".join(study.render(study.run("/nonexistent/history.sqlite3"))))


if __name__ == "__main__":
    unittest.main()
