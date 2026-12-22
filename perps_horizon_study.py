"""Read-only study of hour-scale predictability in the archived public Perps history (hypothesis H11).

Why it exists: at 30-second resolution the momentum rule and its mirror both lose after costs (H1-H3), because a round
trip costs about 9..16 bps while the typical move over minutes is a few bps. Costs are a fixed amount per trade, the
size of a move grows with the holding time, so the first honest question for a Perps-first bot is whether *slower*
signals (hours instead of minutes) have anything to pay for the cost. This module answers it descriptively, with a rule
that is frozen here, before the data is read:

* Horizons H in {1h, 4h, 12h}. Windows are aligned to UTC multiples of H, so outcomes never overlap.
* Signal at the start of a window t0: the sign of the mark-price return over the previous window [t0-H, t0].
  Momentum goes with that sign for the next window [t0, t0+H]; the mirror image (contrarian) goes against it.
* Marks are read at the three times from the last stored snapshot at or before the time, and a window is used only if
  each of the three snapshots is at most ``MAX_STALENESS_S`` old (no bridging of data gaps).
* Each window yields one equal-weighted portfolio return over the instruments that have a valid window (at least
  ``MIN_INSTRUMENTS``), so the t statistic is computed on a time series and is not inflated by instruments that move
  together. Windows are non-overlapping; the signal of a window is the outcome of the one before, which is fine
  for a test of the outcome mean.
* Cost is the reference round trip of the structure study (9 and 16 bps), paid in two ways: ``every window`` (the worst
  case, a fresh round trip each window) and ``on flips`` (a position that keeps its direction into the next window is
  not re-traded; a direction change costs one round trip: close + open).
* Only ``|t| >= 3`` is flagged and the report says so: with 3 horizons x 2 signals x 2 costs (and more cells per
  instrument) some cells look good by chance, in-sample, over a few days. Nothing here is validation or approval.

It also prints, per horizon, the accuracy a sign rule would need just to pay the cost: with an average absolute move of
``m`` bps and a round trip of ``c`` bps the break-even hit rate is ``0.5 + c / (2 m)``. That number is a property of
the market and the cost, so it can be tracked while the sample grows, and it shows where slower trading starts to make
sense at all.

It opens the archive read-only (through ``perps_structure_study.load_series``), has no network, credential or order
code, and never writes to the archive. Funding is ignored (see H8 for the funding study).
"""
from __future__ import annotations

import bisect
import json
import math
import sqlite3
import statistics
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from perps_structure_study import Series, describe

BPS = 1e4
HORIZONS_H: tuple[int, ...] = (1, 4, 12)
COST_BPS: tuple[float, ...] = (9.0, 16.0)
MAX_STALENESS_S = 180.0
MIN_INSTRUMENTS = 3
MIN_WINDOWS = 20  # below this a horizon is reported as insufficient (no t statistic is shown as evidence)
MIN_INSTRUMENT_WINDOWS = 12
FLAG_T = 3.0
DETAIL_LINES = 10  # per horizon in the text report; the JSON digest keeps every instrument
HOUR = 3600.0


@dataclass(frozen=True)
class Config:
    horizons_h: tuple[int, ...] = HORIZONS_H
    cost_bps: tuple[float, ...] = COST_BPS
    max_staleness_s: float = MAX_STALENESS_S
    min_instruments: int = MIN_INSTRUMENTS
    min_windows: int = MIN_WINDOWS
    min_instrument_windows: int = MIN_INSTRUMENT_WINDOWS


def price_at(series: Series, when: float, max_staleness_s: float) -> float | None:
    """Mark of the last snapshot at or before ``when``; ``None`` if there is none or it is too old."""
    index = bisect.bisect_right(series.t, when) - 1
    if index < 0 or when - series.t[index] > max_staleness_s:
        return None
    return series.mark[index]


def _sign(value: float) -> int:
    return (value > 0) - (value < 0)


def instrument_windows(series: Series, horizon_s: float, config: Config) -> dict[int, tuple[float, float]]:
    """``{k: (previous_return_bps, next_return_bps)}`` for every aligned window k (start ``k * horizon_s``)."""
    if len(series.t) < 3:
        return {}
    first, last = series.t[0], series.t[-1]
    k_min = math.ceil((first + horizon_s) / horizon_s)  # the previous window must start inside the data
    k_max = math.floor((last - horizon_s) / horizon_s)  # the next window must end inside the data
    out: dict[int, tuple[float, float]] = {}
    for k in range(k_min, k_max + 1):
        t0 = k * horizon_s
        before = price_at(series, t0 - horizon_s, config.max_staleness_s)
        now = price_at(series, t0, config.max_staleness_s)
        after = price_at(series, t0 + horizon_s, config.max_staleness_s)
        if before is None or now is None or after is None or before <= 0 or now <= 0:
            continue
        out[k] = ((now / before - 1.0) * BPS, (after / now - 1.0) * BPS)
    return out


