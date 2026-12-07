"""Read-only cost-and-predictability study of the archived public Perps market history.

Why it exists: the paper momentum policy has a negative net result, and its entries are gated to the few
instruments that have a published fee schedule. This study asks, on *every* archived instrument and without that
gate, three descriptive questions so the next hypothesis is chosen from data instead of guesswork:

1. Cost: what does a round trip cost (spread, book impact for the paper notional, taker fee) in basis points?
2. Barrier race: if the engine's momentum rule (and, separately, its mirror image) were run on the stored mark
   prices with the engine's stop/take-profit distances, how often is the take-profit reached first compared with
   the zero-edge baseline ``stop / (stop + take)``, and what is the net result after the measured costs?
3. Forward drift: after a momentum signal, does the mark continue or revert at 5/15/60 minutes, and does the
   mark-index basis predict the next move?

It opens the archive read-only, never writes to it, and has no network, credential or order code. It is an
in-sample, few-days diagnostic: with many instruments and horizons some cells will look good by chance, so only a
|t| of 3 or more is flagged, and even that is not validation (see ``interpretation`` in the digest).

Differences from the live paper engine (all stated in the report): fills are taken from the stored book at the
snapshot time (no latency), position size is a fixed notional, funding accruals are ignored, one position per
instrument at a time (the engine also caps total open positions), and a signal window may not span a data gap.
"""
from __future__ import annotations

import bisect
import json
import math
import sqlite3
import statistics
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

BPS = 1e4
FLAG_T = 3.0  # crude multiple-comparison guard: many instrument/horizon cells are read at once

Levels = Sequence[tuple[float, float]]  # (price, quantity), best first


@dataclass
class Series:
    instrument_id: int
    symbol: str
    category: str
    snapshot_ids: list[int] = field(default_factory=list)
    t: list[float] = field(default_factory=list)  # seconds (book timestamp)
    mark: list[float] = field(default_factory=list)
    index: list[float] = field(default_factory=list)
    bid: list[float] = field(default_factory=list)
    ask: list[float] = field(default_factory=list)


@dataclass(frozen=True)
class Config:
    lookback: int = 10
    threshold_bps: float = 20.0
    min_span_s: float = 270.0
    max_span_s: float = 900.0
    stop: float = 0.0075
    take: float = 0.015
    max_hold_s: float = 6 * 3600.0
    max_gap_s: float = 120.0
    max_spread_bps: float = 20.0
    max_impact_bps: float = 50.0
    notional_usd: float = 25.0
    fee_bps: tuple[float, ...] = (4.0, 5.0)  # docs base-tier taker 0.04 %; public equity schedule 0.05 %
    horizons_min: tuple[int, ...] = (5, 15, 60)

    @property
    def baseline_hit_rate(self) -> float:
        """Probability that the take-profit is reached first for a driftless random walk."""
        return self.stop / (self.stop + self.take)


# ------------------------------------------------------------------------------------------------ small maths
def describe(values: Sequence[float]) -> dict[str, Any]:
    n = len(values)
    if n == 0:
        return {"n": 0}
    mean = statistics.fmean(values)
    if n < 2:
        return {"n": n, "mean": round(mean, 3)}
    sd = statistics.stdev(values)
    se = sd / math.sqrt(n)
    t = mean / se if se > 0 else None
    return {
        "n": n, "mean": round(mean, 3), "sd": round(sd, 3), "se": round(se, 3),
        "t": None if t is None else round(t, 2),
        "ci95": [round(mean - 1.96 * se, 3), round(mean + 1.96 * se, 3)],
    }


def ols_slope_t(x: Sequence[float], y: Sequence[float]) -> dict[str, Any]:
    """Slope of y on x with an intercept; ``t`` assumes independent, homoskedastic samples."""
    n = len(x)
    if n != len(y) or n < 5:
        return {"n": n}
    mx, my = statistics.fmean(x), statistics.fmean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx <= 0:
        return {"n": n}
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    residual = [(b - my) - slope * (a - mx) for a, b in zip(x, y)]
    s2 = sum(r * r for r in residual) / (n - 2)
    se = math.sqrt(s2 / sxx) if s2 > 0 else 0.0
    return {"n": n, "slope": round(slope, 5), "t": None if se == 0 else round(slope / se, 2)}


