"""Do published slow strategies cover our costs on crypto perpetuals over years? (hypothesis H18; read-only, no orders)

Our venue has 231 days of history. Over that time only a very strong effect can reach t = 3, so rejecting slow
strategies there says little. The same coins trade as perpetuals on Binance since 2019, and ``binance_history`` reads
its public archive. The rule was registered in ``research/hypotheses-registry-he.md`` on 2026-12-23, before any price
of that archive was read; every parameter comes from published work and a test checks the constants against the entry.

* Signals use data up to midnight UTC. We trade at the volume-weighted average price of the day that follows. A change
  of weight costs 8 bps of the amount changed, and positions pay or receive the funding that was really settled.
* trend: BTC and ETH in equal parts, long or in cash. Long while the 28-day return is in the top third of every 28-day
  return seen so far (at least 180), held for five days in five overlapping parts.
* momentum: on Mondays, of the 30 coins with the most volume in the last 30 days, long the third with the best 14-day
  return and short the worst third. carry: the same with low and high funding over the last 7 days.
* together: a third of the capital in each.
* Candidate: at least 150 weeks, net t >= 3, and positive in both the first 60% and the last 40% of the weeks.

The four together were the first candidate of this project (t = 3.43). ``stress`` holds the seven checks of H19, which were
registered before any of them was computed and try to break it: ``Setup`` changes one thing at a time, and the rule stays
as registered even if a variation looks better.

A candidate is a lead for a forward test at our venue's own prices, never approval to trade.
"""
from __future__ import annotations

import math
import statistics
from bisect import bisect_left, insort
from datetime import datetime, timezone
from itertools import accumulate
from operator import attrgetter
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, NamedTuple, Sequence

import binance_history
from binance_history import Candle
from perps_structure_study import describe

TREND_COINS = ("BTCUSDT", "ETHUSDT")
TREND_LOOKBACK = 28
TREND_HOLD = 5
TREND_MIN_HISTORY = 180
TOP_SHARE = 1 / 3
MOMENTUM_LOOKBACK = 14
CARRY_LOOKBACK = 7
UNIVERSE = 30
UNIVERSE_DAYS = 30
MIN_COINS = 15
COST_BPS = 8.0
MIN_WEEKS = 150
FLAG_T = 3.0
FIRST_SHARE = 0.6
WEEK = 7
WEEKS_A_YEAR = 52
WILD = 3.0
STRESS_T = 2.0
WEEKDAYS_NEEDED = 5
STRESS_COST_BPS = 16.0
STRESS_COINS = (20, 50)
STRESS_CAP = 0.5
AFTER_PAPER = 19_604  # Monday 2023-09-04: the sample of the paper behind trend and momentum ends in August 2023
AFTER_PAPER_T = 1.5
REVIEW_FROM = 20_332  # 2025-09-01: contracts on stocks and funds began after this day
DAY = 86_400

Prices = Mapping[str, Mapping[int, Candle]]
Rates = Mapping[str, Sequence[tuple[int, float]]]


class Setup(NamedTuple):
    """The registered rule, and what a stress check changes in it."""
    weekday: int = 4  # remainder of the day number: Monday
    delay: int = 0  # days between the signal's midnight and the day of the trade
    cost_bps: float = COST_BPS
    coins: int = UNIVERSE
    cap: float | None = None  # limit on what one coin moves in a week


RULE = Setup()


class Held(NamedTuple):
    """What a position earned until the next trade, as shares of the capital. Funding is positive when it is paid."""
    weight: float
    gross: float
    funding: float
    cost: float

    @property
    def net(self) -> float:
        return self.gross - self.funding - self.cost


class Funding:
    """Settled rates of one coin, summed over any time span."""

    def __init__(self, rows: Sequence[tuple[int, float]]):
        self._times = [ts for ts, _ in rows]
        self._sums = [0.0, *accumulate(rate for _, rate in rows)]

    def between(self, start: int, end: int) -> float | None:
        """Sum of the rates settled at ``start <= t < end``; ``None`` if there were none."""
        first, last = bisect_left(self._times, start), bisect_left(self._times, end)
        return self._sums[last] - self._sums[first] if last > first else None


def is_monday(day: int) -> bool:
    return day % WEEK == 4  # day 0, 1970-01-01, was a Thursday


def _noon(day: int) -> int:
    """Where the average trade of a day sits in time: funding is counted from there to the next trade."""
    return day * DAY + DAY // 2


