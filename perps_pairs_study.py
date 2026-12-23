"""Do linked Perps come back together after they drift apart? (hypothesis H16; read-only, no orders)

The rule was registered in ``research/hypotheses-registry-he.md`` on 2026-12-22, before a single gap was read, and the
constants below must match it (a test checks that). In short:

* Eight fixed pairs with a common driver: one company listed twice, an ETF and a main holding, two crude benchmarks...
* Every hour, z is the log price ratio measured against its own last 168 hours. At |z| >= 2, sell the dear contract and
  buy the cheap one with the same amount. Leave when z crosses zero or after 72 hours, and enter again only after |z|
  has been below 2.
* Every trade happens one hour after its signal. A mark that jumps for a moment would otherwise look like a profit.
* A round trip costs 32 bps for both legs together, plus the funding both legs were actually charged.
* One return per UTC day, days without a position included. Candidate: at least 60 days and 20 trades, net t >= 3, and
  positive in both the first 60% and the last 40% of the days up to 2026-12-22. Later days never change the verdict.

A result in bps is relative to the amount in one leg. Prices are hourly marks, not executable quotes, so a candidate is
a lead for a forward test at our own bid and ask, never approval to trade.
"""
from __future__ import annotations

import math
import sqlite3
import statistics
from collections import deque
from pathlib import Path
from typing import Any, Mapping, Sequence

import perps_funding_backfill
from perps_horizon_study import _fmt
from perps_structure_study import describe

SAME_COMPANY = ("SKHYNIX-USD", "SKHY-USD")  # the Korean share and the Nasdaq ADR of SK hynix
PAIRS = (SAME_COMPANY, ("SAMSUNG-USD", "SKHYNIX-USD"), ("DRAM-USD", "MU-USD"), ("EWY-USD", "SAMSUNG-USD"),
         ("WTIOIL-USD", "BRENTOIL-USD"), ("SP500-USD", "NAS100-USD"), ("GOLD-USD", "SILVER-USD"), ("BTC-USD", "ETH-USD"))
LOOKBACK_H = 168
MIN_LOOKBACK_H = 150
ENTRY_Z = 2.0
MAX_HOLD_H = 72
COST_BPS = 32.0
MIN_DAYS = 60
MIN_TRADES = 20
FLAG_T = 3.0
FIRST_SHARE = 0.6
SAMPLE_END = 1_797_984_000  # 2026-12-23T00:00:00Z
HOUR = 3600
DAY = 24 * HOUR
BPS = 1e4

ByHour = Mapping[int, float]


def z_scores(ratio: ByHour) -> dict[int, float]:
    """``{hour: z}`` of the log ratio against its last ``LOOKBACK_H`` hours, itself included."""
    out: dict[int, float] = {}
    base = ratio[min(ratio)]
    window: deque[tuple[int, float]] = deque()
    total = squares = 0.0
    for hour in sorted(ratio):
        value = ratio[hour] - base
        window.append((hour, value))
        total, squares = total + value, squares + value * value
        while window[0][0] <= hour - LOOKBACK_H * HOUR:
            _, old = window.popleft()
            total, squares = total - old, squares - old * old
        n = len(window)
        if n < MIN_LOOKBACK_H:
            continue
        mean = total / n
        variance = (squares - n * mean * mean) / (n - 1)
        if variance > 1e-14:
            out[hour] = (value - mean) / math.sqrt(variance)
    return out


