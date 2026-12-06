"""Read-only, fee-aware study of Polymarket CLOB market structure (research only; it never trades).

Questions it answers from public Gamma metadata and public CLOB order books:

* ``complement_buy`` / ``complement_sell``: can both outcome tokens of one market be bought for less than $1
  (or sold for more than $1) once the documented taker fee is paid on every leg?
* ``set_buy`` / ``set_sell``: for a non-augmented negRisk event (exactly one outcome resolves YES), can the YES
  token of every outcome be bought for less than $1 (or sold for more than $1) after fees?
* spread / depth of the books, by fee type, next to the fee per share, as context for any later maker study.

Honest limits, repeated in the report: a positive number in one snapshot is *not* an executable opportunity
(books move between our reads, fills are partial, the sell sides need inventory or an on-chain split/merge, gas
is ignored). That is why persistence across rounds and the visible depth are measured as well. Nothing here signs,
holds credentials or submits an order; the only network access is two public GET endpoints.

Fee model (docs.polymarket.com/trading/fees): ``fee = shares * rate * p * (1 - p)``, taker only, rounded to five
decimals, USDC. The per-market ``rate`` comes from Gamma ``feeSchedule.rate`` when present (it differs from the
documented category table for some markets); a market with ``feesEnabled == false`` pays nothing; a market whose
fee data is missing or uses an unexpected exponent is priced at a conservative 7 % rate.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import sys
import tempfile
import time
import traceback
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GAMMA_EVENTS_URL = "https://gamma-api.polymarket.com/events"
USER_AGENT = "PolymarketPaperResearchBot/1.0 (market-structure-scan; read-only)"
ASSUMED_MAX_FEE_RATE = 0.07
STATE_VERSION = 1
KINDS = ("complement_buy", "complement_sell", "set_buy", "set_sell")
# Upper bounds (price units) of the histogram bins for the gross edge at the touch, before fees.
GROSS_EDGE_BINS = (-0.10, -0.05, -0.02, -0.01, -0.005, 0.0, 0.005, 0.01)
SPREAD_BINS = (0.001, 0.005, 0.01, 0.02, 0.05, 0.10)
BEST_KEEP = 20
EDGE_EPSILON = 1e-9  # prices have at most four decimals; anything below this is float noise, not an edge

Level = tuple[float, float]  # (price, size in shares), best level first


def _number(value: Any) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed if math.isfinite(parsed) else None


def _list_field(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            decoded = json.loads(value)
        except (TypeError, ValueError):
            return []
        return decoded if isinstance(decoded, list) else []
    return []


# ----------------------------------------------------------------------------------------------- fee model
def fee_per_share(price: float, rate: float) -> float:
    """Unrounded taker fee for one share at ``price`` (the documented ``rate * p * (1 - p)``)."""
    if rate <= 0 or not 0.0 < price < 1.0:
        return 0.0
    return rate * price * (1.0 - price)


def taker_fee(shares: float, price: float, rate: float) -> float:
    """Taker fee in USDC for an order of ``shares`` at ``price``, rounded to five decimals as documented."""
    if shares <= 0:
        return 0.0
    return round(shares * fee_per_share(price, rate), 5)


def fee_rate_for_market(market: Mapping[str, Any]) -> tuple[float, str]:
    """Taker fee rate and where it came from. Never optimistic: unknown fee data is priced at the maximum."""
    schedule = market.get("feeSchedule")
    if isinstance(schedule, Mapping):
        rate = _number(schedule.get("rate"))
        exponent = _number(schedule.get("exponent"))
        if rate is not None and rate >= 0 and (exponent is None or exponent == 1.0) and schedule.get("takerOnly") is not False:
            return rate, "gamma_schedule"
        return max(rate or 0.0, ASSUMED_MAX_FEE_RATE), "unverified_fee_model"
    if market.get("feesEnabled") is False:
        return 0.0, "gamma_fees_disabled"
    return ASSUMED_MAX_FEE_RATE, "assumed_max"


# --------------------------------------------------------------------------------------- ladder arithmetic
def walk_set(ladders: Sequence[Sequence[Level]], rates: Sequence[float], *, side: str) -> dict[str, Any]:
    """Walk the visible levels of a complete set of legs while the marginal net edge stays positive.

    ``side == "buy"``: one share of every leg costs ``sum(ask + fee)`` and pays exactly $1 (one outcome wins).
    ``side == "sell"``: one share of every leg returns ``sum(bid - fee)`` against a $1 cost of producing the set.
    Returns the edge at the touch (best level of every leg) and, if positive, how many sets and how many USDC of
    net edge the visible depth supports before the marginal edge turns non-positive.
    """
    if side not in {"buy", "sell"}:
        raise ValueError("side must be 'buy' or 'sell'")
    if len(ladders) != len(rates) or not ladders:
        raise ValueError("one rate per ladder is required")
    result: dict[str, Any] = {
        "complete": all(len(ladder) > 0 for ladder in ladders),
        "touch_gross": None, "touch_net": None, "touch_sets": 0.0, "sets": 0.0, "edge_usd": 0.0, "levels_used": 0,
    }
    if not result["complete"]:
        return result

    def marginal(prices: Sequence[float]) -> tuple[float, float]:
        total = sum(prices)
        fees = sum(fee_per_share(price, rate) for price, rate in zip(prices, rates))
        if side == "buy":
            return 1.0 - total, 1.0 - total - fees
        return total - 1.0, total - 1.0 - fees

    touch_prices = [ladder[0][0] for ladder in ladders]
    result["touch_gross"], result["touch_net"] = marginal(touch_prices)
    result["touch_sets"] = min(ladder[0][1] for ladder in ladders)
    index = [0] * len(ladders)
    remaining = [ladder[0][1] for ladder in ladders]
    while True:
        prices = [ladders[i][index[i]][0] for i in range(len(ladders))]
        _, net = marginal(prices)
        if net <= EDGE_EPSILON:
            break
        take = min(remaining)
        if take <= 0:
            break
        result["sets"] += take
        result["edge_usd"] += take * net
        result["levels_used"] += 1
        exhausted = False
        for i in range(len(ladders)):
            remaining[i] -= take
            if remaining[i] <= 1e-12:
                index[i] += 1
                if index[i] >= len(ladders[i]):
                    exhausted = True
                else:
                    remaining[i] = ladders[i][index[i]][1]
        if exhausted:
            break
    result["sets"] = round(result["sets"], 6)
    result["edge_usd"] = round(result["edge_usd"], 6)
    return result


def _ladder(book: Mapping[str, Any], side: str) -> list[Level]:
    key = "asks_top5" if side == "ask" else "bids_top5"
    levels: list[Level] = []
    for row in book.get(key) or []:
        if not isinstance(row, Mapping):
            continue
        price, size = _number(row.get("price")), _number(row.get("size"))
        if price is None or size is None or not 0.0 < price < 1.0 or size <= 0:
            continue
        levels.append((price, size))
    levels.sort(key=lambda item: item[0], reverse=(side == "bid"))
    return levels


def _usable_book(book: Any) -> bool:
    return isinstance(book, Mapping) and not book.get("error") and book.get("crossed_book") is not True


# ------------------------------------------------------------------------------------------ target choice
def _market_info(market: Mapping[str, Any]) -> dict[str, Any] | None:
    """Two-outcome, open, order-book-enabled market, or None."""
    if market.get("closed") is True or market.get("active") is False:
        return None
    if market.get("enableOrderBook") is False or market.get("acceptingOrders") is False:
        return None
    tokens = [str(token).strip() for token in _list_field(market.get("clobTokenIds"))]
    outcomes = [str(outcome).strip() for outcome in _list_field(market.get("outcomes"))]
    if len(tokens) != 2 or len(outcomes) != 2 or not all(tokens) or tokens[0] == tokens[1]:
        return None
    lowered = [outcome.casefold() for outcome in outcomes]
    yes_index = lowered.index("yes") if lowered.count("yes") == 1 and lowered.count("no") == 1 else None
    rate, source = fee_rate_for_market(market)
    return {
        "market_id": str(market.get("conditionId") or market.get("id") or "").strip(),
        "question": str(market.get("question") or "")[:120],
        "tokens": tokens,
        "yes_index": yes_index,
        "rate": rate,
        "rate_source": source,
        "fee_type": str(market.get("feeType") or "none"),
    }


def _event_volume(event: Mapping[str, Any]) -> float:
    direct = _number(event.get("volume24hr"))
    if direct is not None:
        return direct
    return sum((_number(m.get("volume24hr")) or 0.0) for m in event.get("markets") or [] if isinstance(m, Mapping))


def select_targets(events: Sequence[Mapping[str, Any]], *, max_tokens: int, max_events: int) -> tuple[list[dict[str, Any]], Counter]:
    """Pick events (highest 24h volume first) within a token budget. Returns targets and skip reasons."""
    skipped: Counter = Counter()
    targets: list[dict[str, Any]] = []
    budget = max_tokens
    for event in sorted((e for e in events if isinstance(e, Mapping)), key=_event_volume, reverse=True):
        if len(targets) >= max_events or budget < 2:
            break
        raw_markets = [m for m in event.get("markets") or [] if isinstance(m, Mapping)]
        infos = [info for info in (_market_info(m) for m in raw_markets) if info and info["market_id"]]
        skipped["market_unusable"] += len(raw_markets) - len(infos)
        if not infos:
            continue
        multi = len(raw_markets) >= 2
        set_eligible = (
            multi and event.get("negRisk") is True and event.get("negRiskAugmented") is not True
            and len(infos) == len(raw_markets) and all(info["yes_index"] is not None for info in infos)
        )
        if multi and not set_eligible:
            if event.get("negRiskAugmented") is True:
                skipped["set_augmented_event"] += 1
            elif event.get("negRisk") is True:
                skipped["set_incomplete_event"] += 1
        need = 2 * len(infos)
        complement = True
        if need > budget:
            if set_eligible and len(infos) <= budget:
                need, complement = len(infos), False  # YES books only: the set test alone
            else:
                skipped["token_budget"] += 1
                continue
        budget -= need
        targets.append({
            "event_id": str(event.get("id") or ""),
            "title": str(event.get("title") or "")[:120],
            "markets": infos,
            "complement": complement,
            "set_eligible": set_eligible,
        })
    return targets, skipped


def target_tokens(target: Mapping[str, Any]) -> list[str]:
    tokens: list[str] = []
    for info in target["markets"]:
        if target["complement"]:
            tokens.extend(info["tokens"])
        else:
            tokens.append(info["tokens"][info["yes_index"]])
    return tokens


# ----------------------------------------------------------------------------------------------- analysis
def analyze_target(target: Mapping[str, Any], books: Mapping[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], Counter]:
    """Observations (one per kind and subject), spread rows and skip reasons for one event."""
    observations: list[dict[str, Any]] = []
    spreads: list[dict[str, Any]] = []
    skipped: Counter = Counter()

    def observe(kind: str, key: str, label: str, fee_type: str, legs: Sequence[Mapping[str, Any]], rates: Sequence[float],
                sources: Sequence[str]) -> None:
        side = "buy" if kind.endswith("_buy") else "sell"
        ladders = [_ladder(book, "ask" if side == "buy" else "bid") for book in legs]
        walked = walk_set(ladders, rates, side=side)
        if not walked["complete"]:
            skipped["no_liquidity_on_a_leg"] += 1
            return
        observations.append({
            "kind": kind, "key": key, "label": label, "fee_type": fee_type, "legs": len(legs),
            "touch_gross": walked["touch_gross"], "touch_net": walked["touch_net"], "touch_sets": walked["touch_sets"],
            "sets": walked["sets"], "edge_usd": walked["edge_usd"],
            "fee_sources": sorted(set(sources)),
        })

    for info in target["markets"]:
        if target["complement"]:
            pair = [books.get(token) for token in info["tokens"]]
            if all(_usable_book(book) for book in pair):
                for kind in ("complement_buy", "complement_sell"):
                    observe(kind, info["market_id"], info["question"], info["fee_type"], pair, [info["rate"]] * 2,
                            [info["rate_source"]] * 2)
                first = pair[0]
                bid, ask = _number(first.get("best_bid")), _number(first.get("best_ask"))
                if bid is not None and ask is not None and ask > bid:
                    mid = (bid + ask) / 2
                    spreads.append({
                        "fee_type": info["fee_type"], "spread": ask - bid, "mid": mid,
                        "fee_per_share_mid": fee_per_share(mid, info["rate"]),
                        "depth_usd": (_number(first.get("bid_depth_usd_top5")) or 0.0) + (_number(first.get("ask_depth_usd_top5")) or 0.0),
                    })
            else:
                skipped["book_missing_or_unusable"] += 1
    if target["set_eligible"]:
        yes_books = [books.get(info["tokens"][info["yes_index"]]) for info in target["markets"]]
        if all(_usable_book(book) for book in yes_books):
            rates = [info["rate"] for info in target["markets"]]
            sources = [info["rate_source"] for info in target["markets"]]
            fee_type = target["markets"][0]["fee_type"]
            for kind in ("set_buy", "set_sell"):
                observe(kind, target["event_id"], target["title"], fee_type, yes_books, rates, sources)
        else:
            skipped["set_book_missing_or_unusable"] += 1
    return observations, spreads, skipped


# ------------------------------------------------------------------------------------------------- state
def new_state() -> dict[str, Any]:
    return {
        "version": STATE_VERSION, "rounds": 0, "rounds_failed": 0, "first_sample_at": None, "last_sample_at": None,
        "interval_seconds": None, "observations": {}, "best": [], "streaks": {}, "spread": {}, "skipped": {},
        "events_scanned_last_round": 0, "books_fetched_last_round": 0, "last_error": None,
        "last_round_seconds": None,
    }


def describe_error(exc: BaseException) -> str:
    """One line naming the exception, its message and the innermost frame (diagnostics for unattended runs)."""
    frames = traceback.extract_tb(exc.__traceback__)
    where = f" @ {frames[-1].name}:{frames[-1].lineno}" if frames else ""
    return f"{type(exc).__name__}: {str(exc)[:200]}{where}"


def _bin_label(value: float, bins: Sequence[float]) -> str:
    for upper in bins:
        if value <= upper:
            return f"<={upper:g}"
    return f">{bins[-1]:g}"


def _kind_bucket(state: dict[str, Any], kind: str) -> dict[str, Any]:
    return state["observations"].setdefault(kind, {
        "n": 0, "gross_positive": 0, "net_positive": 0, "touch_net_max": None, "touch_gross_max": None,
        "edge_usd_sum": 0.0, "edge_usd_max": 0.0, "max_streak_rounds": 0, "fee_free_n": 0, "gross_hist": {},
    })


def update_state(state: dict[str, Any], observations: Sequence[Mapping[str, Any]], spreads: Sequence[Mapping[str, Any]],
                 skipped: Mapping[str, int], *, now: datetime, interval_seconds: float, events_scanned: int,
                 books_fetched: int) -> dict[str, Any]:
    """Fold one successful round into the cumulative state (mutates and returns it)."""
    stamp = now.astimezone(timezone.utc).isoformat()
    state["rounds"] += 1
    state["first_sample_at"] = state["first_sample_at"] or stamp
    state["last_sample_at"] = stamp
    state["interval_seconds"] = interval_seconds
    state["events_scanned_last_round"] = events_scanned
    state["books_fetched_last_round"] = books_fetched
    previous_streaks = state.get("streaks") or {}
    streaks: dict[str, int] = {}
    for obs in observations:
        bucket = _kind_bucket(state, obs["kind"])
        bucket["n"] += 1
        gross, net = obs["touch_gross"], obs["touch_net"]
        bucket["touch_gross_max"] = gross if bucket["touch_gross_max"] is None else max(bucket["touch_gross_max"], gross)
        bucket["touch_net_max"] = net if bucket["touch_net_max"] is None else max(bucket["touch_net_max"], net)
        label = _bin_label(gross, GROSS_EDGE_BINS)
        bucket["gross_hist"][label] = bucket["gross_hist"].get(label, 0) + 1
        if gross > EDGE_EPSILON:
            bucket["gross_positive"] += 1
        if "gamma_fees_disabled" in obs["fee_sources"] and len(obs["fee_sources"]) == 1:
            bucket["fee_free_n"] += 1
        if net > EDGE_EPSILON:
            bucket["net_positive"] += 1
            bucket["edge_usd_sum"] = round(bucket["edge_usd_sum"] + obs["edge_usd"], 6)
            bucket["edge_usd_max"] = max(bucket["edge_usd_max"], obs["edge_usd"])
            key = f"{obs['kind']}|{obs['key']}"
            streaks[key] = int(previous_streaks.get(key, 0)) + 1
            bucket["max_streak_rounds"] = max(bucket["max_streak_rounds"], streaks[key])
    state["streaks"] = streaks
    best = {f"{row['kind']}|{row['key']}": row for row in state["best"]}
    for obs in observations:
        key = f"{obs['kind']}|{obs['key']}"
        row = {k: obs[k] for k in ("kind", "key", "label", "fee_type", "touch_gross", "touch_net", "touch_sets", "sets", "edge_usd")}
        row["observed_at"] = stamp
        old = best.get(key)
        if old is None or (row["edge_usd"], row["touch_net"]) > (old["edge_usd"], old["touch_net"]):
            best[key] = row
    state["best"] = sorted(best.values(), key=lambda r: (r["edge_usd"], r["touch_net"]), reverse=True)[:BEST_KEEP]
    for row in spreads:
        bucket = state["spread"].setdefault(row["fee_type"], {
            "books": 0, "spread_sum": 0.0, "fee_per_share_mid_sum": 0.0, "depth_usd_sum": 0.0, "hist": {},
        })
        bucket["books"] += 1
        bucket["spread_sum"] += row["spread"]
        bucket["fee_per_share_mid_sum"] += row["fee_per_share_mid"]
        bucket["depth_usd_sum"] += row["depth_usd"]
        label = _bin_label(row["spread"], SPREAD_BINS)
        bucket["hist"][label] = bucket["hist"].get(label, 0) + 1
    for reason, count in skipped.items():
        state["skipped"][reason] = state["skipped"].get(reason, 0) + int(count)
    return state


def load_state(path: str | Path) -> dict[str, Any]:
    try:
        loaded = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(loaded, dict) and loaded.get("version") == STATE_VERSION:
            merged = new_state()
            merged.update(loaded)
            return merged
    except (OSError, ValueError):
        pass
    return new_state()


def save_state(path: str | Path, state: Mapping[str, Any]) -> None:
    """Atomic replace, so a kill in the middle of a write never leaves a corrupt file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(prefix=target.name + ".", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as tmp:
            json.dump(state, tmp, sort_keys=True)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


# ------------------------------------------------------------------------------------------------ report
def summarize(state: Mapping[str, Any], *, interval_seconds: float | None = None) -> dict[str, Any]:
    """Compact, JSON-able digest for the session summary."""
    rounds = int(state.get("rounds") or 0)
    if rounds == 0:
        return {"status": "no_samples", "rounds": 0, "rounds_failed": int(state.get("rounds_failed") or 0),
                "last_error": state.get("last_error")}
    interval = interval_seconds if interval_seconds is not None else state.get("interval_seconds")
    kinds: dict[str, Any] = {}
    for kind in KINDS:
        bucket = (state.get("observations") or {}).get(kind)
        if not bucket:
            continue
        entry = dict(bucket)
        entry["max_streak_minutes"] = round(bucket["max_streak_rounds"] * interval / 60, 1) if interval else None
        kinds[kind] = entry
    spread: dict[str, Any] = {}
    for fee_type, bucket in (state.get("spread") or {}).items():
        books = max(1, bucket["books"])
        spread[fee_type] = {
            "books": bucket["books"],
            "mean_spread": round(bucket["spread_sum"] / books, 5),
            "mean_fee_per_share_at_mid": round(bucket["fee_per_share_mid_sum"] / books, 5),
            "mean_top5_depth_usd": round(bucket["depth_usd_sum"] / books, 2),
            "spread_hist": bucket["hist"],
        }
    any_positive = any(entry["net_positive"] > 0 for entry in kinds.values())
    return {
        "status": "ok", "rounds": rounds, "rounds_failed": int(state.get("rounds_failed") or 0),
        "first_sample_at": state.get("first_sample_at"), "last_sample_at": state.get("last_sample_at"),
        "last_error": state.get("last_error"), "last_round_seconds": state.get("last_round_seconds"),
        "interval_seconds": interval, "events_scanned_last_round": state.get("events_scanned_last_round"),
        "books_fetched_last_round": state.get("books_fetched_last_round"),
        "kinds": kinds, "spread_by_fee_type": spread, "closest_to_edge": list(state.get("best") or [])[:5],
        "skipped": dict(state.get("skipped") or {}),
        "net_positive_seen": any_positive,
        "interpretation": (
            "Descriptive snapshots of public books. A net-positive touch is not an executable opportunity "
            "(books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas "
            "ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge."),
    }


def render_report(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## CLOB market structure, fee-aware (read-only snapshots; descriptive only)"]
    if digest.get("status") != "ok":
        lines.append(f"- {digest.get('status')}: rounds={digest.get('rounds', 0)} failed={digest.get('rounds_failed', 0)}")
        if digest.get("last_error"):
            lines.append(f"- last_error: {digest['last_error']}")
        return lines
    lines.append(f"- rounds: {digest['rounds']} (failed {digest['rounds_failed']}), every {digest.get('interval_seconds')}s, "
                 f"{digest.get('events_scanned_last_round')} events / {digest.get('books_fetched_last_round')} books in the last round "
                 f"({digest.get('last_round_seconds')}s)")
    lines.append(f"- window: {digest.get('first_sample_at')} .. {digest.get('last_sample_at')}")
    if digest.get("last_error"):
        lines.append(f"- last_error (most recent failed round): {digest['last_error']}")
    for kind, entry in digest["kinds"].items():
        lines.append(
            f"- {kind}: observations={entry['n']} gross>0={entry['gross_positive']} net>0={entry['net_positive']} "
            f"best_touch_gross={_fmt(entry['touch_gross_max'])} best_touch_net={_fmt(entry['touch_net_max'])} "
            f"max_edge_usd={_fmt(entry['edge_usd_max'])} max_streak_min={entry['max_streak_minutes']} fee_free_obs={entry['fee_free_n']}")
    for row in digest["closest_to_edge"]:
        lines.append(f"  - closest: {row['kind']} net={_fmt(row['touch_net'])} gross={_fmt(row['touch_gross'])} "
                     f"sets={row['sets']} edge_usd={row['edge_usd']} :: {row['label']}")
    for fee_type, entry in sorted(digest["spread_by_fee_type"].items()):
        lines.append(f"- spread[{fee_type}]: books={entry['books']} mean_spread={entry['mean_spread']} "
                     f"mean_fee/share@mid={entry['mean_fee_per_share_at_mid']} mean_top5_depth_usd={entry['mean_top5_depth_usd']}")
    if digest.get("skipped"):
        lines.append("- skipped: " + ", ".join(f"{k}={v}" for k, v in sorted(digest["skipped"].items())))
    lines.append(f"- note: {digest['interpretation']}")
    return lines


def _fmt(value: Any) -> str:
    return "n/a" if value is None else f"{value:.5f}"


# ------------------------------------------------------------------------------------------------ network
def fetch_events(*, limit: int = 40, timeout: float = 60.0, attempts: int = 3, pause: float = 3.0) -> list[dict[str, Any]]:
    """One public Gamma page of active events with their markets, highest 24h volume first.

    Gamma answered page sizes of 60 and 100 with HTTP 406 (repeatedly, even with an Accept header) while 40 worked,
    so every retry also shrinks the page (40 -> 25 -> 15); transient network errors are retried the same way.
    """
    last: Exception | None = None
    sizes = [int(limit)] + [size for size in (40, 25, 15) if size < int(limit)]
    for attempt in range(max(1, attempts)):
        if attempt:
            time.sleep(pause * attempt)
        size = sizes[min(attempt, len(sizes) - 1)]
        query = urlencode({"active": "true", "closed": "false", "limit": size, "order": "volume24hr", "ascending": "false"})
        request = Request(f"{GAMMA_EVENTS_URL}?{query}", headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urlopen(request, timeout=timeout) as response:  # noqa: S310 - fixed https endpoint
                if getattr(response, "status", 200) != 200:
                    raise RuntimeError("Gamma events API returned a non-200 response")
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, list):
                raise ValueError("Gamma events response must be a list")
            return [row for row in payload if isinstance(row, dict)]
        except (OSError, RuntimeError, ValueError) as exc:  # HTTPError/URLError/timeouts are OSError subclasses
            last = exc
    assert last is not None
    raise last


def default_book_fetcher(token: str) -> dict[str, Any]:
    from market_data import fetch_order_book  # lazy: needs the official public SDK

    return fetch_order_book(token)


def fetch_books(tokens: Sequence[str], fetcher: Callable[[str], dict[str, Any]], *, workers: int = 4) -> dict[str, Any]:
    """Fetch books concurrently; a failing token is recorded as an error book, never raised."""
    unique = list(dict.fromkeys(tokens))

    def one(token: str) -> tuple[str, Any]:
        try:
            result = fetcher(token)
            return token, result if isinstance(result, dict) else {"error": "non-object book"}
        except Exception as exc:  # noqa: BLE001 - isolate per-token failures
            return token, {"error": f"{type(exc).__name__}: {str(exc)[:160]}"}

    if not unique:
        return {}
    with ThreadPoolExecutor(max_workers=max(1, min(workers, len(unique))), thread_name_prefix="structure-book") as pool:
        return dict(pool.map(one, unique))


def run_round(state: dict[str, Any], *, events_fetcher: Callable[[], list[dict[str, Any]]],
              book_fetcher: Callable[[str], dict[str, Any]], max_tokens: int, max_events: int, interval_seconds: float,
              now: datetime | None = None, workers: int = 4) -> dict[str, Any]:
    """One snapshot round. Raises only if the events request itself fails."""
    moment = now or datetime.now(timezone.utc)
    began = time.monotonic()
    events = events_fetcher()
    targets, skipped = select_targets(events, max_tokens=max_tokens, max_events=max_events)
    tokens = [token for target in targets for token in target_tokens(target)]
    books = fetch_books(tokens, book_fetcher, workers=workers)
    observations: list[dict[str, Any]] = []
    spreads: list[dict[str, Any]] = []
    for target in targets:
        obs, spr, skp = analyze_target(target, books)
        observations += obs
        spreads += spr
        skipped.update(skp)
    update_state(state, observations, spreads, skipped, now=moment, interval_seconds=interval_seconds,
                 events_scanned=len(targets), books_fetched=len(books))
    state["last_round_seconds"] = round(time.monotonic() - began, 1)
    return state


# ----------------------------------------------------------------------------------------------------- CLI
def _cmd_sample(args: argparse.Namespace) -> int:
    """Sample until ``--rounds`` is reached or SIGTERM/SIGINT arrives. Never raises into the caller's session."""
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
            run_round(state, events_fetcher=lambda: fetch_events(limit=args.events_page), book_fetcher=default_book_fetcher,
                      max_tokens=args.max_tokens, max_events=args.max_events, interval_seconds=args.interval)
            print(f"round {state['rounds']} ok: {state['events_scanned_last_round']} events, "
                  f"{state['books_fetched_last_round']} books", file=sys.stderr, flush=True)
        except Exception as exc:  # noqa: BLE001
            state["rounds_failed"] += 1
            state["streaks"] = {}  # persistence cannot be confirmed across a missed round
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("sample", help="sample public books every --interval seconds (read-only)")
    sample.add_argument("--state", required=True)
    sample.add_argument("--interval", type=float, default=300.0)
    sample.add_argument("--rounds", type=int, default=0, help="0 = until SIGTERM")
    sample.add_argument("--max-tokens", type=int, default=160)
    sample.add_argument("--max-events", type=int, default=40)
    sample.add_argument("--events-page", type=int, default=40)
    sample.set_defaults(func=_cmd_sample)
    args = parser.parse_args(argv)
    if args.interval < 5 or not 2 <= args.max_tokens <= 200 or not 1 <= args.max_events <= 100:
        parser.error("interval must be >= 5 s, 2 <= max-tokens <= 200, 1 <= max-events <= 100")
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
