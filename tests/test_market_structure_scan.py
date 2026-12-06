import json
import signal
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import market_structure_scan as scan

NOW = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)


def levels(rows):
    return [{"price": price, "size": size} for price, size in rows]


def book(bids, asks):
    """A book summary shaped like market_data.summarize_order_book output (top-5 ladders, best first)."""
    best_bid = bids[0][0] if bids else None
    best_ask = asks[0][0] if asks else None
    return {
        "best_bid": best_bid, "best_ask": best_ask, "bids_top5": levels(bids), "asks_top5": levels(asks),
        "bid_depth_usd_top5": sum(p * s for p, s in bids), "ask_depth_usd_top5": sum(p * s for p, s in asks),
        "crossed_book": bool(bids and asks and best_bid >= best_ask),
    }


def market(cid, yes, no, *, rate=0.05, outcomes=("Yes", "No"), fee_type="sports_fees_v3", **extra):
    row = {
        "conditionId": cid, "question": f"Q {cid}", "clobTokenIds": json.dumps([yes, no]),
        "outcomes": json.dumps(list(outcomes)), "feesEnabled": rate > 0, "feeType": fee_type,
        "enableOrderBook": True, "active": True, "closed": False,
    }
    if rate > 0:
        row["feeSchedule"] = {"exponent": 1, "rate": rate, "takerOnly": True, "rebateRate": 0.25}
    row.update(extra)
    return row


def event(eid, markets, *, volume=1000.0, neg_risk=False, augmented=None, title=None):
    row = {"id": eid, "title": title or f"Event {eid}", "markets": markets, "volume24hr": volume, "negRisk": neg_risk}
    if augmented is not None:
        row["negRiskAugmented"] = augmented
    return row


class FeeTests(unittest.TestCase):
    def test_taker_fee_matches_documented_formula_and_rounding(self):
        self.assertAlmostEqual(scan.taker_fee(100, 0.5, 0.05), 1.25)
        self.assertEqual(scan.taker_fee(100, 0.3, 0.05), scan.taker_fee(100, 0.7, 0.05))  # symmetric around 50 %
        self.assertEqual(scan.taker_fee(1, 0.123, 0.07), round(0.07 * 0.123 * 0.877, 5))
        self.assertEqual(scan.taker_fee(0.0001, 0.5, 0.05), 0.0)  # below the smallest charge it rounds to zero

    def test_degenerate_inputs_cost_nothing(self):
        for shares, price, rate in ((0, 0.5, 0.05), (-1, 0.5, 0.05), (10, 0.0, 0.05), (10, 1.0, 0.05), (10, 0.5, 0.0), (10, 0.5, -0.1)):
            self.assertEqual(scan.taker_fee(shares, price, rate), 0.0)
        self.assertEqual(scan.fee_per_share(0.5, 0.0), 0.0)

    def test_rate_comes_from_the_market_schedule_not_the_category_table(self):
        self.assertEqual(scan.fee_rate_for_market({"feeSchedule": {"exponent": 1, "rate": 0.01, "takerOnly": True}}),
                         (0.01, "gamma_schedule"))

    def test_unknown_or_unusual_fee_data_is_never_optimistic(self):
        self.assertEqual(scan.fee_rate_for_market({"feesEnabled": False}), (0.0, "gamma_fees_disabled"))
        self.assertEqual(scan.fee_rate_for_market({"feesEnabled": True}), (scan.ASSUMED_MAX_FEE_RATE, "assumed_max"))
        self.assertEqual(scan.fee_rate_for_market({}), (scan.ASSUMED_MAX_FEE_RATE, "assumed_max"))
        for schedule in ({"exponent": 2, "rate": 0.01}, {"exponent": 1, "rate": 0.01, "takerOnly": False}, {"rate": "x"}):
            rate, source = scan.fee_rate_for_market({"feeSchedule": schedule})
            self.assertEqual(source, "unverified_fee_model")
            self.assertGreaterEqual(rate, scan.ASSUMED_MAX_FEE_RATE)
        # A disabled flag cannot hide an explicit schedule that says otherwise.
        self.assertEqual(scan.fee_rate_for_market({"feesEnabled": False, "feeSchedule": {"exponent": 1, "rate": 0.05}})[1],
                         "gamma_schedule")


