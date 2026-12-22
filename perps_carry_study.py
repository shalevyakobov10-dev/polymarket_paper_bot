"""Does the side that is paid funding still earn after the price has moved? (hypothesis H14; read-only, no orders)

The rule was registered in ``research/hypotheses-registry-he.md`` on 2026-12-22, before the funding history since launch
was downloaded, and the constants below must match it (a test checks that). In short:

* Every UTC day, the signal is the median settlement of the previous 72 hours, so a short spike is not a signal. When it
  is at least the threshold, hold the paid side for 24 hours: short when longs pay, long when shorts pay.
* A day earns the move of the mark, plus the settlements actually published while the position was held, minus a full
  round trip whenever a position opens or turns. The price and funding parts are reported separately, because a large
  payment is often just the price of a move the market expects.
* One equal-weighted portfolio return per day. Candidate: at least 60 days, net t >= 3, and positive in both the first
  60% and the last 40% of the days.
* The verdicts use the days up to the first reading (2026-12-22). Later days are reported beside them and never change
  them, so a borderline result cannot turn into a candidate just because the study is run again every few hours.
* The hedged version keeps only shorts of assets that can be bought outside Polymarket and assumes a perfect hedge, so
  it earns the settlements minus the cost of both legs. It says whether a paper model with real quotes of the outside
  leg is worth building. It needs a second venue and the owner's decision, and does not model liquidation of the short
  or a price gap between the venues.

Prices are hourly marks, not executable quotes. A candidate is never approval to trade.
"""
from __future__ import annotations

import sqlite3
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import perps_funding_backfill
from perps_horizon_study import _fmt
from perps_structure_study import describe

THRESHOLDS_BPS_H = (0.25, 0.5)
SIGNAL_HOURS = 72
MIN_SIGNAL_HOURS = 48
MIN_SETTLEMENTS = 22  # of the 24 in a day
COST_BPS = 16.0
MIN_DAYS = 60
FLAG_T = 3.0
FIRST_SHARE = 0.6
HEDGED_THRESHOLD_BPS_H = 0.25
HEDGED_COST_BPS = 26.0  # 16 for the perp and 10 for the outside leg
HEDGED_MIN_ANNUAL_PCT = 10.0
HEDGEABLE = frozenset(f"{name}-USD" for name in (
    "AAPL AMD AMZN ARM ASML AVGO BABA COIN CRCL CRWV DELL GOOG HOOD INTC META MRVL MSFT MSTR MU NBIS NET NVDA ORCL PLTR QCOM "
    "RKLB SNDK TSLA TSM ZM SP500 NAS100 SOXL EWY GOLD SILVER BTC ETH SOL").split())
TABLE_LINES = 12
HOUR = 3600
DAY = 24 * HOUR
SAMPLE_END_DAY = 1_797_984_000 // DAY  # 2026-12-23T00:00:00Z
BPS = 1e4
YEAR_PCT_PER_DAILY_BPS = 365 / 100
YEAR_PCT_PER_HOURLY_RATE = 24 * 365 * 100

ByHour = Mapping[int, float]