def vwap_for_notional(levels: Levels, notional: float) -> float | None:
    """Average price paid/received to trade ``notional`` USD through the visible levels, or None if too thin."""
    remaining, spent, quantity = float(notional), 0.0, 0.0
    for price, size in levels:
        if price <= 0 or size <= 0:
            continue
        usd = min(remaining, price * size)
        spent += usd
        quantity += usd / price
        remaining -= usd
        if remaining <= 1e-9:
            return spent / quantity
    return None


def slippage_bps(side: int, action: str, mark: float, bids: Levels, asks: Levels, notional: float) -> float | None:
    """Adverse fill versus the mark in bps; ``side`` +1 long / -1 short, ``action`` 'open' or 'close'."""
    buying = (side > 0) == (action == "open")
    price = vwap_for_notional(asks if buying else bids, notional)
    if price is None or mark <= 0:
        return None
    return ((price - mark) if buying else (mark - price)) / mark * BPS


# ---------------------------------------------------------------------------------------------- data loading
def load_series(db_path: str | Path, *, max_rows: int | None = None) -> list[Series]:
    """Read the archive (read-only) into per-instrument chronological series, most recent ``max_rows`` rows."""
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    try:
        where, params = "", []
        if max_rows:
            row = conn.execute("SELECT MAX(snapshot_id) FROM perps_market_snapshots").fetchone()
            if row and row[0] is not None:
                where, params = "WHERE snapshot_id > ?", [int(row[0]) - int(max_rows)]
        rows = conn.execute(
            "SELECT snapshot_id, instrument_id, symbol, category, book_timestamp_ms, mark_price, index_price, "
            f"best_bid, best_ask FROM perps_market_snapshots {where} "
            "ORDER BY instrument_id, book_timestamp_ms, snapshot_id", params).fetchall()
    finally:
        conn.close()
    by_id: dict[int, Series] = {}
    for sid, iid, symbol, category, ts_ms, mark, index, bid, ask in rows:
        try:
            values = (float(mark), float(index), float(bid), float(ask))
        except (TypeError, ValueError):
            continue
        if not all(math.isfinite(v) and v > 0 for v in values):
            continue
        series = by_id.setdefault(int(iid), Series(int(iid), str(symbol), str(category)))
        if series.t and ts_ms / 1000.0 <= series.t[-1]:
            continue  # duplicate or out-of-order timestamp
        series.snapshot_ids.append(int(sid))
        series.t.append(ts_ms / 1000.0)
        series.mark.append(values[0])
        series.index.append(values[1])
        series.bid.append(values[2])
        series.ask.append(values[3])
    return [by_id[k] for k in sorted(by_id)]


def book_cost_reader(db_path: str | Path) -> tuple[Callable[[int], tuple[list[tuple[float, float]], list[tuple[float, float]]] | None], Callable[[], None]]:
    """A cached lookup of (bids, asks) by snapshot id from the read-only archive, and its close function."""
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)

    def read(snapshot_id: int):
        row = conn.execute("SELECT bids_json, asks_json FROM perps_market_snapshots WHERE snapshot_id = ?",
                           (snapshot_id,)).fetchone()
        if not row:
            return None
        try:
            return _levels(json.loads(row[0])), _levels(json.loads(row[1]))
        except (TypeError, ValueError):
            return None

    return read, conn.close


def _levels(raw: Any) -> list[tuple[float, float]]:
    levels = []
    for item in raw or []:
        if isinstance(item, Mapping):
            price, size = item.get("price"), item.get("quantity", item.get("size"))
        else:
            price, size = item[0], item[1]
        levels.append((float(price), float(size)))
    return levels


