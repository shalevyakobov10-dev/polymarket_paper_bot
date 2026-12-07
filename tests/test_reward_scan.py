import json
import tempfile
import unittest
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

import reward_scan as rs

TODAY = date(2026, 12, 7)
NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


def raw_market(**overrides):
    market = {
        "condition_id": "0xc1", "question": "Will it happen?", "rewards_max_spread": 3.5, "rewards_min_size": 100,
        "rewards_config": [{"asset_address": "0xusdc", "start_date": "2026-12-01", "end_date": "2026-12-31", "rate_per_day": 100}],
        "tokens": [{"token_id": "A", "outcome": "Yes", "price": 0.5}, {"token_id": "B", "outcome": "No", "price": 0.5}],
        "one_day_price_change": 0.01, "volume_24hr": 1234.5, "market_competitiveness": 50.0,
    }
    market.update(overrides)
    return market


def book(bids, asks):
    return {"bids": [{"price": str(p), "size": str(s)} for p, s in bids], "asks": [{"price": str(p), "size": str(s)} for p, s in asks]}


SYMMETRIC = {"A": book([(0.49, 200)], [(0.51, 200)]), "B": book([(0.49, 200)], [(0.51, 200)])}


class ScoringTests(unittest.TestCase):
    def test_order_score_is_a_quadratic_falloff(self):
        self.assertAlmostEqual(rs.order_score(0.05, 0.0, 100), 100.0)
        self.assertAlmostEqual(rs.order_score(0.05, 0.025, 100), 25.0)
        self.assertAlmostEqual(rs.order_score(0.05, 0.04, 100), 4.0)

    def test_order_score_is_zero_outside_the_band_or_for_bad_input(self):
        for args in ((0.05, 0.05, 100), (0.05, 0.06, 100), (0.05, -0.01, 100), (0.0, 0.0, 100), (-0.05, 0.0, 100), (0.05, 0.01, 0)):
            with self.subTest(args=args):
                self.assertEqual(rs.order_score(*args), 0.0)

    def test_parse_levels_drops_garbage(self):
        raw = [{"price": "0.4", "size": "10"}, {"price": "1.0", "size": "5"}, {"price": "0", "size": "5"}, {"price": "0.3", "size": "0"},
               {"price": "x", "size": "1"}, "bad", {"price": "nan", "size": "1"}, {"price": "0.2", "size": "-4"}]
        self.assertEqual(rs.parse_levels(raw), [(0.4, 10.0)])
        self.assertEqual(rs.parse_levels(None), [])

    def test_adjusted_mid_skips_orders_below_the_minimum_size(self):
        bids, asks = [(0.48, 5), (0.47, 300)], [(0.52, 2), (0.53, 400)]
        self.assertAlmostEqual(rs.adjusted_mid(bids, asks, 200), 0.50)
        self.assertAlmostEqual(rs.adjusted_mid([(0.40, 10)], [(0.46, 10)], 200), 0.43)  # nothing qualifies: plain touch
        self.assertAlmostEqual(rs.adjusted_mid([(0.47, 300), (0.49, 300)], [(0.53, 300), (0.51, 300)], 200), 0.50)

    def test_adjusted_mid_needs_both_sides_and_an_uncrossed_book(self):
        self.assertIsNone(rs.adjusted_mid([], [(0.5, 1)], 1))
        self.assertIsNone(rs.adjusted_mid([(0.5, 1)], [], 1))
        self.assertIsNone(rs.adjusted_mid([(0.6, 10)], [(0.5, 10)], 1))
        self.assertAlmostEqual(rs.adjusted_mid([(0.5, 10)], [(0.5, 10)], 1), 0.5)

    def test_side_score_counts_only_qualifying_orders_inside_the_band(self):
        levels = [(0.49, 200), (0.40, 200), (0.48, 50), (0.51, 200)]
        self.assertAlmostEqual(rs.side_score(levels, 0.50, 0.035, 100), 2 * 102.0408163, places=4)
        self.assertEqual(rs.side_score([], 0.5, 0.035, 100), 0.0)

    def test_q_min_single_sided_credit_only_in_the_middle_range(self):
        self.assertAlmostEqual(rs.q_min(10, 4, 0.5), 4.0)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.5), 10 / 3)
        self.assertAlmostEqual(rs.q_min(1, 10, 0.5), 10 / 3)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.95), 1.0)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.05), 1.0)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.10), 10 / 3)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.90), 10 / 3)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.0999), 1.0)
        self.assertAlmostEqual(rs.q_min(10, 1, 0.9001), 1.0)


