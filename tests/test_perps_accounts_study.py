from __future__ import annotations

import contextlib
import io
import json
import random
import re
import sqlite3
import statistics
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

import perps_accounts_backfill as backfill
import perps_accounts_study as study
import perps_history_backfill
from perps_accounts_backfill import HourRow

DAY, HOUR = 86_400, 3_600
D0 = 20_600  # a UTC day inside the sample


def trade(day, hour, before, quantity, price, fee=0.0):
    return HourRow((D0 + day) * DAY + hour * HOUR, before, before + quantity, quantity, quantity * price, abs(quantity) * price,
                   abs(quantity) * price, fee)


def prices(by_day, *, step=0.0):
    """Hourly marks: ``by_day[d]`` at midnight of day d, moving by ``step`` per hour after it."""
    return study.Prices({(D0 + day) * DAY + hour * HOUR: value + step * hour for day, value in enumerate(by_day) for hour in range(24)})


class PriceTests(unittest.TestCase):
    def test_a_price_is_the_last_mark_at_or_before_the_moment(self):
        marks = study.Prices({100: 1.0, 200: 2.0})
        self.assertEqual([marks.at(when) for when in (99, 100, 150, 200, 9_999)], [None, 1.0, 1.0, 2.0, 2.0])


class AccountDaysTests(unittest.TestCase):
    def test_a_day_earns_the_move_of_what_was_held_and_of_what_was_traded(self):
        rows = {1: [trade(0, 10, 0, 2, 100.0, fee=1.0), trade(2, 5, 2, -2, 108.0, fee=0.5)]}
        days = study.account_days(rows, {1: prices([100.0, 110.0, 105.0, 200.0])})
        self.assertEqual({day - D0: state.pnl for day, state in days.items()}, {0: 2 * 110 - 200 - 1, 1: 2 * (105 - 110), 2: 2 * 108 - 2 * 105 - 0.5})
        self.assertEqual({day - D0: state.held for day, state in days.items()}, {0: {}, 1: {1: 220.0}, 2: {1: 210.0}})

    def test_a_short_earns_when_the_price_falls(self):
        days = study.account_days({1: [trade(0, 10, 0, -3, 100.0)]}, {1: prices([100.0, 90.0, 80.0, 80.0])})
        self.assertEqual([days[D0 + day].pnl for day in range(3)], [30.0, 30.0, 0.0])
        self.assertEqual(days[D0 + 1].held, {1: -270.0})

    def test_contracts_add_up_and_one_without_marks_is_left_out(self):
        rows = {1: [trade(0, 1, 0, 1, 100.0)], 2: [trade(0, 1, 0, 1, 50.0)], 3: [trade(0, 1, 0, 9, 1.0)]}
        days = study.account_days(rows, {1: prices([100.0, 101.0, 102.0]), 2: prices([50.0, 53.0, 53.0])})
        self.assertEqual((days[D0].pnl, days[D0 + 1].held), (4.0, {1: 101.0, 2: 53.0}))

    def test_a_flat_account_has_no_days_between_its_trades(self):
        rows = {1: [trade(0, 1, 0, 1, 100.0), trade(0, 2, 1, -1, 100.0), trade(3, 1, 0, 1, 100.0)]}
        days = study.account_days(rows, {1: prices([100.0] * 6)})
        self.assertEqual(sorted(day - D0 for day in days), [0, 3, 4])

    def test_the_last_day_is_the_last_one_with_a_mark_at_its_end(self):
        days = study.account_days({1: [trade(0, 1, 0, 1, 100.0)]}, {1: prices([100.0, 101.0, 102.0])})
        self.assertEqual(max(days) - D0, 1)

    def test_dust_is_not_a_position(self):
        days = study.account_days({1: [trade(0, 1, 0, 1, 100.0), trade(0, 2, 1, -0.999, 100.0)]}, {1: prices([100.0] * 4)})
        self.assertEqual(sorted(days), [D0])


def flat_days(values, start=0):
    return {D0 + start + index: study.Day(value, {}) for index, value in enumerate(values)}


def scored(days, day):
    return study.score(study.Account(days), D0 + day)