# ------------------------------------------------------------------------------------------- barrier race
def barrier_trades(series: Series, config: Config, *, direction: int,
                   books: Callable[[int], tuple[Levels, Levels] | None] | None = None) -> list[dict[str, Any]]:
    """Run the momentum rule (``direction`` +1) or its mirror (-1) on the stored marks, one position at a time."""
    trades: list[dict[str, Any]] = []
    n = len(series.t)
    i = config.lookback - 1
    while i < n:
        start = i - config.lookback + 1
        span = series.t[i] - series.t[start]
        if span < config.min_span_s or span > config.max_span_s:
            i += 1
            continue
        move = (series.mark[i] - series.mark[start]) / series.mark[start] * BPS
        if abs(move) < config.threshold_bps:
            i += 1
            continue
        side = (1 if move > 0 else -1) * direction
        mid = (series.bid[i] + series.ask[i]) / 2
        if (series.ask[i] - series.bid[i]) / mid * BPS > config.max_spread_bps:
            i += 1
            continue
        entry_slip = None
        if books is not None:
            entry_books = books(series.snapshot_ids[i])
            if entry_books is None:
                i += 1
                continue
            entry_slip = slippage_bps(side, "open", series.mark[i], entry_books[0], entry_books[1], config.notional_usd)
            if entry_slip is None or entry_slip > config.max_impact_bps:
                i += 1
                continue
        entry = series.mark[i]
        stop_price = entry * (1 - config.stop * side)
        take_price = entry * (1 + config.take * side)
        outcome, j = "timeout", i
        for j in range(i + 1, n):
            if series.t[j] - series.t[j - 1] > config.max_gap_s:
                outcome = "gap"
                break
            mark = series.mark[j]
            if (side > 0 and mark <= stop_price) or (side < 0 and mark >= stop_price):
                outcome = "stop"
                break
            if (side > 0 and mark >= take_price) or (side < 0 and mark <= take_price):
                outcome = "take"
                break
            if series.t[j] - series.t[i] > config.max_hold_s:
                outcome = "timeout"
                break
        else:
            j = n - 1
            outcome = "open_at_end"
        trade = {
            "outcome": outcome, "side": side, "entry_index": i, "exit_index": j,
            "gross_bps": side * (series.mark[j] - entry) / entry * BPS,
            "hold_s": series.t[j] - series.t[i], "entry_slip_bps": entry_slip, "exit_slip_bps": None,
        }
        if books is not None and outcome in {"stop", "take", "timeout"}:
            exit_books = books(series.snapshot_ids[j])
            if exit_books is not None:
                trade["exit_slip_bps"] = slippage_bps(side, "close", series.mark[j], exit_books[0], exit_books[1],
                                                     config.notional_usd)
        trades.append(trade)
        i = j + 1
    return trades


def summarize_trades(trades: Sequence[Mapping[str, Any]], config: Config) -> dict[str, Any]:
    """Outcome mix against the zero-edge baseline, and the net result after measured costs."""
    resolved = [t for t in trades if t["outcome"] in {"stop", "take"}]
    costed = [t for t in trades if t["outcome"] in {"stop", "take", "timeout"}
              and t["entry_slip_bps"] is not None and t["exit_slip_bps"] is not None]
    counts: dict[str, int] = {}
    for trade in trades:
        counts[trade["outcome"]] = counts.get(trade["outcome"], 0) + 1
    hits = sum(1 for t in resolved if t["outcome"] == "take")
    n = len(resolved)
    p0 = config.baseline_hit_rate
    digest: dict[str, Any] = {"trades": len(trades), "outcomes": counts, "baseline_take_rate": round(p0, 4)}
    if n:
        rate = hits / n
        z = (rate - p0) / math.sqrt(p0 * (1 - p0) / n)
        digest.update({"take_rate": round(rate, 4), "z_vs_baseline": round(z, 2)})
    digest["gross_bps"] = describe([t["gross_bps"] for t in costed])
    digest["mean_slippage_bps"] = round(statistics.fmean(t["entry_slip_bps"] + t["exit_slip_bps"] for t in costed), 2) if costed else None
    digest["net_bps_by_fee_bps"] = {
        f"{fee:g}": describe([t["gross_bps"] - t["entry_slip_bps"] - t["exit_slip_bps"] - 2 * fee for t in costed])
        for fee in config.fee_bps
    }
    return digest