def _window_table(series_list: Sequence[Series], horizon_s: float, config: Config) -> dict[int, list[dict[str, Any]]]:
    """Per window k: one row per instrument with its signal sign, outcome and whether the direction flipped."""
    table: dict[int, list[dict[str, Any]]] = {}
    for series in series_list:
        windows = instrument_windows(series, horizon_s, config)
        for k, (previous, following) in windows.items():
            sign = _sign(previous)
            if sign == 0:
                continue  # no direction, no trade
            before = windows.get(k - 1)
            flipped = before is None or _sign(before[0]) != sign  # a gap or a new direction is paid for
            table.setdefault(k, []).append({
                "instrument_id": series.instrument_id, "symbol": series.symbol, "category": series.category,
                "sign": sign, "previous": previous, "next": following, "flip": flipped,
            })
    return table


def _portfolio_series(table: Mapping[int, Sequence[Mapping[str, Any]]], direction: int, cost_bps: float,
                      *, on_flips: bool, config: Config) -> list[float]:
    """Equal-weighted per-window return in bps for ``direction`` (+1 momentum, -1 contrarian)."""
    out: list[float] = []
    for k in sorted(table):
        rows = table[k]
        if len(rows) < config.min_instruments:
            continue
        values = []
        for row in rows:
            paid = cost_bps if (row["flip"] or not on_flips) else 0.0
            values.append(direction * row["sign"] * row["next"] - paid)
        out.append(statistics.fmean(values))
    return out


def breakeven(table: Mapping[int, Sequence[Mapping[str, Any]]], config: Config) -> dict[str, Any]:
    """Average absolute move and the hit rate a sign rule needs to pay each round-trip cost."""
    moves = [abs(row["next"]) for rows in table.values() if len(rows) >= config.min_instruments for row in rows]
    hits = [row["sign"] * row["next"] > 0 for rows in table.values() if len(rows) >= config.min_instruments
            for row in rows if row["next"] != 0]
    if not moves:
        return {"n": 0}
    mean_move = statistics.fmean(moves)
    result: dict[str, Any] = {
        "n": len(moves), "mean_abs_move_bps": round(mean_move, 2),
        "median_abs_move_bps": round(statistics.median(moves), 2),
        "momentum_hit_rate": round(sum(hits) / len(hits), 4) if hits else None,
    }
    for cost in config.cost_bps:
        needed = 0.5 + cost / (2.0 * mean_move) if mean_move > 0 else None
        result[f"needed_hit_rate_at_{cost:g}bps"] = None if needed is None else round(needed, 4)
    return result


def horizon_report(series_list: Sequence[Series], horizon_h: int, config: Config) -> dict[str, Any]:
    horizon_s = horizon_h * HOUR
    table = _window_table(series_list, horizon_s, config)
    gross = _portfolio_series(table, +1, 0.0, on_flips=False, config=config)
    windows = len(gross)
    report: dict[str, Any] = {
        "horizon_h": horizon_h, "windows": windows,
        "instruments": len({row["instrument_id"] for rows in table.values() for row in rows}),
        "sufficient": windows >= config.min_windows,
        "breakeven": breakeven(table, config),
        "signals": {},
    }
    for name, direction in (("momentum", +1), ("contrarian", -1)):
        cells: dict[str, Any] = {"gross_bps": describe(_portfolio_series(table, direction, 0.0, on_flips=False,
                                                                       config=config))}
        for cost in config.cost_bps:
            cells[f"net_every_window_{cost:g}bps"] = describe(
                _portfolio_series(table, direction, cost, on_flips=False, config=config))
            cells[f"net_on_flips_{cost:g}bps"] = describe(
                _portfolio_series(table, direction, cost, on_flips=True, config=config))
        report["signals"][name] = cells
    # Share of instrument-windows that paid a round trip under "on flips" (turnover of the sign rule).
    rows = [row for rs in table.values() if len(rs) >= config.min_instruments for row in rs]
    report["flip_share"] = round(sum(1 for r in rows if r["flip"]) / len(rows), 4) if rows else None
    # Per instrument, gross momentum only (the mirror image is its negative): descriptive, many cells.
    per: list[dict[str, Any]] = []
    by_instrument: dict[int, list[Mapping[str, Any]]] = {}
    for rs in table.values():
        for row in rs:
            by_instrument.setdefault(int(row["instrument_id"]), []).append(row)
    for instrument_id, instrument_rows in sorted(by_instrument.items()):
        values = [row["sign"] * row["next"] for row in instrument_rows]
        if len(values) < config.min_instrument_windows:
            continue
        d = describe(values)
        per.append({"instrument_id": instrument_id, "symbol": instrument_rows[0]["symbol"],
                    "category": instrument_rows[0]["category"], "windows": d["n"],
                    "momentum_gross_bps": d.get("mean"), "t": d.get("t")})
    report["instruments_detail"] = per
    return report