class WalkSetTests(unittest.TestCase):
    def test_touch_edge_and_size_of_a_cheap_complement(self):
        result = scan.walk_set([[(0.45, 10)], [(0.50, 20)]], [0, 0], side="buy")
        self.assertAlmostEqual(result["touch_gross"], 0.05)
        self.assertAlmostEqual(result["touch_net"], 0.05)
        self.assertAlmostEqual(result["sets"], 10)
        self.assertAlmostEqual(result["edge_usd"], 0.5)

    def test_walk_continues_through_levels_while_marginal_edge_is_positive(self):
        result = scan.walk_set([[(0.45, 10), (0.48, 10)], [(0.50, 30)]], [0, 0], side="buy")
        self.assertAlmostEqual(result["sets"], 20)
        self.assertAlmostEqual(result["edge_usd"], 10 * 0.05 + 10 * 0.02)
        self.assertEqual(result["levels_used"], 2)

    def test_walk_stops_at_the_level_that_is_no_longer_profitable(self):
        result = scan.walk_set([[(0.45, 10), (0.55, 10)], [(0.50, 30)]], [0, 0], side="buy")
        self.assertAlmostEqual(result["sets"], 10)

    def test_fee_turns_a_gross_gap_into_a_loss(self):
        result = scan.walk_set([[(0.49, 100)], [(0.50, 100)]], [0.07, 0.07], side="buy")
        self.assertAlmostEqual(result["touch_gross"], 0.01)
        self.assertLess(result["touch_net"], 0)
        self.assertEqual(result["sets"], 0.0)
        self.assertEqual(result["edge_usd"], 0.0)

    def test_fee_free_markets_keep_the_gross_edge(self):
        result = scan.walk_set([[(0.49, 100)], [(0.50, 100)]], [0.0, 0.0], side="buy")
        self.assertAlmostEqual(result["touch_net"], 0.01)
        self.assertAlmostEqual(result["edge_usd"], 1.0)

    def test_sell_side_uses_bids_and_the_one_dollar_cost_of_a_set(self):
        result = scan.walk_set([[(0.55, 10)], [(0.50, 10)]], [0, 0], side="sell")
        self.assertAlmostEqual(result["touch_gross"], 0.05)
        self.assertAlmostEqual(result["edge_usd"], 0.5)
        with_fee = scan.walk_set([[(0.55, 10)], [(0.50, 10)]], [0.05, 0.05], side="sell")
        self.assertAlmostEqual(with_fee["touch_net"], 0.05 - 0.05 * 0.55 * 0.45 - 0.05 * 0.25)

    def test_many_leg_set(self):
        result = scan.walk_set([[(0.30, 5)], [(0.30, 8)], [(0.30, 9)]], [0, 0, 0], side="buy")
        self.assertAlmostEqual(result["touch_gross"], 0.10)
        self.assertAlmostEqual(result["sets"], 5)

    def test_missing_liquidity_on_any_leg_is_incomplete(self):
        result = scan.walk_set([[(0.30, 5)], []], [0, 0], side="buy")
        self.assertFalse(result["complete"])
        self.assertIsNone(result["touch_net"])
        self.assertEqual(result["sets"], 0.0)

    def test_float_noise_is_not_an_edge(self):
        result = scan.walk_set([[(0.03, 10)], [(0.282, 10)], [(0.688, 10)]], [0, 0, 0], side="buy")  # sums to 1 - 1.1e-16 in floats
        self.assertEqual(result["sets"], 0.0)
        state = scan.new_state()
        scan.update_state(state, [{"kind": "complement_buy", "key": "m", "label": "m", "fee_type": "none", "legs": 2,
                                   "touch_gross": 1 - (0.03 + 0.282 + 0.688), "touch_net": 1 - (0.03 + 0.282 + 0.688), "touch_sets": 10,
                                   "sets": 0.0, "edge_usd": 0.0, "fee_sources": ["gamma_fees_disabled"]}], [], {},
                          now=NOW, interval_seconds=300, events_scanned=1, books_fetched=2)
        self.assertEqual(state["observations"]["complement_buy"]["gross_positive"], 0)
        self.assertEqual(state["observations"]["complement_buy"]["net_positive"], 0)

    def test_bad_arguments(self):
        with self.assertRaises(ValueError):
            scan.walk_set([[(0.5, 1)]], [0], side="hold")
        with self.assertRaises(ValueError):
            scan.walk_set([[(0.5, 1)], [(0.5, 1)]], [0], side="buy")
        with self.assertRaises(ValueError):
            scan.walk_set([], [], side="buy")