# ------------------------------------------------------------------------------------- forward drift/basis
def forward_samples(series: Series, config: Config, horizon_min: int) -> tuple[list[float], list[float], list[float]]:
    """Non-overlapping (signal-signed forward return, basis bps, forward return) samples at one horizon.

    The first list holds the side-signed forward move after each momentum signal; the other two pair the
    mark-index basis with the next ``horizon_min`` move at the same non-overlapping sampling times.
    """
    horizon = horizon_min * 60.0
    signed: list[float] = []
    basis: list[float] = []
    forward: list[float] = []
    last_signal_t = -math.inf
    last_basis_t = -math.inf
    n = len(series.t)
    for i in range(config.lookback - 1, n):
        target = series.t[i] + horizon
        j = bisect.bisect_left(series.t, target, i + 1)
        if j >= n or series.t[j] - target > config.max_gap_s:
            continue
        fwd = (series.mark[j] - series.mark[i]) / series.mark[i] * BPS
        if series.t[i] >= last_basis_t + horizon:
            basis.append((series.mark[i] - series.index[i]) / series.index[i] * BPS)
            forward.append(fwd)
            last_basis_t = series.t[i]
        start = i - config.lookback + 1
        span = series.t[i] - series.t[start]
        if series.t[i] < last_signal_t + horizon or span < config.min_span_s or span > config.max_span_s:
            continue
        move = (series.mark[i] - series.mark[start]) / series.mark[start] * BPS
        if abs(move) >= config.threshold_bps:
            signed.append((1 if move > 0 else -1) * fwd)
            last_signal_t = series.t[i]
    return signed, basis, forward


# ----------------------------------------------------------------------------------------------- the study
def instrument_costs(series: Series, books: Callable[[int], tuple[Levels, Levels] | None] | None, config: Config,
                     sample_every: int = 20) -> dict[str, Any]:
    spreads = [(a - b) / ((a + b) / 2) * BPS for a, b in zip(series.ask, series.bid) if a > b]
    impacts: list[float] = []
    attempts = 0
    if books is not None:
        for k in range(0, len(series.t), sample_every):
            fetched = books(series.snapshot_ids[k])
            if fetched is None:
                continue
            for side in (1, -1):
                attempts += 1
                slip = slippage_bps(side, "open", series.mark[k], fetched[0], fetched[1], config.notional_usd)
                if slip is not None:
                    impacts.append(slip)
    return {
        "snapshots": len(series.t),
        "span_hours": round((series.t[-1] - series.t[0]) / 3600.0, 1) if series.t else 0.0,
        "median_spread_bps": round(statistics.median(spreads), 2) if spreads else None,
        "median_entry_slippage_bps": round(statistics.median(impacts), 2) if impacts else None,
        "thin_book_share": round(1 - len(impacts) / attempts, 3) if attempts else None,
    }


