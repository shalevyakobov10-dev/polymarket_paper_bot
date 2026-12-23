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
import importlib
import json
import math
import re
import sqlite3
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

RAILWAY_DATA_PREFIX = "/app/data"
SAFETY_FLAGS = {
    "DRY_RUN": "true",
    "LIVE_EXECUTION_ENABLED": "false",
    "LIVE_TRADING_ENABLED": "false",
    "LIVE_TRADING_ARMED": "false",
    "ENABLE_USER_ORDER_MONITOR": "false",
}
# Every session's artifact is a full backup that is kept for 30 days, four times a day. Local copies travel inside it: on
# 2026-12-23 thirty of them were 39 of the 45 GB that each session downloaded, packed and uploaded.
SESSION_OVERRIDES = {"PERPS_BACKUP_RETAIN": "2", "PAPER_BACKUP_RETAIN": "2"}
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
        session[key] = SESSION_OVERRIDES.get(key, value)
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
        reasons = _dig(portfolio, "entry_blocked_reasons")
        if isinstance(reasons, dict) and reasons:
            highlights["perps_paper"]["entry_blocked_reasons"] = reasons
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


# Halts of the Perps paper engine that mean "observations were missing" (typically: the service was down
# across a funding settlement while a paper position was open). The engine refuses to estimate funding and
# halts for manual reconciliation. Risk-limit halts (drawdown) are NOT in this family and are never bypassed.
def is_funding_gap_halt(reason: str | None) -> bool:
    return isinstance(reason, str) and reason.startswith(("funding_", "published_funding_"))


def reconcile_halted_perps_paper(db_path: str | Path, log_path: str | Path, *, now: datetime | None = None) -> dict[str, Any]:
    """Archive a Perps paper account halted by a funding-observation gap and let the engine start a new epoch.

    Operator action for the GitHub-hosted paper session only. The engine's own halt logic is untouched; this
    just performs the "manual reconciliation" it asks for, by keeping the old account as a read-only archive
    file (with its closing state recorded in the log) so evidence can continue to accumulate.
    """
    path = Path(db_path)
    when = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    if not path.exists():
        return {"action": "none", "reason": "no_database"}
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            row = conn.execute(
                "SELECT cash, peak_equity, halted, halt_reason, updated_at FROM perps_paper_account WHERE account_id=1"
            ).fetchone()
            open_positions = conn.execute(
                "SELECT COUNT(*) FROM perps_paper_positions WHERE status='OPEN'").fetchone()[0]
            closed_count, closed_net = conn.execute(
                "SELECT COUNT(*), COALESCE(SUM(CAST(net_pnl AS REAL)), 0) "
                "FROM perps_paper_positions WHERE status != 'OPEN'").fetchone()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        return {"action": "none", "reason": f"unreadable_database:{type(exc).__name__}"}
    if row is None or not row[2]:
        return {"action": "none", "reason": "not_halted"}
    halt_reason = row[3]
    if not is_funding_gap_halt(halt_reason):
        return {"action": "none", "reason": "halted_for_a_risk_limit_not_reconciled", "halt_reason": halt_reason}
    stamp = when.strftime("%Y%m%dT%H%M%SZ")
    archive = path.with_name(f"{path.stem}.archived-{stamp}-{re.sub(r'[^a-z0-9_]+', '_', halt_reason.lower())[:40]}{path.suffix}")
    src = sqlite3.connect(str(path))
    try:
        dst = sqlite3.connect(str(archive))
        try:
            src.backup(dst)  # consistent copy including any WAL content
        finally:
            dst.close()
    finally:
        src.close()
    for suffix in ("", "-wal", "-shm"):
        try:
            Path(str(path) + suffix).unlink()
        except FileNotFoundError:
            pass
    record = {
        "at": when.isoformat(),
        "action": "archived_halted_perps_paper_account",
        "halt_reason": halt_reason,
        "archive": archive.name,
        "cash_at_halt": row[0],
        "peak_equity_at_halt": row[1],
        "positions_open_at_halt": open_positions,
        "closed_trades_in_archived_epoch": closed_count,
        "net_pnl_closed_trades_in_archived_epoch_approx": round(float(closed_net), 6),
        "note": "funding observations were missing; engine refuses to estimate; new paper epoch started",
    }
    log = Path(log_path)
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def funding_gap_halt_from_payload(payload: Any) -> str | None:
    """The halt reason if /perps-paper reports an account halted by the funding-observation family."""
    portfolio = _dig(payload, "portfolio")
    if isinstance(portfolio, dict) and portfolio.get("halted") is True:
        reason = portfolio.get("halt_reason")
        if is_funding_gap_halt(reason):
            return str(reason)
    return None