class ScoreTests(unittest.TestCase):
    def test_the_score_is_the_t_statistic_of_past_active_days(self):
        values = [1.0, 2.0, 3.0] * 5
        expected = statistics.fmean(values) / statistics.stdev(values) * 15 ** 0.5
        self.assertAlmostEqual(scored(flat_days(values), 15), expected)

    def test_every_earlier_day_counts_and_the_day_itself_does_not(self):
        days = flat_days([1.0, 2.0, 3.0] * 5, start=200)
        base = scored(days, 215)
        self.assertEqual(scored({**days, D0 + 215: study.Day(1e9, {}), D0 + 216: study.Day(-1e9, {})}, 215), base)
        self.assertNotEqual(scored({**days, D0: study.Day(5.0, {})}, 215), base)

    def test_too_few_days_or_no_variation_give_no_score(self):
        self.assertIsNone(scored(flat_days([1.0, 2.0] * 7), 14))
        self.assertIsNotNone(scored(flat_days([1.0, 2.0] * 8), 15))
        self.assertIsNone(scored(flat_days([0.1] * 20), 20))


class GroupTests(unittest.TestCase):
    def test_groups_are_the_outer_fifths_with_the_right_sign(self):
        scores = {f"a{index:03d}": float(index - 50) for index in range(100)}
        winners, losers = study.groups(scores)
        self.assertEqual((sorted(winners), sorted(losers)), ([f"a{index:03d}" for index in range(80, 100)], [f"a{index:03d}" for index in range(20)]))
        only_losses = {name: -1.0 - value ** 2 for name, value in scores.items()}
        self.assertEqual(study.groups(only_losses)[0], [])

    def test_too_few_scored_accounts_give_no_groups(self):
        self.assertEqual(study.groups({f"a{index}": float(index) for index in range(99)}), ([], []))


class WeightTests(unittest.TestCase):
    def test_every_account_has_one_vote_whatever_its_size(self):
        held = [{1: 1_000_000.0}] + [{1: 10.0, 2: -10.0}] * 9
        weights = study.group_weights(held, {1, 2})
        self.assertAlmostEqual(weights[1], (1 + 9 * 0.5) / (1 + 9 * 0.5 + 9 * 0.5))
        self.assertAlmostEqual(weights[2], -(9 * 0.5) / 10.0)
        self.assertAlmostEqual(sum(map(abs, weights.values())), 1.0)

    def test_accounts_without_a_position_do_not_count_as_holders(self):
        self.assertIsNone(study.group_weights([{1: 5.0}] * 9 + [{}] * 50, {1}))
        self.assertEqual(study.group_weights([{1: 5.0}] * 10 + [{}] * 50, {1}), {1: 1.0})

    def test_a_contract_that_cannot_be_traded_is_left_out_before_normalizing(self):
        self.assertEqual(study.group_weights([{1: 5.0, 2: 5.0}] * 10, {1}), {1: 1.0})

    def test_opposite_votes_that_cancel_leave_no_portfolio(self):
        self.assertIsNone(study.group_weights([{1: 5.0}] * 5 + [{1: -5.0}] * 5, {1}))


