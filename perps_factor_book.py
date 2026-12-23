"""A paper book that follows the rule of H18 forward, at our venue's recorded quotes (hypothesis H21; read-only, no orders)

H18 found a candidate on another exchange's prices, H19 could not break it, and H20 showed that the same positions earn
the same here. This book follows the rule forward from Monday 2026-12-28, 00:00 UTC, to see whether it can be carried out
at our own bid and ask. The rule and the decision were registered in ``research/hypotheses-registry-he.md`` before it began.

* 1,000 dollars, a third for each strategy, at most the whole account in positions, no leverage. Momentum and carry are
  chosen every Monday and sized by what the account is worth; the trend changes when its weight does.
* Coins: our crypto contracts with 30 days of prices whose one-way cost (4 bps and half the median spread that we recorded
  in the 14 days before) is at most 10 bps.
* A decision reads only what was known at midnight. It is stored the first time it can be made, and never changed.
* An order is filled at the average of the hourly asks (or bids) recorded on its day and pays the taker fee. With fewer
  than 6 quotes the average mark and half the usual spread are used, and the trade counts as estimated. The venue takes no
  order below 10 dollars, so smaller changes wait; closing a small position is assumed to be allowed.
* After 8 weeks: at least 95% of the turnover at recorded quotes, at most 8 bps of it as cost, and on average no more than
  5 bps a week worse than the same trades at the mark and 8 bps. A fall of 15% from the peak stops the book.

Profit or loss is reported and does not decide: 8 weeks are too short for that. Everything is computed again in each
session from the hourly archive; only the decisions are kept.
"""
from __future__ import annotations

import contextlib
import json
import math
import sqlite3
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, NamedTuple

import binance_history
import crypto_factors_study as factors
import perps_funding_backfill
import perps_history_backfill
import perps_hourly_archive
from binance_history import Candle
from crypto_factors_study import DAY, TREND_COINS, WEEK
from perps_factor_transfer import ARCHIVE_NAMES, archive_name, daily
from perps_market_data import PerpsPublicMarketDataProvider

START = 20_815  # Monday 2026-12-28
MIN_WEEKS = 8
CAPITAL = 1000.0
FEE_BPS, MAX_COST_BPS = 4.0, 10.0
SPREAD_DAYS, MIN_SPREADS = 14, 24
MIN_QUOTES = 6
MIN_ORDER_USD = 10.0  # ``min_notional`` of every crypto contract, read from the venue on 2026-12-23
STOP_FALL = 0.15
PATIENCE_HOURS = 48
MIN_RECORDED_SHARE, MAX_ACTUAL_COST_BPS, MAX_WEEKLY_SHORTFALL_BPS = 0.95, 8.0, 5.0
HOUR = 3600
BPS = 1e4
HISTORY_END = 20_787  # 2026-11-30; from the next day on the trend reads our own closes
HISTORY_FILE = Path(__file__).with_name("research") / "btc_eth_daily_closes.csv"
WEEKLY = ("momentum", "carry")

ByHour = dict[int, float]
Closes = Mapping[str, Mapping[int, float]]
Decisions = Mapping[tuple[int, str], Mapping[str, float]]

SCHEMA = """
CREATE TABLE IF NOT EXISTS perps_factor_decisions (
    day INTEGER NOT NULL,
    strategy TEXT NOT NULL,
    weights TEXT NOT NULL,
    recorded_at INTEGER NOT NULL,
    PRIMARY KEY (day, strategy)
);
"""


class Venue(NamedTuple):
    """What the archive holds of our crypto contracts, by hour; the hour of midnight belongs to the day that ends."""

    marks: dict[str, ByHour]
    quotes: dict[str, dict[int, tuple[float, float]]]
    rates: dict[str, ByHour]


