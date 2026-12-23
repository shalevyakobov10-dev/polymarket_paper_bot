"""Does copying accounts that earned pay? (hypothesis H17; read-only, no orders)

The rule was registered in ``research/hypotheses-registry-he.md`` on 2026-12-22 and amended once on 2026-12-23, both
before any amount, profit or position of an account was read. The constants below must match it (a test checks that).
In short:

* Accounts: the 1000 largest by volume since launch, without those too fast to follow (``perps_accounts_backfill``).
* An account's day is worth the change of its positions at the marks of two UTC midnights plus its trades, after fees.
* Every midnight each account with at least 15 active days so far gets the t statistic of its daily profit over all of
  them. Winners are the top fifth with a positive score, losers the bottom fifth with a negative one.
* A group's portfolio gives every member that holds something one vote, spread over its contracts; gross exposure is 1.
* Three cells: copy the winners, trade against the losers, winners minus losers. We trade one hour after the signal and
  hold for a day. A change of weight costs 8 bps of the amount changed, and funding is assumed to cost 3 bps a day.
* Candidate: at least 60 days, net t >= 3, and positive in both the first 60% and the last 40% of the days up to
  2026-12-22. Later days never change the verdict.

Known bias: the list ranks by volume up to today, so accounts wiped out early may be missing. That flatters copying the
winners and hurts trading against the losers. A candidate is a lead for a forward test on a list chosen at each moment
from what is known at that moment, never approval to trade.
"""
from __future__ import annotations

import itertools
import math
import statistics
from bisect import bisect_left, bisect_right
from pathlib import Path
from typing import Any, Collection, Iterable, Mapping, NamedTuple, Sequence

import perps_accounts_backfill
import perps_history_backfill
from perps_accounts_backfill import HourRow
from perps_horizon_study import _fmt
from perps_structure_study import describe

MIN_ACTIVE_DAYS = 15
MIN_SCORED = 100
GROUP_SHARE = 0.2
MIN_HOLDERS = 10
DELAY_H = 1
HOLD_H = 24
COST_BPS = 8.0
FUNDING_BPS_DAY = 3.0
MIN_DAYS = 60
FLAG_T = 3.0
FIRST_SHARE = 0.6
SAMPLE_END = 1_797_984_000  # 2026-12-23T00:00:00Z
DUST_USD = 1.0
AHEAD_DAYS = 30
FIFTHS = 5
HOUR = 3600
DAY = 24 * HOUR
BPS = 1e4
CELLS = ("copy winners", "against losers", "winners minus losers")

Weights = dict[int, float]


class Prices:
    """Hourly marks of one contract."""

    def __init__(self, by_hour: Mapping[int, float]):
        self.hours = sorted(by_hour)
        self.values = [by_hour[hour] for hour in self.hours]
        self._known = frozenset(by_hour)

    def at(self, when: int) -> float | None:
        """The last mark at or before ``when``; a contract that ended keeps its last one."""
        index = bisect_right(self.hours, when)
        return self.values[index - 1] if index else None

    def __contains__(self, hour: int) -> bool:
        return hour in self._known


class Day(NamedTuple):
    """An account's profit on one UTC day and the USD value of what it held when the day began."""
    pnl: float
    held: dict[int, float]


class Account:
    """The active days of one account, with running totals of its daily profit."""

    def __init__(self, days: Mapping[int, Day]):
        self.days = dict(sorted(days.items()))
        self._order = list(self.days)
        self._sums = [0.0, *itertools.accumulate(state.pnl for state in self.days.values())]
        self._squares = [0.0, *itertools.accumulate(state.pnl ** 2 for state in self.days.values())]

    def before(self, day: int) -> tuple[int, float, float]:
        """Count, mean and standard deviation of the daily profit over the active days before ``day``."""
        count = bisect_left(self._order, day)
        if count < 2:
            return count, 0.0, 0.0
        mean = self._sums[count] / count
        return count, mean, math.sqrt(max(0.0, self._squares[count] - count * mean ** 2) / (count - 1))


class Result(NamedTuple):
    gross: float  # bps of the portfolio
    net: float