class ParseMarketTests(unittest.TestCase):
    def test_active_market_in_price_units(self):
        market = rs.parse_market(raw_market(), TODAY)
        self.assertAlmostEqual(market["max_spread"], 0.035)
        self.assertEqual(market["min_size"], 100)
        self.assertEqual(market["tokens"], ["A", "B"])
        self.assertEqual(market["rate_per_day"], 100)
        self.assertEqual(market["day_change"], 0.01)
        self.assertFalse(market["mixed_assets"])

    def test_inactive_pools_are_rejected(self):
        cases = {
            "expired": [{"asset_address": "x", "end_date": "2026-12-06", "rate_per_day": 5}],
            "not started": [{"asset_address": "x", "start_date": "2026-12-08", "rate_per_day": 5}],
            "zero rate": [{"asset_address": "x", "rate_per_day": 0}],
            "empty": [],
            "garbage": ["x", None],
        }
        for name, config in cases.items():
            with self.subTest(name=name):
                self.assertIsNone(rs.parse_market(raw_market(rewards_config=config), TODAY))

    def test_boundary_dates_are_active_and_missing_dates_are_open_ended(self):
        edge = [{"asset_address": "x", "start_date": "2026-12-07T00:00:00Z", "end_date": "2026-12-07", "rate_per_day": 5}]
        self.assertIsNotNone(rs.parse_market(raw_market(rewards_config=edge), TODAY))
        self.assertIsNotNone(rs.parse_market(raw_market(rewards_config=[{"asset_address": "x", "rate_per_day": 5}]), TODAY))

    def test_only_the_dominant_asset_is_summed(self):
        config = [{"asset_address": "usdc", "rate_per_day": 100}, {"asset_address": "usdc", "rate_per_day": 50},
                  {"asset_address": "other", "rate_per_day": 75}]
        market = rs.parse_market(raw_market(rewards_config=config), TODAY)
        self.assertEqual(market["rate_per_day"], 150)
        self.assertTrue(market["mixed_assets"])
        config = [{"asset_address": "usdc", "rate_per_day": 100}, {"asset_address": "other", "rate_per_day": 75}]
        self.assertEqual(rs.parse_market(raw_market(rewards_config=config), TODAY)["rate_per_day"], 100)  # the larger pool's asset

    def test_bad_markets_are_rejected(self):
        bad = [raw_market(rewards_max_spread=0), raw_market(rewards_max_spread=None), raw_market(rewards_min_size=0),
               raw_market(rewards_min_size="x"), raw_market(tokens=[{"token_id": "A"}]),
               raw_market(tokens=[{"token_id": "A"}, {"token_id": "A"}]),
               raw_market(tokens=[{"token_id": "A"}, {"token_id": "B"}, {"token_id": "C"}]), "x", None]
        for raw in bad:
            with self.subTest(raw=str(raw)[:40]):
                self.assertIsNone(rs.parse_market(raw, TODAY))