class SelectTargetsTests(unittest.TestCase):
    def three_way(self, eid="E", **kw):
        return event(eid, [market("a", "ya", "na"), market("b", "yb", "nb"), market("c", "yc", "nc")], neg_risk=True, **kw)

    def test_orders_by_volume_and_respects_max_events(self):
        events = [event("low", [market("m1", "y1", "n1")], volume=1), event("high", [market("m2", "y2", "n2")], volume=9),
                  event("mid", [market("m3", "y3", "n3")], volume=5)]
        targets, _ = scan.select_targets(events, max_tokens=100, max_events=2)
        self.assertEqual([t["event_id"] for t in targets], ["high", "mid"])

    def test_event_volume_falls_back_to_the_sum_of_market_volumes(self):
        a = event("a", [market("m1", "y1", "n1", volume24hr=3), market("m2", "y2", "n2", volume24hr=4)])
        del a["volume24hr"]
        b = event("b", [market("m3", "y3", "n3")], volume=5)
        targets, _ = scan.select_targets([b, a], max_tokens=100, max_events=5)
        self.assertEqual([t["event_id"] for t in targets], ["a", "b"])

    def test_negrisk_event_with_all_markets_open_is_set_eligible(self):
        targets, skipped = scan.select_targets([self.three_way()], max_tokens=100, max_events=5)
        self.assertTrue(targets[0]["set_eligible"])
        self.assertTrue(targets[0]["complement"])
        self.assertEqual(sorted(scan.target_tokens(targets[0])), sorted(["ya", "na", "yb", "nb", "yc", "nc"]))
        self.assertEqual(sum(skipped.values()), 0)

    def test_augmented_negrisk_event_is_not_treated_as_exhaustive(self):
        targets, skipped = scan.select_targets([self.three_way(augmented=True)], max_tokens=100, max_events=5)
        self.assertFalse(targets[0]["set_eligible"])
        self.assertEqual(skipped["set_augmented_event"], 1)

    def test_a_closed_or_inactive_sibling_makes_the_set_incomplete(self):
        markets = [market("a", "ya", "na"), market("b", "yb", "nb"), market("c", "yc", "nc", closed=True)]
        targets, skipped = scan.select_targets([event("E", markets, neg_risk=True)], max_tokens=100, max_events=5)
        self.assertFalse(targets[0]["set_eligible"])
        self.assertEqual(skipped["set_incomplete_event"], 1)
        self.assertEqual(skipped["market_unusable"], 1)

    def test_a_market_with_non_yes_no_outcomes_blocks_the_set_but_not_the_complement(self):
        markets = [market("a", "ya", "na"), market("b", "yb", "nb", outcomes=("Over", "Under"))]
        targets, _ = scan.select_targets([event("E", markets, neg_risk=True)], max_tokens=100, max_events=5)
        self.assertFalse(targets[0]["set_eligible"])
        self.assertTrue(targets[0]["complement"])

    def test_unusable_markets_are_dropped(self):
        bad = [market("a", "ya", "na", enableOrderBook=False), market("b", "same", "same"),
               market("c", "yc", "nc", outcomes=("A", "B", "C")), market("d", "yd", "nd", active=False),
               market("e", "ye", "ne", acceptingOrders=False)]
        bad[2]["clobTokenIds"] = json.dumps(["x", "y", "z"])
        targets, skipped = scan.select_targets([event("E", bad)], max_tokens=100, max_events=5)
        self.assertEqual(targets, [])
        self.assertEqual(skipped["market_unusable"], 5)

    def test_token_budget_falls_back_to_yes_books_for_a_set(self):
        targets, skipped = scan.select_targets([self.three_way()], max_tokens=4, max_events=5)
        self.assertEqual(len(targets), 1)
        self.assertFalse(targets[0]["complement"])
        self.assertEqual(scan.target_tokens(targets[0]), ["ya", "yb", "yc"])
        self.assertEqual(skipped["token_budget"], 0)

    def test_event_that_cannot_fit_at_all_is_skipped_and_counted(self):
        targets, skipped = scan.select_targets([self.three_way()], max_tokens=2, max_events=5)
        self.assertEqual(targets, [])
        self.assertEqual(skipped["token_budget"], 1)

    def test_budget_is_shared_across_events(self):
        events = [event(f"e{i}", [market(f"m{i}", f"y{i}", f"n{i}")], volume=100 - i) for i in range(5)]
        targets, _ = scan.select_targets(events, max_tokens=6, max_events=10)
        self.assertEqual(len(targets), 3)

    def test_non_dict_rows_are_ignored(self):
        targets, _ = scan.select_targets(["x", None, event("E", ["bad", market("a", "ya", "na")])], max_tokens=10, max_events=5)
        self.assertEqual(len(targets), 1)