def study(series_list: Sequence[Series], config: Config,
          books: Callable[[int], tuple[Levels, Levels] | None] | None = None) -> dict[str, Any]:
    """Compute the digest. ``books(snapshot_id)`` returns (bids, asks) or None; without it costs are not measured."""
    per_instrument: dict[str, Any] = {}
    pooled: dict[str, dict[str, list]] = {"momentum": {}, "contrarian": {}}
    pooled_drift: dict[int, dict[str, list[float]]] = {h: {"signed": [], "basis": [], "forward": []} for h in config.horizons_min}
    by_category: dict[str, dict[str, list]] = {}
    for series in series_list:
        row: dict[str, Any] = {"category": series.category}
        row.update(instrument_costs(series, books, config))
        for name, direction in (("momentum", 1), ("contrarian", -1)):
            trades = barrier_trades(series, config, direction=direction, books=books)
            row[name] = summarize_trades(trades, config)
            pooled[name].setdefault("all", []).extend(trades)
            by_category.setdefault(series.category, {}).setdefault(name, []).extend(trades)
        for horizon in config.horizons_min:
            signed, basis, forward = forward_samples(series, config, horizon)
            bucket = pooled_drift[horizon]
            bucket["signed"].extend(signed)
            # basis and forward are demeaned within the instrument so level differences do not masquerade as signal
            if len(basis) >= 5:
                mb, mf = statistics.fmean(basis), statistics.fmean(forward)
                bucket["basis"].extend(b - mb for b in basis)
                bucket["forward"].extend(f - mf for f in forward)
        per_instrument[series.symbol] = row
    categories = {
        category: {name: summarize_trades(trades_by_name.get(name, []), config) for name in ("momentum", "contrarian")}
        for category, trades_by_name in sorted(by_category.items())
    }
    overall = {name: summarize_trades(pooled[name].get("all", []), config) for name in ("momentum", "contrarian")}
    drift = {
        f"{horizon}m": {
            "signal_forward_bps": describe(bucket["signed"]),
            "basis_to_forward": ols_slope_t(bucket["basis"], bucket["forward"]),
        } for horizon, bucket in pooled_drift.items()
    }
    return {
        "status": "ok" if series_list else "no_data",
        "instruments": len(series_list),
        "config": _config_dict(config),
        "overall": overall, "by_category": categories, "by_instrument": per_instrument, "drift": drift,
        "tests_read": _tests_read(overall, categories, per_instrument, drift),
        "flagged": _flags(overall, categories, per_instrument, drift),
        "interpretation": (
            "Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. "
            "Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not "
            "evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees."),
    }


def _config_dict(config: Config) -> dict[str, Any]:
    return {key: (list(value) if isinstance(value, tuple) else value) for key, value in config.__dict__.items()}


def _tests_read(overall: Mapping, categories: Mapping, instruments: Mapping, drift: Mapping) -> int:
    per_trade_groups = 2 * (1 + len(categories) + len(instruments))
    return per_trade_groups * 2 + 2 * len(drift)  # two fee levels per group; signal-forward and basis per horizon


def _flags(overall: Mapping, categories: Mapping, instruments: Mapping, drift: Mapping) -> list[str]:
    flags: list[str] = []

    def check(label: str, block: Mapping[str, Any], two_sided: bool = True) -> None:
        # Net-of-cost results are flagged only when significantly POSITIVE: a negative net is what costs predict, and
        # the mirrored rule is costed too, so a negative t is not a lead. Drift and basis are flagged either way.
        t = block.get("t") if isinstance(block, Mapping) else None
        if isinstance(t, (int, float)) and (abs(t) if two_sided else t) >= FLAG_T:
            flags.append(f"{label}: t={t}, mean={block.get('mean', block.get('slope'))}, n={block.get('n')}")

    for name, digest in overall.items():
        for fee, block in digest.get("net_bps_by_fee_bps", {}).items():
            check(f"overall/{name}/net@{fee}bps", block, two_sided=False)
    for category, digests in categories.items():
        for name, digest in digests.items():
            for fee, block in digest.get("net_bps_by_fee_bps", {}).items():
                check(f"category:{category}/{name}/net@{fee}bps", block, two_sided=False)
    for symbol, row in instruments.items():
        for name in ("momentum", "contrarian"):
            for fee, block in row[name].get("net_bps_by_fee_bps", {}).items():
                check(f"{symbol}/{name}/net@{fee}bps", block, two_sided=False)
    for horizon, block in drift.items():
        check(f"drift/{horizon}/signal_forward", block["signal_forward_bps"])
        check(f"drift/{horizon}/basis_slope", block["basis_to_forward"])
    return flags