def position_days(marks: ByHour, funding: ByHour, threshold_bps_h: float) -> dict[int, dict[str, Any]]:
    """``{UTC day: position}`` for every day on which the rule holds one instrument."""
    out: dict[int, dict[str, Any]] = {}
    if not marks:
        return out
    for day in range(min(marks) // DAY, max(marks) // DAY + 1):
        start, end = day * DAY, (day + 1) * DAY
        entry, exit_price = marks.get(start), marks.get(end)
        if entry is None or exit_price is None:
            continue
        past = [funding[hour] for hour in range(start - (SIGNAL_HOURS - 1) * HOUR, start + HOUR, HOUR) if hour in funding]
        paid = [funding[hour] for hour in range(start + HOUR, end + HOUR, HOUR) if hour in funding]
        if len(past) < MIN_SIGNAL_HOURS or len(paid) < MIN_SETTLEMENTS:
            continue
        signal = statistics.median(past) * BPS
        if abs(signal) < threshold_bps_h - 1e-9:
            continue
        side = -1 if signal > 0 else 1
        previous = out.get(day - 1)
        out[day] = {"side": side, "opened": previous is None or previous["side"] != side,
                    "price_bps": side * (exit_price / entry - 1.0) * BPS, "funding_bps": -side * sum(paid) * BPS}
    return out


def net_bps(row: Mapping[str, Any]) -> float:
    return row["price_bps"] + row["funding_bps"] - (COST_BPS if row["opened"] else 0.0)


def hedged_net_bps(row: Mapping[str, Any]) -> float:
    return row["funding_bps"] - (HEDGED_COST_BPS if row["opened"] else 0.0)


def split(values: Sequence[float]) -> tuple[Sequence[float], Sequence[float]]:
    cut = int(len(values) * FIRST_SHARE)
    return values[:cut], values[cut:]


def verdict(values: Sequence[float]) -> str:
    """The registered rule for the unhedged version, on net returns per day."""
    if len(values) < MIN_DAYS:
        return "insufficient"
    t = describe(values).get("t")
    return "candidate" if t is not None and t >= FLAG_T and min(map(statistics.fmean, split(values))) > 0 else "not_supported"


def hedged_verdict(values: Sequence[float]) -> str:
    """The registered rule for the hedged version: the level of the income, not its t statistic, decides."""
    if len(values) < MIN_DAYS:
        return "insufficient"
    enough = statistics.fmean(values) * YEAR_PCT_PER_DAILY_BPS >= HEDGED_MIN_ANNUAL_PCT
    return "worth_a_paper_model" if enough and min(map(statistics.fmean, split(values))) > 0 else "not_supported"


def _portfolio(held: Mapping[str, Mapping[int, Mapping[str, Any]]], net) -> dict[str, Any]:
    """Equal-weighted daily portfolio of ``{symbol: {day: position}}``."""
    by_day: dict[int, list[Mapping[str, Any]]] = {}
    for days in held.values():
        for day, row in days.items():
            by_day.setdefault(day, []).append(row)
    mean = lambda value: [statistics.fmean(value(row) for row in by_day[day]) for day in sorted(by_day)]  # noqa: E731
    values = mean(net)
    first, last = split(values)
    return {
        "days": len(values), "positions_per_day": round(sum(map(len, by_day.values())) / len(by_day), 2) if by_day else 0.0,
        "price_bps": describe(mean(lambda row: row["price_bps"])), "funding_bps": describe(mean(lambda row: row["funding_bps"])),
        "net_bps": describe(values), "first_part_bps": describe(first), "last_part_bps": describe(last), "values": values,
        "by_instrument": sorted(({
            "symbol": symbol, "days": len(days), "short_days": sum(1 for row in days.values() if row["side"] < 0),
            "price_bps": round(statistics.fmean(row["price_bps"] for row in days.values()), 2),
            "funding_bps": round(statistics.fmean(row["funding_bps"] for row in days.values()), 2),
            "net_bps": round(statistics.fmean(map(net, days.values())), 2),
        } for symbol, days in held.items() if days), key=lambda item: (-item["days"], item["symbol"])),
    }


def _table_row(symbol: str, category: str, funding: ByHour) -> dict[str, Any]:
    month_start = max(funding) - 30 * DAY
    recent = [rate for hour, rate in funding.items() if hour > month_start]
    return {"symbol": symbol, "category": category, "hours": len(funding),
            "since": datetime.fromtimestamp(min(funding), timezone.utc).date().isoformat(),
            "annual_pct": round(statistics.fmean(funding.values()) * YEAR_PCT_PER_HOURLY_RATE, 1),
            "annual_median_pct": round(statistics.median(funding.values()) * YEAR_PCT_PER_HOURLY_RATE, 1),
            "annual_last_30d_pct": round(statistics.fmean(recent) * YEAR_PCT_PER_HOURLY_RATE, 1),
            "longs_paid_share": round(sum(1 for rate in funding.values() if rate > 0) / len(funding), 3)}


def load(archive_db: str | Path) -> list[tuple[str, str, dict[int, float], dict[int, float]]]:
    """``(symbol, category, marks, funding)`` for every instrument that has both."""
    funding = perps_funding_backfill.load_funding(archive_db)
    if not funding:
        return []
    conn = sqlite3.connect(f"file:{Path(archive_db)}?mode=ro", uri=True)
    try:
        rows = conn.execute("SELECT instrument_id, symbol, category, hour_ts, mark_price FROM perps_hourly_marks").fetchall()
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()
    out: dict[int, tuple[str, str, dict[int, float], dict[int, float]]] = {}
    for instrument_id, symbol, category, hour_ts, mark in rows:
        if instrument_id in funding:
            out.setdefault(instrument_id, (symbol, category, {}, funding[instrument_id]))[2][hour_ts] = float(mark)
    return sorted(out.values(), key=lambda item: item[0])


def _judged(held: Mapping[str, Mapping[int, Mapping[str, Any]]], net, judge) -> dict[str, Any]:
    """The registered verdict on the days of the first reading, with the days since then beside it."""
    part = lambda keep: _portfolio({symbol: {day: row for day, row in days.items() if keep(day)} for symbol, days in held.items()}, net)  # noqa: E731
    sample, later = part(lambda day: day < SAMPLE_END_DAY), part(lambda day: day >= SAMPLE_END_DAY)
    values = sample.pop("values")
    return {**sample, "verdict": judge(values), "annual_pct": round(statistics.fmean(values) * YEAR_PCT_PER_DAILY_BPS, 1) if values else None,
            "later": {key: later[key] for key in ("days", "price_bps", "funding_bps", "net_bps")}}


def run(archive_db: str | Path) -> dict[str, Any]:
    data = load(archive_db)
    if not data:
        return {"status": "no_data", "reason": "no backfilled funding yet"}
    cells = [{"threshold_bps_h": threshold,
              **_judged({symbol: position_days(marks, funding, threshold) for symbol, _, marks, funding in data}, net_bps, verdict)}
             for threshold in THRESHOLDS_BPS_H]
    shorts = {symbol: {day: row for day, row in position_days(marks, funding, HEDGED_THRESHOLD_BPS_H).items() if row["side"] < 0}
              for symbol, _, marks, funding in data if symbol in HEDGEABLE}
    return {"status": "ok", "hypothesis": "H14", "registered": "2026-12-22", "cells": cells,
            "hedged": {"threshold_bps_h": HEDGED_THRESHOLD_BPS_H, **_judged(shorts, hedged_net_bps, hedged_verdict)},
            "instruments": sorted((_table_row(symbol, category, funding) for symbol, category, _, funding in data),
                                  key=lambda row: -abs(row["annual_pct"]))}


def _contributors(cell: Mapping[str, Any]) -> list[str]:
    return [f"    - {row['symbol']}: {row['days']} days ({row['short_days']} short), funding {row['funding_bps']:+}, price {row['price_bps']:+}, "
            f"net {row['net_bps']:+} bps a day" for row in cell["by_instrument"][:TABLE_LINES]]


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps funding carry since launch (H14; rule registered before the history was read, read-only)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append("- funding a long paid, % of the position per year (negative: longs were paid), largest since launch:")
    lines.extend(f"  - {row['symbol']} [{row['category']}] since {row['since']}: mean {row['annual_pct']}%, median {row['annual_median_pct']}%, "
                 f"last 30 days {row['annual_last_30d_pct']}%, longs paid in {row['longs_paid_share']:.0%} of hours"
                 for row in digest["instruments"][:TABLE_LINES])
    lines.append(f"- hold the paid side for a day, equal weights, {COST_BPS:g} bps when a position opens or turns (bps per day):")
    for cell in digest["cells"]:
        lines.append(f"  - median funding >= {cell['threshold_bps_h']:g} bps/h: {cell['days']} days, {cell['positions_per_day']} positions a day; "
                     f"funding {_fmt(cell['funding_bps'])}; price {_fmt(cell['price_bps'])}; net {_fmt(cell['net_bps'])}; "
                     f"first 60% {_fmt(cell['first_part_bps'])}; last 40% {_fmt(cell['last_part_bps'])} -> {cell['verdict']}")
        lines.extend(_contributors(cell))
    hedged = digest["hedged"]
    lines.append(f"- shorts of assets that can be bought elsewhere, assuming a perfect hedge and {HEDGED_COST_BPS:g} bps per opening: {hedged['days']} days, "
                 f"{hedged['annual_pct']}% a year of the position; first 60% {_fmt(hedged['first_part_bps'])}; last 40% "
                 f"{_fmt(hedged['last_part_bps'])} -> {hedged['verdict']}")
    lines.extend(_contributors(hedged))
    if any(part["later"]["days"] for part in (*digest["cells"], hedged)):
        lines.append("- days after the first reading, for information only (they never change the verdicts above):")
        lines.extend(f"  - {name}: {part['later']['days']} days; funding {_fmt(part['later']['funding_bps'])}; price {_fmt(part['later']['price_bps'])}; "
                     f"net {_fmt(part['later']['net_bps'])}" for name, part in
                     [*((f"median funding >= {cell['threshold_bps_h']:g} bps/h", cell) for cell in digest["cells"]), ("hedged shorts", hedged)])
    lines.append("- note: the hedged line ignores price moves by assumption, needs a second venue and the owner's decision; nothing here is approval to trade")
    return lines
