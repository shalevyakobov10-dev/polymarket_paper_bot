import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlparse

import reward_forward as fwd
import reward_quote_sim as sim
import reward_scan as rs

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
HORIZON = NOW + timedelta(days=45)


def side(bids, asks):
    return {"bids": [{"price": str(p), "size": str(s)} for p, s in bids], "asks": [{"price": str(p), "size": str(s)} for p, s in asks]}


CALM = side([(0.49, 200)], [(0.51, 200)])
HIGH_A, HIGH_B = side([(0.94, 200)], [(0.96, 200)]), side([(0.04, 200)], [(0.06, 200)])


def raw(index, *, pool=50.0, volume=5_000.0, **overrides):
    market = {
        "condition_id": f"0xc{index}", "question": f"Question {index}?", "rewards_max_spread": 4.0, "rewards_min_size": 100,
        "rewards_config": [{"asset_address": "a", "rate_per_day": pool}], "tokens": [{"token_id": f"A{index}"}, {"token_id": f"B{index}"}],
        "volume_24hr": volume, "one_day_price_change": 0.01,
    }
    market.update(overrides)
    return market


def book_for(token):
    return {"A7": HIGH_A, "B7": HIGH_B}.get(token, CALM)


def gamma_for(ends):
    """A fake Gamma: end date by condition id, only for the ids asked for; records the queries."""
    queries = []

    def getter(url, *, timeout):
        query = parse_qs(urlparse(url).query)
        queries.append(query)
        return [{"conditionId": cid, "endDate": ends[cid].isoformat()} for cid in query["condition_ids"] if cid in ends]

    getter.queries = queries
    return getter


def far(days=100):
    return NOW + timedelta(days=days)


class EndDateTests(unittest.TestCase):
    def test_parsing(self):
        self.assertEqual(fwd.parse_end_date("2027-01-31T00:00:00Z"), datetime(2027, 1, 31, tzinfo=timezone.utc))
        self.assertEqual(fwd.parse_end_date("2027-01-31T00:00:00+02:00").utcoffset(), timedelta(hours=2))
        self.assertEqual(fwd.parse_end_date("2027-01-31T00:00:00"), datetime(2027, 1, 31, tzinfo=timezone.utc))  # naive means UTC
        for bad in ("", "   ", None, 5, "not a date"):
            self.assertIsNone(fwd.parse_end_date(bad))

    def test_batches_of_twenty_and_foreign_rows_ignored(self):
        ids = [f"0x{k}" for k in range(45)]
        ends = {cid: far(60 + k) for k, cid in enumerate(ids)}
        getter = gamma_for(ends)
        found, info = fwd.fetch_end_dates(ids + ids[:3], getter=getter)  # duplicates are asked once
        self.assertEqual(len(found), 45)
        self.assertEqual((info["requests"], info["errors"]), (3, 0))
        self.assertEqual([len(q["condition_ids"]) for q in getter.queries], [20, 20, 5])
        self.assertEqual([q["limit"] for q in getter.queries], [["20"], ["20"], ["5"]])
        self.assertEqual(found["0x3"], ends["0x3"])

        def stray(url, *, timeout):
            return [{"conditionId": "0xother", "endDate": far().isoformat()}, "junk",
                    {"conditionId": "0x1", "endDate": far().isoformat()}, {"conditionId": "0x2"}, {"condition_id": "0x3", "endDateIso": far(7).isoformat()}]

        found, _ = fwd.fetch_end_dates(["0x1", "0x2", "0x3"], getter=stray)
        self.assertEqual(sorted(found), ["0x1", "0x3"])  # foreign id and a missing date are dropped, the alternative field names work

    def test_failures_are_reported_and_do_not_stop_later_batches(self):
        ids = [f"0x{k}" for k in range(25)]
        calls = []

        def flaky(url, *, timeout):
            calls.append(url)
            if len(calls) == 1:
                raise OSError("boom")
            return [{"conditionId": "0x21", "endDate": far().isoformat()}]

        found, info = fwd.fetch_end_dates(ids, getter=flaky)
        self.assertEqual((sorted(found), info["requests"], info["errors"]), (["0x21"], 2, 1))
        self.assertIn("OSError", info["last_error"])
        found, info = fwd.fetch_end_dates(["0x1"], getter=lambda url, *, timeout: {"oops": 1})
        self.assertEqual((found, info["errors"]), ({}, 1))
        self.assertIn("unexpected payload", info["last_error"])
        self.assertEqual(fwd.fetch_end_dates([], getter=flaky)[1]["requests"], 0)


