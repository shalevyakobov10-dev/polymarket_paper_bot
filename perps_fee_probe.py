"""Read-only probe of the public Perps fee schedule coverage (research diagnostics only).

Why it exists: the paper engine only opens a position when the instrument carries a verified public fee schedule,
and the real API has been seen to publish a schedule for only a few categories (a CI poll had 2 of 22 markets
covered: equity yes, crypto 0/18, commodity 0/2), so ~98 % of entry attempts are blocked. Before anyone decides how to
treat the missing categories, this probe prints what ``/v1/info/fees`` really returns and which instrument categories
have no row of their own (since 2026-12-22 the collector applies the single published schedule to all of them, as the
docs require, so "partial" here no longer means that entries are blocked):

* which fee rows exist (instrument type, category, base taker/maker rate, number of tiers, the keys of the row);
* how many perpetual instruments exist per category, and which categories have no perpetual fee row at all;
* a coverage verdict: ``full`` (every category covered), ``partial`` or ``none``.

It only reads two public endpoints through the existing public provider, never writes to any engine state, never
changes a fee, and has no credentials, order or signing code. Any failure is reported as an ``error`` field.
"""
from __future__ import annotations

import json
from typing import Any

from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider

MAX_FEE_ROWS = 60
MAX_UNCOVERED_SYMBOLS = 60
MAX_LABEL_CHARS = 40
MAX_TIERS_REPORTED = 12


def _label(value: Any) -> str:
    return str(value if value is not None else "").strip().lower()[:MAX_LABEL_CHARS]


def _number_text(value: Any) -> str | None:
    if isinstance(value, bool) or value is None:
        return None
    return str(value)[:40]


def summarize_fee_rows(raw_fees: Any) -> dict[str, Any]:
    """Describe the fee payload without copying it: row facts only, bounded in size."""
    if not isinstance(raw_fees, dict):
        return {"shape": type(raw_fees).__name__, "rows": 0, "rows_by_instrument_type": {}, "perpetual_categories": [],
                "duplicate_perpetual_categories": [], "rows_reported": [], "top_level_keys": []}
    rows = raw_fees.get("fee_schedule")
    if not isinstance(rows, list):
        return {"shape": "object_without_fee_schedule_list", "rows": 0, "rows_by_instrument_type": {},
                "perpetual_categories": [], "duplicate_perpetual_categories": [], "rows_reported": [],
                "top_level_keys": sorted(str(key)[:MAX_LABEL_CHARS] for key in raw_fees)[:20]}
    by_type: dict[str, int] = {}
    seen: dict[str, int] = {}
    reported: list[dict[str, Any]] = []
    for row in rows:
        if not isinstance(row, dict):
            by_type["non_object"] = by_type.get("non_object", 0) + 1
            continue
        instrument_type = _label(row.get("instrument_type")) or "missing"
        by_type[instrument_type] = by_type.get(instrument_type, 0) + 1
        category = _label(row.get("category")) or "missing"
        if instrument_type == "perpetual":
            seen[category] = seen.get(category, 0) + 1
        tiers = row.get("tiers")
        if len(reported) < MAX_FEE_ROWS:
            entry = {
                "instrument_type": instrument_type,
                "category": category,
                "taker_fee_rate": _number_text(row.get("taker_fee_rate")),
                "maker_fee_rate": _number_text(row.get("maker_fee_rate")),
                "tiers": len(tiers) if isinstance(tiers, list) else None,
                "keys": sorted(str(key)[:MAX_LABEL_CHARS] for key in row)[:30],
            }
            if isinstance(tiers, list) and tiers and all(isinstance(tier, dict) for tier in tiers):
                entry["tier_taker_rates"] = [_number_text(tier.get("taker_fee_rate")) for tier in tiers[:MAX_TIERS_REPORTED]]
            reported.append(entry)
    return {
        "shape": "object",
        "rows": len(rows),
        "rows_by_instrument_type": dict(sorted(by_type.items())),
        "perpetual_categories": sorted(seen),
        "duplicate_perpetual_categories": sorted(category for category, count in seen.items() if count > 1),
        "rows_reported": reported,
        "top_level_keys": sorted(str(key)[:MAX_LABEL_CHARS] for key in raw_fees)[:20],
    }


