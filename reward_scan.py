"""Read-only estimate of Polymarket CLOB liquidity-reward yield (research only; it never trades).

Question: for a small two-sided resting quote that meets the market's minimum size, what share of the market's daily
reward pool could it earn, as a percentage of the capital it ties up, and how large an adverse price move per share
would wipe that out?

Method (docs.polymarket.com/market-makers/liquidity-rewards):

* an order scores ``S(v, s) = ((v - s) / v) ** 2 * size`` where ``v`` is the market's max spread and ``s`` its distance
  from the size-cutoff-adjusted midpoint; orders smaller than ``rewards_min_size`` or farther than ``v`` score nothing;
* ``Q_one`` = bids of the first token + asks of its complement, ``Q_two`` = asks of the first token + bids of the
  complement; ``Q_min = min(Q_one, Q_two)``, or, with the midpoint in [0.10, 0.90], single-sided liquidity also counts
  at ``1/3``: ``max(min(Q_one, Q_two), max(Q_one, Q_two) / 3)``;
* the pool is split in proportion to each maker's ``Q_min`` over one-minute samples of the UTC day.

Honest limits, repeated in the report: the competitors' scores are taken from the *aggregated* visible book, which
overstates their total ``Q_min`` and so understates our share (conservative); the estimate assumes the quote rests the
whole day and ignores inventory loss, adverse selection and fills, which is exactly the risk a reward has to pay for;
order books and reward pools change; the reward asset may not be USDC. A high number is a lead for a paper simulation of
a quoting policy, not an expected profit. Only two public GET endpoints are used: no keys, no signing, no orders.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import statistics
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REWARDS_URL = "https://clob.polymarket.com/rewards/markets/multi"
BOOK_URL = "https://clob.polymarket.com/book"
USER_AGENT = "PolymarketPaperResearchBot/1.0 (reward-scan; read-only)"
STATE_VERSION = 1
SINGLE_SIDED_DIVISOR = 3.0
MID_LOW, MID_HIGH = 0.10, 0.90
END_CURSORS = {"", "LTE="}
DISTANCE_FRACTIONS = (0.25, 0.5)  # quote distance from the midpoint as a fraction of the max spread
MID_HISTORY = 300
MAX_MARKETS_KEPT = 150
MIN_DAY_MOVE = 0.0025  # floor for the "typical daily move" when comparing reward per share with price risk

Level = tuple[float, float]


def _number(value: Any) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed if math.isfinite(parsed) else None


# ------------------------------------------------------------------------------------------------ scoring math
def order_score(max_spread: float, distance: float, size: float) -> float:
    """``((v - s) / v) ** 2 * size`` for 0 <= s < v, otherwise zero."""
    if max_spread <= 0 or size <= 0 or distance < 0 or distance >= max_spread:
        return 0.0
    return ((max_spread - distance) / max_spread) ** 2 * size


def parse_levels(raw: Any) -> list[Level]:
    levels: list[Level] = []
    for row in raw or []:
        if not isinstance(row, Mapping):
            continue
        price, size = _number(row.get("price")), _number(row.get("size"))
        if price is None or size is None or not 0.0 < price < 1.0 or size <= 0:
            continue
        levels.append((price, size))
    return levels


def adjusted_mid(bids: Sequence[Level], asks: Sequence[Level], min_size: float) -> float | None:
    """Midpoint of the best bid and ask that each hold at least ``min_size`` (any size if none does)."""
    if not bids or not asks:
        return None
    ordered_bids = sorted(bids, key=lambda level: -level[0])
    ordered_asks = sorted(asks, key=lambda level: level[0])
    best_bid = next((p for p, s in ordered_bids if s >= min_size), ordered_bids[0][0])
    best_ask = next((p for p, s in ordered_asks if s >= min_size), ordered_asks[0][0])
    if best_bid > best_ask:
        return None
    return (best_bid + best_ask) / 2.0


def side_score(levels: Sequence[Level], mid: float, max_spread: float, min_size: float) -> float:
    return sum(order_score(max_spread, abs(price - mid), size) for price, size in levels if size >= min_size)


def q_min(q_one: float, q_two: float, mid: float) -> float:
    if MID_LOW <= mid <= MID_HIGH:
        return max(min(q_one, q_two), max(q_one, q_two) / SINGLE_SIDED_DIVISOR)
    return min(q_one, q_two)


# --------------------------------------------------------------------------------------------- market parsing
def _date(value: Any) -> date | None:
    if not isinstance(value, str) or len(value) < 10:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def parse_market(raw: Any, today: date) -> dict[str, Any] | None:
    """A binary market with an active reward pool, in price units (max spread 3.5 cents -> 0.035), or None."""
    if not isinstance(raw, Mapping):
        return None
    max_spread_cents, min_size = _number(raw.get("rewards_max_spread")), _number(raw.get("rewards_min_size"))
    if max_spread_cents is None or min_size is None or max_spread_cents <= 0 or min_size <= 0:
        return None
    active: list[tuple[float, str]] = []
    for config in raw.get("rewards_config") or []:
        if not isinstance(config, Mapping):
            continue
        rate = _number(config.get("rate_per_day"))
        start, end = _date(config.get("start_date")), _date(config.get("end_date"))
        if rate is None or rate <= 0 or (start and start > today) or (end and end < today):
            continue
        active.append((rate, str(config.get("asset_address") or "")))
    if not active:
        return None
    asset = max(active)[1]
    tokens = [str(t.get("token_id")) for t in raw.get("tokens") or [] if isinstance(t, Mapping) and t.get("token_id")]
    if len(tokens) != 2 or tokens[0] == tokens[1]:
        return None
    return {
        "condition_id": str(raw.get("condition_id") or ""),
        "question": str(raw.get("question") or "")[:120],
        "rate_per_day": sum(rate for rate, a in active if a == asset),
        "mixed_assets": len({a for _, a in active}) > 1,
        "max_spread": max_spread_cents / 100.0,
        "min_size": min_size,
        "tokens": tokens,
        "day_change": _number(raw.get("one_day_price_change")),
        "volume_24hr": _number(raw.get("volume_24hr")),
        "competitiveness": _number(raw.get("market_competitiveness")),
    }


# ------------------------------------------------------------------------------------------------- estimation
def estimate(market: Mapping[str, Any], books: Mapping[str, Any]) -> tuple[dict[str, Any] | None, str]:
    """Estimated daily reward of a minimum-size two-sided quote, or (None, reason)."""
    first, second = market["tokens"]
    parsed = {}
    for token in (first, second):
        book = books.get(token)
        if not isinstance(book, Mapping) or book.get("error"):
            return None, "book_unavailable"
        parsed[token] = (parse_levels(book.get("bids")), parse_levels(book.get("asks")))
    v, n = float(market["max_spread"]), float(market["min_size"])
    (bids_a, asks_a), (bids_b, asks_b) = parsed[first], parsed[second]
    mid_a, mid_b = adjusted_mid(bids_a, asks_a, n), adjusted_mid(bids_b, asks_b, n)
    if mid_a is None or mid_b is None:
        return None, "one_sided_or_crossed_book"
    if abs(mid_a + mid_b - 1.0) > 0.05:
        return None, "complement_mids_inconsistent"
    q_one = side_score(bids_a, mid_a, v, n) + side_score(asks_b, mid_b, v, n)
    q_two = side_score(asks_a, mid_a, v, n) + side_score(bids_b, mid_b, v, n)
    others = q_min(q_one, q_two, mid_a)
    depth = sum(s for _, s in bids_a + asks_a + bids_b + asks_b
                if s >= n)  # visible resting size at or above the minimum, all four ladders
    record: dict[str, Any] = {
        "mid": round(mid_a, 5), "others_q": round(others, 3), "qualifying_depth_shares": round(depth, 1),
        "rate_per_day": market["rate_per_day"], "max_spread": v, "min_size": n, "quotes": {},
    }
    for fraction in DISTANCE_FRACTIONS:
        distance = fraction * v
        mine = q_min(order_score(v, distance, n), order_score(v, distance, n), mid_a)
        total = mine + others
        share = mine / total if total > 0 else 0.0
        capital = n * (mid_a - distance + mid_b - distance)
        daily = market["rate_per_day"] * share
        if capital <= 0:
            return None, "non_positive_capital"
        record["quotes"][str(fraction)] = {
            "distance": round(distance, 5), "share": round(share, 5), "daily_usd": round(daily, 4),
            "capital_usd": round(capital, 2), "daily_return": round(daily / capital, 6),
            "reward_per_share": round(daily / n, 6),
        }
    return record, "ok"


# ------------------------------------------------------------------------------------------------------ state
def new_state() -> dict[str, Any]:
    return {"version": STATE_VERSION, "rounds": 0, "rounds_failed": 0, "last_error": None, "first_sample_at": None,
            "last_sample_at": None, "last_round_markets": 0, "skipped": {}, "markets": {}}


def describe_error(exc: BaseException) -> str:
    tail = exc
    while tail.__cause__ is not None or tail.__context__ is not None:
        tail = tail.__cause__ or tail.__context__
    return f"{type(exc).__name__}: {str(exc)[:120]}" + (f" <- {type(tail).__name__}: {str(tail)[:120]}" if tail is not exc else "")


def update_state(state: dict[str, Any], rows: Sequence[tuple[Mapping[str, Any], Mapping[str, Any]]], skipped: Counter,
                 *, now: datetime) -> None:
    stamp = now.astimezone(timezone.utc).isoformat()
    state["rounds"] += 1
    state["first_sample_at"] = state["first_sample_at"] or stamp
    state["last_sample_at"] = stamp
    state["last_round_markets"] = len(rows)
    state["last_error"] = None
    for reason, count in skipped.items():
        state["skipped"][reason] = state["skipped"].get(reason, 0) + count
    markets = state["markets"]
    for market, record in rows:
        entry = markets.setdefault(market["condition_id"], {"samples": 0, "mids": [], "return_sum": {}, "first_seen": stamp})
        entry["samples"] += 1
        entry["last_seen"] = stamp
        entry["question"] = market["question"]
        entry["day_change"] = market.get("day_change")
        entry["volume_24hr"] = market.get("volume_24hr")
        entry["latest"] = record
        entry["mids"].append([int(now.timestamp()), record["mid"]])
        del entry["mids"][:-MID_HISTORY]
        for key, quote in record["quotes"].items():
            entry["return_sum"][key] = entry["return_sum"].get(key, 0.0) + quote["daily_return"]
    if len(markets) > MAX_MARKETS_KEPT:
        for key in sorted(markets, key=lambda k: markets[k].get("last_seen", ""))[: len(markets) - MAX_MARKETS_KEPT]:
            del markets[key]


def load_state(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return new_state()
    if not isinstance(data, dict) or data.get("version") != STATE_VERSION or not isinstance(data.get("markets"), dict):
        return new_state()
    base = new_state()
    base.update(data)
    return base


def save_state(path: str | Path, state: Mapping[str, Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=target.parent, prefix=target.name + ".", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(state, stream, sort_keys=True)
        os.replace(temp, target)
    except BaseException:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------------------------------- summary
def summarize(state: Mapping[str, Any], *, top: int = 10, headline: str = "0.5") -> dict[str, Any]:
    rounds = int(state.get("rounds", 0))
    if rounds == 0:
        return {"status": "no_samples", "rounds": 0, "rounds_failed": int(state.get("rounds_failed", 0)),
                "last_error": state.get("last_error")}
    rows = []
    for condition_id, entry in state.get("markets", {}).items():
        latest = entry.get("latest") or {}
        quote = (latest.get("quotes") or {}).get(headline)
        samples = int(entry.get("samples", 0))
        if not quote or samples <= 0:
            continue
        mids = [m for _, m in entry.get("mids", [])]
        times = [t for t, _ in entry.get("mids", [])]
        window_hours = round((max(times) - min(times)) / 3600.0, 2) if len(times) > 1 else 0.0
        move = _number(entry.get("day_change"))
        reference_move = max(abs(move) if move is not None else 0.0, MIN_DAY_MOVE)
        rows.append({
            "condition_id": condition_id, "question": entry.get("question", ""), "samples": samples,
            "rate_per_day": latest.get("rate_per_day"), "max_spread_cents": round(latest.get("max_spread", 0) * 100, 3),
            "min_size": latest.get("min_size"), "mid": latest.get("mid"),
            "daily_usd": quote["daily_usd"], "capital_usd": quote["capital_usd"],
            "daily_return_latest": quote["daily_return"],
            "daily_return_mean": round(entry.get("return_sum", {}).get(headline, 0.0) / samples, 6),
            "reward_per_share": quote["reward_per_share"], "share": quote["share"],
            "qualifying_depth_shares": latest.get("qualifying_depth_shares"),
            "one_day_price_change": move,
            "reward_cover_of_day_move": round(quote["reward_per_share"] / reference_move, 3),
            "observed_mid_range": round(max(mids) - min(mids), 5) if mids else None, "window_hours": window_hours,
        })
    if not rows:
        return {"status": "no_scored_markets", "rounds": rounds, "rounds_failed": int(state.get("rounds_failed", 0)),
                "skipped": dict(state.get("skipped", {})), "last_error": state.get("last_error")}
    rows.sort(key=lambda row: row["daily_return_mean"], reverse=True)
    returns = [row["daily_return_mean"] for row in rows]
    return {
        "status": "ok", "rounds": rounds, "rounds_failed": int(state.get("rounds_failed", 0)),
        "last_error": state.get("last_error"), "first_sample_at": state.get("first_sample_at"),
        "last_sample_at": state.get("last_sample_at"), "markets_scored": len(rows),
        "headline_quote_distance": f"{float(headline):g} x max spread from the midpoint",
        "median_daily_return": round(statistics.median(returns), 6), "best_daily_return": round(returns[0], 6),
        "markets_above_0_5_pct_per_day": sum(1 for value in returns if value >= 0.005),
        "markets_above_2_pct_per_day": sum(1 for value in returns if value >= 0.02),
        "skipped": dict(state.get("skipped", {})), "top": rows[:top],
        "interpretation": (
            "A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores "
            "fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible "
            "book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, "
            "not that quoting is profitable; that needs a paper simulation against the real trade flow."),
    }


def render_report(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)"]
    if digest.get("status") != "ok":
        reason = f"; last_error={digest['last_error']}" if digest.get("last_error") else ""
        return lines + [f"- {digest.get('status')}: rounds={digest.get('rounds', 0)} failed={digest.get('rounds_failed', 0)}{reason}"]
    lines.append(f"- rounds={digest['rounds']} (failed {digest['rounds_failed']}), markets scored={digest['markets_scored']}, "
                 f"quote at {digest['headline_quote_distance']}; samples {digest['first_sample_at']} -> {digest['last_sample_at']}")
    lines.append(f"- estimated daily return on the capital tied up (reward only): median {digest['median_daily_return'] * 100:.3f}%, "
                 f"best {digest['best_daily_return'] * 100:.3f}%; markets >= 0.5%/day: {digest['markets_above_0_5_pct_per_day']}, "
                 f">= 2%/day: {digest['markets_above_2_pct_per_day']}")
    if digest.get("skipped"):
        lines.append("- skipped: " + ", ".join(f"{k}={v}" for k, v in sorted(digest["skipped"].items())))
    lines.append("- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h "
                 "price move, observed mid range over the window):")
    for row in digest["top"]:
        lines.append(
            f"  - {row['question'][:70]} | pool={row['rate_per_day']:g} v={row['max_spread_cents']:g}c min={row['min_size']:g} "
            f"capital=${row['capital_usd']:.0f} reward=${row['daily_usd']:.2f} ret={row['daily_return_mean'] * 100:.3f}% "
            f"cover={row['reward_cover_of_day_move']} range={row['observed_mid_range']} over {row['window_hours']}h n={row['samples']}")
    lines.append(f"- note: {digest['interpretation']}")
    return lines


# ------------------------------------------------------------------------------------------------------ network
def _get_json(url: str, *, timeout: float) -> Any:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(request, timeout=timeout) as response:  # noqa: S310 - fixed https endpoints
        if getattr(response, "status", 200) != 200:
            raise RuntimeError("non-200 response")
        return json.loads(response.read().decode("utf-8"))


def fetch_reward_markets(*, max_markets: int = 60, page_size: int = 100, max_pages: int = 4, timeout: float = 30.0,
                         attempts: int = 3, pause: float = 2.0) -> list[dict[str, Any]]:
    """Reward markets, highest daily pool first (paged by cursor; a transient failure is retried)."""
    rows: list[dict[str, Any]] = []
    cursor = ""
    for _ in range(max_pages):
        query = {"order_by": "rate_per_day", "position": "DESC", "page_size": page_size}
        if cursor:
            query["next_cursor"] = cursor
        last: Exception | None = None
        payload: Any = None
        for attempt in range(max(1, attempts)):
            if attempt:
                time.sleep(pause * attempt)
            try:
                payload = _get_json(f"{REWARDS_URL}?{urlencode(query)}", timeout=timeout)
                break
            except (OSError, RuntimeError, ValueError) as exc:
                last = exc
        else:
            assert last is not None
            raise last
        page = payload.get("data") if isinstance(payload, dict) else payload
        if not isinstance(page, list):
            raise ValueError("rewards response has no data list")
        rows.extend(row for row in page if isinstance(row, dict))
        cursor = str(payload.get("next_cursor") or "") if isinstance(payload, dict) else ""
        if cursor in END_CURSORS or not page or len(rows) >= max_markets * 3:
            break
    return rows


def fetch_book(token: str, *, timeout: float = 20.0) -> dict[str, Any]:
    return _get_json(f"{BOOK_URL}?{urlencode({'token_id': token})}", timeout=timeout)


def fetch_books(tokens: Sequence[str], fetcher: Callable[[str], dict[str, Any]], *, workers: int = 4) -> dict[str, Any]:
    unique = list(dict.fromkeys(tokens))

    def one(token: str) -> tuple[str, Any]:
        try:
            result = fetcher(token)
            return token, result if isinstance(result, dict) else {"error": "non-object book"}
        except Exception as exc:  # noqa: BLE001 - isolate per-token failures
            return token, {"error": f"{type(exc).__name__}: {str(exc)[:160]}"}

    if not unique:
        return {}
    with ThreadPoolExecutor(max_workers=max(1, min(workers, len(unique))), thread_name_prefix="reward-book") as pool:
        return dict(pool.map(one, unique))


def run_round(state: dict[str, Any], *, markets_fetcher: Callable[[], list[dict[str, Any]]],
              book_fetcher: Callable[[str], dict[str, Any]], max_markets: int, now: datetime | None = None) -> None:
    now = now or datetime.now(timezone.utc)
    skipped: Counter = Counter()
    parsed = []
    for raw in markets_fetcher():
        market = parse_market(raw, now.date())
        if market is None:
            skipped["no_active_reward_pool"] += 1
        else:
            parsed.append(market)
    parsed.sort(key=lambda market: market["rate_per_day"], reverse=True)
    parsed = parsed[:max_markets]
    books = fetch_books([token for market in parsed for token in market["tokens"]], book_fetcher)
    rows = []
    for market in parsed:
        record, reason = estimate(market, books)
        if record is None:
            skipped[reason] += 1
        else:
            rows.append((market, record))
    update_state(state, rows, skipped, now=now)


def _cmd_sample(args: argparse.Namespace) -> int:
    state = load_state(args.state)
    stop = {"flag": False}

    def request_stop(_signum: int, _frame: Any) -> None:
        stop["flag"] = True

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    done = 0
    while not stop["flag"] and (args.rounds <= 0 or done < args.rounds):
        started = time.monotonic()
        try:
            run_round(state, markets_fetcher=lambda: fetch_reward_markets(max_markets=args.max_markets),
                      book_fetcher=fetch_book, max_markets=args.max_markets)
            print(f"round {state['rounds']} ok: {state['last_round_markets']} markets scored", file=sys.stderr, flush=True)
        except Exception as exc:  # noqa: BLE001
            state["rounds_failed"] += 1
            state["last_error"] = describe_error(exc)
            print(f"round failed: {state['last_error']}", file=sys.stderr, flush=True)
        try:
            save_state(args.state, state)
        except OSError as exc:
            print(f"state not saved: {exc}", file=sys.stderr, flush=True)
        done += 1
        deadline = started + args.interval
        while not stop["flag"] and time.monotonic() < deadline and (args.rounds <= 0 or done < args.rounds):
            time.sleep(min(1.0, max(0.0, deadline - time.monotonic())))
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    print("\n".join(render_report(summarize(load_state(args.state)))))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("sample", help="sample public reward markets and books every --interval seconds (read-only)")
    sample.add_argument("--state", required=True)
    sample.add_argument("--interval", type=float, default=600.0)
    sample.add_argument("--rounds", type=int, default=0, help="0 = until SIGTERM")
    sample.add_argument("--max-markets", type=int, default=40)
    sample.set_defaults(func=_cmd_sample)
    report = sub.add_parser("report", help="print the report for a saved state")
    report.add_argument("--state", required=True)
    report.set_defaults(func=_cmd_report)
    args = parser.parse_args(argv)
    if args.command == "sample" and (args.interval < 5 or not 1 <= args.max_markets <= 100):
        parser.error("interval must be >= 5 s and 1 <= max-markets <= 100")
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
