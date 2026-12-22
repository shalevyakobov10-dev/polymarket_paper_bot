"""Read-only probe of the public Perps account endpoints (research diagnostics only).

Why it exists: every rule tried so far looks at prices and funding, and none of them covers its cost. The venue also
publishes a leaderboard and, per account, PnL, equity, fills and positions. Whether accounts that earned in the past
keep earning can be tested only if those histories are open for any account, reach far enough back and page in a known
way. The docs do not say, so it is measured here instead of assumed.

Privacy: the addresses are public pseudonyms, but this repository and its CI logs are public too. The digest names an
account only by the rank at which it was picked and holds field names, row counts and dates: never an address and
never an amount. An address echoed by an API error is masked.

A few dozen public GET requests, no state, no credentials, no order or signing code. Failures are reported, not raised.
"""
from __future__ import annotations

import json
import re
import time
from typing import Any, Callable, Mapping
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from perps_history_probe import DAY_MS, FAR_BACK_DAYS, summarize_rows
from perps_market_data import MAX_RESPONSE_BYTES, PERPS_API_BASE_URL, USER_AGENT

RANKS = (1, 50, 200, 600, 1000)  # volume ranks: from the largest account to the last one the board can list
PAGE = 100
PAUSE_SECONDS = 0.4
TIMEOUT_SECONDS = 10.0
ADDRESS = re.compile(r"0x[0-9a-fA-F]{8,}")
Get = Callable[[str, Mapping[str, Any]], Any]


class ProbeError(Exception):
    """One request failed; the text is what the API or the network said."""


def fetch(path: str, params: Mapping[str, Any]) -> Any:
    """GET one public endpoint. Unlike the market-data provider it keeps the API's explanation of a refusal."""
    request = Request(f"{PERPS_API_BASE_URL.rstrip('/')}{path}?{urlencode(params)}",
                      headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read(MAX_RESPONSE_BYTES))
    except HTTPError as exc:
        raise ProbeError(f"HTTP {exc.code}: {_explanation(exc)}") from None
    except (OSError, ValueError) as exc:
        raise ProbeError(type(exc).__name__) from None


def _explanation(exc: HTTPError) -> str:
    try:
        return str(json.loads(exc.read(2000))["error"])[:160]
    except (OSError, ValueError, KeyError, TypeError):
        return "no explanation"


def describe(payload: Any, *, now_ms: int) -> dict[str, Any]:
    """Facts about one response: row count, order, reach and field names. Values never leave this function."""
    if isinstance(payload, dict) and isinstance(payload.get("data"), list):
        facts = {key: value for key, value in summarize_rows(payload, now_ms=now_ms).items() if key != "shape"}
        first = payload["data"][0] if payload["data"] else None
        return {**facts, "fields": sorted(first)} if isinstance(first, dict) else facts
    if not isinstance(payload, dict):
        return {"shape": type(payload).__name__}
    nested = {}
    for key, value in payload.items():
        inner = value[0] if isinstance(value, list) and value else value
        if isinstance(inner, dict):
            nested[key] = sorted(inner)
    return {"fields": sorted(payload), "nested_fields": nested}


def probe(get: Get | None = None, *, now_ms: int | None = None, sleep: Callable[[float], None] | None = None) -> dict[str, Any]:
    """The digest, with anything that looks like an address masked wherever the API put it."""
    return json.loads(ADDRESS.sub("<address>", json.dumps(_collect(get, now_ms, sleep))))


def _collect(get: Get | None, now_ms: int | None, sleep: Callable[[float], None] | None) -> dict[str, Any]:
    ask, pause = get or fetch, sleep or time.sleep
    now = int(now_ms if now_ms is not None else time.time() * 1000)

    def request(path: str, params: Mapping[str, Any]) -> Any:
        pause(PAUSE_SECONDS)
        return ask(path, params)

    def board(offset: int, limit: int) -> dict[str, Any]:
        return request("/v1/info/leaderboard", {"window": "all", "sort_by": "notional", "offset": offset, "limit": limit})

    digest: dict[str, Any] = {"schema_version": 1, "research_only": True, "execution": "none", "accounts": []}
    try:
        first, last = board(0, PAGE), board(1000 - PAGE, PAGE)
        digest["leaderboard"] = {"total": first.get("total"), "first_page_rows": len(first["entries"]),
                                 "last_page_rows": len(last["entries"]), "fields": sorted(first["entries"][0])}
        picked = [(rank, board(rank - 1, 1)["entries"][0]["account"]) for rank in RANKS]
    except ProbeError as exc:
        digest["leaderboard"] = {"error": str(exc)}
        return digest
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        digest["leaderboard"] = {"error": f"unexpected shape: {type(exc).__name__}"}
        return digest

    window = {"start_timestamp": now - FAR_BACK_DAYS * DAY_MS, "end_timestamp": now}
    endpoints = {
        "pnl_1d": ("/v1/info/pnl", {"interval": "1d", **window}),
        "total_pnl_1d": ("/v2/info/pnl", {"interval": "1d", **window}),
        "equity_1d": ("/v1/info/equity", {"interval": "1d", **window}),
        "fills_latest": ("/v1/info/fills", {}),
        "fills_since_launch": ("/v1/info/fills", window),
        "portfolio": ("/v1/info/portfolio", {}),
    }
    for rank, address in picked:
        facts: dict[str, Any] = {}
        for name, (path, params) in endpoints.items():
            try:
                facts[name] = describe(request(path, {"address": address, **params}), now_ms=now)
            except ProbeError as exc:
                facts[name] = {"error": str(exc)}
        digest["accounts"].append({"volume_rank": rank, "endpoints": facts})
    return digest


def render(digest: Mapping[str, Any]) -> str:
    lines = ["Perps public accounts probe (read-only; no address and no amount is printed)",
             "- leaderboard: " + _pairs(digest["leaderboard"])]
    for row in digest["accounts"]:
        lines.append(f"- volume rank {row['volume_rank']}")
        lines.extend(f"  - {name}: {_pairs(facts)}" for name, facts in row["endpoints"].items())
    return "\n".join(lines)


def _pairs(facts: Mapping[str, Any]) -> str:
    return " ".join(f"{key}={value}" for key, value in facts.items())


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Probe which account histories the public Perps API serves")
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
