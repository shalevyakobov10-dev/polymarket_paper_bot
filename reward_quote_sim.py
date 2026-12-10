"""Read-only backtest of a two-sided reward-quoting policy against the real public trade tape (research only).

``reward_scan.py`` estimates how much of a market's reward pool a minimum-size two-sided quote could earn. That number
ignores the cost that pays for it: inventory that fills just before the price moves. This module replays the public
trade history of the same markets (Data API ``GET /trades``, no credentials, up to ~3 years back) against a simple,
fully specified quoting policy and reports the trading P&L next to the reward estimate.

Policy (everything is on the first token's ("YES") price axis; a NO bid at ``1 - a`` is a YES ask at ``a``):

* a resting YES bid at ``ref - d`` and a YES ask at ``ref + d`` (a NO bid), each of ``n`` shares (the market's minimum
  size), with ``d = fraction * max_spread``; ``ref`` is an exponential average of trade prices;
* quotes are only refreshed every ``requote_seconds`` (stale quotes are what gets picked off); a side stops quoting while
  the inventory on that side is at its cap; equal YES and NO inventory is merged into $1 (the on-chain merge).

Fill model, deliberately bracketed because the queue position is unknown from the tape:

* ``strict``: a quote fills only when a taker trade prints *through* its price (pessimistic: that is pure adverse
  selection, spread capture at the touch never happens);
* ``touch``: a quote also fills when a trade prints *at* its price (optimistic: we are first in the queue).

Honest limits, repeated in the report: the tape holds taker trades only (no cancels, no book), so latency, queue
position and the reward share are modelled, not observed; the reward estimate uses *today's* pool and competition for the
whole window; a short window cannot contain the rare resolution jump that is the main tail risk of holding
inventory in an event market. A positive number is a lead for a longer replay and then a paper session, not a profit.
Only two public GET endpoints are used: no keys, no signing, no orders.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlencode

import reward_scan

TRADES_URL = "https://data-api.polymarket.com/v2/trades"  # /trades answers HTTP 410 Gone
TRADE_LIMIT = 1_000
FALLBACK_LIMITS = (1_000, 500, 100)
DAY = 86_400
EXIT_COST = 0.01  # price units per share paid to flatten the leftover inventory at the end
MIN_EVENTS_FOR_STATS = 50
FILL_MODES = ("strict", "touch")

Event = tuple[float, float, str, float]  # (unix seconds, YES price, taker side on the YES axis, shares)


# ------------------------------------------------------------------------------------------------ trade tape
def _seconds(value: Any) -> float | None:
    number = reward_scan._number(value)
    if number is None or number <= 0:
        return None
    return number / 1000.0 if number > 1e11 else number  # tolerate millisecond timestamps


def to_events(rows: Sequence[Mapping[str, Any]], tokens: Sequence[str]) -> tuple[list[Event], dict[str, int]]:
    """Convert taker trades of a two-token market to YES-axis events, de-duplicated and time-sorted."""
    skipped = {"unknown_asset": 0, "bad_row": 0, "duplicate": 0}
    seen: set[tuple] = set()
    events: list[Event] = []
    for row in rows:
        if not isinstance(row, Mapping):
            skipped["bad_row"] += 1
            continue
        stamp, price, size = _seconds(row.get("timestamp")), reward_scan._number(row.get("price")), reward_scan._number(row.get("size"))
        side = str(row.get("side") or "").upper()
        asset = str(row.get("token_id") or row.get("asset") or "")
        if stamp is None or price is None or size is None or not 0.0 < price < 1.0 or size <= 0 or side not in ("BUY", "SELL"):
            skipped["bad_row"] += 1
            continue
        key = (row.get("transaction_hash") or row.get("transactionHash"), asset, side, price, size, stamp)
        if key in seen:
            skipped["duplicate"] += 1
            continue
        seen.add(key)
        if asset == tokens[0]:
            events.append((stamp, price, side, size))
        elif asset == tokens[1]:  # a taker BUY of NO at p is a taker SELL of YES at 1 - p
            events.append((stamp, round(1.0 - price, 6), "SELL" if side == "BUY" else "BUY", size))
        else:
            skipped["unknown_asset"] += 1
    events.sort(key=lambda event: event[0])
    return events, skipped


def fetch_trades(condition_id: str, start: int, end: int, *, getter: Callable[..., Any] = reward_scan._get_json,
                 limit: int = TRADE_LIMIT, max_requests: int = 60,
                 timeout: float = 30.0) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Taker trades of one market with ``start <= timestamp < end``, paged newest-first with the opaque cursor.

    Data API v2 ignores ``start``/``end`` for market queries (a fixed three-year window), so pages are walked back from
    the newest trade until one reaches older than ``start``. A rejected first page is retried with the next smaller
    page size (Gamma rejected large pages earlier); a feed that is not newest-first, a malformed answer or a mid-walk
    failure ends the walk and is reported, keeping the rows read so far. If the request budget runs out first,
    ``covered_from`` is the oldest timestamp read, so the caller can shrink the window instead of counting empty days.
    """
    rows: list[dict[str, Any]] = []
    info: dict[str, Any] = {"requests": 0, "pages": 0, "truncated": False, "errors": 0, "last_error": None,
                            "limit_fallbacks": 0, "covered_from": None, "limit": limit}
    cursor: str | None = None
    oldest: float | None = None
    while True:
        if info["requests"] >= max_requests:
            info["truncated"] = True
            info["covered_from"] = oldest
            break
        query: dict[str, Any] = {"condition": condition_id, "taker_only": "true"}
        if cursor:
            query["cursor"] = cursor
        else:
            query["limit"] = info["limit"]
        info["requests"] += 1
        try:
            page = getter(f"{TRADES_URL}?{urlencode(query)}", timeout=timeout)
        except (OSError, RuntimeError, ValueError) as exc:
            info["last_error"] = reward_scan.describe_error(exc)
            smaller = next((size for size in FALLBACK_LIMITS if size < info["limit"]), None)
            if cursor is None and smaller is not None:
                info["limit"] = smaller
                info["limit_fallbacks"] += 1
                continue
            info["errors"] += 1
            break
        data = page.get("data") if isinstance(page, dict) else None
        if not isinstance(data, list):
            info["errors"] += 1
            info["last_error"] = f"unexpected payload: {str(page)[:120]}"
            break
        info["pages"] += 1
        stamps = [_seconds(row.get("timestamp")) for row in data if isinstance(row, dict)]
        valid = [stamp for stamp in stamps if stamp is not None]
        if info["pages"] == 1 and len(valid) >= 2 and valid[0] < valid[-1]:
            info["errors"] += 1
            info["last_error"] = "v2 trades are not newest-first; cannot walk back from the newest trade"
            break
        for row, stamp in zip((r for r in data if isinstance(r, dict)), stamps):
            if stamp is not None and start <= stamp < end:
                rows.append(row)
        if valid:
            oldest = min(valid) if oldest is None else min(oldest, min(valid))
        paging = page.get("pagination") if isinstance(page.get("pagination"), dict) else {}
        cursor = paging.get("next_cursor") or None
        if not data or not paging.get("has_more") or not cursor or (valid and min(valid) < start):
            break
    return rows, info