def _date(day: int) -> str:
    return datetime.fromtimestamp(day * DAY, timezone.utc).date().isoformat()


# ------------------------------------------------------------------------------------------------ trend
def top_third(values: Sequence[float]) -> list[bool | None]:
    """For each value: is it in the top third of all values so far, itself included? ``None`` while there are too few."""
    seen: list[float] = []
    out: list[bool | None] = []
    for value in values:
        insort(seen, value)
        out.append(bisect_left(seen, value) >= (1 - TOP_SHARE) * len(seen) if len(seen) >= TREND_MIN_HISTORY else None)
    return out


def tranches(signals: Mapping[int, bool]) -> dict[int, float]:
    """Weight after each day: one fifth is decided every day and kept for five days."""
    out = {}
    for day in signals:
        last = [signals.get(day - back) for back in range(TREND_HOLD)]
        if None not in last:
            out[day] = sum(map(bool, last)) / TREND_HOLD
    return out


def trend_targets(prices: Prices, setup: Setup = RULE) -> dict[int, float]:
    """By trading day: the share of the capital in BTC and ETH, half in each."""
    coins = [prices.get(name, {}) for name in TREND_COINS]
    days = sorted(set(coins[0]) & set(coins[1]))
    level, levels = 1.0, {}
    for day in days:
        if all(day - 1 in coin for coin in coins):
            level *= 1 + statistics.fmean(coin[day].close / coin[day - 1].close - 1 for coin in coins)
        levels[day] = level
    looked = [day for day in days if day - TREND_LOOKBACK in levels]
    signals = dict(zip(looked, top_third([levels[day] / levels[day - TREND_LOOKBACK] - 1 for day in looked])))
    weights = tranches({day: signal for day, signal in signals.items() if signal is not None})
    return {day + 1 + setup.delay: weight for day, weight in weights.items()}


def hold_trend(targets: Mapping[int, float], prices: Prices, rates: Rates, setup: Setup = RULE) -> dict[int, Held]:
    """By trading day: the position taken at that day's average price and what it earned until the next day's."""
    coins, funding = [prices.get(name, {}) for name in TREND_COINS], [Funding(rates.get(name, ())) for name in TREND_COINS]
    out: dict[int, Held] = {}
    before = 0.0
    for day, weight in targets.items():
        if not all(day in coin and day + 1 in coin for coin in coins):
            continue
        move = statistics.fmean(coin[day + 1].vwap / coin[day].vwap - 1 for coin in coins)
        paid = statistics.fmean(rate.between(_noon(day), _noon(day + 1)) or 0.0 for rate in funding)
        out[day] = Held(weight, weight * move, weight * paid, abs(weight - before) * setup.cost_bps / 1e4)
        before = weight
    return out


def trend(prices: Prices, rates: Rates, setup: Setup = RULE) -> dict[int, Held]:
    return hold_trend(trend_targets(prices, setup), prices, rates, setup)


# ------------------------------------------------------------------------------------------------ cross-section
def universe(prices: Prices, day: int, size: int = UNIVERSE) -> list[str]:
    """The coins with the most volume over the 30 days before ``day``, among those that traded on all of them and on ``day``."""
    volume = {}
    for name, series in prices.items():
        if day in series:
            past = [series.get(day - back) for back in range(1, UNIVERSE_DAYS + 1)]
            if None not in past:
                volume[name] = statistics.fmean(candle.money for candle in past)
    return sorted(sorted(volume, key=lambda name: (-volume[name], name))[:size])


def momentum_scores(prices: Prices, coins: Iterable[str], day: int) -> dict[str, float]:
    return {name: prices[name][day - 1].close / prices[name][day - 1 - MOMENTUM_LOOKBACK].close - 1 for name in coins}


def carry_scores(rates: Rates | Mapping[str, Funding], coins: Iterable[str], day: int) -> dict[str, float]:
    """Minus the funding of the last seven days, the settlement at this midnight included: low funding scores high."""
    out = {}
    for name in coins:
        rows = rates.get(name)
        if rows:
            total = (rows if isinstance(rows, Funding) else Funding(rows)).between((day - CARRY_LOOKBACK) * DAY + 1, day * DAY + 1)
            if total is not None:
                out[name] = -total
    return out