# ------------------------------------------------------------------------------------------------ data
def load(archive_db: str | Path) -> Venue:
    crypto = [series for series in perps_history_backfill.load_series(archive_db) if series.category == "crypto"]
    funding = perps_funding_backfill.load_funding(archive_db)
    recorded = {series.instrument_id: series for series in perps_hourly_archive.load_series(archive_db)}
    quotes = {}
    for series in crypto:
        seen = recorded.get(series.instrument_id)
        quotes[archive_name(series.symbol)] = {} if seen is None else {math.ceil(when / HOUR) * HOUR: (bid, ask) for when, bid, ask in zip(seen.t, seen.bid, seen.ask)}
    return Venue({archive_name(series.symbol): dict(zip(map(int, series.t), series.mark)) for series in crypto}, quotes,
                 {archive_name(series.symbol): funding.get(series.instrument_id, {}) for series in crypto})


def history_text(closes: Closes) -> str:
    names = sorted(closes)
    return "\n".join(["day," + ",".join(names), *(f"{day}," + ",".join(f"{closes[name][day]:g}" for name in names) for day in sorted(closes[names[0]]))]) + "\n"


def parse_history(text: str) -> dict[str, dict[int, float]]:
    header, *lines = text.split()
    names = header.split(",")[1:]
    rows = [line.split(",") for line in lines]
    return {name: {int(row[0]): float(row[column]) for row in rows} for column, name in enumerate(names, 1)}