class CohortTests(unittest.TestCase):
    def build(self, raws, ends, rule=None, **kwargs):
        return fwd.build_cohort(NOW, rule=rule or fwd.RULE, markets_fetcher=lambda: raws, book_fetcher=book_for, gamma_getter=gamma_for(ends), **kwargs)

    def test_every_rule_is_applied_and_counted(self):
        raws = [raw(1, pool=50), raw(2, pool=150), raw(3, pool=1_000), raw(4, pool=2), raw(5, volume=100), raw(6),
                raw(7), raw(8), raw(9, volume=None), raw(10, rewards_config=[]),
                raw(11, one_day_price_change=-0.2), raw(12, one_day_price_change=None)]
        ends = {"0xc1": far(), "0xc2": far(), "0xc5": far(), "0xc6": NOW + timedelta(days=10), "0xc7": far(), "0xc10": far()}
        result = self.build(raws, ends)
        self.assertEqual([m["condition_id"] for m in result["cohort"]], ["0xc2", "0xc1"])  # higher estimated daily return first
        self.assertEqual(result["skipped"], {"pool_out_of_range": 2, "low_volume": 2, "volatile_or_unknown_day_change": 2, "no_end_date": 1,
                                             "ends_soon": 1, "mid_out_of_range": 1, "beyond_prefilter_cap": 0, "not_in_top": 0})
        self.assertEqual((result["markets_seen"], result["end_dates_found"]), (11, 4))  # the market without a reward pool never parses
        top = result["cohort"][0]
        self.assertEqual((top["question"], top["tokens"], top["min_size"], top["max_spread"], top["rate_per_day"]),
                         ("Question 2?", ["A2", "B2"], 100.0, 0.04, 150.0))
        self.assertGreater(top["reward_daily_usd"], result["cohort"][1]["reward_daily_usd"])
        self.assertEqual(top["end_date"], far().isoformat())
        self.assertAlmostEqual(top["mid"], 0.5)
        self.assertGreater(top["capital_usd"], 0)

    def test_the_bounds_are_inclusive_where_the_rule_says_so(self):
        raws = [raw(1, pool=5.0), raw(2, pool=200.0), raw(3, volume=500.0), raw(4, pool=4.99), raw(5, pool=200.01), raw(6, volume=499.99), raw(8)]
        ends = {f"0xc{k}": HORIZON for k in (1, 2, 3, 4, 5, 6)}
        ends["0xc8"] = HORIZON - timedelta(seconds=1)
        result = self.build(raws, ends)
        self.assertEqual(sorted(m["condition_id"] for m in result["cohort"]), ["0xc1", "0xc2", "0xc3"])
        self.assertEqual(result["skipped"]["pool_out_of_range"], 2)
        self.assertEqual(result["skipped"]["low_volume"], 1)
        self.assertEqual(result["skipped"]["ends_soon"], 1)  # an end date exactly on the horizon is fine, one second earlier is not

    def test_the_day_change_bound_is_absolute_and_inclusive(self):
        raws = [raw(1, one_day_price_change=0.03), raw(2, one_day_price_change=-0.03), raw(3, one_day_price_change=0.0301),
                raw(4, one_day_price_change=-0.0301), raw(5, one_day_price_change=0.0)]
        result = self.build(raws, {f"0xc{k}": far() for k in range(1, 6)})
        self.assertEqual(sorted(m["condition_id"] for m in result["cohort"]), ["0xc1", "0xc2", "0xc5"])
        self.assertEqual(result["skipped"]["volatile_or_unknown_day_change"], 2)

    def test_the_mid_bounds_are_inclusive_and_the_reward_is_the_half_spread_estimate(self):
        books = {"A11": side([(0.09, 200)], [(0.11, 200)]), "B11": side([(0.89, 200)], [(0.91, 200)]),
                 "A12": side([(0.89, 200)], [(0.91, 200)]), "B12": side([(0.09, 200)], [(0.11, 200)])}
        raws = [raw(11), raw(12), raw(1)]
        ends = {cid: far() for cid in ("0xc11", "0xc12", "0xc1")}
        result = fwd.build_cohort(NOW, markets_fetcher=lambda: raws, book_fetcher=lambda token: books.get(token, CALM), gamma_getter=gamma_for(ends))
        self.assertEqual(sorted(m["condition_id"] for m in result["cohort"]), ["0xc1", "0xc11", "0xc12"])
        market = rs.parse_market(raw(1), NOW.date())
        expected = rs.estimate(market, {"A1": CALM, "B1": CALM})[0]["quotes"]["0.5"]
        entry = next(m for m in result["cohort"] if m["condition_id"] == "0xc1")
        self.assertEqual((entry["reward_daily_usd"], entry["capital_usd"], entry["daily_return"]),
                         (expected["daily_usd"], expected["capital_usd"], expected["daily_return"]))
        wider = fwd.build_cohort(NOW, rule=dict(fwd.RULE, fraction=0.25), markets_fetcher=lambda: [raw(1)], book_fetcher=book_for, gamma_getter=gamma_for(ends))
        self.assertNotEqual(wider["cohort"][0]["reward_daily_usd"], expected["daily_usd"])

    def test_the_cohort_is_capped_and_the_prefilter_keeps_the_most_traded(self):
        raws = [raw(k, pool=10 + k, volume=1_000 + k) for k in range(1, 6)]
        ends = {f"0xc{k}": far() for k in range(1, 6)}
        rule = dict(fwd.RULE, max_markets=2)
        result = self.build(raws, ends, rule=rule)
        self.assertEqual(len(result["cohort"]), 2)
        self.assertEqual(result["skipped"]["not_in_top"], 3)
        with mock.patch.object(fwd, "PREFILTER_CAP", 3):
            result = self.build(raws, ends)
        self.assertEqual(result["skipped"]["beyond_prefilter_cap"], 2)
        self.assertEqual(sorted(m["condition_id"] for m in result["cohort"]), ["0xc3", "0xc4", "0xc5"])  # volume 1003..1005

    def test_markets_without_a_book_estimate_are_left_out(self):
        result = fwd.build_cohort(NOW, markets_fetcher=lambda: [raw(1)], book_fetcher=lambda token: {"error": "x"},
                                  gamma_getter=gamma_for({"0xc1": far()}))
        self.assertEqual((result["cohort"], result["skipped"]["no_reward_estimate"]), ([], 1))

    def test_nothing_to_select_from(self):
        result = self.build([], {})
        self.assertEqual((result["cohort"], result["markets_seen"], result["end_dates_found"]), ([], 0, 0))

    def test_a_gamma_outage_leaves_everything_without_an_end_date(self):
        def down(url, *, timeout):
            raise OSError("gamma down")

        result = fwd.build_cohort(NOW, markets_fetcher=lambda: [raw(1), raw(2)], book_fetcher=book_for, gamma_getter=down)
        self.assertEqual((result["cohort"], result["skipped"]["no_end_date"], result["gamma"]["errors"]), ([], 2, 1))