class AnalyzeTests(unittest.TestCase):
    def target(self, markets, **kw):
        targets, _ = scan.select_targets([event("E", markets, **kw)], max_tokens=100, max_events=5)
        return targets[0]

    def test_cheap_complement_is_found_on_the_buy_side_only(self):
        target = self.target([market("a", "ya", "na", rate=0)])
        books = {"ya": book([(0.38, 50)], [(0.40, 30)]), "na": book([(0.55, 50)], [(0.57, 20)])}
        observations, spreads, skipped = scan.analyze_target(target, books)
        by_kind = {o["kind"]: o for o in observations}
        self.assertAlmostEqual(by_kind["complement_buy"]["touch_net"], 0.03)
        self.assertAlmostEqual(by_kind["complement_buy"]["edge_usd"], 0.6)  # 20 sets at the touch
        self.assertLess(by_kind["complement_sell"]["touch_net"], 0)
        self.assertEqual(len(spreads), 1)
        self.assertAlmostEqual(spreads[0]["spread"], 0.02)
        self.assertEqual(dict(skipped), {})

    def test_fee_paying_market_needs_a_bigger_gap(self):
        target = self.target([market("a", "ya", "na", rate=0.07)])
        books = {"ya": book([(0.48, 50)], [(0.49, 30)]), "na": book([(0.49, 50)], [(0.50, 30)])}
        observations, _, _ = scan.analyze_target(target, books)
        buy = next(o for o in observations if o["kind"] == "complement_buy")
        self.assertAlmostEqual(buy["touch_gross"], 0.01)
        self.assertLess(buy["touch_net"], 0)
        self.assertEqual(buy["edge_usd"], 0.0)
        self.assertEqual(buy["fee_sources"], ["gamma_schedule"])

    def test_set_buy_across_a_negrisk_event(self):
        markets = [market("a", "ya", "na", rate=0), market("b", "yb", "nb", rate=0), market("c", "yc", "nc", rate=0)]
        target = self.target(markets, neg_risk=True)
        books = {}
        for yes, no, ask in (("ya", "na", 0.30), ("yb", "nb", 0.30), ("yc", "nc", 0.30)):
            books[yes] = book([(ask - 0.02, 10)], [(ask, 10)])
            books[no] = book([(0.68, 10)], [(0.72, 10)])
        observations, _, _ = scan.analyze_target(target, books)
        set_buy = next(o for o in observations if o["kind"] == "set_buy")
        self.assertEqual(set_buy["key"], "E")
        self.assertEqual(set_buy["legs"], 3)
        self.assertAlmostEqual(set_buy["touch_gross"], 0.10)
        self.assertAlmostEqual(set_buy["edge_usd"], 1.0)
        self.assertIn("set_sell", {o["kind"] for o in observations})

    def test_set_only_target_uses_just_the_yes_books(self):
        markets = [market("a", "ya", "na", rate=0), market("b", "yb", "nb", rate=0), market("c", "yc", "nc", rate=0)]
        targets, _ = scan.select_targets([event("E", markets, neg_risk=True)], max_tokens=3, max_events=5)
        books = {t: book([(0.28, 10)], [(0.30, 10)]) for t in ("ya", "yb", "yc")}
        observations, spreads, _ = scan.analyze_target(targets[0], books)
        self.assertEqual(sorted(o["kind"] for o in observations), ["set_buy", "set_sell"])
        self.assertEqual(spreads, [])

    def test_missing_error_and_crossed_books_are_skipped_not_guessed(self):
        target = self.target([market("a", "ya", "na", rate=0), market("b", "yb", "nb", rate=0)])
        books = {"ya": {"error": "HTTPError"}, "na": book([(0.5, 1)], [(0.6, 1)]),
                 "yb": book([(0.7, 5)], [(0.6, 5)]), "nb": book([(0.2, 1)], [(0.3, 1)])}  # yb is crossed
        observations, spreads, skipped = scan.analyze_target(target, books)
        self.assertEqual(observations, [])
        self.assertEqual(spreads, [])
        self.assertEqual(skipped["book_missing_or_unusable"], 2)

    def test_one_sided_book_gives_no_observation_for_the_empty_side(self):
        target = self.target([market("a", "ya", "na", rate=0)])
        books = {"ya": book([], [(0.40, 10)]), "na": book([], [(0.55, 10)])}
        observations, spreads, skipped = scan.analyze_target(target, books)
        self.assertEqual([o["kind"] for o in observations], ["complement_buy"])
        self.assertEqual(skipped["no_liquidity_on_a_leg"], 1)  # the sell side has no bids
        self.assertEqual(spreads, [])