# ------------------------------------------------------------------------------------------------ rendering
def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps market structure study (archived history, read-only, in-sample)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status')}: {digest.get('reason', '')}".rstrip(": ")]
    cfg = digest["config"]
    lines.append(f"- instruments: {digest['instruments']}; rule: momentum {cfg['lookback']} obs >= {cfg['threshold_bps']} bps, "
                 f"stop {cfg['stop'] * 100:.2f}% / take {cfg['take'] * 100:.2f}%, notional ${cfg['notional_usd']:g}, "
                 f"max spread {cfg['max_spread_bps']:g} bps, max impact {cfg['max_impact_bps']:g} bps")
    for name in ("momentum", "contrarian"):
        block = digest["overall"][name]
        net = "; ".join(f"fee {fee}bps: mean {v.get('mean')} t={v.get('t')} n={v.get('n')}"
                        for fee, v in block["net_bps_by_fee_bps"].items())
        lines.append(f"- overall {name}: trades={block['trades']} outcomes={block['outcomes']} take_rate={block.get('take_rate')} "
                     f"(zero-edge {block['baseline_take_rate']}, z={block.get('z_vs_baseline')}) "
                     f"gross_mean_bps={block['gross_bps'].get('mean')} slippage_bps={block['mean_slippage_bps']} | net bps/trade {net}")
    for category, blocks in digest["by_category"].items():
        parts = []
        for name in ("momentum", "contrarian"):
            b = blocks[name]
            fee = next(iter(b["net_bps_by_fee_bps"]), None)
            net = b["net_bps_by_fee_bps"].get(fee, {}) if fee else {}
            parts.append(f"{name}: n={net.get('n', 0)} take={b.get('take_rate')} net@{fee}bps={net.get('mean')} (t={net.get('t')})")
        lines.append(f"- category {category}: " + "; ".join(parts))
    lines.append("- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):")
    for symbol, row in sorted(digest["by_instrument"].items(), key=lambda kv: (kv[1]["category"], kv[0])):
        m = row["momentum"]
        fee = next(iter(m["net_bps_by_fee_bps"]), None)
        net = m["net_bps_by_fee_bps"].get(fee, {}) if fee else {}
        lines.append(f"  - {symbol} [{row['category']}] spread={row['median_spread_bps']} slip={row['median_entry_slippage_bps']} "
                     f"thin={row['thin_book_share']} snaps={row['snapshots']} trades={m['trades']} take={m.get('take_rate')} "
                     f"net={net.get('mean')} (n={net.get('n', 0)})")
    for horizon, block in digest["drift"].items():
        sf, bs = block["signal_forward_bps"], block["basis_to_forward"]
        lines.append(f"- drift {horizon}: after a momentum signal the signed forward move is mean {sf.get('mean')} bps "
                     f"(t={sf.get('t')}, n={sf.get('n')}); basis slope on next move {bs.get('slope')} (t={bs.get('t')}, n={bs.get('n')})")
    lines.append(f"- cells read: {digest['tests_read']}; flagged (|t|>={FLAG_T:g}): "
                 + ("none" if not digest["flagged"] else " | ".join(digest["flagged"][:8])))
    lines.append(f"- note: {digest['interpretation']}")
    return lines


def run(db_path: str | Path, config: Config | None = None, *, max_rows: int | None = 200_000) -> dict[str, Any]:
    config = config or Config()
    series_list = load_series(db_path, max_rows=max_rows)
    books, close = book_cost_reader(db_path)
    try:
        return study(series_list, config, books)
    finally:
        close()


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Read-only study of the archived Perps market history")
    parser.add_argument("--db", required=True)
    parser.add_argument("--max-rows", type=int, default=200_000)
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    digest = run(args.db, max_rows=args.max_rows)
    text = json.dumps(digest, indent=2, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print("\n".join(render(digest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