# ------------------------------------------------------------------------------------------------ accounts
def account_days(contracts: Mapping[int, Sequence[HourRow]], marks: Mapping[int, Prices]) -> dict[int, Day]:
    """Every UTC day on which the account held or traded something, up to the last midnight with marks."""
    out: dict[int, Day] = {}
    for instrument_id, rows in contracts.items():
        series = marks.get(instrument_id)
        if series is None:
            continue
        by_day: dict[int, list[HourRow]] = {}
        for row in rows:
            by_day.setdefault(row.hour // DAY, []).append(row)
        size, end = rows[0].before, series.hours[-1] // DAY
        day = min(by_day)
        while day < end:
            today = by_day.get(day, ())
            start_price, end_price = series.at(day * DAY), series.at((day + 1) * DAY)
            value = size * start_price if start_price is not None else 0.0
            if abs(value) < DUST_USD:
                value = 0.0
            if not value and not today:  # flat: go to the next day with a trade
                day = min((later for later in by_day if later > day), default=end)
                size = by_day[day][0].before if day in by_day else 0.0
                continue
            pnl = 0.0 if start_price is None else size * (end_price - start_price)
            pnl += sum(row.net * end_price - row.cash - row.fees for row in today) if end_price is not None else 0.0
            earlier = out.get(day) or Day(0.0, {})
            out[day] = Day(earlier.pnl + pnl, {**earlier.held, instrument_id: value} if value else earlier.held)
            if today:
                size = today[-1].after
            day += 1
    return out


def prepare(accounts: Mapping[str, Mapping[int, Sequence[HourRow]]], marks: Mapping[int, Prices]) -> dict[str, Account]:
    days = {name: account_days(contracts, marks) for name, contracts in accounts.items()}
    return {name: Account(rows) for name, rows in days.items() if rows}


def score(account: Account, day: int) -> float | None:
    """The t statistic of the daily profit over every active day before ``day``."""
    count, mean, spread = account.before(day)
    return mean / spread * math.sqrt(count) if count >= MIN_ACTIVE_DAYS and spread > 1e-6 * abs(mean) else None


def scores_on(prepared: Mapping[str, Account], day: int) -> dict[str, float]:
    found = {name: score(account, day) for name, account in prepared.items()}
    return {name: value for name, value in found.items() if value is not None}


def _first_day(prepared: Mapping[str, Account]) -> int:
    return min(min(account.days) for account in prepared.values())


def groups(scores: Mapping[str, float]) -> tuple[list[str], list[str]]:
    """``(winners, losers)``; both empty until enough accounts have a score."""
    if len(scores) < MIN_SCORED:
        return [], []
    order = sorted(scores, key=lambda name: (scores[name], name))
    size = int(len(order) * GROUP_SHARE)
    return [name for name in order[-size:] if scores[name] > 0], [name for name in order[:size] if scores[name] < 0]


# ------------------------------------------------------------------------------------------------ portfolios
def _normalized(weights: Mapping[int, float]) -> Weights | None:
    gross = sum(map(abs, weights.values()))
    return {contract: value / gross for contract, value in weights.items() if value} if gross > 1e-9 else None


def group_weights(held: Iterable[Mapping[int, float]], tradable: Collection[int]) -> Weights | None:
    votes: Weights = {}
    holders = 0
    for positions in held:
        kept = _normalized({contract: value for contract, value in positions.items() if contract in tradable})
        if kept is None:
            continue
        holders += 1
        for contract, vote in kept.items():
            votes[contract] = votes.get(contract, 0.0) + vote
    return _normalized(votes) if holders >= MIN_HOLDERS else None


def weights_by_day(prepared: Mapping[str, Account], marks: Mapping[int, Prices]) -> dict[int, dict[str, Weights]]:
    """``{day: {cell: weights}}``, each from what was known at that day's midnight."""
    if not prepared or not marks:
        return {}
    nothing = Day(0.0, {})
    out: dict[int, dict[str, Weights]] = {}
    for day in range(_first_day(prepared), max(series.hours[-1] for series in marks.values()) // DAY):
        winners, losers = groups(scores_on(prepared, day))
        if not winners and not losers:
            continue
        tradable = {contract for contract, series in marks.items() if day * DAY + DELAY_H * HOUR in series}
        best, worst = (group_weights((prepared[name].days.get(day, nothing).held for name in group), tradable) for group in (winners, losers))
        cells = {"copy winners": best, "against losers": worst and {contract: -value for contract, value in worst.items()}}
        if best and worst:
            cells["winners minus losers"] = _normalized({contract: best.get(contract, 0.0) - worst.get(contract, 0.0) for contract in best.keys() | worst.keys()})
        out[day] = {name: weights for name, weights in cells.items() if weights}
    return out


def follow(weights: Mapping[int, Weights], marks: Mapping[int, Prices]) -> dict[int, Result]:
    """Trade an hour after each midnight and hold for a day. A day without a portfolio closes the previous one."""
    out: dict[int, Result] = {}
    previous: Weights = {}
    for day in range(min(weights), max(weights) + 1) if weights else ():
        target = weights.get(day, {})
        start = day * DAY + DELAY_H * HOUR
        gross = sum(weight * (marks[contract].at(start + HOLD_H * HOUR) / marks[contract].at(start) - 1.0) for contract, weight in target.items()) * BPS
        changed = sum(abs(target.get(contract, 0.0) - previous.get(contract, 0.0)) for contract in target.keys() | previous.keys())
        out[day] = Result(gross, gross - COST_BPS * changed - (FUNDING_BPS_DAY if target else 0.0))
        previous = target
    if out:
        last = max(out)
        out[last] = out[last]._replace(net=out[last].net - COST_BPS * sum(map(abs, previous.values())))
    return out


def split(values: Sequence[float]) -> tuple[Sequence[float], Sequence[float]]:
    cut = int(len(values) * FIRST_SHARE)
    return values[:cut], values[cut:]


def verdict(values: Sequence[float]) -> str:
    """The registered decision on net returns per day."""
    if len(values) < MIN_DAYS:
        return "insufficient"
    t = describe(values).get("t")
    return "candidate" if t is not None and t >= FLAG_T and min(map(statistics.fmean, split(values))) > 0 else "not_supported"


# ------------------------------------------------------------------------------------------------ report
def _in_sample(day: int) -> bool:
    return day * DAY + (DELAY_H + HOLD_H) * HOUR <= SAMPLE_END


def _cell(name: str, results: Mapping[int, Result]) -> dict[str, Any]:
    inside = [results[day] for day in sorted(results) if _in_sample(day)]
    later = [results[day].net for day in sorted(results) if not _in_sample(day)]
    values = [row.net for row in inside]
    first, last = split(values)
    return {"name": name, "days": len(values), "gross_bps": describe([row.gross for row in inside]), "net_bps": describe(values),
            "first_part_bps": describe(first), "last_part_bps": describe(last), "verdict": verdict(values),
            "later": {"days": len(later), "net_bps": describe(later)}}


def _persistence(prepared: Mapping[str, Account], taker_share: Mapping[str, float]) -> list[dict[str, Any]]:
    """By fifth of the score: the next day's profit in units of the account's usual daily swing, and the next month's sign."""
    next_day: list[list[float]] = [[] for _ in range(FIFTHS)]
    ahead: list[list[bool]] = [[] for _ in range(FIFTHS)]
    takers: list[list[float]] = [[] for _ in range(FIFTHS)]
    first_day: int | None = None
    last_day = max(max(account.days) for account in prepared.values())
    for day in range(_first_day(prepared), last_day + 1):
        scores = scores_on(prepared, day) if _in_sample(day) else {}
        if len(scores) < MIN_SCORED:
            continue
        first_day = day if first_day is None else first_day
        order = sorted(scores, key=lambda name: (scores[name], name))
        month = (day - first_day) % AHEAD_DAYS == 0 and _in_sample(day + AHEAD_DAYS - 1) and day + AHEAD_DAYS - 1 <= last_day
        for fifth in range(FIFTHS):
            members = order[len(order) * fifth // FIFTHS:len(order) * (fifth + 1) // FIFTHS]
            moves = [prepared[name].days[day].pnl / prepared[name].before(day)[2] for name in members if day in prepared[name].days]
            if moves:
                next_day[fifth].append(statistics.fmean(moves))
            if month:
                for name in members:
                    days = prepared[name].days
                    coming = [days[later].pnl for later in range(day, day + AHEAD_DAYS) if later in days]
                    if coming:
                        ahead[fifth].append(sum(coming) > 0)
                    if name in taker_share:
                        takers[fifth].append(taker_share[name])
    return [{"fifth": fifth + 1, "next_day": describe(next_day[fifth]), "month_ahead": len(ahead[fifth]),
             "in_profit_a_month_later": round(statistics.fmean(ahead[fifth]), 3) if ahead[fifth] else None,
             "median_taker_share": round(statistics.median(takers[fifth]), 2) if takers[fifth] else None} for fifth in range(FIFTHS)]


def evaluate(accounts: Mapping[str, Mapping[int, Sequence[HourRow]]], marks: Mapping[int, Prices]) -> dict[str, Any]:
    prepared = prepare(accounts, marks)
    weights = weights_by_day(prepared, marks)
    cells = [_cell(name, follow({day: found[name] for day, found in weights.items() if name in found}, marks)) for name in CELLS]
    volume = {name: (sum(row.taker_turnover for rows in held.values() for row in rows), sum(row.turnover for rows in held.values() for row in rows))
              for name, held in accounts.items()}
    totals = {name: sum(state.pnl for day, state in account.days.items() if (day + 1) * DAY <= SAMPLE_END) for name, account in prepared.items()}
    return {"cells": cells, "traded": len(prepared), "totals": totals,
            "in_profit": round(statistics.fmean(value > 0 for value in totals.values()), 3) if totals else None,
            "together_usd": round(sum(totals.values())), "fees_usd": round(sum(row.fees for held in accounts.values() for rows in held.values() for row in rows)),
            "persistence": _persistence(prepared, {name: taker / total for name, (taker, total) in volume.items() if total > 0}) if prepared else []}


def same_sign(rebuilt: Mapping[str, float], board: Mapping[str, float]) -> float | None:
    """How often the rebuilt profit has the sign the leaderboard states; an outside check of the whole reconstruction."""
    same = [(value > 0) == (board[name] > 0) for name, value in rebuilt.items() if value and board.get(name)]
    return round(statistics.fmean(same), 3) if same else None


def run(accounts_db: str | Path, archive_db: str | Path) -> dict[str, Any]:
    accounts = perps_accounts_backfill.load(accounts_db)
    marks = {series.instrument_id: Prices(dict(zip(map(int, series.t), series.mark))) for series in perps_history_backfill.load_series(archive_db)}
    if not accounts or not marks:
        return {"status": "no_data", "reason": "no account histories or no hourly marks are stored"}
    digest = evaluate(accounts, marks)
    agree = same_sign(digest.pop("totals"), perps_accounts_backfill.board_pnl(accounts_db))
    return {"status": "ok", "hypothesis": "H17", "registered": "2026-12-22", "accounts": len(accounts), "contracts": len(marks),
            "same_sign_as_board": agree, **digest}


def render(digest: Mapping[str, Any]) -> list[str]:
    lines = ["", "## Perps accounts: does copying those who earned pay? (H17; rule registered before any amount was read, read-only)"]
    if digest.get("status") != "ok":
        return lines + [f"- {digest.get('status', 'not_available')}: {digest.get('reason', '')}"]
    lines.append(f"- {digest['accounts']} accounts slow enough to follow, {digest['contracts']} contracts; score over every earlier day, outer fifths, trade an hour later, hold {HOLD_H} hours, "
                 f"{COST_BPS:g} bps per weight changed and {FUNDING_BPS_DAY:g} bps funding a day (bps of the portfolio, per day):")
    for cell in digest["cells"]:
        lines.append(f"  - {cell['name']}: {cell['days']} days; gross {_fmt(cell['gross_bps'])}; net {_fmt(cell['net_bps'])}; first 60% {_fmt(cell['first_part_bps'])}; "
                     f"last 40% {_fmt(cell['last_part_bps'])} -> {cell['verdict']}")
        if cell["later"]["days"]:
            lines.append(f"    - since then, for information only: {cell['later']['days']} days; net {_fmt(cell['later']['net_bps'])}")
    if digest["traded"]:
        lines.append(f"- description only: {digest['in_profit']:.0%} of the {digest['traded']} accounts are in profit since launch after fees; together {digest['together_usd']:+,} USD, "
                     f"fees {digest['fees_usd']:,} USD; the sign of the rebuilt profit matches the leaderboard for {digest['same_sign_as_board'] or 0:.0%}")
        lines.append("- do past results last? by fifth of the score, 1 = worst (next day in units of the account's usual daily swing):")
    for row in digest["persistence"]:
        share = "n/a" if row["in_profit_a_month_later"] is None else f"{row['in_profit_a_month_later']:.0%} of {row['month_ahead']}"
        next_day = row["next_day"]
        moved = f"{next_day['mean']:+.2f} (t={next_day.get('t')}, n={next_day['n']})" if next_day["n"] else "n/a"
        lines.append(f"  - {row['fifth']}: next day {moved}; in profit over the next {AHEAD_DAYS} days: {share}; median taker share {row['median_taker_share']}")
    lines.append("- note: hourly marks, not executable quotes, and a list that knows who kept trading; a candidate is a lead for a forward test, never approval to trade")
    return lines


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Collect public account histories and read H17 (read-only)")
    parser.add_argument("stage", choices=("marks", "accounts", "study"), help="collect marks, collect account histories, or read the rule")
    parser.add_argument("--accounts-db", required=True)
    parser.add_argument("--archive", required=True, help="SQLite file with the hourly marks")
    parser.add_argument("--max-seconds", type=float, default=perps_accounts_backfill.MAX_SECONDS, help="time budget for the account histories")
    parser.add_argument("--summary", help="also append the report to this file")
    args = parser.parse_args(argv)
    if args.stage == "marks":
        lines = perps_history_backfill.render(perps_history_backfill.run(args.archive))
    elif args.stage == "accounts":
        lines = perps_accounts_backfill.render(perps_accounts_backfill.run(args.accounts_db, max_seconds=args.max_seconds))
    else:
        lines = render(run(args.accounts_db, args.archive))
    report = "\n".join(lines)
    print(report)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