def trade_pair(a: ByHour, b: ByHour, funding_a: ByHour, funding_b: ByHour) -> dict[str, Any]:
    """Run the frozen rule on one pair: finished trades, and the result of every day on which the rule could trade."""
    known = sorted(a.keys() & b.keys())
    trades: list[dict[str, Any]] = []
    if len(known) < MIN_LOOKBACK_H:
        return {"trades": trades, "daily": {}, "open_at_end": False, "largest_move_bps": 0.0}
    ratio = {hour: math.log(a[hour] / b[hour]) for hour in known}
    z = z_scores(ratio)
    daily = {hour // DAY: 0.0 for hour in z}
    position: dict[str, Any] | None = None
    armed, entry_signal, exit_signal, previous = True, None, False, known[0]
    for hour in known:
        if position:
            side = position["side"]
            move = side * ((a[hour] - a[previous]) / position["price_a"] - (b[hour] - b[previous]) / position["price_b"]) * BPS
            funding = 0.0
            for settled in range(previous + HOUR, hour + HOUR, HOUR):
                for rate, leg_side in ((funding_a.get(settled), side), (funding_b.get(settled), -side)):
                    if rate is None:
                        position["missing_settlements"] += 1
                    else:
                        funding -= leg_side * rate * BPS
            position["gross_bps"] += move
            position["funding_bps"] += funding
            earned_on = (hour - 1) // DAY  # the hour that ends at midnight belongs to the day before
            daily[earned_on] = daily.get(earned_on, 0.0) + move + funding
            if exit_signal:
                trades.append({**{key: position[key] for key in ("side", "entry", "gross_bps", "funding_bps", "missing_settlements")},
                               "exit": hour, "net_bps": position["gross_bps"] + position["funding_bps"] - COST_BPS})
                position, exit_signal = None, False
        elif entry_signal and entry_signal[0] == hour - HOUR:
            position = {"side": entry_signal[1], "entry": hour, "price_a": a[hour], "price_b": b[hour],
                        "gross_bps": 0.0, "funding_bps": 0.0, "missing_settlements": 0}
            daily[hour // DAY] = daily.get(hour // DAY, 0.0) - COST_BPS
            armed = False
        entry_signal = None
        score = z.get(hour)
        if position:
            crossed = score is not None and score * position["side"] >= 0
            exit_signal = crossed or hour + HOUR - position["entry"] >= MAX_HOLD_H * HOUR
        elif score is not None:
            if abs(score) < ENTRY_Z:
                armed = True
            elif armed:
                entry_signal = (hour, -1 if score > 0 else 1)
        previous = hour
    return {"trades": trades, "daily": daily, "open_at_end": position is not None,
            "largest_move_bps": round(max(abs(ratio[later] - ratio[earlier]) for earlier, later in zip(known, known[1:])) * BPS, 1)}


def split(values: Sequence[float]) -> tuple[Sequence[float], Sequence[float]]:
    cut = int(len(values) * FIRST_SHARE)
    return values[:cut], values[cut:]


def verdict(values: Sequence[float], trades: int) -> str:
    """The registered decision on net returns per day."""
    if len(values) < MIN_DAYS or trades < MIN_TRADES:
        return "insufficient"
    t = describe(values).get("t")
    return "candidate" if t is not None and t >= FLAG_T and min(map(statistics.fmean, split(values))) > 0 else "not_supported"


def load(archive_db: str | Path) -> dict[str, tuple[dict[int, float], dict[int, float]]]:
    """``{symbol: (marks, funding)}`` for the contracts of the pairs that have stored marks."""
    path = Path(archive_db)
    if not path.is_file():
        return {}
    symbols = sorted({symbol for pair in PAIRS for symbol in pair})
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = conn.execute(f"SELECT symbol, instrument_id, hour_ts, mark_price FROM perps_hourly_marks WHERE symbol IN ({','.join('?' * len(symbols))})",
                            symbols).fetchall()
    except sqlite3.OperationalError:
        return {}
    finally:
        conn.close()
    funding = perps_funding_backfill.load_funding(archive_db)
    out: dict[str, tuple[dict[int, float], dict[int, float]]] = {}
    for symbol, instrument_id, hour, price in rows:
        out.setdefault(symbol, ({}, funding.get(instrument_id, {})))[0][hour] = float(price)
    return out


def _name(pair: tuple[str, str]) -> str:
    return "/".join(symbol.removesuffix("-USD") for symbol in pair)


def _cell(name: str, results: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Equal weights over the pairs that could trade on each day."""
    by_day: dict[int, list[float]] = {}
    for result in results:
        for day, value in result["daily"].items():
            by_day.setdefault(day, []).append(value)

    def part(keep) -> tuple[list[float], int]:
        return ([statistics.fmean(by_day[day]) for day in sorted(by_day) if keep(day * DAY)],
                sum(1 for result in results for trade in result["trades"] if keep(trade["entry"])))

    values, trades = part(lambda when: when < SAMPLE_END)
    later, later_trades = part(lambda when: when >= SAMPLE_END)
    first, last = split(values)
    return {"name": name, "pairs": len(results), "days": len(values), "trades": trades, "net_bps": describe(values),
            "first_part_bps": describe(first), "last_part_bps": describe(last), "verdict": verdict(values, trades),
            "later": {"days": len(later), "trades": later_trades, "net_bps": describe(later)}}


def _pair_row(pair: tuple[str, str], result: Mapping[str, Any]) -> dict[str, Any]:
    trades = [trade for trade in result["trades"] if trade["entry"] < SAMPLE_END]
    mean = lambda key: round(statistics.fmean(trade[key] for trade in trades), 1) if trades else None  # noqa: E731
    return {"pair": _name(pair), "trades": len(trades), "gross_bps": mean("gross_bps"), "funding_bps": mean("funding_bps"), "net_bps": mean("net_bps"),
            "win_share": round(sum(1 for trade in trades if trade["net_bps"] > 0) / len(trades), 2) if trades else None,
            "hours": round(statistics.fmean((trade["exit"] - trade["entry"]) / HOUR for trade in trades), 1) if trades else None,
            "daily_net_bps": describe([value for day, value in sorted(result["daily"].items()) if day * DAY < SAMPLE_END]),
            "missing_settlements": sum(trade["missing_settlements"] for trade in trades), "largest_move_bps": result["largest_move_bps"]}


def run(archive_db: str | Path) -> dict[str, Any]:
    data = load(archive_db)
    results = {}
    for pair in PAIRS:
        if all(symbol in data for symbol in pair):
            (a, funding_a), (b, funding_b) = (data[symbol] for symbol in pair)
            result = trade_pair(a, b, funding_a, funding_b)
            if result["daily"]:
                results[pair] = result
    if not results:
        return {"status": "no_data", "reason": "no pair has a week of hourly marks yet"}
    return {"status": "ok", "hypothesis": "H16", "registered": "2026-12-22",
            "cells": [_cell(_name(SAME_COMPANY), [results[SAME_COMPANY]] if SAME_COMPANY in results else []),
                      _cell(f"all {len(results)} pairs", list(results.values()))],
            "pairs": [_pair_row(pair, result) for pair, result in results.items()],
            "missing_pairs": [_name(pair) for pair in PAIRS if pair not in results]}


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps pairs: do linked contracts come back together? (H16; rule registered before any gap was read, read-only)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- sell the dear one and buy the cheap one at |z| >= {ENTRY_Z:g} over {LOOKBACK_H} hours, trade an hour after the signal, leave at z = 0 or after "
                 f"{MAX_HOLD_H} hours, {COST_BPS:g} bps per round trip of both legs, published funding (bps of one leg, per day):")
    for cell in digest["cells"]:
        lines.append(f"  - {cell['name']}: {cell['days']} days, {cell['trades']} trades; net {_fmt(cell['net_bps'])}; first 60% {_fmt(cell['first_part_bps'])}; "
                     f"last 40% {_fmt(cell['last_part_bps'])} -> {cell['verdict']}")
        if cell["later"]["days"]:
            lines.append(f"    - since then, for information only: {cell['later']['days']} days, {cell['later']['trades']} trades; net {_fmt(cell['later']['net_bps'])}")
    lines.append("- per pair, description only (bps per trade):")
    for row in digest["pairs"]:
        if not row["trades"]:
            lines.append(f"  - {row['pair']}: no finished trades; largest hourly move {row['largest_move_bps']:g} bps")
            continue
        lines.append(f"  - {row['pair']}: {row['trades']} trades of {row['hours']:g} hours; gross {row['gross_bps']:+}, funding {row['funding_bps']:+}, net {row['net_bps']:+}, "
                     f"{row['win_share']:.0%} profitable; per day {_fmt(row['daily_net_bps'])}; largest hourly move {row['largest_move_bps']:g} bps"
                     + (f"; {row['missing_settlements']} settlements unknown" if row["missing_settlements"] else ""))
    if digest["missing_pairs"]:
        lines.append(f"- no data yet: {', '.join(digest['missing_pairs'])}")
    lines.append("- note: hourly marks, not executable quotes; a candidate is a lead for a forward test at our own bid and ask, never approval to trade")
    return lines