def terciles(scores: Mapping[str, float]) -> dict[str, float]:
    order = sorted(scores, key=lambda name: (scores[name], name))
    size = len(order) // 3
    return {**{name: 0.5 / size for name in order[-size:]}, **{name: -0.5 / size for name in order[:size]}}


def _weeks(prices: Prices, weekday: int = RULE.weekday) -> range:
    """The days on which a week of the rule starts: 30 days after the first price, up to a week before the last."""
    days = [day for series in prices.values() for day in (min(series), max(series))]
    if not days:
        return range(0)
    first = min(days) + UNIVERSE_DAYS
    return range(first + (weekday - first) % WEEK, max(days) - WEEK + 1, WEEK)


def targets(prices: Prices, rates: Rates, kind: str, setup: Setup = RULE) -> dict[int, dict[str, float]]:
    """By trading day: the long-short portfolio of ``kind`` (``momentum`` or ``carry``) to hold for a week."""
    funding = {name: Funding(rows) for name, rows in rates.items()}
    out: dict[int, dict[str, float]] = {}
    last = max((max(series) for series in prices.values()), default=0)
    for day in _weeks(prices, setup.weekday):
        trade = day + setup.delay
        if trade + WEEK > last:
            break
        coins = [name for name in universe(prices, day, setup.coins) if trade in prices[name]]
        scores = momentum_scores(prices, coins, day) if kind == "momentum" else carry_scores(funding, coins, day)
        if len(scores) >= MIN_COINS:
            out[trade] = terciles(scores)
    return out


def hold(chosen: Mapping[int, Mapping[str, float]], prices: Prices, rates: Rates, setup: Setup = RULE) -> dict[int, Held]:
    """By trading day: what each portfolio earned in its week at these prices. After a week without one, all is bought again."""
    funding = {name: Funding(rows) for name, rows in rates.items()}
    out: dict[int, Held] = {}
    before: dict[str, float] = {}
    for trade, weights in chosen.items():
        if trade - WEEK not in chosen:
            before = {}
        moves = {name: _exit_price(prices[name], trade) / prices[name][trade].vwap - 1 for name in weights}
        if setup.cap is not None:
            moves = {name: max(-setup.cap, min(setup.cap, move)) for name, move in moves.items()}
        gross = sum(weight * moves[name] for name, weight in weights.items())
        paid = sum(weight * (funding[name].between(_noon(trade), _noon(trade + WEEK)) or 0.0) for name, weight in weights.items() if name in funding)
        changed = sum(abs(weights.get(name, 0.0) - before.get(name, 0.0)) for name in weights.keys() | before.keys())
        out[trade] = Held(1.0, gross, paid, changed * setup.cost_bps / 1e4)
        before = {name: weight * (1 + moves[name]) / (1 + gross) for name, weight in weights.items()}
    return out


def cross_section(prices: Prices, rates: Rates, kind: str, setup: Setup = RULE) -> dict[int, Held]:
    return hold(targets(prices, rates, kind, setup), prices, rates, setup)


def _exit_price(series: Mapping[int, Candle], day: int) -> float:
    """The average price a week later, or the last close of a coin that stopped trading in between."""
    if day + WEEK in series:
        return series[day + WEEK].vwap
    return series[max(later for later in range(day, day + WEEK) if later in series)].close


# ------------------------------------------------------------------------------------------------ report
def _by_week(days: Mapping[int, float], weekday: int = RULE.weekday) -> dict[int, float]:
    return {start: sum(days[start + offset] for offset in range(WEEK)) for start in days
            if start % WEEK == weekday and all(start + offset in days for offset in range(WEEK))}


def strategies(prices: Prices, rates: Rates, setup: Setup = RULE) -> dict[str, dict[int, Held]]:
    return {"trend": trend(prices, rates, setup), **{kind: cross_section(prices, rates, kind, setup) for kind in ("momentum", "carry")}}


def combine(held: Mapping[str, Mapping[int, Held]], setup: Setup = RULE, part: str = "net") -> dict[str, dict[int, float]]:
    """Return per week (or one ``part`` of it), by the day the week starts on, of each strategy and of a third of the capital in each."""
    read = attrgetter(part)
    cells = {name: {day: read(row) for day, row in days.items()} for name, days in held.items()}
    cells["trend"] = _by_week(cells["trend"], (setup.weekday + setup.delay) % WEEK)
    shared = cells["trend"].keys() & cells["momentum"].keys() & cells["carry"].keys()
    cells["together"] = {day: statistics.fmean(cells[name][day] for name in ("trend", "momentum", "carry")) for day in sorted(shared)}
    return cells