def _get_json(url: str, timeout: float = 10.0) -> Any:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def read_reconciliations(log_path: str | Path, limit: int = 5) -> list[dict[str, Any]]:
    try:
        lines = Path(log_path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    records: list[dict[str, Any]] = []
    for line in lines[-limit:]:
        try:
            item = json.loads(line)
        except ValueError:
            continue
        if isinstance(item, dict):
            records.append(item)
    return records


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
    reconciliations: list[dict[str, Any]] | None = None,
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
        "recent_reconciliations": list(reconciliations or []),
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
    if document["recent_reconciliations"]:
        lines += ["", "## Recent reconciliations (operator actions on halted paper accounts)"]
        lines += [
            f"- {item.get('at')}: {item.get('action')} ({item.get('halt_reason')}) -> {item.get('archive')}"
            for item in document["recent_reconciliations"]
        ]
    if document["highlights"]:
        lines += ["", "## Highlights (cumulative: paper state carries over between sessions)"]
        lines += _render_highlights(document["highlights"])
    for path in sorted(results):
        scalars = document["endpoints"][path]
        lines += ["", f"## {path} — {results[path].get('status') or results[path].get('error')}"]
        lines += [f"- {key}: {value}" for key, value in scalars.items()] or ["- (no scalar fields)"]
    return "\n".join(lines) + "\n", document


def walk_forward_digest(report: Mapping[str, Any]) -> dict[str, Any]:
    """The few fields of a frozen-policy walk-forward report a human needs. Never claims validation."""
    aggregate = report.get("aggregate") if isinstance(report.get("aggregate"), dict) else {}
    folds = []
    for fold in report.get("fold_reports") or []:
        if isinstance(fold, dict):
            row = _pick(fold, (
                "fold", "test_start", "test_end", "closed_trades", "paper_entry_events",
                "net_closed_pnl_after_fees_and_funding", "profit_factor", "peak_drawdown_pct",
                "open_positions_at_test_end", "fold_consistency_passed"))
            reasons = fold.get("blocked_reasons")
            row["blocked_reasons"] = [str(r)[:80] for r in reasons[:8]] if isinstance(reasons, list) else []
            folds.append(row)
    return {
        "status": "ok",
        **_pick(report, ("validation_state", "first_capture_at", "last_capture_at", "distinct_capture_timestamps",
                         "snapshots_in_requested_window", "fold_count", "walk_forward_consistency_passed",
                         "out_of_sample_validated")),
        "aggregate": _pick(aggregate, (
            "paper_entry_events", "closed_trades", "net_closed_pnl_after_fees_and_funding", "profit_factor",
            "minimum_sample_passed", "all_folds_consistent")),
        "folds": folds,
        "interpretation": "exploratory consistency diagnostic of a frozen policy; not validation, not approval",
    }


def render_walk_forward(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Walk-forward diagnostic (frozen policy, exploratory; paper only)"]
    if digest.get("status") != "ok":
        return lines + [f"- not available yet: {digest.get('reason')}"]
    for key in ("window", "validation_state", "first_capture_at", "last_capture_at", "distinct_capture_timestamps"):
        lines.append(f"- {key}: {digest.get(key)}")
    lines.append("- aggregate: " + ", ".join(f"{k}={v}" for k, v in (digest.get("aggregate") or {}).items()))
    for fold in digest.get("folds") or []:
        lines.append(
            f"- fold {fold.get('fold')}: closed={fold.get('closed_trades')} net={fold.get('net_closed_pnl_after_fees_and_funding')} "
            f"pf={fold.get('profit_factor')} dd%={fold.get('peak_drawdown_pct')} "
            f"blocked={','.join(fold.get('blocked_reasons') or []) or '-'}")
    lines.append(f"- note: {digest.get('interpretation')}")
    return lines


def recent_window_start(db_path: str | Path, rows: int) -> str | None:
    """received_at of the ``rows``-th newest archived snapshot, or None when the archive is not larger than that.

    The walk-forward replay costs time proportional to the window, so the session runs it on a rolling window
    of the most recent rows instead of an ever-growing archive.
    """
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    try:
        row = conn.execute(
            "SELECT received_at FROM perps_market_snapshots ORDER BY received_at DESC LIMIT 1 OFFSET ?",
            (max(0, int(rows) - 1),),
        ).fetchone()
    finally:
        conn.close()
    return row[0] if row else None


def _append_section(out: Path, key: str, digest: Mapping[str, Any], lines: list[str]) -> str:
    """Append a rendered section to summary/latest.md and the digest to summary/latest.json (if they exist)."""
    section = "\n".join(lines) + "\n"
    latest_md, latest_json = out / "latest.md", out / "latest.json"
    if latest_md.exists():
        latest_md.write_text(latest_md.read_text(encoding="utf-8") + section, encoding="utf-8")
    if latest_json.exists():
        try:
            document = json.loads(latest_json.read_text(encoding="utf-8"))
            document[key] = dict(digest)
            latest_json.write_text(json.dumps(document, indent=2, sort_keys=True), encoding="utf-8")
        except ValueError:
            pass
    return section


def trade_stats(db_paths: Iterable[str | Path]) -> dict[str, Any]:
    """Per-trade statistics of closed Perps paper positions (descriptive; no claim of edge or validation).

    Opens each database read-only. Pools the current account and any archived epochs it is given.
    """
    rows: list[dict[str, Any]] = []
    databases = 0
    for path in db_paths:
        path = Path(path)
        if not path.is_file():
            continue
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            fetched = conn.execute(
                "SELECT symbol, side, status, close_reason, opened_at, closed_at, net_pnl, gross_pnl, "
                "entry_fee, funding_paid FROM perps_paper_positions WHERE status IN ('CLOSED','LIQUIDATED') "
                "ORDER BY closed_at, position_id"
            ).fetchall()
        except sqlite3.DatabaseError:
            continue
        finally:
            conn.close()
        databases += 1
        rows.extend(dict(row) for row in fetched)
    rows.sort(key=lambda row: (str(row["closed_at"]), str(row["opened_at"])))
    if not rows:
        return {"status": "no_closed_trades", "databases_read": databases, "closed_trades": 0}
    nets = [float(row["net_pnl"]) for row in rows]
    gross = [float(row["gross_pnl"]) for row in rows]
    n = len(nets)
    wins = [x for x in nets if x > 0]
    losses = [x for x in nets if x < 0]
    mean = sum(nets) / n
    result: dict[str, Any] = {
        "status": "ok", "databases_read": databases, "closed_trades": n,
        "net_pnl_total": round(sum(nets), 4), "gross_pnl_total": round(sum(gross), 4),
        "entry_fees_total": round(sum(float(r["entry_fee"]) for r in rows), 4),
        "funding_total": round(sum(float(r["funding_paid"]) for r in rows), 4),
        "mean_net_per_trade": round(mean, 5),
        "win_rate_pct": round(100 * len(wins) / n, 2),
        "avg_win": round(sum(wins) / len(wins), 4) if wins else None,
        "avg_loss": round(sum(losses) / len(losses), 4) if losses else None,
        "payoff_ratio": round((sum(wins) / len(wins)) / abs(sum(losses) / len(losses)), 3) if wins and losses else None,
    }
    if n >= 2:
        sd = statistics.stdev(nets)
        result["stdev_net_per_trade"] = round(sd, 5)
        if sd > 0:
            sem = sd / math.sqrt(n)
            result["t_stat_mean_net"] = round(mean / sem, 3)
            result["mean_net_ci95_approx"] = [round(mean - 1.96 * sem, 5), round(mean + 1.96 * sem, 5)]
            result["ci95_lower_above_zero"] = mean - 1.96 * sem > 0
    peak = cumulative = 0.0
    drawdown = 0.0
    for value in nets:
        cumulative += value
        peak = max(peak, cumulative)
        drawdown = max(drawdown, peak - cumulative)
    result["max_drawdown_of_closed_sequence"] = round(drawdown, 4)
    holds = []
    for row in rows:
        try:
            holds.append((datetime.fromisoformat(row["closed_at"]) - datetime.fromisoformat(row["opened_at"])).total_seconds() / 60)
        except (TypeError, ValueError):
            continue
    if holds:
        result["median_hold_minutes"] = round(statistics.median(holds), 1)

    def breakdown(key: str) -> dict[str, Any]:
        groups: dict[str, list[float]] = {}
        for row, net in zip(rows, nets):
            groups.setdefault(str(row[key]), []).append(net)
        ordered = sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))[:15]
        return {name: {"trades": len(v), "net": round(sum(v), 4), "win_rate_pct": round(100 * sum(1 for x in v if x > 0) / len(v), 1)}
                for name, v in ordered}

    result["by_side"] = breakdown("side")
    result["by_close_reason"] = breakdown("close_reason")
    result["by_symbol"] = breakdown("symbol")
    result["interpretation"] = (
        "descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and "
        "slicing by symbol/reason multiplies false positives"
    )
    return result