def summarize_instruments(raw_instruments: Any) -> dict[str, Any]:
    """Count perpetual instruments per category and keep the symbols for later matching."""
    categories: dict[str, list[str]] = {}
    if isinstance(raw_instruments, list):
        for raw in raw_instruments:
            if not isinstance(raw, dict):
                continue
            if _label(raw.get("instrument_type") or "perpetual") != "perpetual":
                continue
            if raw.get("settlement") is not None:
                continue  # same filter as the collector: settled (expired) contracts are not tradable markets
            category = _label(raw.get("category")) or "missing"
            categories.setdefault(category, []).append(str(raw.get("symbol") or "")[:60])
    return {category: sorted(symbols) for category, symbols in sorted(categories.items())}


def coverage(fee_summary: dict[str, Any], instruments_by_category: dict[str, list[str]]) -> dict[str, Any]:
    """Join the two summaries: which instrument categories have no perpetual fee row."""
    covered = set(fee_summary.get("perpetual_categories") or [])
    per_category: dict[str, dict[str, Any]] = {}
    uncovered_symbols: list[str] = []
    total = 0
    covered_total = 0
    for category, symbols in instruments_by_category.items():
        has_row = category in covered
        per_category[category] = {"instruments": len(symbols), "has_perpetual_fee_row": has_row}
        total += len(symbols)
        if has_row:
            covered_total += len(symbols)
        else:
            uncovered_symbols.extend(symbols)
    if total == 0:
        verdict = "no_instruments"
    elif covered_total == total:
        verdict = "full"
    elif covered_total == 0:
        verdict = "none"
    else:
        verdict = "partial"
    return {
        "verdict": verdict,
        "instruments": total,
        "instruments_covered": covered_total,
        "per_category": per_category,
        "fee_categories_without_instruments": sorted(covered - set(instruments_by_category)),
        "uncovered_symbols": sorted(uncovered_symbols)[:MAX_UNCOVERED_SYMBOLS],
    }


def probe(provider: Any = None) -> dict[str, Any]:
    """Fetch the two public payloads and report coverage. Never raises: failures become an ``error`` field."""
    provider = provider or PerpsPublicMarketDataProvider()
    digest: dict[str, Any] = {"schema_version": 1, "research_only": True, "execution": "none"}
    try:
        raw_fees = provider._get_json("/v1/info/fees")
    except (PerpsAPIError, ValueError, OSError) as exc:
        digest["error"] = f"fee_endpoint:{type(exc).__name__}"
        return digest
    fee_summary = summarize_fee_rows(raw_fees)
    digest["fee_endpoint"] = fee_summary
    try:
        raw_instruments = provider._get_json("/v1/info/instruments")
    except (PerpsAPIError, ValueError, OSError) as exc:
        digest["error"] = f"instrument_endpoint:{type(exc).__name__}"
        return digest
    digest["coverage"] = coverage(fee_summary, summarize_instruments(raw_instruments))
    return digest


def render(digest: dict[str, Any]) -> str:
    lines = ["Perps public fee schedule coverage (read-only probe)"]
    if digest.get("error"):
        lines.append(f"- error: {digest['error']}")
    fees = digest.get("fee_endpoint") or {}
    if fees:
        lines.append(f"- fee rows: {fees.get('rows')} by type {fees.get('rows_by_instrument_type')}; "
                     f"perpetual categories {fees.get('perpetual_categories')}; top-level keys {fees.get('top_level_keys')}")
        for row in fees.get("rows_reported") or []:
            lines.append(f"  - {row['instrument_type']}/{row['category']}: taker {row['taker_fee_rate']} maker "
                         f"{row['maker_fee_rate']} tiers {row['tiers']} tier takers {row.get('tier_taker_rates')}")
        if fees.get("duplicate_perpetual_categories"):
            lines.append(f"  - duplicate perpetual categories: {fees['duplicate_perpetual_categories']}")
    cov = digest.get("coverage")
    if cov:
        lines.append(f"- coverage: {cov['verdict']} ({cov['instruments_covered']}/{cov['instruments']} instruments)")
        for category, info in cov["per_category"].items():
            lines.append(f"  - {category}: {info['instruments']} instruments, perpetual fee row: {info['has_perpetual_fee_row']}")
        if cov["fee_categories_without_instruments"]:
            lines.append(f"  - fee rows without instruments: {cov['fee_categories_without_instruments']}")
        if cov["uncovered_symbols"]:
            lines.append(f"  - uncovered symbols: {', '.join(cov['uncovered_symbols'])}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Probe which Perps categories the public fee schedule covers")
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