class PortfolioTests(unittest.TestCase):
    """100 accounts whose score rises with their number; on day 30 the outer fifths hold what the test gives them."""

    def cells(self, winners_hold, losers_hold, marks):
        prepared = {}
        for index in range(100):
            days = flat_days([index - 49.5 + (10 if past % 2 else -10) for past in range(30)])
            days[D0 + 30] = study.Day(0.0, winners_hold if index >= 80 else losers_hold if index < 20 else {9: 1.0})
            prepared[f"a{index:03d}"] = study.Account(days)
        return study.weights_by_day(prepared, marks)[D0 + 30]

    def test_the_three_cells(self):
        cells = self.cells({1: 5.0}, {1: 7.0, 2: 7.0}, {contract: prices([100.0] * 32) for contract in (1, 2, 9)})
        self.assertEqual(cells, {"copy winners": {1: 1.0}, "against losers": {1: -0.5, 2: -0.5}, "winners minus losers": {1: 0.5, 2: -0.5}})
        self.assertEqual(tuple(cells), study.CELLS)

    def test_a_contract_that_ended_before_the_trade_is_left_out_and_does_not_end_the_study(self):
        ended = study.Prices({(D0 + 29) * DAY + hour * HOUR: 100.0 for hour in range(25)})  # its last mark is the midnight of day 30
        cells = self.cells({1: 5.0}, {1: 7.0, 2: 7.0}, {1: prices([100.0] * 32), 2: ended})
        self.assertEqual(cells["against losers"], {1: -1.0})

    def test_an_account_that_starts_later_does_not_delay_the_study(self):
        late = {"late": study.Account({D0 + 40: study.Day(1.0, {})})}
        first = study.weights_by_day({**late, **{f"a{index:03d}": study.Account(
            {**flat_days([index - 49.5 + (10 if past % 2 else -10) for past in range(30)]), D0 + 30: study.Day(0.0, {1: 5.0})}) for index in range(100)}},
            {1: prices([100.0] * 45)})
        self.assertIn(D0 + 30, first)

    def test_one_group_alone_still_has_its_own_cell(self):
        cells = self.cells({1: 5.0}, {}, {1: prices([100.0] * 32)})
        self.assertEqual(cells, {"copy winners": {1: 1.0}})


class FollowTests(unittest.TestCase):
    marks = {1: prices([100.0, 110.0, 121.0, 121.0, 121.0], step=1.0), 2: prices([50.0] * 5)}

    def test_trades_happen_an_hour_after_the_signal_and_last_a_day(self):
        results = study.follow({D0: {1: 1.0}}, self.marks)
        self.assertAlmostEqual(results[D0].gross, (111.0 / 101.0 - 1) * 1e4)
        self.assertAlmostEqual(results[D0].net, results[D0].gross - study.FUNDING_BPS_DAY - 2 * study.COST_BPS)

    def test_only_changes_of_weight_cost_money(self):
        results = study.follow({D0: {2: 1.0}, D0 + 1: {2: 1.0}, D0 + 2: {2: 0.5, 1: -0.5}}, {**self.marks, 1: prices([100.0] * 5)})
        costs = [-results[D0 + day].net - study.FUNDING_BPS_DAY for day in range(3)]
        self.assertEqual([round(cost, 9) for cost in costs], [study.COST_BPS, 0.0, 2 * study.COST_BPS])  # half sold, half opened, all closed

    def test_a_day_without_a_portfolio_closes_the_old_one_and_earns_nothing(self):
        results = study.follow({D0: {2: 1.0}, D0 + 2: {2: 1.0}}, self.marks)
        self.assertEqual((results[D0 + 1].gross, results[D0 + 1].net), (0.0, -study.COST_BPS))

    def test_a_contract_that_ends_is_closed_at_its_last_mark(self):
        ended = {1: study.Prices({D0 * DAY + hour * HOUR: 100.0 + hour for hour in range(10)})}
        self.assertAlmostEqual(study.follow({D0: {1: 1.0}}, ended)[D0].gross, (109.0 / 101.0 - 1) * 1e4)


class RuleTests(unittest.TestCase):
    def test_the_constants_match_the_registered_rule(self):
        row = next(line for line in Path("research/hypotheses-registry-he.md").read_text(encoding="utf-8").splitlines() if line.startswith("| H17 |"))
        for text in (f"{backfill.TOP:,} החשבונות", f"יותר מ-{backfill.CAP_FILLS:,} מילויים", "מתוך כל הימים הקודמים מאז ההשקה",
                     f"לפחות {study.MIN_ACTIVE_DAYS} ימים פעילים", f"לפחות {study.MIN_SCORED} חשבונות עם ציון", f"{study.GROUP_SHARE:.0%} העליונים",
                     f"לפחות {study.MIN_HOLDERS} חשבונות", f"({study.DELAY_H:02d}:00 UTC) והחזקה {study.HOLD_H} שעות", f"{study.COST_BPS:g} bps על כל שינוי",
                     f"{study.FUNDING_BPS_DAY:g} bps ליום על funding", f"לפחות {study.MIN_DAYS} ימים", f"t ≥ {study.FLAG_T:g}",
                     f"{study.FIRST_SHARE:.0%} הראשונים", "עד 22.12.2026"):
            self.assertIn(text, row)
        self.assertEqual(study.SAMPLE_END, 1_797_984_000)

    def test_the_verdict_needs_days_strength_and_both_parts(self):
        noisy = [10.0 + (5 if index % 2 else -5) for index in range(100)]
        self.assertEqual(study.verdict(noisy), "candidate")
        self.assertEqual(study.verdict(noisy[:study.MIN_DAYS]), "candidate")
        self.assertEqual(study.verdict(noisy[:study.MIN_DAYS - 1]), "insufficient")
        self.assertEqual(study.verdict([value - 9.9 for value in noisy]), "not_supported")
        self.assertEqual(study.verdict([value + 40 for value in noisy[:60]] + [value - 11 for value in noisy[60:]]), "not_supported")


