"""Does the candidate of H18 give the same result at our own venue? (hypothesis H20; read-only, no orders)

H18 and H19 were read on Binance's prices, because our venue is only 231 days old. Before a forward test it has to be
shown that the same positions earn the same here: our contracts have their own prices, their own hourly funding and fewer
coins. The rule was registered in ``research/hypotheses-registry-he.md`` on 2026-12-23, before any result of it at our
venue was computed.

* Coins: our crypto contracts with 30 days of prices before the trading day whose one-way cost (4 bps and half the median
  recorded spread) is at most 10 bps. On 2026-12-23 that leaves out ``TOO_DEAR``.
* Momentum and carry read our venue's prices and funding, as the bot will; the trend reads the long history.
* The same weights are valued twice at 8 bps per weight changed: at our venue (average of the day's 24 hourly marks,
  published hourly funding) and at Binance (volume-weighted average price, its own settlements).
* It transfers if there are at least 8 weeks up to 2026-11-30, the weekly returns correlate at 0.95 or more, and ours are
  on average at most 15 bps a week worse.

This checks the transfer, not the profit: a few weeks cannot confirm or reject the strategy.
"""
from __future__ import annotations

import statistics
import sys
from pathlib import Path
from typing import Any, Mapping

import binance_history
import crypto_factors_study as factors
import perps_funding_backfill
import perps_history_backfill
from binance_history import Candle
from crypto_factors_study import DAY, Held, Prices, Rates, WEEK
from perps_market_data import PerpsPublicMarketDataProvider

ARCHIVE_NAMES = {"KPEPE": "1000PEPEUSDT", "LIT": "LITUSDT#2", "PUMP": "PUMPUSDT#2"}  # the others are COIN + USDT
TOO_DEAR = ("PRL", "PONS", "CASHCAT")
MIN_HOURS = 20
MIN_WEEKS = 8
MIN_CORRELATION = 0.95
MAX_SHORTFALL_BPS = 15.0
LAST_DAY = 20_787  # 2026-11-30, the last day of the archive that H18 was read on
HOUR = 3600
BPS = 1e4
MARKS_SECONDS, FUNDING_SECONDS = 900.0, 1800.0


# ------------------------------------------------------------------------------------------------ our venue
def archive_name(symbol: str) -> str:
    coin = symbol.removesuffix("-USD")
    return ARCHIVE_NAMES.get(coin, coin + "USDT")