class EstimateTests(unittest.TestCase):
    def market(self, **kw):
        return rs.parse_market(raw_market(**kw), TODAY)

    def test_hand_computed_symmetric_book(self):
        record, reason = rs.estimate(self.market(), SYMMETRIC)
        self.assertEqual(reason, "ok")
        self.assertAlmostEqual(record["mid"], 0.5)
        self.assertAlmostEqual(record["others_q"], 204.082, places=2)
        self.assertEqual(record["qualifying_depth_shares"], 800.0)
        half = record["quotes"]["0.5"]
        self.assertAlmostEqual(half["share"], 25 / (25 + 204.0816), places=4)
        self.assertAlmostEqual(half["daily_usd"], 100 * 25 / (25 + 204.0816), places=3)
        self.assertAlmostEqual(half["capital_usd"], 96.5)
        self.assertAlmostEqual(half["daily_return"], half["daily_usd"] / 96.5, places=5)
        self.assertAlmostEqual(half["reward_per_share"], half["daily_usd"] / 100, places=5)
        quarter = record["quotes"]["0.25"]
        self.assertAlmostEqual(quarter["share"], 56.25 / (56.25 + 204.0816), places=4)
        self.assertAlmostEqual(quarter["capital_usd"], 100 * (1 - 2 * 0.00875), places=2)
        self.assertGreater(quarter["daily_usd"], half["daily_usd"])  # closer to the midpoint scores more

    def test_an_empty_competitor_book_gives_the_whole_pool(self):
        books = {"A": book([(0.49, 5)], [(0.51, 5)]), "B": book([(0.49, 5)], [(0.51, 5)])}  # all below the minimum size
        record, _ = rs.estimate(self.market(), books)
        self.assertEqual(record["others_q"], 0.0)
        self.assertAlmostEqual(record["quotes"]["0.5"]["share"], 1.0)
        self.assertAlmostEqual(record["quotes"]["0.5"]["daily_usd"], 100.0)

    def test_one_sided_competition_still_earns_single_sided_credit_mid_range(self):
        books = {"A": book([(0.49, 200)], [(0.51, 5)]), "B": book([(0.49, 5)], [(0.51, 200)])}
        record, _ = rs.estimate(self.market(), books)
        # Q_one = bid A (102.04) + ask B (102.04); Q_two = 0 -> max(0, Q_one/3)
        self.assertAlmostEqual(record["others_q"], 204.0816 / 3, places=2)
        self.assertEqual(record["qualifying_depth_shares"], 400.0)  # the two 5-share orders are below the minimum size

    def test_extreme_midpoints_need_both_sides(self):
        books = {"A": book([(0.04, 200)], [(0.06, 5)]), "B": book([(0.94, 5)], [(0.96, 200)])}
        record, _ = rs.estimate(self.market(), books)
        self.assertAlmostEqual(record["mid"], 0.05)
        self.assertEqual(record["others_q"], 0.0)  # only one side is quoted and single-sided credit stops at 10 %

    def test_unusable_books_are_skipped_with_a_reason(self):
        self.assertEqual(rs.estimate(self.market(), {"A": {"error": "x"}, "B": SYMMETRIC["B"]}), (None, "book_unavailable"))
        self.assertEqual(rs.estimate(self.market(), {"A": SYMMETRIC["A"]}), (None, "book_unavailable"))
        self.assertEqual(rs.estimate(self.market(), {"A": book([], [(0.5, 9)]), "B": SYMMETRIC["B"]}), (None, "one_sided_or_crossed_book"))
        skewed = {"A": SYMMETRIC["A"], "B": book([(0.79, 200)], [(0.81, 200)])}
        self.assertEqual(rs.estimate(self.market(), skewed), (None, "complement_mids_inconsistent"))

    def test_complement_mids_slightly_off_are_accepted(self):
        books = {"A": SYMMETRIC["A"], "B": book([(0.47, 200)], [(0.51, 200)])}  # mid_b 0.49: sum 0.99
        self.assertEqual(rs.estimate(self.market(), books)[1], "ok")