def weekly_cells(prices: Prices, rates: Rates, setup: Setup = RULE) -> dict[str, dict[int, float]]:
    """Net return per week, by the day it starts on."""
    return combine(strategies(prices, rates, setup), setup)


def buy_and_hold(prices: Prices, rates: Rates) -> dict[int, float]:
    """BTC and ETH in equal parts, always long, paying funding: what the trend rule has to be compared with."""
    coins, funding = [prices.get(name, {}) for name in TREND_COINS], [Funding(rates.get(name, ())) for name in TREND_COINS]
    return _by_week({day: statistics.fmean(coin[day + 1].vwap / coin[day].vwap - 1 for coin in coins)
                     - statistics.fmean(rate.between(_noon(day), _noon(day + 1)) or 0.0 for rate in funding)
                     for day in sorted(set(coins[0]) & set(coins[1])) if all(day + 1 in coin for coin in coins)})


def split(values: Sequence[float]) -> tuple[Sequence[float], Sequence[float]]:
    cut = int(len(values) * FIRST_SHARE)
    return values[:cut], values[cut:]


def verdict(values: Sequence[float]) -> str:
    """The registered decision on net returns per week."""
    if len(values) < MIN_WEEKS:
        return "insufficient"
    t = describe(values).get("t")
    return "candidate" if t is not None and t >= FLAG_T and min(map(statistics.fmean, split(values))) > 0 else "not_supported"


def statistics_of(weeks: Mapping[int, float]) -> dict[str, Any]:
    values = [weeks[day] for day in sorted(weeks)]
    if len(values) < 2:
        return {"weeks": len(values)}
    mean, spread = statistics.fmean(values), statistics.stdev(values)
    peak = total = drop = 0.0
    for value in values:
        total += value
        peak = max(peak, total)
        drop = max(drop, peak - total)
    years: dict[str, float] = {}
    for day in sorted(weeks):
        years[_date(day)[:4]] = years.get(_date(day)[:4], 0.0) + weeks[day]
    return {"weeks": len(values), "since": _date(min(weeks)), "annual_pct": round(mean * WEEKS_A_YEAR * 100, 1), "volatility_pct": round(spread * WEEKS_A_YEAR ** 0.5 * 100, 1),
            "sharpe": round(mean / spread * WEEKS_A_YEAR ** 0.5, 2) if spread else None, "t": round(mean / spread * math.sqrt(len(values)), 2) if spread else None,
            "max_drawdown_pct": round(drop * 100, 1), "by_year_pct": {year: round(value * 100, 1) for year, value in years.items()},
            "first_part_annual_pct": round(statistics.fmean(split(values)[0]) * WEEKS_A_YEAR * 100, 1) if split(values)[0] else None,
            "last_part_annual_pct": round(statistics.fmean(split(values)[1]) * WEEKS_A_YEAR * 100, 1)}


def evaluate(prices: Prices, rates: Rates) -> dict[str, Any]:
    held = strategies(prices, rates)
    parts = {part: (sign, combine(held, part=part)) for part, sign in (("gross", 1), ("funding", -1), ("cost", -1))}
    made_of = lambda name: {f"{label}_pct": round(sign * statistics.fmean(cells[name].values()) * WEEKS_A_YEAR * 100, 1) if cells[name] else None  # noqa: E731
                            for label, (sign, cells) in zip(("price", "funding", "cost"), parts.values())}
    return {"cells": [{"name": name, **statistics_of(weeks), **made_of(name), "verdict": verdict([weeks[day] for day in sorted(weeks)])} for name, weeks in combine(held).items()],
            "buy_and_hold": statistics_of(buy_and_hold(prices, rates))}


def run(db: str | Path) -> dict[str, Any]:
    prices, rates = binance_history.load(db)
    if not prices or not rates:
        return {"status": "no_data", "reason": "the archive has not been downloaded"}
    return {"status": "ok", "hypothesis": "H18", "registered": "2026-12-23", "coins": len(prices), **evaluate(prices, rates)}


