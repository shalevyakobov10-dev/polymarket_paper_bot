"""Helpers for the GitHub-hosted paper session (``.github/workflows/paper-session.yml``).

The workflow runs the same service and settings that ``.railway/railway.ts`` describes, in
fixed-length sessions on a GitHub runner, and carries the paper state from one session to the next.
Paper only: no secrets, no account access, no orders.

This module has two jobs:
* ``env``     — read the environment block of ``.railway/railway.ts`` (one source of truth), point its
                data paths at the runner, check that every live/account switch is off, and write the
                result to ``$GITHUB_ENV``.
* ``summary`` — read the service's own public status endpoints and write a small report.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

RAILWAY_DATA_PREFIX = "/app/data"
SAFETY_FLAGS = {
    "DRY_RUN": "true",
    "LIVE_EXECUTION_ENABLED": "false",
    "LIVE_TRADING_ENABLED": "false",
    "LIVE_TRADING_ARMED": "false",
    "ENABLE_USER_ORDER_MONITOR": "false",
}
FORBIDDEN_ENV_NAMES = ("POLYMARKET_PRIVATE_KEY", "PRIVATE_KEY", "POLYMARKET_API_KEY", "POLYMARKET_API_SECRET")
ENDPOINTS = (
    "/health",
    "/paper",
    "/event-paper",
    "/perps-market",
    "/perps-paper",
    "/execution-readiness",
    "/event-live-gate",
    "/perps-live-gate",
)
_ENV_LINE = re.compile(r'^\s*([A-Z][A-Z0-9_]*)\s*:\s*"([^"\n]*)"\s*,?\s*$')


class UnsafeSessionError(ValueError):
    """The session environment would not be a plain paper session."""


def parse_railway_env(text: str) -> dict[str, str]:
    """Return the ``env: { KEY: "value", ... }`` block of the Railway IaC file."""
    start = re.search(r"\benv\s*:\s*\{", text)
    if start is None:
        raise ValueError("no env block found in the Railway file")
    values: dict[str, str] = {}
    for line in text[start.end():].splitlines():
        if line.strip().startswith("}"):
            break
        match = _ENV_LINE.match(line)
        if match is None:
            if line.strip() and not line.strip().startswith("//"):
                raise ValueError(f"unrecognised line in env block: {line.strip()[:60]!r}")
            continue
        key, value = match.groups()
        if key in values:
            raise ValueError(f"duplicate env key: {key}")
        values[key] = value
    else:
        raise ValueError("env block is not closed")
    if not values:
        raise ValueError("env block is empty")
    return values


def to_session_env(railway_env: Mapping[str, str], data_dir: str | Path) -> dict[str, str]:
    """Rewrite data paths for the runner and prove the session is paper-only."""
    target = str(Path(data_dir))
    session: dict[str, str] = {}
    for key, value in railway_env.items():
        if key.startswith("RAILWAY_"):
            continue  # platform-specific, meaningless on a runner
        if value == RAILWAY_DATA_PREFIX or value.startswith(RAILWAY_DATA_PREFIX + "/"):
            value = target + value[len(RAILWAY_DATA_PREFIX):]
        session[key] = value
    session["DATA_DIR"] = target
    for flag, expected in SAFETY_FLAGS.items():
        if session.get(flag, "").lower() != expected:
            raise UnsafeSessionError(f"{flag} must be {expected!r} for a paper session (got {session.get(flag)!r})")
    for name in FORBIDDEN_ENV_NAMES:
        if name in session:
            raise UnsafeSessionError(f"{name} must never be part of a paper session environment")
    return session


def write_github_env(session: Mapping[str, str], path: str | Path) -> None:
    with Path(path).open("a", encoding="utf-8") as handle:
        for key, value in session.items():
            if "\n" in value or "\r" in value or "\n" in key:
                raise ValueError(f"{key}: multi-line values are not allowed")
            handle.write(f"{key}={value}\n")


def _scalars(payload: Any, limit: int = 12) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return {}
    out: dict[str, Any] = {}
    for key, value in payload.items():
        if isinstance(value, (str, int, float, bool)) or value is None:
            out[str(key)] = value
        if len(out) >= limit:
            break
    return out


def _dig(payload: Any, *path: str) -> Any:
    for key in path:
        if not isinstance(payload, dict) or key not in payload:
            return None
        payload = payload[key]
    return payload


def _pick(source: Any, names: tuple[str, ...]) -> dict[str, Any]:
    """Scalar (or null) values for the named keys that are present; nested data is never copied."""
    if not isinstance(source, dict):
        return {}
    return {
        name: source[name]
        for name in names
        if name in source and (source[name] is None or isinstance(source[name], (str, int, float, bool)))
    }


def extract_highlights(results: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The few numbers a human wants from a session. Missing fields are simply left out."""
    def payload(path: str) -> Any:
        entry = results.get(path) or {}
        return entry.get("payload") if entry.get("status") == 200 else None

    highlights: dict[str, Any] = {}
    perps = payload("/perps-paper")
    if isinstance(perps, dict):
        portfolio = perps.get("portfolio")
        highlights["perps_paper"] = {
            **_pick(portfolio, ("equity", "cash", "open_positions", "closed_positions", "closed_net_pnl",
                                "halted", "halt_reason", "peak_drawdown_pct")),
            **{f"perf_{k}": v for k, v in _pick(
                _dig(portfolio, "performance"),
                ("closed_trades", "winning_trades", "losing_trades", "win_rate_pct", "profit_factor",
                 "net_expectancy_per_closed_trade", "net_closed_pnl_after_fees_and_funding",
                 "total_fees_paid", "funding_paid", "out_of_sample_validated")).items()},
        }
        counts = _dig(portfolio, "event_counts")
        if isinstance(counts, dict):
            highlights["perps_paper"]["event_counts"] = counts
    paper = payload("/paper")
    if isinstance(paper, dict):
        highlights["event_paper_portfolio"] = _pick(
            paper.get("metrics") if isinstance(paper.get("metrics"), dict) else paper,
            ("equity", "cash", "open_positions", "closed_trades", "realized_pnl", "unrealized_pnl",
             "total_fees", "win_rate_pct", "max_drawdown_pct", "new_entries_halted", "circuit_breaker_tripped"))
    event = payload("/event-paper")
    if isinstance(event, dict):
        highlights["event_worker"] = {
            **_pick(event, ("worker_state", "cycles", "consecutive_failures", "total_failures",
                            "markets_loaded_last_cycle", "opened_last_cycle", "closed_last_cycle",
                            "event_order_journal_present")),
            "evaluation_status": _dig(event, "portfolio", "performance", "evaluation_status"),
        }
    market = payload("/perps-market")
    if isinstance(market, dict):
        highlights["perps_market_data"] = _pick(
            market, ("worker_state", "markets_in_last_snapshot", "markets_with_fee_schedule",
                     "snapshots_inserted_total", "history_rows", "consecutive_failures"))
    health = payload("/health")
    if isinstance(health, dict):
        components = health.get("components")
        highlights["health"] = {
            "status": health.get("status"),
            "components": {
                name: comp.get("status") for name, comp in components.items() if isinstance(comp, dict)
            } if isinstance(components, dict) else {},
        }
    return {key: value for key, value in highlights.items() if value}


