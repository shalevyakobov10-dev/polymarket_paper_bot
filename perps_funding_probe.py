"""Read-only probe of the public Perps funding-history endpoint (research diagnostics only).

Why it exists: the research worker asks ``/v1/info/funding`` for a 14-day window per instrument and refuses any
response with ``more: true`` (truncated) as incomplete data. In real CI runs every one of 22 instruments failed with
only the exception *type* recorded, and the funding study (H8) only ever saw 6 instruments (4 equity perps). The likely
cause is paging: an instrument that settles every hour has ~336 rows in 14 days and may not fit one response page,
while an 8-hour instrument does. This probe checks that guess against the real API instead of assuming it. For one
instrument per category and for several window lengths it prints the HTTP outcome, the number of rows, the ``more``
flag and the spacing between settlements.

It issues a handful of public GET requests through the existing public provider, writes no state, changes no setting
and has no credentials, order or signing code. Failures are reported per request and never raised.
"""
from __future__ import annotations

import json
import statistics
import time
from typing import Any, Callable

from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider

WINDOWS_HOURS = (24, 72, 336)  # 1 day, 3 days, 14 days (the worker's lookback)
MAX_INSTRUMENTS = 8
MAX_LABEL_CHARS = 40
PAUSE_SECONDS = 0.25


def _label(value: Any) -> str:
    return str(value if value is not None else "").strip().lower()[:MAX_LABEL_CHARS]


def pick_instruments(raw_instruments: Any, *, per_category: int = 1, limit: int = MAX_INSTRUMENTS) -> list[dict[str, Any]]:
    """Choose a small, deterministic sample: the first ``per_category`` perpetual instruments of each category by symbol."""
    if not isinstance(raw_instruments, list):
        return []
    by_category: dict[str, list[dict[str, Any]]] = {}
    for raw in raw_instruments:
        if not isinstance(raw, dict):
            continue
        if _label(raw.get("instrument_type") or "perpetual") != "perpetual" or raw.get("settlement") is not None:
            continue
        instrument_id = raw.get("instrument_id", raw.get("id"))
        if isinstance(instrument_id, bool) or not isinstance(instrument_id, int) or instrument_id < 0:
            continue
        symbol = str(raw.get("symbol") or "")[:60]
        if not symbol:
            continue
        by_category.setdefault(_label(raw.get("category")) or "missing", []).append(
            {"instrument_id": instrument_id, "symbol": symbol, "category": _label(raw.get("category")) or "missing"})
    picked: list[dict[str, Any]] = []
    for category in sorted(by_category):
        picked.extend(sorted(by_category[category], key=lambda row: row["symbol"])[:per_category])
    return picked[:limit]


def _timestamp_ms(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = int(value)
    if 1_000_000_000 <= number <= 9_999_999_999:
        return number * 1000
    if 1_000_000_000_000 <= number <= 9_999_999_999_999:
        return number
    return None


def summarize_payload(payload: Any) -> dict[str, Any]:
    """Facts about one funding response: rows, truncation flag, spacing of settlements, first/last row keys."""
    if not isinstance(payload, dict):
        return {"shape": type(payload).__name__}
    rows = payload.get("data")
    if not isinstance(rows, list):
        return {"shape": "object_without_data_list", "top_level_keys": sorted(str(key)[:MAX_LABEL_CHARS] for key in payload)[:20]}
    stamps = sorted(stamp for stamp in (_timestamp_ms(row.get("timestamp")) for row in rows if isinstance(row, dict)) if stamp is not None)
    gaps = [(later - earlier) / 1000.0 for earlier, later in zip(stamps, stamps[1:])]
    result: dict[str, Any] = {
        "shape": "object",
        "rows": len(rows),
        "more": payload.get("more"),
        "top_level_keys": sorted(str(key)[:MAX_LABEL_CHARS] for key in payload)[:20],
        "row_keys": sorted(str(key)[:MAX_LABEL_CHARS] for key in rows[0])[:20] if rows and isinstance(rows[0], dict) else [],
        "median_spacing_s": statistics.median(gaps) if gaps else None,
        "first_timestamp_ms": stamps[0] if stamps else None,
        "last_timestamp_ms": stamps[-1] if stamps else None,
    }
    return result


def probe(
    provider: Any = None,
    *,
    windows_hours: tuple[int, ...] = WINDOWS_HOURS,
    now_ms: int | None = None,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, Any]:
    """Request each window for a sample of instruments. Never raises: every failure becomes a per-request ``error``."""
    provider = provider or PerpsPublicMarketDataProvider()
    pause = sleep if sleep is not None else time.sleep
    digest: dict[str, Any] = {"schema_version": 1, "research_only": True, "execution": "none", "windows_hours": list(windows_hours)}
    try:
        raw_instruments = provider._get_json("/v1/info/instruments")
    except (PerpsAPIError, ValueError, OSError) as exc:
        digest["error"] = f"instrument_endpoint:{type(exc).__name__}"
        return digest
    end_ms = int(now_ms if now_ms is not None else time.time() * 1000)
    results: list[dict[str, Any]] = []
    for instrument in pick_instruments(raw_instruments):
        entry: dict[str, Any] = {**instrument, "windows": []}
        for hours in windows_hours:
            request = {
                "instrument_id": instrument["instrument_id"],
                "start_timestamp": end_ms - int(hours) * 3_600_000,
                "end_timestamp": end_ms,
            }
            window: dict[str, Any] = {"hours": int(hours)}
            try:
                window.update(summarize_payload(provider._get_json("/v1/info/funding", request)))
            except (PerpsAPIError, ValueError, OSError) as exc:
                window["error"] = f"{type(exc).__name__}: {str(exc)[:120]}"
            entry["windows"].append(window)
            pause(PAUSE_SECONDS)
        results.append(entry)
    digest["instruments"] = results
    digest["verdict"] = verdict(results)
    return digest


def verdict(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Which window lengths are complete (no error, ``more`` false) for how many sampled instruments."""
    complete: dict[int, int] = {}
    truncated: dict[int, int] = {}
    errors: dict[int, int] = {}
    for entry in results:
        for window in entry.get("windows", []):
            hours = window["hours"]
            complete.setdefault(hours, 0)
            truncated.setdefault(hours, 0)
            errors.setdefault(hours, 0)
            if "error" in window:
                errors[hours] += 1
            elif window.get("more") is True:
                truncated[hours] += 1
            elif window.get("shape") == "object":
                complete[hours] += 1
    return {
        "instruments": len(results),
        "complete_by_window_hours": dict(sorted(complete.items())),
        "truncated_by_window_hours": dict(sorted(truncated.items())),
        "errors_by_window_hours": dict(sorted(errors.items())),
    }


def render(digest: dict[str, Any]) -> str:
    lines = ["Perps public funding-history probe (read-only)"]
    if digest.get("error"):
        lines.append(f"- error: {digest['error']}")
    for entry in digest.get("instruments") or []:
        lines.append(f"- {entry['symbol']} [{entry['category']}] id={entry['instrument_id']}")
        for window in entry["windows"]:
            if "error" in window:
                lines.append(f"  - {window['hours']}h: ERROR {window['error']}")
            else:
                lines.append(f"  - {window['hours']}h: rows={window.get('rows')} more={window.get('more')} "
                             f"median spacing {window.get('median_spacing_s')} s keys {window.get('row_keys')}")
    if digest.get("verdict"):
        lines.append(f"- verdict: {json.dumps(digest['verdict'], sort_keys=True)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Probe how the public Perps funding history pages, per window length")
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