def daily(by_hour: Mapping[int, float]) -> dict[int, Candle]:
    """UTC days with at least 20 hourly marks: the last one closes the day, their average is the price of a trade spread over it."""
    days: dict[int, list[float]] = {}
    for when in sorted(by_hour):
        days.setdefault((when - 1) // DAY, []).append(by_hour[when])  # the mark of midnight belongs to the day that ends
    return {day: Candle(marks[-1], statistics.fmean(marks), 1.0) for day, marks in days.items() if len(marks) >= MIN_HOURS}


def contracts(archive_db: str | Path) -> dict[str, Any]:
    """Our crypto contracts that are cheap enough, by their name in the archive."""
    return {archive_name(series.symbol): series for series in perps_history_backfill.load_series(archive_db)
            if series.category == "crypto" and series.symbol.removesuffix("-USD") not in TOO_DEAR}


def load_venue(archive_db: str | Path) -> tuple[Prices, Rates]:
    funding = perps_funding_backfill.load_funding(archive_db)
    found = contracts(archive_db)
    return ({name: daily(dict(zip(map(int, series.t), series.mark))) for name, series in found.items()},
            {name: sorted(funding.get(series.instrument_id, {}).items()) for name, series in found.items()})


# ------------------------------------------------------------------------------------------------ comparison
def shared(venue: Prices, history: Prices) -> Prices:
    """Our prices on the days of the sample that both exchanges have."""
    both = {name: {day: candle for day, candle in series.items() if day <= LAST_DAY and day in history[name]} for name, series in venue.items() if name in history}
    return {name: series for name, series in both.items() if series}


def positions(prices: Prices, rates: Rates, history: Prices) -> dict[str, dict[int, Any]]:
    """What the rule holds at our venue, from the first Monday with enough coins on; empty if there is none."""
    chosen: dict[str, dict[int, Any]] = {kind: factors.targets(prices, rates, kind) for kind in ("momentum", "carry")}
    if not all(chosen.values()):
        return {}
    first, last = max(map(min, chosen.values())), max(map(max, chosen.values()))
    chosen["trend"] = factors.trend_targets(history)
    return {name: {day: weights for day, weights in days.items() if first <= day < last + WEEK} for name, days in chosen.items()}


def _held(chosen: Mapping[str, Mapping[int, Any]], prices: Prices, rates: Rates) -> dict[str, dict[int, Held]]:
    return {name: (factors.hold_trend if name == "trend" else factors.hold)(days, prices, rates) for name, days in chosen.items()}


def _correlation(ours: Mapping[int, float], theirs: Mapping[int, float]) -> float | None:
    pairs = [(ours[day], theirs[day]) for day in sorted(ours) if day in theirs]
    try:
        return statistics.correlation(*zip(*pairs))
    except (statistics.StatisticsError, TypeError):  # fewer than two weeks, or one side never moves
        return None


def verdict(ours: Mapping[int, float], theirs: Mapping[int, float]) -> str:
    """The registered decision on the net weekly returns of the three strategies together."""
    if len(ours) < MIN_WEEKS:
        return "insufficient"
    correlation = _correlation(ours, theirs)
    shortfall = statistics.fmean(theirs.values()) - statistics.fmean(ours.values())
    return "transfers" if correlation is not None and correlation >= MIN_CORRELATION and shortfall * BPS <= MAX_SHORTFALL_BPS else "does_not_transfer"


def _same_position(chosen: Mapping[int, Mapping[str, float]], other: Mapping[int, Mapping[str, float]]) -> float:
    """Share of the position that the other exchange's signals would have chosen too."""
    return round(statistics.fmean(1 - sum(abs(weights.get(name, 0.0) - other[day].get(name, 0.0)) for name in weights.keys() | other[day].keys()) / 2
                                  for day, weights in chosen.items() if day in other), 3)


def evaluate(venue: Prices, venue_rates: Rates, history: Prices, history_rates: Rates) -> dict[str, Any]:
    prices = shared(venue, history)
    chosen = positions(prices, venue_rates, history)
    if not chosen:
        return {"cells": [], "same_position": {}, "verdict": "insufficient"}
    ours, theirs = _held(chosen, prices, venue_rates), _held(chosen, history, history_rates)
    parts = {part: (factors.combine(ours, part=part), factors.combine(theirs, part=part)) for part in ("net", "gross", "funding", "cost")}
    mean = lambda part, side, name: statistics.fmean(parts[part][side][name].values()) * BPS  # noqa: E731
    cells = []
    for name in ("trend", "momentum", "carry", "together"):
        net, other = (parts["net"][side][name] for side in (0, 1))
        correlation = _correlation(net, other)
        cells.append({"name": name, "weeks": len(net), "since": factors._date(min(net)), "ours_bps": round(mean("net", 0, name), 1), "theirs_bps": round(mean("net", 1, name), 1),
                      "difference_bps": round(mean("net", 0, name) - mean("net", 1, name), 1), "price_bps": round(mean("gross", 0, name) - mean("gross", 1, name), 1),
                      "funding_bps": round(mean("funding", 1, name) - mean("funding", 0, name), 1), "cost_bps": round(mean("cost", 1, name) - mean("cost", 0, name), 1),
                      "largest_difference_bps": round(max(abs(net[day] - other[day]) for day in net) * BPS, 1), "correlation": None if correlation is None else round(correlation, 3)})
    there = {name: {day: history[name][day] for day in series} for name, series in prices.items()}
    return {"cells": cells, "same_position": {kind: _same_position(chosen[kind], factors.targets(there, history_rates, kind)) for kind in ("momentum", "carry")},
            "coins": len({name for kind in ("momentum", "carry") for weights in chosen[kind].values() for name in weights}),
            "verdict": verdict(parts["net"][0]["together"], parts["net"][1]["together"])}


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Does the candidate of H18 transfer to our venue? (H20; rule registered before any result here was computed, read-only)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- the same positions valued at our venue and at Binance, net of {factors.COST_BPS:g} bps per weight changed; averages in bps a week:")
    for cell in digest["cells"]:
        lines.append(f"  - {cell['name']}: {cell['weeks']} weeks since {cell['since']}; ours {cell['ours_bps']:+g}, theirs {cell['theirs_bps']:+g}, difference {cell['difference_bps']:+g} "
                     f"(price {cell['price_bps']:+g}, funding {cell['funding_bps']:+g}, cost {cell['cost_bps']:+g}; largest in one week {cell['largest_difference_bps']:g}); correlation {cell['correlation']}")
    if digest["cells"]:
        lines.append(f"- description only: {digest['coins']} coins were held; Binance's own signals would have chosen the same position for "
                     + " and ".join(f"{share:.0%} ({kind})" for kind, share in digest["same_position"].items()))
    return lines + [f"- three together: at least {MIN_WEEKS} weeks, correlation of {MIN_CORRELATION} or more and at most {MAX_SHORTFALL_BPS:g} bps a week worse -> {digest['verdict']}",
                    "- note: this reads the transfer, not the profit; a few weeks cannot confirm or reject the strategy"]


# ------------------------------------------------------------------------------------------------ data quality
def quality(venue: Prices, venue_rates: Rates, history: Prices, history_rates: Rates) -> dict[str, Any]:
    rows = []
    for name in sorted(venue):
        here, there = {day: candle for day, candle in venue[name].items() if day <= LAST_DAY}, history.get(name, {})
        if not here:
            continue
        first, both = min(here), sorted(day for day in here if day in there)
        gaps = [abs(here[day].close / there[day].close - 1) * BPS for day in both]
        paid_there = {when // DAY for when, _ in history_rates.get(name, ())}
        rows.append({"coin": name, "since": factors._date(first), "days": len(both), "missing_here": LAST_DAY - first + 1 - len(here), "missing_there": len(here) - len(both),
                     "median_gap_bps": round(statistics.median(gaps), 1) if gaps else None, "max_gap_bps": round(max(gaps), 1) if gaps else None,
                     "hours_without_funding": (LAST_DAY + 1 - first) * 24 - len({when for when, _ in venue_rates.get(name, ()) if first * DAY <= when < (LAST_DAY + 1) * DAY}),
                     "days_without_funding_there": sum(day not in paid_there for day in range(first, LAST_DAY + 1))})
    chosen = positions(shared(venue, history), venue_rates, history)
    return {"coins": rows, "weeks": len(chosen.get("momentum", ())), "since": factors._date(min(chosen["momentum"])) if chosen else None}


def render_quality(facts: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Data quality at both exchanges (before any result of H20 exists)", f"- {facts['weeks']} weeks with enough coins, the first on {facts['since']}",
             f"- per coin up to {factors._date(LAST_DAY)}: days at both; days missing here and there; difference of the daily closes; hours without funding here and days without it there"]
    return lines + [f"  - {row['coin'].replace('USDT', '')}: {row['days']} days since {row['since']}; missing {row['missing_here']} and {row['missing_there']}; closes differ by {row['median_gap_bps']} bps "
                    f"(median), {row['max_gap_bps']} (largest); without funding {row['hours_without_funding']} hours and {row['days_without_funding_there']} days" for row in facts["coins"]]


def collect(archive_db: str, history_db: str) -> list[str]:
    provider = PerpsPublicMarketDataProvider()
    lines = ["", "## Data of H20", f"- candles at Binance: {binance_history.collect_candles(binance_history.fetch, history_db)}"]
    lines += perps_history_backfill.render(perps_history_backfill.backfill(provider, archive_db, max_seconds=MARKS_SECONDS))
    found = contracts(archive_db)
    lines += perps_funding_backfill.render(perps_funding_backfill.backfill(provider, archive_db, max_seconds=FUNDING_SECONDS, first=sorted(series.symbol for series in found.values()), only_first=True))
    return lines + [f"- funding at Binance: {binance_history.collect_funding(binance_history.fetch, history_db, sorted({name.split('#')[0] for name in found}))}"]


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Compare the H18 rule at our venue and at Binance (H20, read-only)")
    parser.add_argument("stage", choices=("collect", "quality", "study"), help="download, judge the data, or read the comparison")
    parser.add_argument("--archive", required=True, help="SQLite file with our venue's hourly marks and funding")
    parser.add_argument("--history", required=True, help="SQLite file with Binance's archive")
    parser.add_argument("--summary", help="also append the report to this file")
    args = parser.parse_args(argv)
    if args.stage == "collect":
        lines = collect(args.archive, args.history)
    else:
        world = (*load_venue(args.archive), *binance_history.load(args.history))
        if not all(world):
            lines = render({"status": "no_data", "reason": "prices or funding of one of the exchanges are missing"})
        else:
            lines = render_quality(quality(*world)) if args.stage == "quality" else render({"status": "ok", **evaluate(*world)})
    report = "\n".join(lines)
    print(report)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