def _line(facts: Mapping[str, Any]) -> str:
    if facts["weeks"] < 2:
        return "no weeks"
    years = ", ".join(f"{year} {value:+g}" for year, value in facts["by_year_pct"].items())
    return (f"{facts['weeks']} weeks since {facts['since']}; {facts['annual_pct']:+g}% a year, volatility {facts['volatility_pct']:g}%, Sharpe {facts['sharpe']} (t={facts['t']}), "
            f"largest fall {facts['max_drawdown_pct']:g}%; first 60% {facts['first_part_annual_pct']:+g}%, last 40% {facts['last_part_annual_pct']:+g}% a year; by year: {years}")


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Published slow strategies on crypto perpetuals, 2020-2026 (H18; rule registered before any price was read, read-only)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- {digest['coins']} coins of Binance's public archive, delisted ones included; net of {COST_BPS:g} bps per weight changed and of settled funding; returns are simple sums on constant capital:")
    lines += [f"  - {cell['name']}: {_line(cell)}" + (f"; made of price {cell['price_pct']:+g}%, funding {cell['funding_pct']:+g}%, cost {cell['cost_pct']:+g}% a year" if cell["weeks"] > 1 else "")
              + f" -> {cell['verdict']}" for cell in digest["cells"]]
    lines.append(f"  - for comparison, buy and hold BTC and ETH with funding: {_line(digest['buy_and_hold'])}")
    lines.append("- note: another exchange's prices at our costs; a candidate is a lead for a forward test at our venue's own prices, never approval to trade")
    return lines


# ------------------------------------------------------------------------------------------------ stress (H19)
def passes(results: Sequence[Mapping[str, Any]], least_t: float) -> bool:
    return all((facts.get("t") or 0.0) >= least_t and facts["annual_pct"] > 0 for facts in results)


def passes_weekdays(results: Sequence[Mapping[str, Any]]) -> bool:
    return all(facts.get("annual_pct", 0.0) > 0 for facts in results) and sum((facts.get("t") or 0.0) >= STRESS_T for facts in results) >= WEEKDAYS_NEEDED


def since(weeks: Mapping[int, float], start: int) -> dict[int, float]:
    return {day: value for day, value in weeks.items() if day >= start}


def without_best_year(weeks: Mapping[int, float]) -> dict[int, float]:
    years: dict[str, float] = {}
    for day, value in weeks.items():
        years[_date(day)[:4]] = years.get(_date(day)[:4], 0.0) + value
    best = max(years, key=years.__getitem__) if years else ""
    return {day: value for day, value in weeks.items() if _date(day)[:4] != best}


def stress(prices: Prices, rates: Rates) -> dict[str, Any]:
    """The seven registered checks on the three strategies together."""
    def together(setup: Setup = RULE) -> dict[int, float]:
        return weekly_cells(prices, rates, setup)["together"]

    base = together()
    weekdays = [statistics_of(together(Setup(weekday=weekday))) for weekday in range(WEEK)]
    checks = [("each day of the week as trading day", weekdays, passes_weekdays(weekdays))]
    for name, weeks in (("traded one day later", [together(Setup(delay=1))]),
                        (f"{STRESS_COST_BPS:g} bps per weight changed", [together(Setup(cost_bps=STRESS_COST_BPS))]),
                        (f"{STRESS_COINS[0]} and {STRESS_COINS[1]} coins", [together(Setup(coins=coins)) for coins in STRESS_COINS]),
                        (f"weekly move of a coin limited to {STRESS_CAP:.0%}", [together(Setup(cap=STRESS_CAP))]),
                        ("only weeks after the paper's sample", [since(base, AFTER_PAPER)]),
                        ("without the best calendar year", [without_best_year(base)])):
        results = [statistics_of(week) for week in weeks]
        checks.append((name, results, passes(results, AFTER_PAPER_T if "after the paper" in name else STRESS_T)))
    return {"base": statistics_of(base), "checks": [{"number": number, "name": name, "results": results, "passed": passed}
                                                    for number, (name, results, passed) in enumerate(checks, 1)]}


def render_stress(digest: Mapping[str, Any]) -> list[str]:
    short = lambda facts: f"{facts['annual_pct']:+g}% a year, Sharpe {facts['sharpe']}, t={facts['t']}" if "t" in facts else "no weeks"  # noqa: E731
    lines = ["", "## Trying to break the candidate: trend, momentum and carry together (H19; checks registered before any was computed)",
             f"- the registered rule: {short(digest['base'])}"]
    lines += [f"  - ({check['number']}) {check['name']}: {' | '.join(map(short, check['results']))} -> {'holds' if check['passed'] else 'FAILS'}" for check in digest["checks"]]
    broken = [str(check["number"]) for check in digest["checks"] if not check["passed"]]
    return lines + [f"- all seven must hold -> {'broken by check ' + ', '.join(broken) if broken else 'robust: next is a transfer test at our own venue, not a trade'}"]


