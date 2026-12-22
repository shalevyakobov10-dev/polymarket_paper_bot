"""Slow and cross-sectional momentum on the backfilled hourly Perps marks (hypothesis H12; read-only, no orders).

The rule was registered in ``research/hypotheses-registry-he.md`` on 2026-12-22, before any backfilled price was read,
and the constants below must match it (a test checks that). In short:

* Windows are UTC-aligned and never overlap; the signal is the return over the previous window of the same length.
* ``ts`` takes the sign of that return. ``xs`` takes its sign relative to the median instrument in the window, so a move
  of the whole market cancels out. Momentum follows the sign, contrarian fades it.
* One equal-weighted portfolio return per window, so instruments that move together do not inflate the t statistic.
* A round trip is paid when a position opens or changes direction (a missing window closes it). Every long also pays
  the venue's usual funding rate; shorts are credited nothing.
* A cell is a candidate only if the net result after 16 bps has t >= 3 on the full sample AND is positive in both the
  first 60% and the last 40% of the windows. A candidate still needs a forward test with real funding and per-instrument
  costs; it is never approval to trade.

Prices are hourly marks, not executable quotes, and there is no latency, sizing or liquidation model.
"""
from __future__ import annotations

import statistics
from pathlib import Path
from typing import Any, Mapping, Sequence

import perps_horizon_study as horizon
from perps_structure_study import Series, describe

HORIZONS_H: tuple[int, ...] = (1, 4, 12, 24, 72, 168)
CONSTRUCTIONS = ("ts", "xs")
DIRECTIONS = {"momentum": 1, "contrarian": -1}
COST_BPS: tuple[float, ...] = (9.0, 16.0)
DECISION_COST_BPS = 16.0
LONG_FUNDING_BPS_PER_H = 0.125
MIN_INSTRUMENTS = 10
MIN_WINDOWS = 20
FLAG_T = 3.0
DISCOVERY_SHARE = 0.6

Windows = Mapping[int, Mapping[int, tuple[float, float]]]  # window -> instrument -> (previous return, next return) in bps


def windows_by_instrument(series_list: Sequence[Series], horizon_h: int) -> dict[int, dict[int, tuple[float, float]]]:
    table: dict[int, dict[int, tuple[float, float]]] = {}
    for series in series_list:
        for k, returns in horizon.instrument_windows(series, horizon_h * horizon.HOUR, horizon.Config()).items():
            table.setdefault(k, {})[series.instrument_id] = returns
    return dict(sorted(table.items()))


def portfolio_returns(windows: Windows, horizon_h: int, construction: str, direction: int, *, cost_bps: float,
                      long_funding_bps_per_h: float = LONG_FUNDING_BPS_PER_H,
                      min_instruments: int = MIN_INSTRUMENTS) -> dict[int, float]:
    """Equal-weighted net return in bps per window."""
    out: dict[int, float] = {}
    held: dict[int, int] = {}
    held_window = None
    for k, members in windows.items():
        if len(members) < min_instruments:
            continue
        center = statistics.median(previous for previous, _ in members.values()) if construction == "xs" else 0.0
        if held_window != k - 1:
            held = {}
        positions, values = {}, []
        for instrument_id, (previous, following) in members.items():
            side = direction * ((previous > center) - (previous < center))
            if side == 0:
                continue
            positions[instrument_id] = side
            net = side * following
            if held.get(instrument_id) != side:
                net -= cost_bps
            if side > 0:
                net -= long_funding_bps_per_h * horizon_h
            values.append(net)
        held, held_window = positions, k
        if values:
            out[k] = statistics.fmean(values)
    return out


def split(values: Sequence[float]) -> tuple[Sequence[float], Sequence[float]]:
    cut = int(len(values) * DISCOVERY_SHARE)
    return values[:cut], values[cut:]


def verdict(values: Sequence[float]) -> str:
    """The registered decision rule, applied to net returns at the decision cost."""
    if len(values) < MIN_WINDOWS:
        return "insufficient"
    t = describe(values).get("t")
    strong = t is not None and t >= FLAG_T
    return "candidate" if strong and all(statistics.fmean(part) > 0 for part in split(values)) else "not_supported"


def study(series_list: Sequence[Series]) -> dict[str, Any]:
    cells: list[dict[str, Any]] = []
    for horizon_h in HORIZONS_H:
        windows = windows_by_instrument(series_list, horizon_h)
        for construction in CONSTRUCTIONS:
            for name, direction in DIRECTIONS.items():
                net = {cost: list(portfolio_returns(windows, horizon_h, construction, direction, cost_bps=cost).values())
                       for cost in COST_BPS}
                gross = portfolio_returns(windows, horizon_h, construction, direction, cost_bps=0.0, long_funding_bps_per_h=0.0)
                decision = net[DECISION_COST_BPS]
                discovery, holdout = split(decision)
                cells.append({
                    "horizon_h": horizon_h, "construction": construction, "direction": name, "windows": len(decision),
                    "gross_bps": describe(list(gross.values())),
                    **{f"net_{cost:g}bps": describe(values) for cost, values in net.items()},
                    "discovery_net_bps": describe(discovery), "holdout_net_bps": describe(holdout),
                    "verdict": verdict(decision),
                })
    return {
        "status": "ok" if any(cell["windows"] for cell in cells) else "no_data",
        "hypothesis": "H12", "registered": "2026-12-22", "instruments": len(series_list),
        "span": horizon._span(series_list), "cells": cells,
        "candidates": [f"{c['horizon_h']}h {c['construction']} {c['direction']}" for c in cells if c["verdict"] == "candidate"],
    }


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps slow and cross-sectional momentum (H12; registered before the data was read, hourly marks since launch)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', 'no backfilled marks')}"]
    span = digest["span"]
    lines.append(f"- data: {digest['instruments']} instruments, {span['first']} .. {span['last']} ({span['days']} days)")
    lines.append(f"- net = after {DECISION_COST_BPS:g} bps per round trip on entries/flips and {LONG_FUNDING_BPS_PER_H} bps/h funding on longs; "
                 f"candidate = t >= {FLAG_T:g} and positive in the first 60% and the last 40%")
    for c in digest["cells"]:
        show = lambda key: horizon._fmt(c[key])  # noqa: E731
        lines.append(f"  - {c['horizon_h']}h {c['construction']} {c['direction']}: gross {show('gross_bps')}; net {show('net_16bps')}; "
                     f"first 60% {show('discovery_net_bps')}; last 40% {show('holdout_net_bps')} -> {c['verdict']}")
    lines.append(f"- candidates: {', '.join(digest['candidates']) or 'none'} (of {len(digest['cells'])} cells)")
    lines.append("- note: a candidate is a lead for a forward test on data after 2026-12-22 with real funding and per-instrument "
                 "costs, not evidence of an edge and never approval to trade")
    return lines


def run(archive_db: str | Path) -> dict[str, Any]:
    import perps_history_backfill

    return study(perps_history_backfill.load_series(archive_db))