# --------------------------------------------------------------------------------------------- simulation
TICKS = (0.01, 0.001, 0.0001)


def infer_tick(events: Sequence[Event]) -> float:
    """Coarsest price grid every traded price sits on (0.01 when the tape is empty); real orders live on that grid."""
    for tick in TICKS:
        if all(abs(event[1] / tick - round(event[1] / tick)) < 1e-6 for event in events):
            return tick
    return TICKS[-1]


def _grid(value: float, tick: float, *, up: bool) -> float:
    """``value`` moved away from the middle onto the tick grid (down for a bid, up for an ask); tick 0 = no grid."""
    if tick <= 0:
        return value
    steps = value / tick
    return round((math.ceil(steps - 1e-9) if up else math.floor(steps + 1e-9)) * tick, 6)


def simulate(events: Sequence[Event], *, distance: float, size: float, mode: str, start: float, end: float,
             requote_seconds: float = 60.0, alpha: float = 0.2, inventory_cap_multiple: float = 2.0,
             exit_cost: float = EXIT_COST, tick: float = 0.0) -> dict[str, Any]:
    """Replay the policy over time-sorted events; equity is marked at the smoothed reference price.

    Quotes sit on the price grid (``tick``), rounded away from the middle, because a smoothed reference price never
    equals a traded price: without the grid the two fill modes could not differ. Fills compare grid prices.
    """
    if mode not in FILL_MODES:
        raise ValueError("mode must be strict or touch")
    first_day, last_day = int(start // DAY), math.ceil(end / DAY) - 1  # an end exactly at midnight belongs to the day before
    days = list(range(first_day, last_day + 1))
    if not events or not days:
        return {"events": len(events), "days": len(days), "fills_bid": 0.0, "fills_ask": 0.0, "merged": 0.0, "daily_pnl": [0.0] * len(days),
                "pnl_mark": 0.0, "pnl_liquidated": 0.0, "inventory_end": 0.0}
    cap = inventory_cap_multiple * size
    ref = events[0][1]
    bid_price = ask_price = None
    bid_left = ask_left = 0.0
    last_requote = -math.inf
    yes = no = cash = 0.0
    fills_bid = fills_ask = merged = 0.0
    day_equity: dict[int, float] = {}
    for stamp, price, side, shares in events:
        if stamp - last_requote >= requote_seconds:
            bid_price = _grid(ref - distance, tick, up=False) if ref - distance > 0.001 else None
            ask_price = _grid(ref + distance, tick, up=True) if ref + distance < 0.999 else None
            bid_left = ask_left = size
            last_requote = stamp
        if side == "SELL" and bid_price is not None and yes < cap and bid_left > 0 and (price < bid_price if mode == "strict" else price <= bid_price):
            filled = min(bid_left, shares)
            yes += filled
            cash -= filled * bid_price
            bid_left -= filled
            fills_bid += filled
        if side == "BUY" and ask_price is not None and no < cap and ask_left > 0 and (price > ask_price if mode == "strict" else price >= ask_price):
            filled = min(ask_left, shares)
            no += filled
            cash -= filled * (1.0 - ask_price)
            ask_left -= filled
            fills_ask += filled
        pair = min(yes, no)
        if pair > 0:
            cash += pair
            yes -= pair
            no -= pair
            merged += pair
        ref += alpha * (price - ref)
        day_equity[int(stamp // DAY)] = cash + yes * ref + no * (1.0 - ref)
    daily_pnl, previous = [], 0.0
    for day in days:
        equity = day_equity.get(day, previous)
        daily_pnl.append(equity - previous)
        previous = equity
    inventory = yes + no
    return {"events": len(events), "days": len(days), "fills_bid": round(fills_bid, 4), "fills_ask": round(fills_ask, 4),
            "merged": round(merged, 4), "daily_pnl": [round(value, 6) for value in daily_pnl], "pnl_mark": round(previous, 6),
            "pnl_liquidated": round(previous - exit_cost * inventory, 6), "inventory_end": round(inventory, 4)}


def day_stats(daily: Sequence[float]) -> dict[str, Any]:
    n = len(daily)
    if n == 0:
        return {"days": 0, "mean": None, "sd": None, "t": None, "worst": None}
    mean = statistics.fmean(daily)
    if n < 3:
        return {"days": n, "mean": round(mean, 6), "sd": None, "t": None, "worst": round(min(daily), 6)}
    sd = statistics.stdev(daily)
    return {"days": n, "mean": round(mean, 6), "sd": round(sd, 6), "t": round(mean / (sd / math.sqrt(n)), 2) if sd > 0 else None,
            "worst": round(min(daily), 6)}


def evaluate_market(market: Mapping[str, Any], reward_record: Mapping[str, Any], rows: Sequence[Mapping[str, Any]],
                    *, start: float, end: float, fraction: float = 0.5) -> dict[str, Any]:  # start/end: the window actually covered
    """Both fill modes for one market, with the reward estimate for the same quote added to the daily trading P&L."""
    events, skipped = to_events(rows, market["tokens"])
    distance, size = fraction * market["max_spread"], market["min_size"]
    tick = infer_tick(events)
    reward = reward_record["quotes"][str(fraction)]
    result: dict[str, Any] = {
        "condition_id": market["condition_id"], "question": market["question"], "events": len(events), "skipped": skipped,
        "window_days": round((end - start) / DAY, 2),
        "size": size, "distance": round(distance, 5), "tick": tick, "capital_usd": reward["capital_usd"],
        "reward_daily_usd": reward["daily_usd"], "pool_per_day": market["rate_per_day"],
    }
    for mode in FILL_MODES:
        run = simulate(events, distance=distance, size=size, mode=mode, start=start, end=end, tick=tick)
        stats = day_stats(run["daily_pnl"])
        mean = stats["mean"] or 0.0
        result[mode] = {
            "fills_bid": run["fills_bid"], "fills_ask": run["fills_ask"], "merged": run["merged"], "inventory_end": run["inventory_end"],
            "trading_daily_mean_usd": stats["mean"], "trading_daily_t": stats["t"], "worst_day_usd": stats["worst"],
            "pnl_mark_usd": run["pnl_mark"], "pnl_liquidated_usd": run["pnl_liquidated"], "daily_pnl": run["daily_pnl"],
            "net_daily_usd": round(mean + reward["daily_usd"], 4),
            "net_daily_return": round((mean + reward["daily_usd"]) / reward["capital_usd"], 6) if reward["capital_usd"] else None,
        }
    return result


def _pooled_trading(counted: Sequence[Mapping[str, Any]], mode: str) -> dict[str, Any] | None:
    """Day-by-day trading P&L summed over the markets (aligned on the most recent days) with its own t-statistic."""
    series = [list(m[mode].get("daily_pnl") or []) for m in counted]
    series = [s for s in series if s]
    if not series:
        return None
    length = min(len(s) for s in series)
    pooled = [sum(s[len(s) - length + day] for s in series) for day in range(length)]
    return day_stats(pooled)


def _without_top_reward(counted: Sequence[Mapping[str, Any]], mode: str) -> dict[str, Any] | None:
    """Totals without the single market with the biggest reward estimate: one thin or near-resolution pool can dominate."""
    if len(counted) < 2:
        return None
    top = max(counted, key=lambda m: m["reward_daily_usd"])
    rest = [m for m in counted if m is not top]
    total_reward = sum(m["reward_daily_usd"] for m in counted)
    trading = sum(m[mode]["trading_daily_mean_usd"] or 0.0 for m in rest)
    reward = sum(m["reward_daily_usd"] for m in rest)
    return {"top_question": str(top["question"])[:60], "top_reward_daily_usd": round(top["reward_daily_usd"], 2),
            "top_reward_share": round(top["reward_daily_usd"] / total_reward, 3) if total_reward else None,
            "markets": len(rest), "total_trading_daily_usd": round(trading, 4), "total_reward_daily_usd": round(reward, 4),
            "total_net_daily_usd": round(trading + reward, 4)}


def summarize(markets: Sequence[Mapping[str, Any]], *, days: float, fraction: float) -> dict[str, Any]:
    counted = [m for m in markets if m["events"] >= MIN_EVENTS_FOR_STATS]
    digest: dict[str, Any] = {
        "status": "ok" if markets else "no_markets", "window_days": days, "quote_distance": f"{fraction:g} x max spread",
        "markets": len(markets), "markets_with_enough_trades": len(counted), "min_events": MIN_EVENTS_FOR_STATS,
        "modes": {}, "top": [], "interpretation": (
            "Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the "
            "whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote "
            "(optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding "
            "inventory in an event market, so a positive net is only a lead for a longer replay and a paper session."),
    }
    if not markets:
        return digest
    for mode in FILL_MODES:
        nets = [m[mode]["net_daily_usd"] for m in counted]
        trading = [m[mode]["trading_daily_mean_usd"] or 0.0 for m in counted]
        rewards = [m["reward_daily_usd"] for m in counted]
        digest["modes"][mode] = {
            "markets_net_positive": sum(1 for value in nets if value > 0), "markets": len(counted),
            "median_net_daily_usd": round(statistics.median(nets), 4) if nets else None,
            "total_net_daily_usd": round(sum(nets), 4), "total_reward_daily_usd": round(sum(rewards), 4),
            "total_trading_daily_usd": round(sum(trading), 4),
            "median_net_daily_return": round(statistics.median([m[mode]["net_daily_return"] or 0.0 for m in counted]), 6) if counted else None,
            "total_capital_usd": round(sum(m.get("capital_usd") or 0.0 for m in counted), 2),
            "pooled_trading": _pooled_trading(counted, mode),
            "without_top_reward": _without_top_reward(counted, mode),
        }
    ranked = sorted(markets, key=lambda m: m["strict"]["net_daily_usd"], reverse=True)
    digest["top"] = ranked[:10]
    fetches = [m.get("fetch") or {} for m in markets]
    digest["fetch"] = {
        "requests": sum(f.get("requests", 0) for f in fetches), "errors": sum(f.get("errors", 0) for f in fetches),
        "truncated_markets": sum(1 for f in fetches if f.get("truncated")),
        "markets_with_trades": sum(1 for m in markets if m["events"] > 0),
        "last_error": next((f["last_error"] for f in fetches if f.get("last_error")), None),
    }
    return digest


def render_report(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status')}: {digest.get('reason', '')}".rstrip(": ")]
    lines.append(f"- window={digest['window_days']:g} days, markets={digest['markets']} (>= {digest['min_events']} trades: "
                 f"{digest['markets_with_enough_trades']}), quote at {digest['quote_distance']}")
    fetch = digest.get("fetch") or {}
    lines.append(f"- trade fetch: requests={fetch.get('requests')} errors={fetch.get('errors')} truncated markets={fetch.get('truncated_markets')} "
                 f"markets with trades={fetch.get('markets_with_trades')}/{digest['markets']}"
                 + (f" last_error={fetch['last_error']}" if fetch.get("last_error") else ""))
    for mode, block in digest["modes"].items():
        lines.append(f"- {mode}: net positive in {block['markets_net_positive']}/{block['markets']} markets; per day: trading "
                     f"{block['total_trading_daily_usd']:+.2f} USD + reward {block['total_reward_daily_usd']:+.2f} USD = "
                     f"{block['total_net_daily_usd']:+.2f} USD (median market {block['median_net_daily_usd']}, "
                     f"median return {block['median_net_daily_return']})")
        pooled, rest = block.get("pooled_trading"), block.get("without_top_reward")
        if pooled:
            lines.append(f"  - trading alone, markets pooled per day: mean {pooled['mean']:+.2f} USD/day (t={pooled['t']}, "
                         f"worst day {pooled['worst']:+.2f}, {pooled['days']} days) on {block['total_capital_usd']:.0f} USD tied up")
        if rest:
            lines.append(f"  - without the biggest reward estimate ({rest['top_question']}: {rest['top_reward_daily_usd']:.2f} USD/day = "
                         f"{(rest['top_reward_share'] or 0) * 100:.0f}% of all reward): trading {rest['total_trading_daily_usd']:+.2f} + "
                         f"reward {rest['total_reward_daily_usd']:+.2f} = {rest['total_net_daily_usd']:+.2f} USD/day over {rest['markets']} markets")
    lines.append("- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):")
    for market in digest["top"]:
        strict, touch = market["strict"], market["touch"]
        lines.append(f"  - {market['question'][:62]} | n={market['size']:g} reward={market['reward_daily_usd']:.2f} "
                     f"trade={strict['trading_daily_mean_usd']}/{touch['trading_daily_mean_usd']} worst={strict['worst_day_usd']} "
                     f"events={market['events']} days={market.get('window_days')} inv_end={strict['inventory_end']}")
    lines.append(f"- note: {digest['interpretation']}")
    return lines


# --------------------------------------------------------------------------------------------------- driver
def run(*, markets_limit: int = 12, days: float = 7.0, fraction: float = 0.5, now: datetime | None = None,
        markets_fetcher: Callable[[], list[dict[str, Any]]] | None = None,
        book_fetcher: Callable[[str], dict[str, Any]] = reward_scan.fetch_book,
        trades_getter: Callable[..., Any] = reward_scan._get_json) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    end = int(now.timestamp())
    start = end - int(days * DAY)
    fetch = markets_fetcher or (lambda: reward_scan.fetch_reward_markets(max_markets=markets_limit * 3))
    parsed = [m for m in (reward_scan.parse_market(raw, now.date()) for raw in fetch()) if m]
    parsed.sort(key=lambda m: m["rate_per_day"], reverse=True)
    parsed = parsed[: markets_limit * 2]
    books = reward_scan.fetch_books([t for m in parsed for t in m["tokens"]], book_fetcher)
    results, skipped = [], {"no_reward_estimate": 0, "no_trades": 0}
    for market in parsed:
        if len(results) >= markets_limit:
            break
        record, _ = reward_scan.estimate(market, books)
        if record is None or str(fraction) not in record["quotes"]:
            skipped["no_reward_estimate"] += 1
            continue
        rows, info = fetch_trades(market["condition_id"], start, end, getter=trades_getter)
        covered = info["covered_from"]
        outcome = evaluate_market(market, record, rows, start=max(start, covered) if covered else start, end=end, fraction=fraction)
        outcome["fetch"] = info
        if outcome["events"] == 0:
            skipped["no_trades"] += 1
        results.append(outcome)
    digest = summarize(results, days=days, fraction=fraction)
    digest["skipped"] = skipped
    digest["generated_at"] = now.isoformat()
    return digest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--markets", type=int, default=12)
    parser.add_argument("--days", type=float, default=7.0)
    parser.add_argument("--fraction", type=float, default=0.5, choices=[float(f) for f in reward_scan.DISTANCE_FRACTIONS])
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    if not 1 <= args.markets <= 40 or not 1 <= args.days <= 60:
        parser.error("1 <= markets <= 40 and 1 <= days <= 60")
    digest = run(markets_limit=args.markets, days=args.days, fraction=args.fraction)
    if args.out:
        Path(args.out).write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print("\n".join(render_report(digest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