class DescriptionTests(unittest.TestCase):
    """The numbers that explain a verdict; they never change it."""

    def accounts(self, next_days, *, start=0):
        """100 accounts: 30 days of history whose score rises with the number, then ``next_days(fifth)``."""
        out = {}
        for index in range(100):
            history = [index - 49.5 + (10 if past % 2 else -10) for past in range(30)]
            out[f"a{index:03d}"] = study.Account(flat_days(history + next_days(index // 20), start=start))
        return out

    def test_fifths_are_followed_a_day_and_a_month_ahead(self):
        prepared = self.accounts(lambda fifth: [100.0 if fifth == 4 else -100.0] + [0.0] * 29)
        for account in prepared.values():  # a score from the first month only: every later day has the same groups
            account.before = lambda day, before=account.before: before(min(day, D0 + 30))
        rows = study._persistence(prepared, {name: 0.25 if int(name[1:]) < 20 else 0.75 for name in prepared})
        spread = statistics.stdev([10 if past % 2 else -10 for past in range(30)])
        self.assertEqual([row["fifth"] for row in rows], [1, 2, 3, 4, 5])
        # scores exist from day 15 on; the month starts there, so it covers days 15 to 44 and then no full month is left
        self.assertEqual([row["month_ahead"] for row in rows], [20] * 5)
        self.assertEqual([row["median_taker_share"] for row in rows], [0.25, 0.75, 0.75, 0.75, 0.75])
        self.assertEqual({row["next_day"]["n"] for row in rows}, {45})
        self.assertGreater(rows[4]["next_day"]["mean"], rows[0]["next_day"]["mean"])
        one_day = study._persistence({name: study.Account({day: state for day, state in account.days.items() if day <= D0 + 30})
                                      for name, account in prepared.items()}, {})
        self.assertEqual((one_day[4]["month_ahead"], one_day[4]["in_profit_a_month_later"], one_day[4]["median_taker_share"]), (0, None, None))
        self.assertGreater(100.0 / spread, one_day[4]["next_day"]["mean"])

    def test_a_month_ahead_counts_who_ends_in_profit(self):
        prepared = self.accounts(lambda fifth: [60.0 if fifth == 4 else -60.0] * 30)
        rows = study._persistence(prepared, {})
        self.assertEqual([row["in_profit_a_month_later"] for row in rows], [0.0, 0.0, 0.0, 0.0, 1.0])

    def test_nothing_after_the_sample_is_described(self):
        shift = study.SAMPLE_END // DAY - D0 - 40
        rows = study._persistence(self.accounts(lambda fifth: [60.0] * 60, start=shift), {})
        self.assertEqual({row["next_day"]["n"] for row in rows}, {40 - 15 - 1})
        self.assertEqual({row["month_ahead"] for row in rows}, {0})


def world(*, skill: float, accounts=120, contracts=12, days=95, seed=1):
    """Accounts that hold one random contract for two days; skilled ones are on the right side ``50% + skill`` of the time."""
    rng = random.Random(seed)
    marks = {}
    for contract in range(1, contracts + 1):
        level, by_hour = 100.0, {}
        for hour in range(days * 24):
            level *= 1 + rng.gauss(0, 0.004)
            by_hour[D0 * DAY + hour * HOUR] = level
        marks[contract] = study.Prices(by_hour)
    out = {}
    for index in range(accounts):
        rows: dict[int, list[HourRow]] = {}
        better = skill if index < accounts // 5 else 0.0
        for day in range(index % 2, days - 3, 2):
            contract, start, end = rng.randint(1, contracts), (D0 + day) * DAY + 5 * HOUR, (D0 + day + 2) * DAY + 4 * HOUR
            entry, leave = marks[contract].at(start), marks[contract].at(end)
            right = 1 if leave > entry else -1
            side = right if rng.random() < 0.5 + better else -right
            size = side * 1000 / entry
            rows.setdefault(contract, []).extend([HourRow(start, 0.0, size, size, size * entry, 1000.0, 1000.0, 0.4),
                                                  HourRow(end, size, 0.0, -size, -size * leave, 1000.0, 1000.0, 0.4)])
        out[f"account{index:03d}"] = rows
    return out, marks


class StudyTests(unittest.TestCase):
    def test_skill_is_found_and_luck_is_not(self):
        lucky = study.evaluate(*world(skill=0.0))
        skilled = study.evaluate(*world(skill=0.45))
        self.assertEqual({cell["verdict"] for cell in lucky["cells"]}, {"not_supported"})
        self.assertEqual({cell["name"]: cell["verdict"] for cell in skilled["cells"]}["copy winners"], "candidate")
        self.assertGreater(skilled["persistence"][-1]["next_day"]["t"], 5)
        self.assertLess(abs(lucky["persistence"][-1]["next_day"]["t"]), 4)

    def test_nothing_after_the_signal_changes_its_weights(self):
        accounts, marks = world(skill=0.2, days=80)
        day = D0 + 70
        cut = day * DAY
        base = study.weights_by_day(study.prepare(accounts, marks), marks)[day]
        later = {name: {contract: [row if row.hour < cut else row._replace(net=-row.net, after=-row.after, cash=0.0) for row in rows]
                        for contract, rows in held.items()} for name, held in accounts.items()}
        moved = {contract: study.Prices({hour: value * (1 if hour <= cut else 3.0) for hour, value in zip(series.hours, series.values)})
                 for contract, series in marks.items()}
        self.assertEqual(study.weights_by_day(study.prepare(later, moved), moved)[day], base)

    def test_days_after_the_sample_never_change_the_verdict(self):
        accounts, marks = world(skill=0.45)
        shift = study.SAMPLE_END // DAY - (D0 + 70)
        moved = {name: {contract: [row._replace(hour=row.hour + shift * DAY) for row in rows] for contract, rows in held.items()} for name, held in accounts.items()}
        late = {contract: study.Prices({hour + shift * DAY: value for hour, value in zip(series.hours, series.values)}) for contract, series in marks.items()}
        digest = study.evaluate(moved, late)
        cell = digest["cells"][0]
        # half of the accounts start on day 1, so 100 of them have a score from day 16 on; day 68 is the last to end by day 70
        self.assertEqual((cell["verdict"], cell["days"], cell["later"]["days"]), ("insufficient", 68 - 16 + 1, 93 - 69 + 1))
        inside = {name: {contract: [row for row in rows if row.hour < study.SAMPLE_END] for contract, rows in held.items()} for name, held in moved.items()}
        cut = {contract: study.Prices({hour: value for hour, value in zip(series.hours, series.values) if hour <= study.SAMPLE_END}) for contract, series in late.items()}
        self.assertEqual(study.evaluate({name: {contract: rows for contract, rows in held.items() if rows} for name, held in inside.items()}, cut)["together_usd"],
                         digest["together_usd"])

    def test_the_last_day_of_the_sample_is_the_last_one_that_ends_inside_it(self):
        self.assertTrue(study._in_sample(study.SAMPLE_END // DAY - 2))
        self.assertFalse(study._in_sample(study.SAMPLE_END // DAY - 1))

    def test_the_share_that_agrees_with_the_board_skips_zeros(self):
        same = study.same_sign({"a": 5.0, "b": -5.0, "c": 5.0, "d": 0.0, "e": 5.0, "f": 1.0}, {"a": 1.0, "b": -2.0, "c": -3.0, "d": 4.0, "e": 0.0})
        self.assertEqual(same, round(2 / 3, 3))
        self.assertIsNone(study.same_sign({"a": 5.0}, {}))

    def test_an_empty_archive_has_no_data(self):
        with tempfile.TemporaryDirectory() as folder:
            digest = study.run(Path(folder) / "none.sqlite3", Path(folder) / "marks.sqlite3")
        self.assertEqual(digest["status"], "no_data")
        self.assertIn("no_data", "\n".join(study.render(digest)))

    def test_run_reads_both_archives_and_the_report_names_no_account(self):
        accounts, marks = world(skill=0.45)
        with tempfile.TemporaryDirectory() as folder:
            accounts_db, marks_db = Path(folder) / "accounts.sqlite3", Path(folder) / "marks.sqlite3"
            with closing(sqlite3.connect(accounts_db)) as conn, conn:
                conn.executescript(backfill.SCHEMA)
                for rank, (name, held) in enumerate(accounts.items(), 1):
                    days = study.account_days(held, marks)
                    conn.execute("INSERT INTO perps_accounts VALUES (?,?,?,?,?,?,?)",
                                 (name, rank, "complete", 1.0, sum(state.pnl for state in days.values()), json.dumps({}), 0))
                    conn.executemany("INSERT INTO perps_account_hours VALUES (?,?,?,?,?,?,?,?,?,?)",
                                     [(name, contract, *row) for contract, rows in held.items() for row in rows])
            with closing(sqlite3.connect(marks_db)) as conn, conn:
                conn.executescript(perps_history_backfill.SCHEMA)
                conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,?,?)",
                                 [(contract, hour, f"C{contract}-USD", "crypto", str(value)) for contract, series in marks.items()
                                  for hour, value in zip(series.hours, series.values)])
            digest = study.run(accounts_db, marks_db)
        self.assertEqual((digest["status"], digest["hypothesis"], digest["accounts"]), ("ok", "H17", 120))
        self.assertEqual(digest["cells"][0]["verdict"], "candidate")
        self.assertEqual(digest["same_sign_as_board"], 1.0)
        text = "\n".join(study.render(digest))
        self.assertIsNone(re.search(r"account\d", text + repr(digest)))
        self.assertIn("copy winners", text)
        self.assertRegex(text, r"  - 5: next day \+\d\.\d\d \(t=[\d.]+, n=\d+\); in profit")  # a share of the account's usual swing, not bps


class MainTests(unittest.TestCase):
    def run_stage(self, stage, *extra):
        calls = []

        def step(name):
            return lambda *args, **options: calls.append((name, args, options)) or {"status": f"no_{name}"}

        with mock.patch.object(perps_history_backfill, "run", step("marks")), mock.patch.object(backfill, "run", step("accounts")), \
                mock.patch.object(study, "run", step("study")), tempfile.TemporaryDirectory() as folder, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            summary = Path(folder) / "summary.md"
            summary.write_text("before\n", encoding="utf-8")
            self.assertEqual(study.main([stage, "--accounts-db", "a.sqlite3", "--archive", "m.sqlite3", "--summary", str(summary), *extra]), 0)
            self.assertEqual(summary.read_text(encoding="utf-8"), "before\n" + output.getvalue())
        return calls, output.getvalue()

    def test_each_stage_does_one_thing_so_collecting_never_shows_a_result(self):
        for stage, expected in (("marks", ("marks", ("m.sqlite3",), {})), ("accounts", ("accounts", ("a.sqlite3",), {"max_seconds": 7.0})),
                                ("study", ("study", ("a.sqlite3", "m.sqlite3"), {}))):
            calls, report = self.run_stage(stage, "--max-seconds", "7")
            self.assertEqual(calls, [expected])
            self.assertIn(f"no_{stage}", report)
            self.assertEqual("H17; rule registered" in report, stage == "study")


if __name__ == "__main__":
    unittest.main()
