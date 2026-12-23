"""Rebuild what public Perps accounts held, hour by hour, from their published fills (research data for H17).

The probe in #113 measured what this relies on: the leaderboard lists 1000 accounts, ``/v1/info/fills`` serves every
fill of any account since launch (newest first, 100 per page, ``end_timestamp`` included), ``previous_size`` is signed,
and fills that share a millisecond have no published order but as a group lead to the next size.

* Universe: the 1000 accounts with the largest volume since launch. An account with more than ``CAP_FILLS`` fills is
  marked ``fast`` and left out: nobody can follow it with an hour's delay, and its history would take most of the time.
  The board's total volume divided by the average fill tells that after a page or a few.
* Stored per account, contract and hour: size before and after, net quantity, money paid, volume and fees.
* Privacy: the repository and its logs are public. An account is stored under a short one-way hash, and the summary
  counts accounts and fills; it never shows one account.

Public GET requests only, within a time budget. A run that is cut short continues where it stopped, on the list of the
first run: that list is the sample, and an account that climbs into the board later does not join it. No credential or
order code.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sqlite3
import statistics
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, NamedTuple

from perps_history_backfill import FAR_BACK_MS, HOUR_MS, PAUSE_SECONDS, wait_out_rate_limits
from perps_market_data import PerpsAPIError, PerpsPublicMarketDataProvider

TOP = 1000  # the most the board can list
PAGE = 100
CAP_FILLS = 4000
MAX_SECONDS = 5400.0
SCHEMA = """
CREATE TABLE IF NOT EXISTS perps_accounts (
    account TEXT PRIMARY KEY,
    volume_rank INTEGER NOT NULL,
    state TEXT NOT NULL,
    notional_ratio REAL,
    board_pnl REAL NOT NULL,
    facts TEXT NOT NULL,
    collected_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS perps_accounts_listed (account TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS perps_account_hours (
    account TEXT NOT NULL,
    instrument_id INTEGER NOT NULL,
    hour_ts INTEGER NOT NULL,
    size_before REAL NOT NULL,
    size_after REAL NOT NULL,
    net REAL NOT NULL,
    cash REAL NOT NULL,
    turnover REAL NOT NULL,
    taker_turnover REAL NOT NULL,
    fees REAL NOT NULL,
    PRIMARY KEY (account, instrument_id, hour_ts)
);
"""
Request = Callable[[str, Mapping[str, Any]], Any]


class HourRow(NamedTuple):
    """One contract of one account in one hour with fills. ``net`` and ``cash`` are positive for buying."""
    hour: int
    before: float
    after: float
    net: float
    cash: float
    turnover: float
    taker_turnover: float
    fees: float


class Fill(NamedTuple):
    instrument_id: int
    at: int
    before: float
    quantity: float  # signed
    price: float
    fee: float
    taker: bool


def _parse(row: Mapping[str, Any]) -> Fill | None:
    try:
        quantity = float(row["quantity"]) * {"long": 1, "short": -1}[row["side"]]
        fill = Fill(int(row["instrument_id"]), int(row["timestamp"]), float(row["previous_size"]), quantity, float(row["price"]),
                    float(row["total_fee"]), row["taker"] is True)
    except (KeyError, TypeError, ValueError):
        return None
    return fill if all(map(math.isfinite, fill[2:6])) and fill.price > 0 else None


def aggregate(fills: Iterable[Mapping[str, Any]]) -> tuple[list[tuple], dict[str, Any]]:
    """Rows of ``perps_account_hours`` without the account, and what was seen on the way."""
    unique = {row.get("trade_id"): row for row in fills}
    parsed = sorted(fill for fill in map(_parse, unique.values()) if fill is not None)
    rows: list[tuple] = []
    moments = broken = 0
    for instrument_id, of_instrument in itertools.groupby(parsed, key=lambda fill: fill.instrument_id):
        size: float | None = None
        for hour, in_hour in itertools.groupby(of_instrument, key=lambda fill: fill.at // HOUR_MS * (HOUR_MS // 1000)):
            traded: list[Fill] = []
            first: float | None = None
            for _, together in itertools.groupby(in_hour, key=lambda fill: fill.at):
                group = list(together)
                net = sum(fill.quantity for fill in group)
                before = (min if net >= 0 else max)(fill.before for fill in group)
                if size is not None:
                    moments += 1
                    broken += abs(before - size) > 1e-9 * max(1.0, abs(size))
                first, size = before if first is None else first, before + net
                traded.extend(group)
            value = [abs(fill.quantity) * fill.price for fill in traded]
            rows.append((instrument_id, hour, first, size, sum(fill.quantity for fill in traded), sum(fill.quantity * fill.price for fill in traded),
                         sum(value), sum(amount for amount, fill in zip(value, traded) if fill.taker), sum(fill.fee for fill in traded)))
    return rows, {"fills": len(parsed), "moments": moments, "broken": broken, "malformed": len(unique) - len(parsed),
                  "liquidations": sum(1 for row in unique.values() if row.get("liquidation") is True),
                  "fee_assets": dict(Counter(str(row.get("fee_asset"))[:12] for row in unique.values() if _parse(row)))}


def fetch_fills(request: Request, address: str, notional: float, now_ms: int) -> tuple[str, list[dict[str, Any]]]:
    """``("complete", every fill since launch)``, or ``("fast", [])`` as soon as the account is known to be too fast."""
    fills: dict[Any, dict[str, Any]] = {}
    end = now_ms
    for page in range(1, CAP_FILLS // PAGE + 1):
        payload = request("/v1/info/fills", {"address": address, "start_timestamp": now_ms - FAR_BACK_MS, "end_timestamp": end})
        rows = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(rows, list):
            raise PerpsAPIError("Perps fills response has no data list")
        known = len(fills)
        fills.update((row["trade_id"], row) for row in rows)
        if payload.get("more") is not True or not rows:
            return "complete", list(fills.values())
        average = statistics.fmean(abs(float(row["price"]) * float(row["quantity"])) for row in fills.values())
        if average > 0 and notional / average > CAP_FILLS * (1 + 2 / page):
            return "fast", []
        oldest = min(int(row["timestamp"]) for row in rows)
        end = oldest if len(fills) > known and oldest < end else oldest - 1  # a full page of one millisecond: step over it
    return "fast", []


def _board(request: Request) -> list[tuple[str, tuple[float, float]]]:
    """``(address, (volume, realized profit))`` in the order of volume since launch."""
    listed: dict[str, tuple[float, float]] = {}
    for offset in range(0, TOP, PAGE):
        payload = request("/v1/info/leaderboard", {"window": "all", "sort_by": "notional", "limit": PAGE, "offset": offset})
        entries = payload.get("entries") if isinstance(payload, dict) else None
        if not isinstance(entries, list):
            raise PerpsAPIError("Perps leaderboard response has no entries")
        listed.update((str(row["account"]).lower(), (float(row["notional"]), float(row["pnl"]))) for row in entries)
    return list(listed.items())


def collect(provider: Any, db: str | Path, *, now_ms: int | None = None, max_seconds: float = MAX_SECONDS,
            sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic) -> dict[str, Any]:
    """Collect every listed account that is not stored yet; one failing account never stops the others."""
    now = int(now_ms if now_ms is not None else time.time() * 1000)
    started = clock()

    def request(path: str, params: Mapping[str, Any]) -> Any:
        payload = wait_out_rate_limits(lambda: provider._get_json(path, params), sleep)
        sleep(PAUSE_SECONDS)
        return payload

    failures: Counter[str] = Counter()
    not_reached = 0
    path = Path(db)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=20)
    try:
        conn.executescript(SCHEMA)
        stored = {row[0] for row in conn.execute("SELECT account FROM perps_accounts")}
        sample = {row[0] for row in conn.execute("SELECT account FROM perps_accounts_listed")} or (stored if len(stored) >= TOP else set())
        board = [(hashlib.sha256(address.encode()).hexdigest()[:16], address, *facts) for address, facts in _board(request)] if not sample or sample - stored else []
        if not sample:
            sample = {row[0] for row in board}
            with conn:
                conn.executemany("INSERT INTO perps_accounts_listed VALUES (?)", [(account,) for account in sample])
        for rank, (account, address, notional, pnl) in enumerate(board, 1):
            if account in stored or account not in sample:
                continue
            if clock() - started > max_seconds:
                not_reached += 1
                continue
            try:
                state, fills = fetch_fills(request, address, notional, now)
            except (PerpsAPIError, KeyError, TypeError, ValueError, OSError) as exc:
                failures[f"{type(exc).__name__}: {str(exc)[:60]}" if isinstance(exc, PerpsAPIError) else type(exc).__name__] += 1
                continue
            rows, facts = aggregate(fills)
            ratio = sum(row[6] for row in rows) / notional if state == "complete" and notional > 0 else None
            with conn:
                conn.executemany("INSERT INTO perps_account_hours VALUES (?,?,?,?,?,?,?,?,?,?)", [(account, *row) for row in rows])
                conn.execute("INSERT INTO perps_accounts VALUES (?,?,?,?,?,?,?)", (account, rank, state, ratio, pnl, json.dumps(facts), now // 1000))
        accounts = conn.execute("SELECT state, notional_ratio, facts FROM perps_accounts").fetchall()
        hours = conn.execute("SELECT COUNT(*) FROM perps_account_hours").fetchone()[0]
    finally:
        conn.close()
    facts = [json.loads(row[2]) for row in accounts if row[0] == "complete"]
    total = lambda key: sum(row[key] for row in facts)  # noqa: E731
    ratios = [row[1] for row in accounts if row[1] is not None]
    assets: Counter[str] = Counter()
    for row in facts:
        assets.update(row["fee_assets"])
    failed = sum(failures.values())
    return {"status": "ok" if sample and not failed and not not_reached else "partial", "listed": len(sample), "complete": len(facts),
            "fast": sum(1 for row in accounts if row[0] == "fast"), "failed": failed, "not_reached": not_reached, "failures": dict(failures),
            "fills": total("fills"), "hours": hours, "moment_pairs": total("moments"), "broken_moments": total("broken"),
            "malformed": total("malformed"), "liquidations": total("liquidations"), "fee_assets": dict(assets),
            "median_notional_ratio": round(statistics.median(ratios), 4) if ratios else None}


def load(db: str | Path) -> dict[str, dict[int, list[HourRow]]]:
    """``{account: {instrument_id: rows in time order}}`` for complete accounts, those without a fill included."""
    path = Path(db)
    if not path.is_file():
        return {}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        out: dict[str, dict[int, list[HourRow]]] = {row[0]: {} for row in conn.execute("SELECT account FROM perps_accounts WHERE state = 'complete'")}
        for account, instrument_id, *row in conn.execute(
                "SELECT account, instrument_id, hour_ts, size_before, size_after, net, cash, turnover, taker_turnover, fees "
                "FROM perps_account_hours ORDER BY account, instrument_id, hour_ts"):
            out[account].setdefault(instrument_id, []).append(HourRow(*row))
    finally:
        conn.close()
    return out


def board_pnl(db: str | Path) -> dict[str, float]:
    """``{account: realized profit as the leaderboard states it}``: an outside check of the rebuilt profits."""
    path = Path(db)
    if not path.is_file():
        return {}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return dict(conn.execute("SELECT account, board_pnl FROM perps_accounts WHERE state = 'complete'"))
    finally:
        conn.close()


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps accounts: hourly positions rebuilt from public fills (H17 data; counts only, no account is shown)"]
    if "listed" not in digest:
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- {digest['status']}: of {digest['listed']} listed accounts {digest['complete']} complete, {digest['fast']} too fast to follow "
                 f"(more than {CAP_FILLS} fills), {digest['failed']} failed, {digest['not_reached']} not reached in the time budget")
    if digest["fills"]:
        broken = 100 * digest["broken_moments"] / digest["moment_pairs"] if digest["moment_pairs"] else 0.0
        lines.append(f"- quality: {digest['fills']} fills in {digest['hours']} contract hours; {broken:.2f}% of the steps do not start where the last one ended; "
                     f"price x quantity is {digest['median_notional_ratio']} of the board's volume (median account)")
        lines.append(f"- liquidation fills: {digest['liquidations']}, malformed: {digest['malformed']}, fee assets: {digest['fee_assets']}")
    lines.extend(f"  - {count} x {reason}" for reason, count in digest["failures"].items())
    return lines


def run(db: str | Path, *, max_seconds: float = MAX_SECONDS) -> dict[str, Any]:
    return collect(PerpsPublicMarketDataProvider(), db, max_seconds=max_seconds)
