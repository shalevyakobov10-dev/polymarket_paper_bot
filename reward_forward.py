"""Pre-registered forward test of CLOB reward quoting (hypothesis H7). Read-only: public GETs, no keys, no orders.

The back-test in ``reward_quote_sim.py`` picks today's biggest reward pools and replays the *past*, which favours
temporary boosts near resolution (the first real run was dominated by one 1,000 USD/day pool). This module removes that
look-ahead: a cohort of calm markets is chosen once, by a fixed rule written down before any result, and only trading days
*after* the selection count. The cohort is stored in a state file that the paper sessions carry from one session to the
next. A verdict is only ever a label in the report; nothing trades on it.

Reward model: the estimated daily reward of the minimum-size quote at selection time, held constant (competition and pool
are not observed again), so a positive result is a lead for a live-book paper simulation, not evidence of profit.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlencode

import reward_quote_sim as quote_sim
import reward_scan

GAMMA_URL = "https://gamma-api.polymarket.com/markets"
DAY = 86_400
STATE_VERSION = 1
GAMMA_BATCH = 20
PREFILTER_CAP = 60  # candidates (by 24h volume) that get an end-date lookup and an order-book estimate

# Frozen before the first result. Changing a value starts a new test, so ``rule`` is stored in the state file.
RULE: dict[str, Any] = {
    "min_days_to_end": 45,         # far from resolution: no information jump inside the test
    "pool_min_usd_per_day": 5.0,   # a real programme ...
    "pool_max_usd_per_day": 200.0,  # ... but not a temporary boost
    "min_volume_24hr_usd": 500.0,  # there is taker flow at all
    "max_abs_day_change": 0.03,    # no jump in the last 24h (news-driven markets lost most in the replay check)
    "mid_min": 0.10, "mid_max": 0.90,  # the reward formula pays in full only away from the extremes
    "max_markets": 10,
    "fraction": 0.5,               # quote at half the maximum reward spread
    "decision_days": 14,
    "decision_t": 3.0,
}


# ------------------------------------------------------------------------------------------------ selection
def parse_end_date(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def fetch_end_dates(condition_ids: Sequence[str], *, getter: Callable[..., Any] = reward_scan._get_json,
                    timeout: float = 30.0) -> tuple[dict[str, datetime], dict[str, Any]]:
    """End dates by condition id from Gamma (batched). Markets Gamma does not answer for are simply absent."""
    found: dict[str, datetime] = {}
    info: dict[str, Any] = {"requests": 0, "errors": 0, "last_error": None}
    ids = list(dict.fromkeys(condition_ids))
    for start in range(0, len(ids), GAMMA_BATCH):
        batch = ids[start:start + GAMMA_BATCH]
        query = urlencode([("condition_ids", cid) for cid in batch] + [("limit", len(batch))])
        info["requests"] += 1
        try:
            payload = getter(f"{GAMMA_URL}?{query}", timeout=timeout)
        except (OSError, RuntimeError, ValueError) as exc:
            info["errors"] += 1
            info["last_error"] = reward_scan.describe_error(exc)
            continue
        if not isinstance(payload, list):
            info["errors"] += 1
            info["last_error"] = f"unexpected payload: {str(payload)[:120]}"
            continue
        for row in payload:
            if not isinstance(row, Mapping):
                continue
            cid = str(row.get("conditionId") or row.get("condition_id") or "")
            moment = parse_end_date(row.get("endDate") or row.get("endDateIso"))
            if cid in batch and moment is not None:
                found[cid] = moment
    return found, info


def build_cohort(now: datetime, *, rule: Mapping[str, Any] = RULE, markets_fetcher: Callable[[], list[dict[str, Any]]] | None = None,
                 book_fetcher: Callable[[str], dict[str, Any]] = reward_scan.fetch_book,
                 gamma_getter: Callable[..., Any] = reward_scan._get_json) -> dict[str, Any]:
    """Apply the frozen rule to the current reward markets. Returns the cohort, why others were left out, and fetch notes."""
    fetch = markets_fetcher or (lambda: reward_scan.fetch_reward_markets(max_markets=200, max_pages=6))
    skipped: Counter = Counter()
    parsed = [m for m in (reward_scan.parse_market(raw, now.date()) for raw in fetch()) if m]
    candidates = []
    for market in parsed:
        if not rule["pool_min_usd_per_day"] <= market["rate_per_day"] <= rule["pool_max_usd_per_day"]:
            skipped["pool_out_of_range"] += 1
        elif market["volume_24hr"] is None or market["volume_24hr"] < rule["min_volume_24hr_usd"]:
            skipped["low_volume"] += 1
        elif market["day_change"] is None or abs(market["day_change"]) > rule["max_abs_day_change"]:
            skipped["volatile_or_unknown_day_change"] += 1
        else:
            candidates.append(market)
    candidates.sort(key=lambda m: m["volume_24hr"], reverse=True)
    skipped["beyond_prefilter_cap"] = max(0, len(candidates) - PREFILTER_CAP)
    candidates = candidates[:PREFILTER_CAP]
    end_dates, gamma = fetch_end_dates([m["condition_id"] for m in candidates], getter=gamma_getter)
    horizon = now + timedelta(days=rule["min_days_to_end"])
    survivors = []
    for market in candidates:
        end = end_dates.get(market["condition_id"])
        if end is None:
            skipped["no_end_date"] += 1
        elif end < horizon:
            skipped["ends_soon"] += 1
        else:
            survivors.append((market, end))
    books = reward_scan.fetch_books([t for market, _ in survivors for t in market["tokens"]], book_fetcher)
    key = str(rule["fraction"])
    ranked = []
    for market, end in survivors:
        record, _ = reward_scan.estimate(market, books)
        if record is None or key not in record["quotes"]:
            skipped["no_reward_estimate"] += 1
        elif not rule["mid_min"] <= record["mid"] <= rule["mid_max"]:
            skipped["mid_out_of_range"] += 1
        else:
            quote = record["quotes"][key]
            ranked.append({
                "condition_id": market["condition_id"], "question": market["question"], "tokens": market["tokens"],
                "max_spread": market["max_spread"], "min_size": market["min_size"], "rate_per_day": market["rate_per_day"],
                "volume_24hr": market["volume_24hr"], "mid": record["mid"], "end_date": end.isoformat(),
                "reward_daily_usd": quote["daily_usd"], "capital_usd": quote["capital_usd"], "daily_return": quote["daily_return"],
            })
    ranked.sort(key=lambda row: row["daily_return"], reverse=True)
    skipped["not_in_top"] = max(0, len(ranked) - rule["max_markets"])
    return {"cohort": ranked[: rule["max_markets"]], "skipped": dict(skipped), "markets_seen": len(parsed),
            "end_dates_found": len(end_dates), "gamma": gamma}


# ------------------------------------------------------------------------------------------------------ state
def load_state(path: str | Path) -> dict[str, Any] | None:
    """The stored cohort, or None when there is none yet. A file that exists but cannot be read raises (never re-select)."""
    target = Path(path)
    if not target.exists():
        return None
    state = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or state.get("version") != STATE_VERSION or not isinstance(state.get("markets"), list):
        raise ValueError("reward forward state has an unexpected shape")
    return state


def save_state(path: str | Path, state: Mapping[str, Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=str(target.parent), prefix=".reward_forward-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(state, stream, indent=2, sort_keys=True)
        os.replace(temp, target)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


def new_state(now: datetime, selection: Mapping[str, Any], rule: Mapping[str, Any] = RULE) -> dict[str, Any]:
    return {"version": STATE_VERSION, "selected_at": now.isoformat(), "rule": dict(rule), "markets": list(selection["cohort"]),
            "skipped": dict(selection["skipped"]), "markets_seen": selection["markets_seen"]}


# -------------------------------------------------------------------------------------------------- evaluation
def full_day_window(selected_at: datetime, now: datetime) -> tuple[int, int]:
    """[first, last) in unix seconds: only whole UTC days that started after the selection and have ended."""
    first = math.ceil(selected_at.timestamp() / DAY) * DAY
    last = math.floor(now.timestamp() / DAY) * DAY
    return int(first), int(max(first, last))


def verdict(days: int, modes: Mapping[str, Mapping[str, Any]], rule: Mapping[str, Any]) -> str:
    if days < rule["decision_days"]:
        return f"collecting ({days}/{rule['decision_days']} full days)"
    passed = all((modes[mode]["net"]["mean"] or 0.0) > 0 and (modes[mode]["net"]["t"] or 0.0) >= rule["decision_t"]
                 for mode in quote_sim.FILL_MODES)
    if passed:
        return ("candidate: net positive in both fill bounds with t >= {t:g}; next step is a live-book paper simulation, "
                "not money".format(t=rule["decision_t"]))
    return "no edge under this rule"


def evaluate(state: Mapping[str, Any], now: datetime, *, trades_getter: Callable[..., Any] = reward_scan._get_json) -> dict[str, Any]:
    rule = state["rule"]
    selected_at = datetime.fromisoformat(state["selected_at"])
    first, last = full_day_window(selected_at, now)
    days = (last - first) // DAY
    digest: dict[str, Any] = {"status": "ok", "selected_at": state["selected_at"], "markets": len(state["markets"]),
                              "days": days, "window": [first, last], "rule": rule,
                              "reward_daily_usd": round(sum(m["reward_daily_usd"] for m in state["markets"]), 4)}
    if days < 1:
        digest["verdict"] = verdict(0, {}, rule)
        digest["modes"] = {}
        return digest
    per_market: list[dict[str, Any]] = []
    series: dict[str, list[list[float]]] = {mode: [] for mode in quote_sim.FILL_MODES}
    fetches = []
    for market in state["markets"]:
        rows, info = quote_sim.fetch_trades(market["condition_id"], first, last, getter=trades_getter)
        fetches.append(info)
        events, _ = quote_sim.to_events(rows, market["tokens"])
        tick = quote_sim.infer_tick(events)
        entry = {"condition_id": market["condition_id"], "question": market["question"], "events": len(events),
                 "reward_daily_usd": market["reward_daily_usd"]}
        for mode in quote_sim.FILL_MODES:
            run = quote_sim.simulate(events, distance=rule["fraction"] * market["max_spread"], size=market["min_size"], mode=mode,
                                     start=first, end=last, tick=tick)
            series[mode].append(run["daily_pnl"])
            entry[mode] = {"trading_daily_mean_usd": round(statistics.fmean(run["daily_pnl"]), 4), "inventory_end": run["inventory_end"],
                           "worst_day_usd": round(min(run["daily_pnl"]), 4)}
        per_market.append(entry)
    reward = digest["reward_daily_usd"]
    modes: dict[str, Any] = {}
    for mode, rows_by_market in series.items():
        pooled = [sum(daily[day] for daily in rows_by_market) for day in range(days)]
        modes[mode] = {
            "trading": quote_sim.day_stats(pooled),
            "net": quote_sim.day_stats([value + reward for value in pooled]),
            "markets_net_positive": sum(1 for entry in per_market if entry[mode]["trading_daily_mean_usd"] + entry["reward_daily_usd"] > 0),
        }
    digest["modes"] = modes
    digest["per_market"] = per_market
    digest["fetch"] = {"requests": sum(f["requests"] for f in fetches), "errors": sum(f["errors"] for f in fetches),
                       "truncated_markets": sum(1 for f in fetches if f["truncated"]),
                       "markets_with_trades": sum(1 for entry in per_market if entry["events"] > 0),
                       "last_error": next((f["last_error"] for f in fetches if f["last_error"]), None)}
    digest["verdict"] = verdict(days, modes, rule)
    if days >= rule["decision_days"] and (digest["fetch"]["errors"] or digest["fetch"]["truncated_markets"]):
        # missing trades look like quiet days, which would flatter the result: never label an incomplete tape
        digest["verdict"] = (f"inconclusive: trade data incomplete (fetch errors {digest['fetch']['errors']}, "
                             f"truncated markets {digest['fetch']['truncated_markets']})")
    return digest


# ----------------------------------------------------------------------------------------------------- driver
def run(state_path: str | Path, *, now: datetime | None = None, replay_days: float = 0.0,
        markets_fetcher: Callable[[], list[dict[str, Any]]] | None = None,
        book_fetcher: Callable[[str], dict[str, Any]] = reward_scan.fetch_book,
        gamma_getter: Callable[..., Any] = reward_scan._get_json,
        trades_getter: Callable[..., Any] = reward_scan._get_json) -> dict[str, Any]:
    """Select the cohort on the first call, evaluate it on every later one.

    ``replay_days > 0`` pretends the cohort was chosen that many days ago (selection still uses today's data, so it is a
    pipeline check against the real API and not a forward test); a replay never reads or writes the state file.
    """
    now = now or datetime.now(timezone.utc)
    state = load_state(state_path) if replay_days <= 0 else None
    newly_selected = False
    if state is None:
        selection = build_cohort(now, markets_fetcher=markets_fetcher, book_fetcher=book_fetcher, gamma_getter=gamma_getter)
        if not selection["cohort"]:
            return {"status": "no_cohort", "reason": "no market passes the frozen rule right now", "skipped": selection["skipped"],
                    "markets_seen": selection["markets_seen"], "end_dates_found": selection["end_dates_found"], "gamma": selection["gamma"]}
        state = new_state(now - timedelta(days=replay_days), selection)
        if replay_days <= 0:  # a replay is never stored
            save_state(state_path, state)
            newly_selected = True
    digest = evaluate(state, now, trades_getter=trades_getter)
    digest["replay"] = replay_days > 0
    digest["generated_at"] = now.isoformat()
    digest["newly_selected"] = newly_selected
    digest["skipped_at_selection"] = state.get("skipped", {})
    digest["cohort"] = [{k: m[k] for k in ("question", "mid", "rate_per_day", "reward_daily_usd", "capital_usd", "end_date")} for m in state["markets"]]
    return digest


def render_report(digest: Mapping[str, Any]) -> list[str]:
    title = "## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)"
    lines = ["", title]
    if digest.get("status") != "ok":
        detail = f"{digest.get('status')}: {digest.get('reason', '')}".rstrip(": ")
        extra = digest.get("skipped")
        return lines + [f"- {detail}" + (f" (seen {digest.get('markets_seen')}, end dates {digest.get('end_dates_found')}, left out: {extra})" if extra else "")]
    rule = digest["rule"]
    flag = " REPLAY (selected with today's data, so not a forward test)" if digest.get("replay") else ""
    lines.append(f"- cohort of {digest['markets']} markets selected {digest['selected_at'][:16]}Z{flag}; full days evaluated: {digest['days']}; "
                 f"verdict: {digest['verdict']}")
    lines.append(f"- rule: ends in >= {rule['min_days_to_end']} days, pool {rule['pool_min_usd_per_day']:g}..{rule['pool_max_usd_per_day']:g} USD/day, "
                 f"24h volume >= {rule['min_volume_24hr_usd']:g}, |24h change| <= {rule['max_abs_day_change']:g}, mid {rule['mid_min']:g}..{rule['mid_max']:g}, top {rule['max_markets']} by estimated "
                 f"daily return, quote at {rule['fraction']:g} x max spread; reward = the estimate at selection, held constant "
                 f"({digest['reward_daily_usd']:.2f} USD/day for the cohort)")
    if digest.get("newly_selected"):
        lines.append(f"- selected now; left out: {digest.get('skipped_at_selection')}")
    for mode, block in digest.get("modes", {}).items():
        trading, net = block["trading"], block["net"]
        lines.append(f"- {mode}: trading pooled {trading['mean']:+.2f} USD/day (t={trading['t']}), net with reward {net['mean']:+.2f} USD/day "
                     f"(t={net['t']}, worst day {net['worst']:+.2f}); markets net positive {block['markets_net_positive']}/{digest['markets']}")
    fetch = digest.get("fetch")
    if fetch:
        lines.append(f"- trade fetch: requests={fetch['requests']} errors={fetch['errors']} truncated markets={fetch['truncated_markets']} "
                     f"markets with trades={fetch['markets_with_trades']}/{digest['markets']}"
                     + (f" last_error={fetch['last_error']}" if fetch.get("last_error") else ""))
    for entry in sorted(digest.get("per_market", []), key=lambda e: e["strict"]["trading_daily_mean_usd"])[:5]:
        lines.append(f"  - {entry['question'][:62]} | reward={entry['reward_daily_usd']:.2f} trade={entry['strict']['trading_daily_mean_usd']}/"
                     f"{entry['touch']['trading_daily_mean_usd']} events={entry['events']}")
    lines.append("- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured "
                 "and fills are bracketed, so the next step would be a live-book paper simulation, never money.")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", required=True)
    parser.add_argument("--out", default="")
    parser.add_argument("--replay-days", type=float, default=0.0)
    args = parser.parse_args(argv)
    if not 0 <= args.replay_days <= 30:
        parser.error("0 <= replay-days <= 30")
    digest = run(args.state, replay_days=args.replay_days)
    if args.out:
        Path(args.out).write_text(json.dumps(digest, indent=2, sort_keys=True), encoding="utf-8")
    print("\n".join(render_report(digest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