def _flags(reports: Sequence[Mapping[str, Any]]) -> list[str]:
    flags: list[str] = []
    for report in reports:
        if not report["sufficient"]:
            continue
        for name, cells in report["signals"].items():
            for key, cell in cells.items():
                t = cell.get("t")
                if t is not None and abs(t) >= FLAG_T and key != "gross_bps" and cell.get("mean", 0) > 0:
                    flags.append(f"{report['horizon_h']}h {name} {key}: mean {cell['mean']} bps t={t}")
        for item in report["instruments_detail"]:
            if item["t"] is not None and abs(item["t"]) >= FLAG_T:
                flags.append(f"{report['horizon_h']}h {item['symbol']} momentum gross: {item['momentum_gross_bps']} bps"
                             f" t={item['t']} (n={item['windows']})")
    return flags


def _span(series_list: Sequence[Series]) -> dict[str, Any]:
    starts = [s.t[0] for s in series_list if s.t]
    ends = [s.t[-1] for s in series_list if s.t]
    if not starts:
        return {"first": None, "last": None, "days": 0.0}
    first, last = min(starts), max(ends)
    iso = lambda value: datetime.fromtimestamp(value, timezone.utc).isoformat()  # noqa: E731
    return {"first": iso(first), "last": iso(last), "days": round((last - first) / 86400.0, 2)}


def study(series_list: Sequence[Series], config: Config | None = None) -> dict[str, Any]:
    config = config or Config()
    usable = [s for s in series_list if len(s.t) >= 3]
    reports = [horizon_report(usable, h, config) for h in config.horizons_h]
    flags = _flags(reports)
    return {
        "status": "ok" if usable else "no_data",
        "hypothesis": "H11",
        "span": _span(usable),
        "instruments": len(usable),
        "rule": {"horizons_h": list(config.horizons_h), "round_trip_cost_bps": list(config.cost_bps),
                 "max_staleness_s": config.max_staleness_s, "min_instruments_per_window": config.min_instruments,
                 "min_windows": config.min_windows, "signal": "sign of the previous-window mark return"},
        "horizons": reports,
        "flagged": flags,
        "interpretation": "Descriptive, in-sample, few days of data, many cells; a flag is a lead to confirm on new data, "
                          "not evidence of an edge and never approval to trade.",
    }


def load_series(db_path: str | Path, *, max_rows: int | None = None) -> list[Series]:
    """Read the archive (read-only) in one sequential pass over ``snapshot_id``, newest ``max_rows`` rows.

    The structure study walks the (instrument, time) index, which is a random read per row on a large archive; the
    hour-scale study only needs the light columns, so it scans the rowid order instead and groups in memory.
    """
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    try:
        where, params = "", []
        if max_rows:
            row = conn.execute("SELECT MAX(snapshot_id) FROM perps_market_snapshots").fetchone()
            if row and row[0] is not None:
                where, params = "WHERE snapshot_id > ?", [int(row[0]) - int(max_rows)]
        cursor = conn.execute(
            "SELECT snapshot_id, instrument_id, symbol, category, book_timestamp_ms, mark_price "
            f"FROM perps_market_snapshots {where} ORDER BY snapshot_id", params)
        by_id: dict[int, Series] = {}
        for sid, iid, symbol, category, ts_ms, mark in cursor:
            try:
                price = float(mark)
                seconds = int(ts_ms) / 1000.0
            except (TypeError, ValueError):
                continue
            if not (math.isfinite(price) and price > 0):
                continue
            series = by_id.setdefault(int(iid), Series(int(iid), str(symbol), str(category)))
            if series.t and seconds <= series.t[-1]:
                continue  # duplicate or out-of-order timestamp
            series.snapshot_ids.append(int(sid))
            series.t.append(seconds)
            series.mark.append(price)
    finally:
        conn.close()
    return [by_id[k] for k in sorted(by_id)]


