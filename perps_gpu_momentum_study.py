"""Forward test of 4-hour momentum in the GPU-rental perps at executable prices (hypothesis H13; read-only, no orders).

The per-instrument cells of H11 showed very strong 4-hour momentum in the *mark* price of the GPU-rental perps. That was
seen after the fact, on about 25 days and one shared trend, and a mark that is smoothed from a slow index is predictable
without being tradable. So the rule was frozen in ``research/hypotheses-registry-he.md`` on 2026-12-22, before any
executable price was examined, and only windows entered from ``FORWARD_START_TS`` on can decide it:

* Signal: the sign of the mark return over the previous 4 hours (UTC-aligned windows).
* Entry at the ask (long) or bid (short) of our own hourly snapshot, exit 4 hours later at the opposite side of the book,
  a full round trip in every window, an assumed 5 bps fee per side (the venue publishes none for this category) and
  0.125 bps/h funding on longs.
* One equal-weighted return per window. The first 126 forward windows decide: net t >= 3 and positive in both halves.

On 2026-12-22, after 1 forward window, the published settlements turned out to be 12 to 18 times larger than that funding
assumption. The rule above stays, and a candidate must now pass the same test with the published settlements as well.

The report also shows the same signal on mark and mid prices and an always-long position. If always-long does as well,
the result is one trend and not momentum. Nothing here is approval to trade.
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

SYMBOLS = ("H100-USD", "H200-USD", "B200-USD", "B300-USD")
HORIZON_H = 4
FEE_BPS = 5.0
LONG_FUNDING_BPS_PER_H = 0.125
FORWARD_START_TS = 1_797_940_800  # 2026-12-22T12:00:00Z
FORWARD_WINDOWS = 126
FLAG_T = 3.0
BPS = 1e4
STEP_S = HORIZON_H * 3600
METRICS = ("mark_gross_bps", "mid_gross_bps", "net_bps", "net_published_bps", "always_long_mark_bps")

Quote = tuple[float, float, float]  # mark, bid, ask


def load_quotes(archive_db: str | Path) -> dict[str, dict[int, Quote]]:
    """``{symbol: {hour_ts: (mark, bid, ask)}}`` at the 4-hour boundaries; empty if there is no archive."""
    path = Path(archive_db)
    if not path.is_file():
        return {}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = conn.execute(f"SELECT symbol, hour_ts, mark_price, best_bid, best_ask FROM perps_hourly WHERE hour_ts % {STEP_S} = 0 "
                            f"AND symbol IN ({','.join('?' * len(SYMBOLS))})", SYMBOLS).fetchall()
    except sqlite3.OperationalError:
        return {}
    finally:
        conn.close()
    quotes: dict[str, dict[int, Quote]] = {}
    for symbol, hour_ts, *prices in rows:
        quotes.setdefault(symbol, {})[hour_ts] = tuple(float(price) for price in prices)
    return quotes


def load_settlements(archive_db: str | Path) -> dict[str, dict[int, float]]:
    """``{symbol: {hour_ts: bps a long paid at that hour}}`` from the published settlements."""
    published = perps_funding_backfill.load_funding(archive_db)
    if not published:
        return {}
    conn = sqlite3.connect(f"file:{Path(archive_db)}?mode=ro", uri=True)
    try:
        ids = conn.execute(f"SELECT DISTINCT symbol, instrument_id FROM perps_hourly WHERE symbol IN ({','.join('?' * len(SYMBOLS))})", SYMBOLS).fetchall()
    finally:
        conn.close()
    return {symbol: {hour: rate * BPS for hour, rate in published.get(instrument_id, {}).items()} for symbol, instrument_id in ids}


def window_result(before: Quote, now: Quote, after: Quote, paid_by_long_bps: float | None) -> dict[str, float | None] | None:
    """What the frozen rule earned in one window, in bps of the entry price."""
    side = (now[0] > before[0]) - (now[0] < before[0])
    if side == 0:
        return None
    mid_now, mid_after = (now[1] + now[2]) / 2, (after[1] + after[2]) / 2
    entry, exit_price = (now[2], after[1]) if side > 0 else (now[1], after[2])
    traded = side * (exit_price / entry - 1) * BPS - 2 * FEE_BPS
    return {
        "mark_gross_bps": side * (after[0] / now[0] - 1) * BPS,
        "mid_gross_bps": side * (mid_after / mid_now - 1) * BPS,
        "net_bps": traded - (LONG_FUNDING_BPS_PER_H * HORIZON_H if side > 0 else 0.0),
        "net_published_bps": None if paid_by_long_bps is None else traded - side * paid_by_long_bps,
        "always_long_mark_bps": (after[0] / now[0] - 1) * BPS,
    }


def _passes(net: Sequence[float]) -> bool:
    half = FORWARD_WINDOWS // 2
    t = describe(net).get("t")
    return t is not None and t >= FLAG_T and min(map(statistics.fmean, (net[:half], net[half:]))) > 0


def verdict(net: Sequence[float], published: Sequence[float | None]) -> str:
    """The registered decision; windows after the first ``FORWARD_WINDOWS`` never change it."""
    if len(net) < FORWARD_WINDOWS:
        return f"pending ({len(net)}/{FORWARD_WINDOWS})"
    if not _passes(net[:FORWARD_WINDOWS]):
        return "not_supported"
    known = [value for value in published[:FORWARD_WINDOWS] if value is not None]
    if len(known) < FORWARD_WINDOWS:
        return f"pending (published funding missing for {FORWARD_WINDOWS - len(known)} of {FORWARD_WINDOWS} windows)"
    return "candidate" if _passes(known) else "not_supported"


def run(archive_db: str | Path) -> dict[str, Any]:
    quotes, settlements = load_quotes(archive_db), load_settlements(archive_db)
    windows: dict[int, list[dict[str, float | None]]] = {}
    for symbol, by_hour in quotes.items():
        for hour_ts, now in by_hour.items():
            before, after = by_hour.get(hour_ts - STEP_S), by_hour.get(hour_ts + STEP_S)
            if not before or not after:
                continue
            paid = [settlements.get(symbol, {}).get(hour_ts + k * 3600) for k in range(1, HORIZON_H + 1)]
            result = window_result(before, now, after, None if None in paid else sum(paid))
            if result is not None:
                windows.setdefault(hour_ts, []).append(result)

    def segment(starts: list[int]) -> tuple[dict[str, Any], dict[str, list[float | None]]]:
        series = {metric: [None if any(row[metric] is None for row in windows[start]) else statistics.fmean(row[metric] for row in windows[start])
                           for start in starts] for metric in METRICS}
        facts = {"windows": len(starts), "instrument_windows": sum(len(windows[start]) for start in starts)}
        return {**facts, **{metric: describe([value for value in values if value is not None]) for metric, values in series.items()}}, series

    ordered = sorted(windows)
    in_sample, _ = segment([start for start in ordered if start < FORWARD_START_TS])
    forward, series = segment([start for start in ordered if start >= FORWARD_START_TS])
    return {"status": "ok" if windows else "no_data", "hypothesis": "H13", "symbols": sorted(quotes),
            "forward_start": datetime.fromtimestamp(FORWARD_START_TS, timezone.utc).isoformat(),
            "in_sample": in_sample, "forward": forward, "verdict": verdict(series["net_bps"], series["net_published_bps"])}


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps GPU-rental momentum at executable prices (H13; pre-registered forward test, read-only)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', 'no hourly quotes for these instruments')}"]
    lines.append(f"- {', '.join(digest['symbols'])}; {HORIZON_H}h windows; net = buy ask / sell bid, {FEE_BPS:g} bps assumed fee per side, "
                 f"{LONG_FUNDING_BPS_PER_H} bps/h funding on longs; a candidate must also pass with the published funding")
    for name in ("in_sample", "forward"):
        part = digest[name]
        lines.append(f"- {name.replace('_', '-')} ({part['windows']} windows): net {_fmt(part['net_bps'])}; with published funding {_fmt(part['net_published_bps'])}; mid gross {_fmt(part['mid_gross_bps'])}; "
                     f"mark gross {_fmt(part['mark_gross_bps'])}; always long {_fmt(part['always_long_mark_bps'])}")
    lines.append(f"- verdict: {digest['verdict']}; only windows entered from {digest['forward_start']} decide (in-sample led to the hypothesis)")
    return lines