def load_history() -> dict[str, dict[int, float]]:
    """Daily closes of BTC and ETH on Binance from 2020 to 2026-11-30: the trend compares itself with all returns so far."""
    return parse_history(HISTORY_FILE.read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ decisions
def one_way_cost_bps(quotes: Mapping[int, tuple[float, float]], day: int) -> float | None:
    """The taker fee and half the median spread recorded in the 14 days before ``day``; None if it is not known."""
    spreads = [(ask - bid) / ((ask + bid) / 2) * BPS for when, (bid, ask) in quotes.items() if (day - SPREAD_DAYS) * DAY < when <= day * DAY]
    return FEE_BPS + statistics.median(spreads) / 2 if len(spreads) >= MIN_SPREADS else None


def _known(by_hour: Mapping[int, float], day: int) -> ByHour:
    return {when: value for when, value in by_hour.items() if when <= day * DAY}


def _reaches(by_hour: Mapping[int, float], day: int) -> bool:
    return max(by_hour, default=0) >= day * DAY


def _late(venue: Venue, name: str, day: int) -> bool:
    """A contract that still trades, but whose data does not reach the midnight before ``day`` yet."""
    return _reaches(venue.marks[name], day - 2) and not (_reaches(venue.marks[name], day) and _reaches(venue.rates[name], day))


def classify(venue: Venue, day: int) -> dict[str, list[str]]:
    """The contracts that can be chosen on ``day``, and those that cannot, each under the first reason that applies."""
    out: dict[str, list[str]] = {"eligible": [], "too_dear": [], "cost_unknown": [], "too_young": [], "late": []}
    for name in sorted(venue.marks):
        candles, cost = daily(_known(venue.marks[name], day)), one_way_cost_bps(venue.quotes.get(name, {}), day)
        if not _reaches(venue.marks[name], day - 2):
            continue  # it left the venue
        out["late" if _late(venue, name, day) else "too_young" if not all(past in candles for past in range(day - factors.UNIVERSE_DAYS, day))
            else "cost_unknown" if cost is None else "too_dear" if cost > MAX_COST_BPS else "eligible"].append(name)
    return out


def _weekly(venue: Venue, day: int) -> dict[str, dict[str, float]]:
    names = classify(venue, day)["eligible"]
    prices = {name: daily(_known(venue.marks[name], day)) for name in names}
    rates = {name: factors.Funding(sorted(_known(venue.rates[name], day).items())) for name in names}
    scores = {"momentum": factors.momentum_scores(prices, prices, day), "carry": factors.carry_scores(rates, prices, day)}
    return {kind: factors.terciles(found) if len(found) >= factors.MIN_COINS else {} for kind, found in scores.items()}


def _trend(venue: Venue, history: Closes, day: int, patient: bool) -> dict[str, float] | None:
    """Half the weight in each of BTC and ETH. If a day of theirs never arrives, the last weight that could be computed stays."""
    joined = {}
    for name in TREND_COINS:
        last = max(history[name])
        own = {when: candle.close for when, candle in daily(_known(venue.marks.get(name, {}), day)).items() if when > last}
        joined[name] = {when: Candle(close, close, 0.0) for when, close in {**history[name], **own}.items()}
    weights = {when: weight for when, weight in factors.trend_targets(joined).items() if when <= day}
    if day not in weights or not all(_reaches(venue.marks.get(name, {}), day) for name in TREND_COINS):
        if patient or not weights:
            return None
    return {name: weights[max(weights)] / len(TREND_COINS) for name in TREND_COINS}


def decide(venue: Venue, history: Closes, day: int, now: float) -> dict[str, dict[str, float]] | None:
    """Weights of each strategy for the trades of ``day``, from what was known at its midnight; None while data is still missing.

    It waits up to two days for data that is late, and then decides without it.
    """
    patient = now < day * DAY + PATIENCE_HOURS * HOUR
    trend = _trend(venue, history, day, patient)
    if trend is None:
        return None
    if not factors.is_monday(day):
        return {"trend": trend}
    if patient and any(_late(venue, name, day) for name in venue.marks):
        return None
    return {**_weekly(venue, day), "trend": trend}


def load_decisions(archive_db: str | Path) -> dict[tuple[int, str], dict[str, float]]:
    path = Path(archive_db)
    if not path.is_file():
        return {}
    with contextlib.closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as conn:
        try:
            rows = conn.execute("SELECT day, strategy, weights FROM perps_factor_decisions ORDER BY day, strategy").fetchall()
        except sqlite3.OperationalError:  # nothing decided yet
            return {}
    return {(day, strategy): json.loads(weights) for day, strategy, weights in rows}


def _all_decisions(venue: Venue, history: Closes, start: int, now: float) -> dict[tuple[int, str], dict[str, float]]:
    """Every decision that can be made by ``now``, up to the first day whose data is missing."""
    out: dict[tuple[int, str], dict[str, float]] = {}
    for day in range(start, int(now // DAY) + 1):
        decision = decide(venue, history, day, now)
        if decision is None:
            break
        out.update({(day, strategy): weights for strategy, weights in decision.items()})
    return out


def record_decisions(archive_db: str | Path, venue: Venue, history: Closes, now: float) -> dict[str, Any]:
    """Store decisions that are new. One that is stored stays, even if the data behind it was corrected since."""
    stored, found = load_decisions(archive_db), _all_decisions(venue, history, START, now)
    new = {key: weights for key, weights in found.items() if key not in stored}
    with contextlib.closing(sqlite3.connect(archive_db, timeout=20)) as conn, conn:
        conn.executescript(SCHEMA)
        conn.executemany("INSERT OR IGNORE INTO perps_factor_decisions VALUES (?,?,?,?)",
                         [(day, strategy, json.dumps(weights, sort_keys=True), int(now)) for (day, strategy), weights in new.items()])
        delay = conn.execute(f"SELECT MAX(recorded_at - day * {DAY}) FROM perps_factor_decisions").fetchone()[0]
    changed = sum(1 for key, weights in found.items() if key in stored and stored[key] != weights)
    return {"stored": len(stored) + len(new), "recorded": len(new), "changed": changed, "largest_delay_hours": None if delay is None else round(delay / HOUR, 1)}


# ------------------------------------------------------------------------------------------------ the book
def _of_day(by_hour: Mapping[int, Any], day: int) -> list[Any]:
    return [by_hour[day * DAY + hour * HOUR] for hour in range(1, 25) if day * DAY + hour * HOUR in by_hour]


def _fill(venue: Venue, name: str, day: int, units: float) -> dict[str, Any] | None:
    """The price of an order spread over ``day``; None if the contract has no price on it."""
    marks, quotes = _of_day(venue.marks[name], day), _of_day(venue.quotes.get(name, {}), day)
    recorded = len(quotes) >= MIN_QUOTES
    if not marks:
        return None
    mark = statistics.fmean(marks)
    if recorded:
        price, middle = statistics.fmean(ask if units > 0 else bid for bid, ask in quotes), statistics.fmean((bid + ask) / 2 for bid, ask in quotes)
    else:
        cost = one_way_cost_bps(venue.quotes.get(name, {}), day)
        half = (MAX_COST_BPS if cost is None else cost) - FEE_BPS
        price, middle = mark * (1 + math.copysign(half, units) / BPS), mark
    return {"day": day, "coin": name, "units": units, "price": price, "mark": mark, "middle": middle, "recorded": recorded, "fee": abs(units) * price * FEE_BPS / BPS}


def simulate(venue: Venue, decisions: Decisions, *, end: int, start: int = START, min_order: float = MIN_ORDER_USD) -> dict[str, Any]:
    """Carry out the decisions day by day until ``end`` (not included) or the first day without one."""
    cash = equity = peak = capital = CAPITAL
    held: dict[str, float] = {}
    weekly: dict[str, float] = {}
    trend: dict[str, float] = {}
    followed: Mapping[str, float] = {}
    last_mark: dict[str, float] = {}
    trades: list[dict[str, Any]] = []
    days: list[dict[str, Any]] = []
    stopped_on = None
    price_before = lambda name, day: next((venue.marks[name][when] for when in range(day * DAY, (day - 7) * DAY, -HOUR) if when in venue.marks[name]), None)  # noqa: E731
    for day in range(start, end):
        if (day, "trend") not in decisions:
            break
        wanted = decisions[(day, "trend")]
        if (day - start) % WEEK == 0:
            capital = equity
            weights: dict[str, float] = {}
            for strategy in WEEKLY:
                for name, weight in decisions.get((day, strategy), {}).items():
                    weights[name] = weights.get(name, 0.0) + weight / 3
            weekly = {name: weight * capital / price_before(name, day) for name, weight in weights.items()}
        if (day - start) % WEEK == 0 or wanted != followed:
            trend = {name: weight / 3 * capital / price_before(name, day) for name, weight in wanted.items() if weight}
            followed = wanted
        target = {} if stopped_on is not None else {name: weekly.get(name, 0.0) + trend.get(name, 0.0) for name in weekly.keys() | trend.keys()}
        before, done = dict(held), []
        for name in sorted(target.keys() | held.keys()):
            units = target.get(name, 0.0) - held.get(name, 0.0)
            fill = _fill(venue, name, day, units) if units else None
            if fill is None or (name in target and abs(units) * fill["mark"] < min_order):
                continue
            done.append(fill)
            cash -= units * fill["price"] + fill["fee"]
            held[name] = held.get(name, 0.0) + units
            if name not in target:
                del held[name]
        paid = 0.0
        for hour in range(1, 25):
            when = day * DAY + hour * HOUR
            for name, units in (before if hour <= 12 else held).items():
                last_mark[name] = venue.marks[name].get(when, last_mark.get(name) or price_before(name, day))
                paid += units * last_mark[name] * venue.rates[name].get(when, 0.0)
        cash -= paid
        equity = cash + sum(units * last_mark[name] for name, units in held.items())
        trades += done
        days.append({"day": day, "equity": equity, "capital": capital, "funding": paid, "positions": dict(held)})
        peak = max(peak, equity)
        if stopped_on is None and equity <= peak * (1 - STOP_FALL):
            stopped_on = day
    return {"start": start, "days": days, "trades": trades, "stopped_on": stopped_on, "peak": peak}


def judge(run: Mapping[str, Any]) -> dict[str, Any]:
    """The registered decision, from the first eight full weeks; what happens later does not change it."""
    weeks = min(len(run["days"]) // WEEK, MIN_WEEKS)
    end = run["start"] + weeks * WEEK
    trades = [trade for trade in run["trades"] if trade["day"] < end]
    stopped = run["stopped_on"] is not None and run["stopped_on"] < run["start"] + MIN_WEEKS * WEEK
    size = lambda trade: abs(trade["units"]) * trade["middle"]  # noqa: E731
    turnover = sum(map(size, trades))
    if not turnover:
        return {"weeks": weeks, "turnover": 0.0, "verdict": "stopped" if stopped else "running" if weeks < MIN_WEEKS else "insufficient", "failed": []}
    better = [0.0] * weeks
    for trade in trades:
        assumed = abs(trade["units"]) * trade["mark"] * factors.COST_BPS / BPS
        week = (trade["day"] - run["start"]) // WEEK
        better[week] += (trade["units"] * (trade["mark"] - trade["price"]) - trade["fee"] + assumed) / run["days"][week * WEEK]["capital"]
    facts = {"weeks": weeks, "turnover": turnover, "recorded_share": sum(size(trade) for trade in trades if trade["recorded"]) / turnover,
             "cost_bps": sum(trade["units"] * (trade["price"] - trade["middle"]) + trade["fee"] for trade in trades) / turnover * BPS,
             "weekly_difference_bps": statistics.fmean(better) * BPS}
    failed = [name for name, bad in (("recorded", facts["recorded_share"] < MIN_RECORDED_SHARE), ("cost", facts["cost_bps"] > MAX_ACTUAL_COST_BPS),
                                     ("difference", facts["weekly_difference_bps"] < -MAX_WEEKLY_SHORTFALL_BPS)) if bad]
    verdict = "stopped" if stopped else "running" if weeks < MIN_WEEKS else "fails" if failed else "passes"
    return {**facts, "failed": failed, "verdict": verdict}


# ------------------------------------------------------------------------------------------------ report
def coin(name: str) -> str:
    """The name of a contract at our venue."""
    return next((ours for ours, archived in ARCHIVE_NAMES.items() if archived == name), name.removesuffix("USDT"))


def _date(day: int) -> str:
    return datetime.fromtimestamp(day * DAY, timezone.utc).date().isoformat()


def _last_full_day(venue: Venue) -> int:
    """The last day whose closing hour is in our own quotes, so that nothing about it changes any more."""
    return max((when for by_hour in venue.quotes.values() for when in by_hour), default=0) // DAY - 1


def run(archive_db: str | Path, *, history: Closes | None = None, now: float, start: int | None = None) -> dict[str, Any]:
    """Bring the book up to date. With a ``start`` it is a rehearsal from that Monday on, and nothing is stored."""
    venue = load(archive_db)
    if not any(venue.quotes.values()):
        return {"status": "no_data", "reason": "no recorded quotes of crypto contracts", "days": 0}
    past = load_history() if history is None else history
    rehearsal, first = start is not None, START if start is None else start
    if rehearsal:
        decisions: Decisions = _all_decisions(venue, past, first, now)
        kept = {"stored": 0, "recorded": len(decisions), "changed": 0, "largest_delay_hours": None}
    else:
        kept = record_decisions(archive_db, venue, past, now)
        decisions = load_decisions(archive_db)
    end = _last_full_day(venue) + 1
    result, free = simulate(venue, decisions, end=end, start=first), simulate(venue, decisions, end=end, start=first, min_order=0.0)
    facts = judge(result)
    days = result["days"]
    equity = [CAPITAL, *(day["equity"] for day in days)]
    weekly = [{"week": _date(first + index * WEEK), "return_pct": round((equity[(index + 1) * WEEK] / equity[index * WEEK] - 1) * 100, 2)} for index in range(len(days) // WEEK)]
    rounded = {key: round(value, 4) if isinstance(value, float) else value for key, value in facts.items()}
    current = days[-1] if days else None
    chosen_on = max((day for day, strategy in decisions if strategy in WEEKLY), default=int(now // DAY))
    found = classify(venue, chosen_on)
    value = {name: units * next((venue.marks[name][when] for when in range((current["day"] + 1) * DAY, current["day"] * DAY, -HOUR) if when in venue.marks[name]), 0.0)
             for name, units in current["positions"].items()} if current else {}
    return {"status": "rehearsal" if rehearsal else "running" if days else "not_started", "hypothesis": "H21", "start": _date(first), "days": len(days), "through": _date(days[-1]["day"]) if days else None,
            "equity": round(equity[-1], 2), "equity_without_minimum": round(free["days"][-1]["equity"], 2) if days else None, "peak": round(result["peak"], 2), "stopped_on": None if result["stopped_on"] is None else _date(result["stopped_on"]),
            "funding": round(sum(day["funding"] for day in days), 2), "fees": round(sum(trade["fee"] for trade in result["trades"]), 2), "trades": len(result["trades"]),
            "weekly": weekly, "positions": {coin(name): round(usd, 2) for name, usd in sorted(value.items(), key=lambda item: -abs(item[1]))}, "decisions": kept,
            "coins": {"day": _date(chosen_on), "eligible": len(found.pop("eligible")), **{why: list(map(coin, names)) for why, names in found.items()}}, **rounded}


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Paper book of the H18 rule at our own quotes (H21; rule registered before it began, no orders)"]
    if digest["status"] == "no_data":
        return lines + [f"- no_data: {digest['reason']}"]
    if digest["status"] == "rehearsal":
        lines.append("- rehearsal on days before the test: it checks the pipeline and is not part of the result")
    kept = digest["decisions"]
    lines.append(f"- decisions: {kept['stored']} stored, {kept['recorded']} new; later corrections of the data would have changed {kept['changed']}; largest delay after midnight UTC: {kept['largest_delay_hours']} hours")
    coins = digest["coins"]
    lines.append(f"- {coins['day']}: {coins['eligible']} coins could be chosen" + "".join(f"; {label}: {', '.join(coins[why])}" for why, label in (
        ("too_dear", "too dear"), ("cost_unknown", "cost not known"), ("too_young", f"less than {factors.UNIVERSE_DAYS} days of prices"), ("late", "data late")) if coins[why]))
    if not digest["days"]:
        return lines + [f"- the first trading day is {digest['start']}; no full day has been recorded yet"]
    lines.append(f"- {digest['days']} days since {digest['start']} (through {digest['through']}); equity {digest['equity']:g} of {CAPITAL:g} dollars, peak {digest['peak']:g}; "
                 f"{digest['trades']} trades, fees {digest['fees']:g}, funding paid {digest['funding']:g}; without the {MIN_ORDER_USD:g}-dollar minimum order it would be {digest['equity_without_minimum']:g}" + (f"; STOPPED on {digest['stopped_on']}" if digest["stopped_on"] else ""))
    if digest["turnover"]:
        lines.append(f"- checks so far, {digest['weeks']} of {MIN_WEEKS} weeks: {digest['recorded_share']:.1%} of the turnover at recorded quotes (at least {MIN_RECORDED_SHARE:.0%}); cost {digest['cost_bps']:.1f} bps of it "
                     f"(at most {MAX_ACTUAL_COST_BPS:g}); {digest['weekly_difference_bps']:+.1f} bps a week against the same trades at the mark and {factors.COST_BPS:g} bps (at least -{MAX_WEEKLY_SHORTFALL_BPS:g}) "
                     f"-> {digest['verdict']}" + (f" ({', '.join(digest['failed'])})" if digest["failed"] else ""))
    if digest["weekly"]:
        lines.append("- by week: " + ", ".join(f"{week['week']} {week['return_pct']:+g}%" for week in digest["weekly"]))
    lines.append("- positions in dollars: " + (", ".join(f"{name} {usd:+g}" for name, usd in digest["positions"].items()) or "none"))
    return lines + ["- note: paper only; profit or loss over some weeks proves nothing, and passing is never approval to trade: that decision is the owner's"]


def main(argv: list[str] | None = None) -> int:
    """What the book takes from outside, printed so that it can be made and checked again; the book itself runs in each paper session."""
    import argparse

    parser = argparse.ArgumentParser(description="Inputs of the H21 paper book (read-only)")
    parser.add_argument("stage", choices=("export", "limits"), help="print the daily closes of BTC and ETH from Binance's archive, or the order limits of our crypto contracts")
    parser.add_argument("--history", help="SQLite file with Binance's archive")
    args = parser.parse_args(argv)
    if args.stage == "export":
        prices, _ = binance_history.load(args.history)
        print(history_text({name: {day: candle.close for day, candle in prices[name].items() if day <= HISTORY_END} for name in TREND_COINS}), end="")
        return 0
    rows = [row for row in PerpsPublicMarketDataProvider()._get_json("/v1/info/instruments") if row["category"] == "crypto"]
    for row in rows:
        print(f"{row['symbol']}: at least {row['min_notional']} dollars, {row['quantity_decimals']} decimals")
    print(f"largest minimum: {max(float(row['min_notional']) for row in rows):g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