def _render_highlights(highlights: Mapping[str, Any]) -> list[str]:
    lines: list[str] = []
    for section, values in highlights.items():
        lines += ["", f"### {section}"]
        for key, value in values.items():
            if isinstance(value, dict):
                value = ", ".join(f"{k}={v}" for k, v in value.items())
            lines.append(f"- {key}: {value}")
    return lines


def fetch_endpoints(base_url: str, *, timeout: float = 10.0) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    for path in ENDPOINTS:
        entry: dict[str, Any] = {"status": None, "payload": None, "error": None}
        try:
            with urllib.request.urlopen(base_url.rstrip("/") + path, timeout=timeout) as response:
                entry["status"] = response.status
                entry["payload"] = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            entry["status"] = exc.code
            entry["error"] = f"http_{exc.code}"
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            entry["error"] = type(exc).__name__
        results[path] = entry
    return results


def build_summary(
    results: Mapping[str, Mapping[str, Any]],
    *,
    minutes: float,
    started_at: datetime,
    finished_at: datetime,
    run_url: str = "",
) -> tuple[str, dict[str, Any]]:
    ok = sorted(path for path, entry in results.items() if entry.get("status") == 200)
    failed = sorted(path for path in results if path not in ok)
    document = {
        "kind": "paper_session_summary",
        "mode": "paper_only_no_orders",
        "started_at": started_at.astimezone(timezone.utc).isoformat(),
        "finished_at": finished_at.astimezone(timezone.utc).isoformat(),
        "planned_minutes": minutes,
        "run_url": run_url,
        "endpoints_ok": ok,
        "endpoints_failed": failed,
        "highlights": extract_highlights(results),
        "endpoints": {path: _scalars(entry.get("payload")) for path, entry in results.items()},
    }
    lines = [
        "# Paper session (paper only, no orders)",
        "",
        f"- started: {document['started_at']}",
        f"- finished: {document['finished_at']}",
        f"- planned minutes: {minutes:g}",
        f"- endpoints ok: {len(ok)}/{len(results)}" + (f" (failed: {', '.join(failed)})" if failed else ""),
    ]
    if run_url:
        lines.append(f"- run: {run_url}")
    if document["highlights"]:
        lines += ["", "## Highlights (cumulative: paper state carries over between sessions)"]
        lines += _render_highlights(document["highlights"])
    for path in sorted(results):
        scalars = document["endpoints"][path]
        lines += ["", f"## {path} — {results[path].get('status') or results[path].get('error')}"]
        lines += [f"- {key}: {value}" for key, value in scalars.items()] or ["- (no scalar fields)"]
    return "\n".join(lines) + "\n", document