class StateTests(unittest.TestCase):
    def selection(self):
        return {"cohort": [{"condition_id": "0xc1"}], "skipped": {"low_volume": 3}, "markets_seen": 9}

    def test_roundtrip_and_shape(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "state.json"
            self.assertIsNone(fwd.load_state(path))
            state = fwd.new_state(NOW, self.selection())
            fwd.save_state(path, state)
            self.assertEqual(fwd.load_state(path), state)
            self.assertEqual((state["version"], state["selected_at"], state["rule"], state["skipped"], state["markets_seen"]),
                             (fwd.STATE_VERSION, NOW.isoformat(), fwd.RULE, {"low_volume": 3}, 9))
            self.assertEqual([p.name for p in path.parent.iterdir()], ["state.json"])  # no temp file left behind

    def test_a_broken_state_is_an_error_and_never_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            for text in ("{not json", json.dumps({"version": 99, "markets": []}), json.dumps({"version": fwd.STATE_VERSION}), "[]"):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    fwd.load_state(path)

    def test_a_failed_save_keeps_the_old_file_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            fwd.save_state(path, fwd.new_state(NOW, self.selection()))
            before = path.read_text(encoding="utf-8")
            with mock.patch.object(os, "replace", side_effect=OSError("disk")):
                with self.assertRaises(OSError):
                    fwd.save_state(path, {"version": 1, "markets": []})
            self.assertEqual(path.read_text(encoding="utf-8"), before)
            self.assertEqual([p.name for p in Path(directory).iterdir()], ["state.json"])


class WindowAndVerdictTests(unittest.TestCase):
    def test_only_whole_utc_days_after_the_selection_count(self):
        selected = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
        first, last = fwd.full_day_window(selected, NOW)
        self.assertEqual((datetime.fromtimestamp(first, timezone.utc), datetime.fromtimestamp(last, timezone.utc)),
                         (datetime(2026, 12, 2, tzinfo=timezone.utc), datetime(2026, 12, 10, tzinfo=timezone.utc)))
        self.assertEqual((last - first) // fwd.DAY, 8)
        midnight = datetime(2026, 12, 9, tzinfo=timezone.utc)
        self.assertEqual(fwd.full_day_window(midnight, NOW), (int(midnight.timestamp()), int(datetime(2026, 12, 10, tzinfo=timezone.utc).timestamp())))
        first, last = fwd.full_day_window(NOW - timedelta(hours=3), NOW)
        self.assertEqual(first, last)  # same day: nothing to evaluate yet

    def modes(self, strict=(1.0, 3.0), touch=(1.0, 3.0)):
        return {"strict": {"net": {"mean": strict[0], "t": strict[1]}}, "touch": {"net": {"mean": touch[0], "t": touch[1]}}}

    def test_verdicts(self):
        rule = fwd.RULE
        self.assertEqual(fwd.verdict(0, {}, rule), "collecting (0/14 full days)")
        self.assertEqual(fwd.verdict(13, self.modes(), rule), "collecting (13/14 full days)")
        self.assertTrue(fwd.verdict(14, self.modes(), rule).startswith("candidate: net positive in both fill bounds with t >= 3"))
        self.assertIn("never money" if False else "not money", fwd.verdict(14, self.modes(), rule))
        for label, modes in (("strict t low", self.modes(strict=(1.0, 2.99))), ("touch t low", self.modes(touch=(1.0, 2.99))),
                             ("strict negative", self.modes(strict=(-0.1, 9.0))), ("touch zero", self.modes(touch=(0.0, 9.0))),
                             ("no t", self.modes(strict=(1.0, None))), ("no mean", self.modes(touch=(None, 9.0)))):
            with self.subTest(label):
                self.assertEqual(fwd.verdict(20, modes, rule), "no edge under this rule")


def v2_row(stamp, price, side_, size, token):
    return {"timestamp": stamp, "price": price, "side": side_, "size": size, "token_id": token, "transaction_hash": f"0x{stamp}{token}{side_}"}


def trades_for(rows_by_condition):
    queries = []

    def getter(url, *, timeout):
        query = {key: values[0] for key, values in parse_qs(urlparse(url).query).items()}
        queries.append(query)
        rows = sorted(rows_by_condition.get(query["condition"], []), key=lambda row: -row["timestamp"])
        return {"data": rows, "pagination": {"has_more": False, "next_cursor": None}}

    getter.queries = queries
    return getter


def market_entry(index, reward=2.0):
    return {"condition_id": f"0xc{index}", "question": f"Question {index}?", "tokens": [f"A{index}", f"B{index}"], "max_spread": 0.04,
            "min_size": 100.0, "reward_daily_usd": reward, "capital_usd": 98.0, "mid": 0.5, "rate_per_day": 50.0, "end_date": far().isoformat()}


def state_for(markets, selected_at=datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)):
    return {"version": fwd.STATE_VERSION, "selected_at": selected_at.isoformat(), "rule": dict(fwd.RULE), "markets": markets,
            "skipped": {}, "markets_seen": 5}


FIRST = int(datetime(2026, 12, 8, tzinfo=timezone.utc).timestamp())  # selection on the 7th, evaluation on the 10th: days 8 and 9
LAST = int(datetime(2026, 12, 10, tzinfo=timezone.utc).timestamp())


class EvaluateTests(unittest.TestCase):
    def tape(self, index, base):
        token = f"A{index}"
        return [v2_row(base + 100, 0.50, "BUY", 1.0, token), v2_row(base + 101, 0.47, "SELL", 30.0, token),
                v2_row(base + 102, 0.53, "BUY", 40.0, token)]

    def test_only_the_whole_days_after_selection_are_replayed(self):
        state = state_for([market_entry(1, reward=2.0), market_entry(2, reward=3.0)])
        rows = {"0xc1": self.tape(1, FIRST) + [v2_row(FIRST - 1, 0.40, "SELL", 500.0, "A1"), v2_row(LAST, 0.30, "SELL", 500.0, "A1")]}
        getter = trades_for(rows)
        digest = fwd.evaluate(state, NOW, trades_getter=getter)
        self.assertEqual((digest["status"], digest["days"], digest["window"], digest["markets"]), ("ok", 2, [FIRST, LAST], 2))
        self.assertEqual(digest["reward_daily_usd"], 5.0)
        self.assertEqual(digest["verdict"], "collecting (2/14 full days)")
        first, second = digest["per_market"]
        self.assertEqual((first["events"], second["events"]), (3, 0))  # the two rows outside [first, last) are ignored
        self.assertEqual({q["condition"] for q in getter.queries}, {"0xc1", "0xc2"})
        for mode in ("strict", "touch"):
            self.assertEqual(second[mode]["trading_daily_mean_usd"], 0.0)
            block = digest["modes"][mode]
            self.assertEqual((block["trading"]["days"], block["net"]["days"]), (2, 2))
            self.assertAlmostEqual(block["net"]["mean"], block["trading"]["mean"] + 5.0, places=5)
            self.assertAlmostEqual(block["trading"]["mean"], first[mode]["trading_daily_mean_usd"], places=4)
            self.assertAlmostEqual(block["net"]["worst"], block["trading"]["worst"] + 5.0, places=5)
            self.assertEqual(block["markets_net_positive"], 2 if first[mode]["trading_daily_mean_usd"] + 2.0 > 0 else 1)
        self.assertNotEqual(first["strict"]["trading_daily_mean_usd"], 0.0)  # quotes were filled
        self.assertEqual(digest["fetch"], {"requests": 2, "errors": 0, "truncated_markets": 0, "markets_with_trades": 1, "last_error": None})

    def test_the_simulation_uses_the_stored_policy_and_the_inferred_tick(self):
        entry = dict(market_entry(1), max_spread=0.05)  # quote distance 0.025: bid 0.47 on the grid
        state = state_for([entry, market_entry(2, reward=0.0)])
        tape = [v2_row(FIRST + 100, 0.50, "BUY", 1.0, "A1"), v2_row(FIRST + 101, 0.47, "SELL", 30.0, "A1"), v2_row(FIRST + 5_000, 0.60, "BUY", 5.0, "A1")]
        digest = fwd.evaluate(state, NOW, trades_getter=trades_for({"0xc1": tape}))
        events, _ = sim.to_events(tape, ["A1", "B1"])
        for mode in ("strict", "touch"):
            expected = sim.simulate(events, distance=0.025, size=100.0, mode=mode, start=FIRST, end=LAST, tick=0.01)
            self.assertEqual(digest["per_market"][0][mode]["trading_daily_mean_usd"], round(sum(expected["daily_pnl"]) / 2, 4))
            self.assertEqual(digest["per_market"][0][mode]["inventory_end"], expected["inventory_end"])
            self.assertEqual(digest["per_market"][0][mode]["worst_day_usd"], round(min(expected["daily_pnl"]), 4))
        self.assertNotEqual(digest["per_market"][0]["strict"]["inventory_end"], digest["per_market"][0]["touch"]["inventory_end"])
        self.assertEqual(digest["modes"]["strict"]["markets_net_positive"], 1)  # the market without trades or reward is not positive

    def test_incomplete_trade_data_never_earns_a_label(self):
        state = state_for([market_entry(1)])
        state["rule"] = dict(fwd.RULE, decision_days=2)

        def down(url, *, timeout):
            raise OSError("api down")

        digest = fwd.evaluate(state, NOW, trades_getter=down)
        self.assertEqual(digest["verdict"], "inconclusive: trade data incomplete (fetch errors 1, truncated markets 0)")
        info = {"requests": 60, "pages": 60, "truncated": True, "errors": 0, "last_error": None, "limit_fallbacks": 0, "covered_from": FIRST + 3 * 3600, "limit": 1000}
        with mock.patch.object(sim, "fetch_trades", return_value=([], info)):
            truncated = fwd.evaluate(state, NOW)
        self.assertEqual(truncated["fetch"]["truncated_markets"], 1)
        self.assertEqual(truncated["verdict"], "inconclusive: trade data incomplete (fetch errors 0, truncated markets 1)")
        young = fwd.evaluate(state_for([market_entry(1)]), NOW, trades_getter=down)
        self.assertEqual(young["verdict"], "collecting (2/14 full days)")  # the fetch line still shows the problem; the label waits

    def test_the_daily_series_is_pooled_over_the_markets(self):
        state = state_for([market_entry(1), market_entry(2)])
        rows = {"0xc1": self.tape(1, FIRST), "0xc2": self.tape(2, FIRST)}
        pooled = fwd.evaluate(state, NOW, trades_getter=trades_for(rows))
        single = fwd.evaluate(state_for([market_entry(1)]), NOW, trades_getter=trades_for(rows))
        self.assertAlmostEqual(pooled["modes"]["strict"]["trading"]["mean"], 2 * single["modes"]["strict"]["trading"]["mean"], places=5)
        self.assertAlmostEqual(pooled["modes"]["strict"]["trading"]["worst"], 2 * single["modes"]["strict"]["trading"]["worst"], places=5)

    def test_losing_markets_are_not_counted_as_positive(self):
        state = state_for([market_entry(1, reward=0.0)])
        rows = {"0xc1": [v2_row(FIRST + 100, 0.50, "BUY", 1.0, "A1"), v2_row(FIRST + 101, 0.47, "SELL", 100.0, "A1"),
                         v2_row(FIRST + 5_000, 0.40, "BUY", 1.0, "A1"), v2_row(FIRST + 5_001, 0.20, "SELL", 1.0, "A1")]}
        digest = fwd.evaluate(state, NOW, trades_getter=trades_for(rows))
        self.assertLess(digest["modes"]["strict"]["trading"]["mean"], 0)
        self.assertEqual(digest["modes"]["strict"]["markets_net_positive"], 0)
        worst = digest["per_market"][0]["strict"]["worst_day_usd"]
        self.assertLess(worst, 0)
        self.assertAlmostEqual(worst, digest["modes"]["strict"]["trading"]["worst"], places=3)  # one market: the pooled worst day is its worst day

    def test_a_cohort_less_than_a_day_old_makes_no_requests(self):
        def boom(url, *, timeout):
            raise AssertionError("no request expected")

        digest = fwd.evaluate(state_for([market_entry(1)], selected_at=NOW - timedelta(hours=2)), NOW, trades_getter=boom)
        self.assertEqual((digest["days"], digest["modes"], digest["verdict"]), (0, {}, "collecting (0/14 full days)"))

    def test_fetch_problems_are_surfaced(self):
        def down(url, *, timeout):
            raise OSError("api down")

        digest = fwd.evaluate(state_for([market_entry(1)]), NOW, trades_getter=down)
        self.assertEqual((digest["fetch"]["errors"], digest["fetch"]["markets_with_trades"]), (1, 0))
        self.assertIn("OSError", digest["fetch"]["last_error"])

    def test_the_rule_stored_with_the_cohort_decides_not_the_current_code(self):
        state = state_for([market_entry(1)])
        state["rule"] = dict(fwd.RULE, fraction=0.25, decision_days=2)
        digest = fwd.evaluate(state, NOW, trades_getter=trades_for({}))
        self.assertTrue(digest["verdict"].startswith("no edge") or digest["verdict"].startswith("candidate"))  # 2 days >= decision_days 2
        self.assertEqual(digest["rule"]["fraction"], 0.25)


class RunTests(unittest.TestCase):
    RAWS = [raw(1, pool=50), raw(2, pool=150)]
    ENDS = {"0xc1": far(), "0xc2": far()}

    def kwargs(self, **extra):
        base = dict(markets_fetcher=lambda: self.RAWS, book_fetcher=book_for, gamma_getter=gamma_for(self.ENDS), trades_getter=trades_for({}))
        base.update(extra)
        return base

    def test_first_call_selects_and_stores_later_calls_only_evaluate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sub" / "forward.json"
            digest = fwd.run(path, now=NOW, **self.kwargs())
            self.assertEqual((digest["status"], digest["newly_selected"], digest["replay"], digest["days"]), ("ok", True, False, 0))
            self.assertEqual(digest["generated_at"], NOW.isoformat())
            self.assertEqual([m["question"] for m in digest["cohort"]], ["Question 2?", "Question 1?"])
            stored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual((stored["selected_at"], len(stored["markets"]), stored["rule"]), (NOW.isoformat(), 2, fwd.RULE))

            def boom():
                raise AssertionError("the cohort must not be selected twice")

            later = fwd.run(path, now=NOW + timedelta(days=3), **self.kwargs(markets_fetcher=boom))
            self.assertEqual((later["newly_selected"], later["days"], later["selected_at"]), (False, 2, NOW.isoformat()))
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), stored)

    def test_no_cohort_stores_nothing_and_says_why(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "forward.json"
            digest = fwd.run(path, now=NOW, **self.kwargs(markets_fetcher=lambda: [raw(1, pool=1_000)]))
            self.assertEqual(digest["status"], "no_cohort")
            self.assertEqual((digest["skipped"], digest["markets_seen"]), ({"pool_out_of_range": 1, "beyond_prefilter_cap": 0, "not_in_top": 0}, 1))
            self.assertFalse(path.exists())

    def test_a_replay_pretends_an_earlier_selection_and_never_touches_the_state(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "forward.json"
            digest = fwd.run(path, now=NOW, replay_days=3, **self.kwargs())
            self.assertEqual((digest["replay"], digest["newly_selected"], digest["days"]), (True, False, 2))  # 3 days back from noon: two whole days
            self.assertEqual(digest["selected_at"], (NOW - timedelta(days=3)).isoformat())
            self.assertFalse(path.exists())
            path.write_text(json.dumps(state_for([market_entry(9)])), encoding="utf-8")
            before = path.read_text(encoding="utf-8")
            digest = fwd.run(path, now=NOW, replay_days=2, **self.kwargs())
            self.assertEqual([m["question"] for m in digest["cohort"]], ["Question 2?", "Question 1?"])  # a fresh selection, not the stored one
            self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_an_unreadable_state_is_never_replaced_by_a_new_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "forward.json"
            path.write_text("{broken", encoding="utf-8")
            with self.assertRaises(ValueError):
                fwd.run(path, now=NOW, **self.kwargs())
            self.assertEqual(path.read_text(encoding="utf-8"), "{broken")


class ReportTests(unittest.TestCase):
    def digest(self, **changes):
        state = state_for([market_entry(1), market_entry(2)])
        value = fwd.evaluate(state, NOW, trades_getter=trades_for({"0xc1": [v2_row(FIRST + 100, 0.50, "BUY", 1.0, "A1"),
                                                                            v2_row(FIRST + 101, 0.47, "SELL", 30.0, "A1")]}))
        value.update({"replay": False, "newly_selected": False, "skipped_at_selection": {"low_volume": 4},
                      "cohort": [{"question": "Question 1?"}]})
        value.update(changes)
        return value

    def test_a_normal_report(self):
        text = "\n".join(fwd.render_report(self.digest()))
        self.assertIn("pre-registered forward test", text)
        self.assertIn("cohort of 2 markets selected 2026-12-07T12:00Z", text)
        self.assertIn("full days evaluated: 2", text)
        self.assertIn("verdict: collecting (2/14 full days)", text)
        self.assertIn("ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10", text)
        self.assertIn("(5.00 USD/day for the cohort)" if False else "USD/day for the cohort)", text)
        self.assertIn("- strict: trading pooled", text)
        self.assertIn("- touch: trading pooled", text)
        self.assertIn("markets net positive", text)
        self.assertIn("trade fetch: requests=2 errors=0 truncated markets=0 markets with trades=1/2", text)
        self.assertNotIn("REPLAY", text)
        self.assertNotIn("selected now", text)
        self.assertIn("never money", text)

    def test_flags_and_extras(self):
        text = "\n".join(fwd.render_report(self.digest(replay=True, newly_selected=True)))
        self.assertIn("REPLAY (selected with today's data, so not a forward test)", text)
        self.assertIn("selected now; left out: {'low_volume': 4}", text)
        errors = self.digest()
        errors["fetch"] = dict(errors["fetch"], last_error="OSError: x")
        self.assertIn("last_error=OSError: x", "\n".join(fwd.render_report(errors)))

    def test_the_weakest_markets_are_listed_first_and_at_most_five(self):
        per_market = [{"condition_id": f"0x{k}", "question": f"Q{k}", "events": 10, "reward_daily_usd": 1.0,
                       "strict": {"trading_daily_mean_usd": float(k)}, "touch": {"trading_daily_mean_usd": float(k) + 0.5}} for k in (5, 3, 9, 1, 7, 2, 8)]
        lines = [line for line in fwd.render_report(self.digest(per_market=per_market)) if line.startswith("  - ")]
        self.assertEqual([line.split(" | ")[0].strip(" -") for line in lines], ["Q1", "Q2", "Q3", "Q5", "Q7"])
        self.assertIn("trade=1.0/1.5", lines[0])

    def test_not_ok_statuses(self):
        lines = fwd.render_report({"status": "no_cohort", "reason": "none pass", "skipped": {"low_volume": 2}, "markets_seen": 7, "end_dates_found": 3})
        self.assertEqual(lines[-1], "- no_cohort: none pass (seen 7, end dates 3, left out: {'low_volume': 2})")
        self.assertEqual(fwd.render_report({"status": "no_cohort", "reason": "r"})[-1], "- no_cohort: r")

    def test_a_cohort_that_is_not_a_day_old_has_no_mode_lines(self):
        digest = fwd.evaluate(state_for([market_entry(1)], selected_at=NOW - timedelta(hours=1)), NOW, trades_getter=trades_for({}))
        digest.update({"replay": False, "newly_selected": True, "skipped_at_selection": {}, "cohort": []})
        text = "\n".join(fwd.render_report(digest))
        self.assertIn("full days evaluated: 0", text)
        self.assertNotIn("- strict:", text)


class CliTests(unittest.TestCase):
    def test_main_writes_the_digest_and_prints_the_report(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(fwd, "run", return_value={"status": "no_cohort", "reason": "r"}) as run:
            out = Path(directory) / "digest.json"
            self.assertEqual(fwd.main(["--state", str(Path(directory) / "s.json"), "--out", str(out), "--replay-days", "2"]), 0)
            run.assert_called_once_with(str(Path(directory) / "s.json"), replay_days=2.0)
            self.assertEqual(json.loads(out.read_text())["status"], "no_cohort")

    def test_replay_days_are_bounded(self):
        for value in ("-1", "31"):
            with self.assertRaises(SystemExit):
                fwd.main(["--state", "x", "--replay-days", value])


if __name__ == "__main__":
    unittest.main()