def run(db_path: str | Path, config: Config | None = None, *, max_rows: int | None = 1_500_000,
        archive_db: str | Path | None = None) -> dict[str, Any]:
    """Study the backfilled hourly marks (history since launch), else our own hourly archive, else the snapshots.
    Hour-aligned windows read the last mark at or before the same hour from all three."""
    series: list[Series] = []
    source = "snapshot_history"
    if archive_db:
        import perps_history_backfill
        import perps_hourly_archive

        series, source = perps_history_backfill.load_series(archive_db), "mark_backfill"
        if not series:
            series, source = perps_hourly_archive.load_series(archive_db), "hourly_archive"
    if not series:
        series, source = load_series(db_path, max_rows=max_rows), "snapshot_history"
    digest = study(series, config)
    digest["source"] = source
    return digest


def _fmt(cell: Mapping[str, Any]) -> str:
    if not cell or cell.get("n", 0) == 0:
        return "n=0"
    return f"{cell['mean']:+.2f} bps (t={cell.get('t')}, n={cell['n']})"


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)"]
    if digest.get("status") != "ok":
        lines.append(f"- {digest.get('status', 'not_available')}: {digest.get('reason', 'no archived history')}")
        return lines
    span = digest["span"]
    rule = digest["rule"]
    lines.append(f"- data: {digest['instruments']} instruments, {span['first']} .. {span['last']} ({span['days']} days); "
                 f"source: {digest.get('source', 'snapshot_history')}")
    lines.append(f"- rule (frozen): UTC-aligned non-overlapping windows of {rule['horizons_h']} h; signal = sign of the previous "
                 f"window's mark return; momentum follows it, contrarian fades it; equal-weighted portfolio per window "
                 f"(>= {rule['min_instruments_per_window']} instruments); round trip {rule['round_trip_cost_bps']} bps")
    for report in digest["horizons"]:
        h = report["horizon_h"]
        status = "" if report["sufficient"] else f" INSUFFICIENT (< {rule['min_windows']} windows; no conclusion)"
        lines.append(f"- {h}h: {report['windows']} windows, {report['instruments']} instruments, "
                     f"sign flips in {report['flip_share']} of instrument-windows{status}")
        be = report["breakeven"]
        if be.get("n"):
            needs = ", ".join(f"{be.get(f'needed_hit_rate_at_{c:g}bps')} at {c:g} bps" for c in rule["round_trip_cost_bps"])
            lines.append(f"  - mean |move| {be['mean_abs_move_bps']} bps (median {be['median_abs_move_bps']}); "
                         f"momentum hit rate {be['momentum_hit_rate']}; a sign rule needs a hit rate of {needs} just to pay the cost")
        for name, cells in report["signals"].items():
            costs = "; ".join(f"net@{c:g}: every window {_fmt(cells[f'net_every_window_{c:g}bps'])}, on flips "
                              f"{_fmt(cells[f'net_on_flips_{c:g}bps'])}" for c in rule["round_trip_cost_bps"])
            lines.append(f"  - {name}: gross {_fmt(cells['gross_bps'])}; {costs}")
    flagged = digest.get("flagged") or []
    lines.append("- flagged (|t| >= 3, positive net or any instrument cell): " + ("none" if not flagged else ""))
    lines.extend(f"  - {item}" for item in flagged)
    for report in digest["horizons"]:
        detail = report["instruments_detail"] if report["sufficient"] else []
        strongest = sorted(detail, key=lambda item: -abs(item["t"] or 0.0))[:DETAIL_LINES]
        if strongest:
            lines.append(f"- per instrument at {report['horizon_h']}h, gross momentum (the mirror is its negative), "
                         f"{len(strongest)} strongest of {len(detail)}:")
        for item in strongest:
            lines.append(f"  - {report['horizon_h']}h {item['symbol']} [{item['category']}]: {item['momentum_gross_bps']:+} bps "
                         f"(t={item['t']}, n={item['windows']})")
    lines.append(f"- note: {digest['interpretation']} Funding is ignored (see the funding study).")
    return lines


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Read-only hour-scale study of the archived Perps market history (H11)")
    parser.add_argument("--db", required=True)
    parser.add_argument("--max-rows", type=int, default=1_500_000)
    parser.add_argument("--archive", default="", help="compact hourly archive (perps_hourly_archive.py); used when it has rows")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    digest = run(args.db, max_rows=args.max_rows, archive_db=args.archive or None)
    if args.out:
        Path(args.out).write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print("\n".join(render(digest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