def _cmd_env(args: argparse.Namespace) -> int:
    railway_env = parse_railway_env(Path(args.railway).read_text(encoding="utf-8"))
    session = to_session_env(railway_env, args.data_dir)
    write_github_env(session, args.github_env)
    print(f"wrote {len(session)} environment variables (paper only; live flags verified off)")
    return 0


def _cmd_summary(args: argparse.Namespace) -> int:
    started = datetime.fromisoformat(args.started)
    results = fetch_endpoints(args.base_url)
    markdown, document = build_summary(
        results,
        minutes=float(args.minutes),
        started_at=started,
        finished_at=datetime.now(timezone.utc),
        run_url=args.run_url,
    )
    out = Path(args.out)
    (out / "endpoints").mkdir(parents=True, exist_ok=True)
    (out / "latest.md").write_text(markdown, encoding="utf-8")
    (out / "latest.json").write_text(json.dumps(document, indent=2, sort_keys=True), encoding="utf-8")
    for path, entry in results.items():
        name = path.strip("/").replace("/", "_") or "root"
        (out / "endpoints" / f"{name}.json").write_text(
            json.dumps(entry, indent=2, sort_keys=True), encoding="utf-8"
        )
    print(markdown)
    # the session is useful even if a few endpoints are down; require only the health endpoint
    return 0 if results.get("/health", {}).get("status") == 200 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    env = sub.add_parser("env")
    env.add_argument("--railway", default=".railway/railway.ts")
    env.add_argument("--data-dir", required=True)
    env.add_argument("--github-env", required=True)
    env.set_defaults(func=_cmd_env)
    summary = sub.add_parser("summary")
    summary.add_argument("--base-url", default="http://127.0.0.1:8080")
    summary.add_argument("--started", required=True)
    summary.add_argument("--minutes", required=True)
    summary.add_argument("--run-url", default="")
    summary.add_argument("--out", required=True)
    summary.set_defaults(func=_cmd_summary)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