def render_trade_stats(stats: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps paper trade statistics (all epochs; descriptive only)"]
    if stats.get("status") != "ok":
        return lines + [f"- {stats.get('status')}: closed_trades={stats.get('closed_trades', 0)}"]
    for key in ("closed_trades", "net_pnl_total", "gross_pnl_total", "entry_fees_total", "funding_total",
                "mean_net_per_trade", "stdev_net_per_trade", "t_stat_mean_net", "mean_net_ci95_approx",
                "ci95_lower_above_zero", "win_rate_pct", "avg_win", "avg_loss", "payoff_ratio",
                "max_drawdown_of_closed_sequence", "median_hold_minutes"):
        if key in stats:
            lines.append(f"- {key}: {stats[key]}")
    for title in ("by_side", "by_close_reason", "by_symbol"):
        group = stats.get(title) or {}
        lines.append(f"- {title}: " + "; ".join(
            f"{name}: n={v['trades']} net={v['net']} win%={v['win_rate_pct']}" for name, v in group.items()))
    lines.append(f"- note: {stats.get('interpretation')}")
    return lines


def _cmd_trade_stats(args: argparse.Namespace) -> int:
    """Never fails the session: any problem is recorded as an unavailable section."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        paths = [Path(args.db)]
        if args.archived_glob_dir:
            paths += sorted(Path(args.archived_glob_dir).glob("perps_paper.archived-*.sqlite3"))
        stats = trade_stats(paths)
    except Exception as exc:  # noqa: BLE001
        stats = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
    (out / "trade_stats.json").write_text(json.dumps(stats, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "trade_stats", stats, render_trade_stats(stats)))
    return 0


def _cmd_market_structure(args: argparse.Namespace) -> int:
    """Append the cumulative CLOB market-structure study to the summary. Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import market_structure_scan as scan

        digest = scan.summarize(scan.load_state(args.state))
        lines = scan.render_report(digest)
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## CLOB market structure, fee-aware (read-only snapshots; descriptive only)",
                 f"- not_available: {digest['reason']}"]
    (out / "market_structure.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "market_structure", digest, lines))
    return 0


def _cmd_reward_scan(args: argparse.Namespace) -> int:
    """Append the cumulative CLOB liquidity-rewards estimate to the summary. Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import reward_scan as rewards

        digest = rewards.summarize(rewards.load_state(args.state))
        lines = rewards.render_report(digest)
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)",
                 f"- not_available: {digest['reason']}"]
    (out / "reward_scan.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "reward_scan", digest, lines))
    return 0


def _cmd_reward_sim(args: argparse.Namespace) -> int:
    """Append the reward-quoting backtest on the public trade tape to the summary. Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import reward_quote_sim as quote_sim

        digest = quote_sim.run(markets_limit=args.markets, days=args.days)
        lines = quote_sim.render_report(digest)
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)",
                 f"- not_available: {digest['reason']}"]
    (out / "reward_sim.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "reward_sim", digest, lines))
    return 0


def _cmd_reward_forward(args: argparse.Namespace) -> int:
    """Append the pre-registered forward test of reward quoting (or its replay) to the summary. Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    name = "reward_forward_replay" if args.replay_days > 0 else "reward_forward"
    try:
        import reward_forward as forward

        digest = forward.run(args.state, replay_days=args.replay_days)
        lines = forward.render_report(digest)
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session (and never replaces a stored cohort)
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)",
                 f"- not_available: {digest['reason']}"]
    (out / f"{name}.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, name, digest, lines))
    return 0


def _cmd_structure_study(args: argparse.Namespace) -> int:
    """Append the read-only structure study of the archived perps history. Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import perps_structure_study as study

        digest = study.run(args.db, max_rows=args.max_rows)
        lines = study.render(digest)
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## Perps market structure study (archived history, read-only, in-sample)",
                 f"- not_available: {digest['reason']}"]
    (out / "structure_study.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "structure_study", digest, lines))
    return 0


def _cmd_hourly_archive(args: argparse.Namespace) -> int:
    """Extend the compact hourly Perps archive from the snapshot history (read-only source). Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import perps_hourly_archive as archive

        digest = archive.update(args.db, args.archive)
        lines = archive.render(digest)
    except Exception as exc:  # noqa: BLE001 - a data-keeping step must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## Perps hourly archive (compact, kept beyond the 14-day snapshot retention; read-only source)",
                 f"- not_available: {digest['reason']}"]
    (out / "hourly_archive.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "hourly_archive", digest, lines))
    return 0


def _archive_section(args: argparse.Namespace, module_name: str, key: str, title: str, **options: Any) -> int:
    """Run ``module.run(archive, **options)`` and append its section. A research step must never fail the paper session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        module = importlib.import_module(module_name)
        digest = module.run(args.archive, **options)
        lines = module.render(digest)
    except Exception as exc:  # noqa: BLE001 - recorded in the section instead of raised
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", f"## {title}", f"- not_available: {digest['reason']}"]
    (out / f"{key}.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, key, digest, lines))
    return 0


def _cmd_mark_backfill(args: argparse.Namespace) -> int:
    """Backfill/extend hourly public marks since launch (public GET requests, bounded in time)."""
    return _archive_section(args, "perps_history_backfill", "mark_backfill", "Perps hourly mark backfill")


def _cmd_slow_study(args: argparse.Namespace) -> int:
    """Append the registered slow / cross-sectional momentum study (H12) over the backfilled marks."""
    return _archive_section(args, "perps_slow_study", "slow_study", "Perps slow and cross-sectional momentum (H12)")


def _cmd_gpu_study(args: argparse.Namespace) -> int:
    """Append the registered forward test of GPU-rental momentum (H13) on our own hourly bid/ask."""
    return _archive_section(args, "perps_gpu_momentum_study", "gpu_study", "Perps GPU-rental momentum (H13)")


def _cmd_funding_backfill(args: argparse.Namespace) -> int:
    """Backfill/extend every hourly funding settlement since launch (public GET requests, bounded in time)."""
    return _archive_section(args, "perps_funding_backfill", "funding_backfill", "Perps hourly funding backfill",
                            max_seconds=args.max_seconds, first=tuple(symbol for symbol in args.first.split(",") if symbol))


def _cmd_pairs_study(args: argparse.Namespace) -> int:
    """Append the registered relative-value study of linked contracts (H16)."""
    return _archive_section(args, "perps_pairs_study", "pairs_study", "Perps pairs of linked contracts (H16)")


def _cmd_factor_book(args: argparse.Namespace) -> int:
    """Bring the registered forward paper book (H21) up to date; a rehearsal begins on a Monday some weeks ago and stores nothing."""
    now = time.time()
    today = int(now // 86_400)
    start = today - (today - 4) % 7 - 7 * args.rehearse_weeks if args.rehearse_weeks else None
    return _archive_section(args, "perps_factor_book", "factor_book" if start is None else "factor_book_rehearsal", "Perps factor paper book (H21)", now=now, start=start)


def _cmd_carry_study(args: argparse.Namespace) -> int:
    """Append the registered study of holding the side that is paid funding (H14)."""
    return _archive_section(args, "perps_carry_study", "carry_study", "Perps funding carry since launch (H14)")


def _cmd_horizon_study(args: argparse.Namespace) -> int:
    """Append the read-only hour-scale predictability study (H11) of the archived perps history. Never fails the session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import perps_horizon_study as study

        digest = study.run(args.db, max_rows=args.max_rows, archive_db=args.archive or None)
        lines = study.render(digest)
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
        lines = ["", "## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)",
                 f"- not_available: {digest['reason']}"]
    (out / "horizon_study.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print(_append_section(out, "horizon_study", digest, lines))
    return 0


def _cmd_funding_study(args: argparse.Namespace) -> int:
    """Append a read-only Perps funding carry/directionality study; never fails the Paper session."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        import perps_funding_study as study

        digest = study.run(args.db)
        lines = study.render(digest)
    except Exception as exc:  # noqa: BLE001 - a research diagnostic cannot fail the session
        digest = {
            "status": "not_available",
            "reason": f"{type(exc).__name__}: {str(exc)[:200]}",
            "instruments": [],
        }
        lines = [
            "",
            "## Perps funding carry and directionality study (read-only)",
            f"- not_available: {digest['reason']}",
        ]
    (out / "funding_study.json").write_text(
        json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(_append_section(out, "funding_study", digest, lines))
    return 0

def _cmd_walk_forward(args: argparse.Namespace) -> int:
    """Run the existing frozen-policy walk-forward diagnostic over the archived market history.

    Never fails the session: if there is not enough history yet (or anything goes wrong) the reason is recorded.
    """
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        from perps_walk_forward_evaluation import evaluate_perps_walk_forward

        start = recent_window_start(args.db, args.max_rows)
        report = evaluate_perps_walk_forward(
            args.db, start_received_at=start, max_snapshots=min(100_000, args.max_rows + 5_000))
        digest = walk_forward_digest(report)
        digest["window"] = f"most recent {args.max_rows} archived rows" if start else "all archived rows"
        (out / "walk_forward_full.json").write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    except Exception as exc:  # noqa: BLE001 - a diagnostic must never fail the paper session
        digest = {"status": "not_available", "reason": f"{type(exc).__name__}: {str(exc)[:200]}"}
    (out / "walk_forward.json").write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    section = _append_section(out, "walk_forward", digest, render_walk_forward(digest))
    print(section)
    return 0


def _cmd_env(args: argparse.Namespace) -> int:
    railway_env = parse_railway_env(Path(args.railway).read_text(encoding="utf-8"))
    session = to_session_env(railway_env, args.data_dir)
    write_github_env(session, args.github_env)
    print(f"wrote {len(session)} environment variables (paper only; live flags verified off)")
    return 0


JOB_LIMIT_MIN = 355  # timeout-minutes of the session job
RESERVE_MIN = 25  # the studies and the save that follow the service


def service_seconds(minutes: int, *, job_started: int, now: int) -> int:
    """How long the service may run so that the save after it is never cut off.

    On 2026-12-23 a session of 330 minutes ended with its save finishing at the job's limit; a restore a few minutes
    slower would have lost six hours of paper state.
    """
    left = (JOB_LIMIT_MIN - RESERVE_MIN) * 60 - (now - job_started)
    return max(60, min(minutes * 60, left))


def _cmd_service_seconds(args: argparse.Namespace) -> int:
    print(service_seconds(args.minutes, job_started=args.job_started, now=int(time.time())))
    return 0


def _cmd_halt_check(args: argparse.Namespace) -> int:
    """Exit 3 (and print the reason) when the running service's paper account needs a funding-gap reconciliation."""
    try:
        reason = funding_gap_halt_from_payload(_get_json(args.base_url.rstrip("/") + "/perps-paper"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return 0  # unknown is not a reason to restart anything
    if reason:
        print(reason)
        return 3
    return 0


def _cmd_reconcile(args: argparse.Namespace) -> int:
    print(json.dumps(reconcile_halted_perps_paper(args.db, args.log), sort_keys=True))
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
        reconciliations=read_reconciliations(args.reconciliation_log) if args.reconciliation_log else None,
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
    # A 503 is an answer: /health reports 503 when a required component (e.g. a halted paper engine) is unhealthy,
    # and that is information to record, not a reason to discard the session. Fail only if nothing answered.
    return 0 if any(entry.get("status") is not None for entry in results.values()) else 1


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
    summary.add_argument("--reconciliation-log", default="")
    summary.set_defaults(func=_cmd_summary)
    ts = sub.add_parser("trade-stats")
    ts.add_argument("--db", required=True)
    ts.add_argument("--archived-glob-dir", default=None, help="also pool perps_paper.archived-*.sqlite3 from this directory")
    ts.add_argument("--out", required=True)
    ts.set_defaults(func=_cmd_trade_stats)
    ms = sub.add_parser("market-structure")
    ms.add_argument("--state", required=True, help="cumulative state written by market_structure_scan.py sample")
    ms.add_argument("--out", required=True)
    ms.set_defaults(func=_cmd_market_structure)
    rw = sub.add_parser("reward-scan")
    rw.add_argument("--state", required=True, help="cumulative state written by reward_scan.py sample")
    rw.add_argument("--out", required=True)
    rw.set_defaults(func=_cmd_reward_scan)
    rsim = sub.add_parser("reward-sim")
    rsim.add_argument("--out", required=True)
    rsim.add_argument("--markets", type=int, default=12)
    rsim.add_argument("--days", type=float, default=7.0)
    rsim.set_defaults(func=_cmd_reward_sim)
    rfwd = sub.add_parser("reward-forward")
    rfwd.add_argument("--state", required=True, help="cohort file carried between sessions (written once, then only read)")
    rfwd.add_argument("--out", required=True)
    rfwd.add_argument("--replay-days", type=float, default=0.0, help="pipeline check: pretend the cohort was chosen N days ago; never stores")
    rfwd.set_defaults(func=_cmd_reward_forward)
    ss = sub.add_parser("structure-study")
    ss.add_argument("--db", required=True, help="archived perps market history (opened read-only)")
    ss.add_argument("--out", required=True)
    ss.add_argument("--max-rows", type=int, default=200_000, help="most recent N archived rows to read")
    ss.set_defaults(func=_cmd_structure_study)
    ha = sub.add_parser("hourly-archive")
    ha.add_argument("--db", required=True, help="archived perps market history (opened read-only)")
    ha.add_argument("--archive", required=True, help="compact hourly archive file to create or extend")
    ha.add_argument("--out", required=True)
    ha.set_defaults(func=_cmd_hourly_archive)
    for command, handler in (("mark-backfill", _cmd_mark_backfill), ("slow-study", _cmd_slow_study), ("gpu-study", _cmd_gpu_study),
                             ("carry-study", _cmd_carry_study), ("funding-backfill", _cmd_funding_backfill), ("pairs-study", _cmd_pairs_study),
                             ("factor-book", _cmd_factor_book)):
        archive_command = sub.add_parser(command)
        archive_command.add_argument("--archive", required=True, help="compact hourly archive file that holds the backfilled marks")
        archive_command.add_argument("--out", required=True)
        if command == "funding-backfill":
            archive_command.add_argument("--max-seconds", type=float, default=120.0, help="stop asking after this long; the next session continues")
            archive_command.add_argument("--first", default="", help="comma-separated symbols to complete before the others")
        if command == "factor-book":
            archive_command.add_argument("--rehearse-weeks", type=int, default=0, help="check the pipeline on the weeks since the Monday N weeks ago; stores nothing")
        archive_command.set_defaults(func=handler)
    hs = sub.add_parser("horizon-study")
    hs.add_argument("--db", required=True, help="archived perps market history (opened read-only)")
    hs.add_argument("--out", required=True)
    hs.add_argument("--max-rows", type=int, default=1_500_000, help="most recent N archived rows to read")
    hs.add_argument("--archive", default="", help="compact hourly archive; the study uses it when it has rows")
    hs.set_defaults(func=_cmd_horizon_study)
    fs = sub.add_parser("funding-study")
    fs.add_argument("--db", required=True, help="Perps market-history SQLite archive (opened read-only)")
    fs.add_argument("--out", required=True)
    fs.set_defaults(func=_cmd_funding_study)
    wf = sub.add_parser("walk-forward")
    wf.add_argument("--db", required=True)
    wf.add_argument("--out", required=True)
    wf.add_argument("--max-rows", type=int, default=50_000,
                    help="rolling window: evaluate only the most recent N archived rows (bounds the run time)")
    wf.set_defaults(func=_cmd_walk_forward)
    budget = sub.add_parser("service-seconds")
    budget.add_argument("--minutes", type=int, required=True)
    budget.add_argument("--job-started", type=int, required=True, help="Unix time at which the job began")
    budget.set_defaults(func=_cmd_service_seconds)
    halt = sub.add_parser("halt-check")
    halt.add_argument("--base-url", default="http://127.0.0.1:8080")
    halt.set_defaults(func=_cmd_halt_check)
    reconcile = sub.add_parser("reconcile")
    reconcile.add_argument("--db", required=True)
    reconcile.add_argument("--log", required=True)
    reconcile.set_defaults(func=_cmd_reconcile)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