# ------------------------------------------------------------------------------------------------ data quality
def members(prices: Prices) -> dict[str, int]:
    """How many Mondays each coin was among the 30."""
    count: dict[str, int] = {}
    for day in _weeks(prices):
        for name in universe(prices, day):
            count[name] = count.get(name, 0) + 1
    return count


def quality(prices: Prices, rates: Rates) -> dict[str, Any]:
    chosen = members(prices)
    funding = {name: Funding(rows) for name, rows in rates.items()}
    wild = [{"symbol": name, "date": _date(day + 1), "ratio": round(series[day + 1].vwap / series[day].vwap, 3)} for name, series in prices.items() if name in chosen
            for day in sorted(series) if day + 1 in series and not 1 / WILD < series[day + 1].vwap / series[day].vwap < WILD]
    unpaid = sum(1 for day in _weeks(prices) for name in universe(prices, day) if name not in funding or funding[name].between(_noon(day), _noon(day + WEEK)) is None)
    return {"coins": len(prices), "first": _date(min(map(min, prices.values()))), "last": _date(max(map(max, prices.values()))),
            "with_gaps": sum(1 for series in prices.values() if max(series) - min(series) + 1 != len(series)),
            "members": [{"symbol": name, "weeks": weeks, "since": _date(min(prices[name]))} for name, weeks in sorted(chosen.items(), key=lambda item: -item[1])],
            "member_weeks": sum(chosen.values()), "member_weeks_without_funding": unpaid, "wild": wild,
            "gaps": [(name, _date(earlier + 1), later - earlier - 1) for name in sorted(chosen) for earlier, later in zip(sorted(prices[name]), sorted(prices[name])[1:])
                     if later - earlier > 1],
            "handed_over": [(name, _date(min(series))) for name, series in prices.items() if "#" in name],
            "new_names": sorted(name for name, series in prices.items() if min(series) >= REVIEW_FROM)}


def render_quality(facts: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Data quality of the archive (before any result of H18 exists)",
             f"- {facts['coins']} coins, {facts['first']} .. {facts['last']}; {facts['with_gaps']} have missing days; "
             f"{facts['member_weeks_without_funding']} of {facts['member_weeks']} coin weeks have no settled funding",
             "- coins that were ever among the 30, weeks and first day: " + ", ".join(f"{row['symbol'].removesuffix('USDT')} {row['weeks']} ({row['since'][:7]})" for row in facts["members"]),
             "- missing days of coins that were among the 30: " + (", ".join(f"{name.replace('USDT', '')} {day} ({days})" for name, day, days in facts["gaps"]) or "none"),
             "- symbols handed to another contract: " + (", ".join(f"{name.replace('USDT', '')} ({day})" for name, day in facts["handed_over"]) or "none"),
             f"- listed since {_date(REVIEW_FROM)}, to tell coins from stocks: " + " ".join(name.replace("USDT", "") for name in facts["new_names"]),
             f"- days on which a member moved {WILD:g} times or more: {len(facts['wild'])}"]
    return lines + [f"  - {row['symbol']} {row['date']}: x{row['ratio']:g}" for row in facts["wild"][:40]]


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Download Binance's public perpetual history and read H18 (read-only)")
    parser.add_argument("stage", choices=("collect", "study", "stress"), help="download and check the data, read the rule, or try to break its candidate")
    parser.add_argument("--db", required=True)
    parser.add_argument("--summary", help="also append the report to this file")
    args = parser.parse_args(argv)
    if args.stage == "collect":
        lines = ["", "## Binance public archive: daily candles and funding (H18 data)", f"- candles: {binance_history.collect_candles(binance_history.fetch, args.db)}"]
        prices, _ = binance_history.load(args.db)
        chosen = {name.split("#")[0] for name in members(prices)} | set(TREND_COINS)
        lines.append(f"- funding: {binance_history.collect_funding(binance_history.fetch, args.db, sorted(chosen))}")
        lines += render_quality(quality(*binance_history.load(args.db)))
    elif args.stage == "stress":
        lines = render_stress(stress(*binance_history.load(args.db)))
    else:
        lines = render(run(args.db))
    report = "\n".join(lines)
    print(report)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
