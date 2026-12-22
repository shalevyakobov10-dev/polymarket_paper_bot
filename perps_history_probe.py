"""Read-only probe of the public Perps history endpoints (research diagnostics only).

Why it exists: every perps study so far runs on the ~14 days of snapshots this project records by itself. The docs list
``GET /v1/info/klines`` (up to 1000 candles per request), ``/v1/info/mark-history`` and the public trade tape
``/v1/info/trades``, but not how far back they go, in which order a truncated window is returned, or whether a trade's
``side`` is the taker. Those facts decide whether months of hour-scale history can be backfilled and whether a maker's
markout can be measured from real executions, so they are measured here instead of assumed.

It issues a few dozen public GET requests through the existing public provider, writes no state, changes no setting and
has no credentials, order or signing code. Failures are reported per request and never raised.
"""
from __future__ import annotations

import json
import statistics
import time
from typing import Any, Callable

from perps_funding_probe import pick_instruments
from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider

PREFERRED = ("BTC-USD", "NVDA-USD", "GOLD-USD")  # liquid names whose history matters most; other categories: first by symbol
HOUR_MS = 3_600_000
DAY_MS = 86_400_000
FAR_BACK_DAYS = 730
MINUTE_BACK_DAYS = 90
OLD_TRADES_DAYS = 14  # the snapshot archive's retention: can the tape be joined to all of it?
PAUSE_SECONDS = 0.25
ERRORS = (PerpsAPIError, ValueError, OSError)


def pick_targets(raw_instruments: Any) -> list[dict[str, Any]]:
    """One perpetual per category: a preferred liquid symbol when the category has one, else the first by symbol."""
    rows = pick_instruments(raw_instruments, per_category=10_000, limit=10_000)
    chosen: dict[str, dict[str, Any]] = {}
    for row in rows:
        if row["category"] not in chosen or row["symbol"] in PREFERRED:
            chosen[row["category"]] = row
    return [chosen[category] for category in sorted(chosen)]


def _stamp(row: Any) -> int | None:
    value = row.get("timestamp") if isinstance(row, dict) else row[0] if isinstance(row, list) and row else None
    return value if isinstance(value, int) and not isinstance(value, bool) and value > 1_000_000_000_000 else None


def summarize_rows(payload: Any, *, now_ms: int) -> dict[str, Any]:
    """Facts about one response: rows, truncation flag, order, covered span and spacing."""
    if not isinstance(payload, dict):
        return {"shape": type(payload).__name__}
    rows = payload.get("data")
    if not isinstance(rows, list):
        return {"shape": "object_without_data_list", "top_level_keys": sorted(str(key)[:40] for key in payload)[:20]}
    stamps = [stamp for stamp in map(_stamp, rows) if stamp is not None]
    ordered = sorted(stamps)
    order = None
    if len(stamps) > 1:
        order = "asc" if stamps == ordered else "desc" if stamps == ordered[::-1] else "mixed"
    gaps = [(later - earlier) / 1000.0 for earlier, later in zip(ordered, ordered[1:])]
    days_ago = lambda stamp: round((now_ms - stamp) / DAY_MS, 2)
    return {
        "shape": "object", "rows": len(rows), "more": payload.get("more"), "order": order,
        "columns": len(rows[0]) if rows and isinstance(rows[0], (list, dict)) else None,
        "median_spacing_s": statistics.median(gaps) if gaps else None,
        "oldest_days_ago": days_ago(ordered[0]) if ordered else None,
        "newest_days_ago": days_ago(ordered[-1]) if ordered else None,
    }


def tick_test(trades: Any) -> dict[str, Any]:
    """How often ``side`` agrees with the tick rule (long on an uptick). Near 1: side is the taker; near 0: the maker."""
    parsed = []
    for row in trades if isinstance(trades, list) else []:
        try:
            parsed.append((int(row["timestamp"]), int(row["trade_id"]), float(row["price"]), str(row["side"])))
        except (KeyError, TypeError, ValueError):
            continue
    parsed.sort()
    moves = [(later[2] - earlier[2], later[3]) for earlier, later in zip(parsed, parsed[1:]) if later[2] != earlier[2]]
    matches = sum(1 for change, side in moves if (change > 0) == (side == "long"))
    return {"price_changes": len(moves), "side_matches_tick": matches, "share": round(matches / len(moves), 3) if moves else None}


def probe(provider: Any = None, *, now_ms: int | None = None, sleep: Callable[[float], None] | None = None) -> dict[str, Any]:
    """Ask each history endpoint for each target. Never raises: every failure becomes a per-series ``error``."""
    provider = provider or PerpsPublicMarketDataProvider()
    pause = sleep if sleep is not None else time.sleep
    now = int(now_ms if now_ms is not None else time.time() * 1000)
    digest: dict[str, Any] = {"schema_version": 1, "research_only": True, "execution": "none", "instruments": []}
    try:
        targets = pick_targets(provider._get_json("/v1/info/instruments"))
    except ERRORS as exc:
        digest["error"] = f"instrument_endpoint:{type(exc).__name__}"
        return digest
    far, old = now - FAR_BACK_DAYS * DAY_MS, now - OLD_TRADES_DAYS * DAY_MS
    requests = {
        "klines_1d": ("/v1/info/klines", {"interval": "1d", "start_timestamp": far}),
        "klines_1h": ("/v1/info/klines", {"interval": "1h", "start_timestamp": far}),
        "klines_1m": ("/v1/info/klines", {"interval": "1m", "start_timestamp": now - MINUTE_BACK_DAYS * DAY_MS}),
        "mark_1h": ("/v1/info/mark-history", {"interval": "1h", "start_timestamp": far}),
        "trades_latest": ("/v1/info/trades", {}),
        "trades_old": ("/v1/info/trades", {"start_timestamp": old, "end_timestamp": old + HOUR_MS}),
    }
    for target in targets:
        series: dict[str, Any] = {}
        for name, (path, params) in requests.items():
            try:
                payload = provider._get_json(path, {"instrument_id": target["instrument_id"], **params})
                series[name] = summarize_rows(payload, now_ms=now)
                if name.startswith("trades") and isinstance(payload, dict):
                    series[name]["tick_test"] = tick_test(payload.get("data"))
            except ERRORS as exc:
                series[name] = {"error": f"{type(exc).__name__}: {str(exc)[:120]}"}
            pause(PAUSE_SECONDS)
        digest["instruments"].append({**target, "series": series})
    return digest


def render(digest: dict[str, Any]) -> str:
    lines = ["Perps public history probe (read-only)"]
    if digest.get("error"):
        lines.append(f"- error: {digest['error']}")
    for entry in digest["instruments"]:
        lines.append(f"- {entry['symbol']} [{entry['category']}] id={entry['instrument_id']}")
        for name, facts in entry["series"].items():
            lines.append(f"  - {name}: " + " ".join(f"{key}={value}" for key, value in facts.items() if key != "shape" or value != "object"))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Probe how far back the public Perps history endpoints reach")
    parser.add_argument("--out", help="optional JSON output path")
    args = parser.parse_args(argv)
    digest = probe()
    print(render(digest))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(digest, handle, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