def obs(kind="complement_buy", key="m", net=0.02, gross=0.02, edge=1.0, sources=("gamma_schedule",)):
    return {"kind": kind, "key": key, "label": f"label {key}", "fee_type": "t", "legs": 2, "touch_gross": gross,
            "touch_net": net, "touch_sets": 10.0, "sets": 10.0 if net > 0 else 0.0, "edge_usd": edge if net > 0 else 0.0,
            "fee_sources": list(sources)}


class StateTests(unittest.TestCase):
    def fold(self, state, observations, spreads=(), skipped=None, minutes=0):
        return scan.update_state(state, observations, list(spreads), skipped or {}, now=NOW + timedelta(minutes=minutes),
                                 interval_seconds=300, events_scanned=3, books_fetched=7)

    def test_streak_counts_consecutive_rounds_and_resets(self):
        state = scan.new_state()
        self.fold(state, [obs(net=0.02)], minutes=0)
        self.fold(state, [obs(net=0.02)], minutes=5)
        self.fold(state, [obs(net=0.02)], minutes=10)
        self.assertEqual(state["observations"]["complement_buy"]["max_streak_rounds"], 3)
        self.fold(state, [obs(net=-0.01)], minutes=15)
        self.assertEqual(state["streaks"], {})
        self.fold(state, [obs(net=0.02)], minutes=20)
        self.assertEqual(state["streaks"], {"complement_buy|m": 1})
        self.assertEqual(state["observations"]["complement_buy"]["max_streak_rounds"], 3)
        self.assertEqual(state["observations"]["complement_buy"]["net_positive"], 4)

    def test_a_subject_missing_from_a_round_breaks_its_streak(self):
        state = scan.new_state()
        self.fold(state, [obs(key="a"), obs(key="b")])
        self.fold(state, [obs(key="a")], minutes=5)
        self.assertEqual(state["streaks"], {"complement_buy|a": 2})

    def test_streaks_are_per_kind_and_key(self):
        state = scan.new_state()
        self.fold(state, [obs(kind="complement_buy"), obs(kind="set_buy")])
        self.fold(state, [obs(kind="complement_buy")], minutes=5)
        self.assertEqual(state["observations"]["set_buy"]["max_streak_rounds"], 1)
        self.assertEqual(state["observations"]["complement_buy"]["max_streak_rounds"], 2)

    def test_histogram_maxima_and_fee_free_counts(self):
        state = scan.new_state()
        self.fold(state, [obs(gross=-0.03, net=-0.05), obs(key="b", gross=0.004, net=-0.01),
                          obs(key="c", gross=0.02, net=0.02, sources=("gamma_fees_disabled",))])
        bucket = state["observations"]["complement_buy"]
        self.assertEqual(bucket["n"], 3)
        self.assertEqual(bucket["gross_hist"], {"<=-0.02": 1, "<=0.005": 1, ">0.01": 1})
        self.assertEqual(bucket["gross_positive"], 2)
        self.assertEqual(bucket["net_positive"], 1)
        self.assertAlmostEqual(bucket["touch_gross_max"], 0.02)
        self.assertAlmostEqual(bucket["touch_net_max"], 0.02)
        self.assertEqual(bucket["fee_free_n"], 1)

    def test_best_list_is_deduplicated_sorted_and_capped(self):
        state = scan.new_state()
        for index in range(30):
            self.fold(state, [obs(key=f"k{index}", net=0.01 + index / 1000, edge=float(index))], minutes=index)
        self.fold(state, [obs(key="k3", net=0.5, edge=99.0)], minutes=40)
        self.fold(state, [obs(key="k3", net=0.01, edge=0.5)], minutes=41)  # a worse later look must not replace the best
        best = state["best"]
        self.assertEqual(len(best), scan.BEST_KEEP)
        self.assertEqual(best[0]["key"], "k3")
        self.assertEqual(best[0]["edge_usd"], 99.0)
        self.assertEqual(len({row["key"] for row in best}), len(best))
        self.assertEqual([r["edge_usd"] for r in best], sorted((r["edge_usd"] for r in best), reverse=True))

    def test_closest_to_edge_is_kept_even_when_nothing_is_positive(self):
        state = scan.new_state()
        self.fold(state, [obs(key="far", net=-0.08, gross=-0.05), obs(key="near", net=-0.003, gross=0.001)])
        self.assertEqual(state["best"][0]["key"], "near")

    def test_spread_and_skip_aggregates(self):
        state = scan.new_state()
        rows = [{"fee_type": "sports", "spread": 0.01, "mid": 0.5, "fee_per_share_mid": 0.0125, "depth_usd": 100.0},
                {"fee_type": "sports", "spread": 0.03, "mid": 0.4, "fee_per_share_mid": 0.012, "depth_usd": 300.0}]
        self.fold(state, [], rows, {"token_budget": 2})
        self.fold(state, [], [], {"token_budget": 1, "no_liquidity_on_a_leg": 4}, minutes=5)
        self.assertEqual(state["spread"]["sports"]["books"], 2)
        self.assertEqual(state["spread"]["sports"]["hist"], {"<=0.01": 1, "<=0.05": 1})
        self.assertEqual(state["skipped"], {"token_budget": 3, "no_liquidity_on_a_leg": 4})
        self.assertEqual(state["rounds"], 2)
        self.assertEqual(state["first_sample_at"], NOW.isoformat())
        self.assertEqual(state["last_sample_at"], (NOW + timedelta(minutes=5)).isoformat())

    def test_save_and_load_round_trip_without_leftover_temp_files(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sub" / "state.json"
            state = scan.new_state()
            self.fold(state, [obs()])
            scan.save_state(path, state)
            self.assertEqual(scan.load_state(path), state)
            self.assertEqual([p.name for p in path.parent.iterdir()], ["state.json"])

    def test_corrupt_missing_or_foreign_state_starts_fresh(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            self.assertEqual(scan.load_state(path), scan.new_state())
            path.write_text("{not json", encoding="utf-8")
            self.assertEqual(scan.load_state(path), scan.new_state())
            path.write_text(json.dumps({"version": 999, "rounds": 5}), encoding="utf-8")
            self.assertEqual(scan.load_state(path), scan.new_state())
            path.write_text(json.dumps([1, 2]), encoding="utf-8")
            self.assertEqual(scan.load_state(path), scan.new_state())

    def test_failed_save_leaves_the_old_file_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            scan.save_state(path, {"version": scan.STATE_VERSION, "rounds": 1})
            with self.assertRaises(TypeError):
                scan.save_state(path, {"bad": object()})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["rounds"], 1)
            self.assertEqual([p.name for p in path.parent.iterdir()], ["state.json"])


class ReportTests(unittest.TestCase):
    def test_empty_state(self):
        digest = scan.summarize(scan.new_state())
        self.assertEqual(digest["status"], "no_samples")
        self.assertIn("no_samples", "\n".join(scan.render_report(digest)))

    def test_digest_and_rendering(self):
        state = scan.new_state()
        for minute in (0, 5):
            scan.update_state(state, [obs(net=0.02, edge=2.0), obs(kind="set_sell", key="e", net=-0.04, gross=-0.01)],
                              [{"fee_type": "sports", "spread": 0.02, "mid": 0.5, "fee_per_share_mid": 0.0125, "depth_usd": 50.0}],
                              {"token_budget": 1}, now=NOW + timedelta(minutes=minute), interval_seconds=300,
                              events_scanned=4, books_fetched=9)
        digest = scan.summarize(state)
        self.assertEqual(digest["status"], "ok")
        self.assertTrue(digest["net_positive_seen"])
        self.assertEqual(digest["kinds"]["complement_buy"]["max_streak_minutes"], 10.0)
        self.assertEqual(digest["spread_by_fee_type"]["sports"]["mean_spread"], 0.02)
        json.dumps(digest)
        text = "\n".join(scan.render_report(digest))
        for needle in ("complement_buy", "set_sell", "spread[sports]", "skipped: token_budget=2", "not an executable opportunity",
                       "No claim of edge"):
            self.assertIn(needle, text)

    def test_net_positive_flag_is_false_when_nothing_is_positive(self):
        state = scan.new_state()
        scan.update_state(state, [obs(net=-0.02, gross=0.0)], [], {}, now=NOW, interval_seconds=300, events_scanned=1, books_fetched=2)
        self.assertFalse(scan.summarize(state)["net_positive_seen"])


class RoundTests(unittest.TestCase):
    def events(self):
        return [
            event("bin", [market("m1", "y1", "n1", rate=0)], volume=10),
            event("set", [market("a", "ya", "na", rate=0), market("b", "yb", "nb", rate=0)], volume=5, neg_risk=True),
        ]

    def fetcher(self, token):
        table = {
            "y1": book([(0.38, 9)], [(0.40, 9)]), "n1": book([(0.56, 9)], [(0.58, 9)]),
            "ya": book([(0.40, 9)], [(0.45, 9)]), "yb": book([(0.50, 9)], [(0.52, 9)]),
            "na": book([(0.50, 9)], [(0.60, 9)]),
        }
        if token == "nb":
            raise RuntimeError("boom")
        return table[token]

    def test_one_round_end_to_end_isolates_a_failing_token(self):
        state = scan.new_state()
        scan.run_round(state, events_fetcher=self.events, book_fetcher=self.fetcher, max_tokens=100, max_events=10,
                       interval_seconds=300, now=NOW)
        self.assertEqual(state["rounds"], 1)
        self.assertGreaterEqual(state["last_round_seconds"], 0.0)
        self.assertEqual(state["events_scanned_last_round"], 2)
        self.assertEqual(state["books_fetched_last_round"], 6)
        obs_state = state["observations"]
        self.assertAlmostEqual(obs_state["complement_buy"]["touch_net_max"], 0.02)  # market m1: 1 - 0.40 - 0.58
        self.assertEqual(obs_state["complement_buy"]["net_positive"], 1)
        self.assertEqual(obs_state["set_buy"]["n"], 1)
        set_row = next(row for row in state["best"] if row["kind"] == "set_buy")
        self.assertAlmostEqual(set_row["touch_gross"], 0.03)  # 1 - (0.45 + 0.52)
        self.assertAlmostEqual(set_row["edge_usd"], 0.27)  # 9 sets
        self.assertEqual(state["skipped"].get("book_missing_or_unusable"), 1)  # market b lost its NO book

    def test_events_failure_propagates_to_the_caller(self):
        def broken():
            raise OSError("down")

        with self.assertRaises(OSError):
            scan.run_round(scan.new_state(), events_fetcher=broken, book_fetcher=self.fetcher, max_tokens=10, max_events=1,
                           interval_seconds=300)

    def test_fetch_books_never_raises_and_deduplicates(self):
        calls = []

        def fetcher(token):
            calls.append(token)
            if token == "bad":
                raise ValueError("x" * 500)
            return {"ok": True} if token != "weird" else ["not", "a", "dict"]

        books = scan.fetch_books(["a", "bad", "a", "weird"], fetcher)
        self.assertEqual(sorted(calls), ["a", "bad", "weird"])
        self.assertTrue(books["a"]["ok"])
        self.assertTrue(books["bad"]["error"].startswith("ValueError"))
        self.assertLess(len(books["bad"]["error"]), 200)
        self.assertEqual(books["weird"], {"error": "non-object book"})
        self.assertEqual(scan.fetch_books([], fetcher), {})


class FetchEventsRetryTests(unittest.TestCase):
    class Response:
        status = 200

        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return self.body

    def test_transient_errors_are_retried_then_succeed(self):
        from urllib.error import HTTPError

        outcomes = [HTTPError("u", 406, "Not Acceptable", {}, None), OSError("reset"), self.Response(b'[{"id": 1}, 5]')]
        calls = []
        limits = []

        def fake_urlopen(request, timeout):
            calls.append(request.get_header("Accept"))
            limits.append(int(request.full_url.split("limit=")[1].split("&")[0]))
            outcome = outcomes.pop(0)
            if isinstance(outcome, Exception):
                raise outcome
            return outcome

        with mock.patch.object(scan, "urlopen", fake_urlopen):
            self.assertEqual(scan.fetch_events(limit=100, pause=0), [{"id": 1}])
        self.assertEqual(calls, ["application/json"] * 3)
        self.assertEqual(limits, [100, 40, 25])  # a refused large page is retried smaller

    def test_gives_up_after_the_attempts_and_raises_the_last_error(self):
        def always_down(request, timeout):
            raise OSError("down")

        with mock.patch.object(scan, "urlopen", always_down):
            with self.assertRaises(OSError):
                scan.fetch_events(pause=0, attempts=2)

    def test_non_list_payload_is_an_error(self):
        with mock.patch.object(scan, "urlopen", lambda request, timeout: self.Response(b'{"a": 1}')):
            with self.assertRaises(ValueError):
                scan.fetch_events(pause=0, attempts=1)


class CliTests(unittest.TestCase):
    def run_main(self, argv, **patches):
        saved = {sig: signal.getsignal(sig) for sig in (signal.SIGTERM, signal.SIGINT)}
        try:
            with mock.patch.multiple(scan, **patches):
                return scan.main(argv)
        finally:
            for sig, handler in saved.items():
                signal.signal(sig, handler)

    def test_sample_one_round_saves_state(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "s.json"
            code = self.run_main(["sample", "--state", str(path), "--rounds", "1", "--interval", "5"],
                                 fetch_events=lambda **kw: [event("bin", [market("m1", "y1", "n1", rate=0)])],
                                 default_book_fetcher=lambda token: book([(0.38, 9)], [(0.40 if token == "y1" else 0.58, 9)]))
            self.assertEqual(code, 0)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["rounds"], 1)
            self.assertEqual(saved["observations"]["complement_buy"]["net_positive"], 1)

    def test_a_failing_round_is_counted_and_clears_streaks_without_failing_the_session(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "s.json"
            state = scan.new_state()
            state["streaks"] = {"complement_buy|m": 4}
            scan.save_state(path, state)

            def down(**kwargs):
                raise OSError("network down")

            code = self.run_main(["sample", "--state", str(path), "--rounds", "1", "--interval", "5"], fetch_events=down)
            self.assertEqual(code, 0)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["rounds_failed"], 1)
            self.assertEqual(saved["streaks"], {})
            self.assertEqual(saved["rounds"], 0)
            self.assertTrue(saved["last_error"].startswith("OSError: network down @ down:"))
            digest = scan.summarize(saved)
            self.assertEqual(digest["status"], "no_samples")
            self.assertIn("last_error: OSError: network down", "\n".join(scan.render_report(digest)))

    def test_cumulative_state_is_continued_across_invocations(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "s.json"
            patches = {"fetch_events": lambda **kw: [event("bin", [market("m1", "y1", "n1", rate=0)])],
                       "default_book_fetcher": lambda token: book([(0.38, 9)], [(0.40, 9)])}
            for _ in range(2):
                self.run_main(["sample", "--state", str(path), "--rounds", "1", "--interval", "5"], **patches)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["rounds"], 2)

    def test_argument_limits(self):
        for argv in (["sample", "--state", "x", "--interval", "1"], ["sample", "--state", "x", "--max-tokens", "1"],
                     ["sample", "--state", "x", "--max-events", "0"], ["sample", "--state", "x", "--max-tokens", "500"]):
            with self.assertRaises(SystemExit):
                scan.main(argv)

    def test_module_has_no_signing_or_order_code(self):
        source = Path(scan.__file__).read_text(encoding="utf-8").lower()
        for forbidden in ("private_key", "post_order", "create_order", "place_order", "sign(", "api_secret", "authorization"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