class StateTests(unittest.TestCase):
    def rows(self, count=1, question="Q"):
        market = rs.parse_market(raw_market(question=question), TODAY)
        record, _ = rs.estimate(market, SYMMETRIC)
        return [(market, record)] * count

    def test_update_accumulates_returns_and_history(self):
        state = rs.new_state()
        rs.update_state(state, self.rows(), Counter({"book_unavailable": 2}), now=NOW)
        rs.update_state(state, self.rows(), Counter({"book_unavailable": 1}), now=NOW.replace(hour=13))
        entry = state["markets"]["0xc1"]
        self.assertEqual((state["rounds"], entry["samples"]), (2, 2))
        self.assertEqual(state["skipped"], {"book_unavailable": 3})
        self.assertEqual(len(entry["mids"]), 2)
        self.assertAlmostEqual(entry["return_sum"]["0.5"], 2 * entry["latest"]["quotes"]["0.5"]["daily_return"])
        self.assertEqual(state["first_sample_at"], NOW.isoformat())
        self.assertEqual(state["last_sample_at"], NOW.replace(hour=13).isoformat())

    def test_mid_history_and_market_count_are_capped(self):
        state = rs.new_state()
        with mock.patch.object(rs, "MID_HISTORY", 3):
            for hour in range(8):
                rs.update_state(state, self.rows(), Counter(), now=NOW.replace(hour=hour))
        self.assertEqual(len(state["markets"]["0xc1"]["mids"]), 3)
        self.assertEqual(state["markets"]["0xc1"]["mids"][-1][0], int(NOW.replace(hour=7).timestamp()))
        state = rs.new_state()
        with mock.patch.object(rs, "MAX_MARKETS_KEPT", 2):
            for number in range(4):
                market = rs.parse_market(raw_market(condition_id=f"0x{number}"), TODAY)
                record, _ = rs.estimate(market, SYMMETRIC)
                rs.update_state(state, [(market, record)], Counter(), now=NOW.replace(hour=number))
        self.assertEqual(sorted(state["markets"]), ["0x2", "0x3"])  # the least recently seen are dropped

    def test_save_and_load_round_trip_and_reject_foreign_state(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "state.json"
            state = rs.new_state()
            rs.update_state(state, self.rows(), Counter(), now=NOW)
            rs.save_state(path, state)
            self.assertEqual(rs.load_state(path)["rounds"], 1)
            self.assertEqual([p.name for p in path.parent.iterdir()], ["state.json"])
            path.write_text(json.dumps({"version": 99, "rounds": 5, "markets": {}}), encoding="utf-8")
            self.assertEqual(rs.load_state(path)["rounds"], 0)
            path.write_text("not json", encoding="utf-8")
            self.assertEqual(rs.load_state(path)["rounds"], 0)
            self.assertEqual(rs.load_state(Path(directory) / "missing.json")["rounds"], 0)

    def test_describe_error_names_the_innermost_cause(self):
        try:
            try:
                raise OSError("socket closed")
            except OSError as inner:
                raise RuntimeError("fetch failed") from inner
        except RuntimeError as exc:
            text = rs.describe_error(exc)
        self.assertIn("RuntimeError: fetch failed", text)
        self.assertIn("OSError: socket closed", text)
        self.assertEqual(rs.describe_error(ValueError("x")), "ValueError: x")


class SummaryTests(unittest.TestCase):
    def state_with(self, specs):
        state = rs.new_state()
        for number, (rate, change, mids) in enumerate(specs):
            market = rs.parse_market(raw_market(
                condition_id=f"0x{number}", question=f"Q{number}", one_day_price_change=change,
                rewards_config=[{"asset_address": "a", "rate_per_day": rate}]), TODAY)
            record, _ = rs.estimate(market, SYMMETRIC)
            for hour, mid in enumerate(mids):
                record = dict(record, mid=mid)
                rs.update_state(state, [(market, record)], Counter(), now=NOW.replace(hour=hour))
        return state

    def test_no_samples_and_no_scored_markets(self):
        self.assertEqual(rs.summarize(rs.new_state())["status"], "no_samples")
        state = rs.new_state()
        state["rounds"] = 2
        self.assertEqual(rs.summarize(state)["status"], "no_scored_markets")

    def test_ranking_cover_and_range(self):
        state = self.state_with([(100, 0.02, [0.50, 0.52, 0.49]), (400, None, [0.5]), (10, 0.0, [0.5])])
        digest = rs.summarize(state)
        self.assertEqual(digest["status"], "ok")
        self.assertEqual([row["question"] for row in digest["top"]], ["Q1", "Q0", "Q2"])  # by daily return
        q0 = digest["top"][1]
        self.assertEqual(q0["samples"], 3)
        self.assertAlmostEqual(q0["observed_mid_range"], 0.03)
        self.assertAlmostEqual(q0["window_hours"], 2.0)
        self.assertAlmostEqual(q0["reward_cover_of_day_move"], q0["reward_per_share"] / 0.02, places=3)
        q1 = digest["top"][0]
        self.assertAlmostEqual(q1["reward_cover_of_day_move"], q1["reward_per_share"] / rs.MIN_DAY_MOVE, places=3)  # no move -> floor
        self.assertEqual(q1["window_hours"], 0.0)
        self.assertAlmostEqual(digest["median_daily_return"], digest["top"][1]["daily_return_mean"])
        self.assertAlmostEqual(q0["daily_return_mean"], q0["daily_return_latest"], places=6)  # same quote every sample: mean == latest
        self.assertAlmostEqual(q0["daily_return_latest"], 100 * (25 / 229.0816) / 96.5, places=4)
        self.assertAlmostEqual(digest["best_daily_return"], q1["daily_return_mean"])
        self.assertGreaterEqual(digest["markets_above_0_5_pct_per_day"], digest["markets_above_2_pct_per_day"])

    def test_thresholds_count_markets(self):
        digest = rs.summarize(self.state_with([(1000, 0.01, [0.5]), (10, 0.01, [0.5]), (1, 0.01, [0.5])]))
        self.assertEqual(digest["markets_above_2_pct_per_day"], 1)   # 1000/day on ~$96 of capital
        self.assertEqual(digest["markets_above_0_5_pct_per_day"], 2)  # 10/day is ~1.1 %/day, 1/day is ~0.11 %

    def test_top_limit(self):
        state = self.state_with([(10 + k, 0.01, [0.5]) for k in range(5)])
        self.assertEqual(len(rs.summarize(state, top=3)["top"]), 3)

    def test_render_report(self):
        text = "\n".join(rs.render_report(rs.summarize(self.state_with([(100, 0.02, [0.5, 0.51])]))))
        for needle in ("liquidity rewards", "markets scored=1", "median", "Q0", "pool=100", "cover=", "note:"):
            self.assertIn(needle, text)
        self.assertIn("no_samples", "\n".join(rs.render_report(rs.summarize(rs.new_state()))))
        failing = rs.new_state()
        failing["rounds_failed"], failing["last_error"] = 1, "OSError: x"
        failing["rounds"] = 1
        self.assertIn("last_error=OSError: x", "\n".join(rs.render_report(rs.summarize(failing))))


class NetworkTests(unittest.TestCase):
    def test_pagination_stops_at_the_end_cursor(self):
        pages = [{"data": [{"a": 1}], "next_cursor": "NQ=="}, {"data": [{"a": 2}], "next_cursor": "LTE="}, {"data": [{"a": 3}]}]
        urls = []

        def fake(url, *, timeout):
            urls.append(url)
            return pages[len(urls) - 1]

        with mock.patch.object(rs, "_get_json", fake):
            rows = rs.fetch_reward_markets(max_markets=10)
        self.assertEqual(rows, [{"a": 1}, {"a": 2}])
        self.assertIn("order_by=rate_per_day", urls[0])
        self.assertNotIn("next_cursor", urls[0])
        self.assertIn("next_cursor=NQ%3D%3D", urls[1])

    def test_transient_errors_are_retried_and_persistent_ones_raised(self):
        calls = []

        def flaky(url, *, timeout):
            calls.append(url)
            if len(calls) < 3:
                raise OSError("boom")
            return {"data": [{"a": 1}], "next_cursor": "LTE="}

        with mock.patch.object(rs, "_get_json", flaky), mock.patch.object(rs.time, "sleep"):
            self.assertEqual(rs.fetch_reward_markets(attempts=3), [{"a": 1}])
        with mock.patch.object(rs, "_get_json", side_effect=OSError("down")), mock.patch.object(rs.time, "sleep"):
            with self.assertRaises(OSError):
                rs.fetch_reward_markets(attempts=2)

    def test_a_response_without_a_list_is_an_error_and_a_bare_list_is_accepted(self):
        with mock.patch.object(rs, "_get_json", return_value={"oops": 1}):
            with self.assertRaises(ValueError):
                rs.fetch_reward_markets()
        with mock.patch.object(rs, "_get_json", return_value=[{"a": 1}, "junk"]):
            self.assertEqual(rs.fetch_reward_markets(), [{"a": 1}])

    def test_enough_rows_end_the_walk_early(self):
        calls = []

        def fake(url, *, timeout):
            calls.append(url)
            return {"data": [{"a": k} for k in range(5)], "next_cursor": "NQ=="}

        with mock.patch.object(rs, "_get_json", fake):
            self.assertEqual(len(rs.fetch_reward_markets(max_markets=1, max_pages=5)), 5)
        self.assertEqual(len(calls), 1)  # 5 rows already exceed three times the markets we will score

    def test_empty_page_ends_the_walk_even_with_a_cursor(self):
        calls = []

        def fake(url, *, timeout):
            calls.append(url)
            return {"data": [], "next_cursor": "NQ=="}

        with mock.patch.object(rs, "_get_json", fake):
            self.assertEqual(rs.fetch_reward_markets(max_pages=5), [])
        self.assertEqual(len(calls), 1)

    def test_book_fetch_failures_are_isolated(self):
        def fetcher(token):
            if token == "bad":
                raise TimeoutError("slow")
            return {"bids": [], "asks": []}

        books = rs.fetch_books(["ok", "bad", "ok"], fetcher)
        self.assertEqual(set(books), {"ok", "bad"})
        self.assertIn("TimeoutError", books["bad"]["error"])
        self.assertEqual(rs.fetch_books([], fetcher), {})
        self.assertIn("non-object", rs.fetch_books(["x"], lambda token: [1])["x"]["error"])


class RoundTests(unittest.TestCase):
    def test_round_scores_the_biggest_pools_and_counts_skips(self):
        raws = [raw_market(condition_id="0xbig", rewards_config=[{"asset_address": "a", "rate_per_day": 900}]),
                raw_market(condition_id="0xsmall", rewards_config=[{"asset_address": "a", "rate_per_day": 10}]),
                raw_market(condition_id="0xnone", rewards_config=[])]
        state = rs.new_state()
        rs.run_round(state, markets_fetcher=lambda: raws, book_fetcher=lambda token: SYMMETRIC[token], max_markets=1, now=NOW)
        self.assertEqual(list(state["markets"]), ["0xbig"])
        self.assertEqual(state["skipped"], {"no_active_reward_pool": 1})
        self.assertEqual(state["last_round_markets"], 1)

    def test_unreadable_books_are_counted_not_raised(self):
        state = rs.new_state()

        def broken(token):
            raise OSError("no book")

        rs.run_round(state, markets_fetcher=lambda: [raw_market()], book_fetcher=broken, max_markets=5, now=NOW)
        self.assertEqual(state["skipped"], {"book_unavailable": 1})
        self.assertEqual(state["markets"], {})


class CliTests(unittest.TestCase):
    def test_sample_one_round_saves_state_and_report_prints(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reward.json"
            with mock.patch.object(rs, "fetch_reward_markets", return_value=[raw_market()]), \
                    mock.patch.object(rs, "fetch_book", side_effect=lambda token: SYMMETRIC[token]):
                self.assertEqual(rs.main(["sample", "--state", str(path), "--rounds", "1", "--interval", "5"]), 0)
            self.assertEqual(rs.load_state(path)["rounds"], 1)
            with mock.patch("builtins.print") as printed:
                self.assertEqual(rs.main(["report", "--state", str(path)]), 0)
            self.assertIn("Will it happen?", printed.call_args[0][0])

    def test_a_failing_round_is_recorded_and_the_loop_survives(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reward.json"
            with mock.patch.object(rs, "fetch_reward_markets", side_effect=OSError("down")):
                self.assertEqual(rs.main(["sample", "--state", str(path), "--rounds", "1", "--interval", "5"]), 0)
            state = rs.load_state(path)
            self.assertEqual((state["rounds"], state["rounds_failed"]), (0, 1))
            self.assertIn("OSError: down", state["last_error"])

    def test_argument_validation(self):
        with self.assertRaises(SystemExit):
            rs.main(["sample", "--state", "x", "--interval", "1"])
        with self.assertRaises(SystemExit):
            rs.main(["sample", "--state", "x", "--max-markets", "500"])


if __name__ == "__main__":
    unittest.main()
