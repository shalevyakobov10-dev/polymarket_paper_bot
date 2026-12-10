import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlparse

import reward_quote_sim as sim
import reward_scan as rs

NOW = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
TODAY = date(2026, 12, 8)
WINDOW = dict(start=0, end=86_400)
PARAMS = dict(distance=0.02, size=100.0, alpha=0.0, requote_seconds=60.0, **WINDOW)


def raw_market(**overrides):
    market = {
        "condition_id": "0xc1", "question": "Will it happen?", "rewards_max_spread": 4.0, "rewards_min_size": 100,
        "rewards_config": [{"asset_address": "a", "rate_per_day": 100}],
        "tokens": [{"token_id": "A"}, {"token_id": "B"}], "one_day_price_change": 0.01,
    }
    market.update(overrides)
    return market


def side(bids, asks):
    return {"bids": [{"price": str(p), "size": str(s)} for p, s in bids], "asks": [{"price": str(p), "size": str(s)} for p, s in asks]}


BOOKS = {"A": side([(0.49, 200)], [(0.51, 200)]), "B": side([(0.49, 200)], [(0.51, 200)])}


def trade(ts, price, side_, size, asset="A", tx=None):
    return {"timestamp": ts, "price": price, "side": side_, "size": size, "asset": asset, "transactionHash": tx or f"0x{ts}{asset}{side_}"}


class ToEventsTests(unittest.TestCase):
    def test_second_token_is_flipped_to_the_yes_axis(self):
        events, skipped = sim.to_events([trade(10, 0.3, "BUY", 5, "B"), trade(20, 0.6, "SELL", 7, "A")], ["A", "B"])
        self.assertEqual(events[0][0], 10)
        self.assertAlmostEqual(events[0][1], 0.7)
        self.assertEqual((events[0][2], events[0][3]), ("SELL", 5.0))  # taker BUY of NO == taker SELL of YES
        self.assertEqual(events[1], (20.0, 0.6, "SELL", 7.0))
        self.assertEqual(sim.to_events([trade(10, 0.3, "SELL", 5, "B")], ["A", "B"])[0][0][2], "BUY")
        self.assertEqual(sum(skipped.values()), 0)

    def test_bad_duplicate_and_foreign_rows_are_counted(self):
        rows = [trade(10, 0.5, "BUY", 1), trade(10, 0.5, "BUY", 1), trade(11, 0.5, "BUY", 1, "Z"), trade(12, 1.0, "BUY", 1),
                trade(13, 0.5, "HOLD", 1), trade(14, 0.5, "BUY", 0), trade(0, 0.5, "BUY", 1), "junk", trade(15, 0.5, "BUY", 1, asset="")]
        events, skipped = sim.to_events(rows, ["A", "B"])
        self.assertEqual(len(events), 1)
        self.assertEqual(skipped, {"unknown_asset": 2, "bad_row": 5, "duplicate": 1})

    def test_v2_field_names_are_understood(self):
        rows = [v2_row(10, 0.3, "BUY", 5, token="B"), v2_row(20, 0.6, "SELL", 7, token="A")]
        events, skipped = sim.to_events(rows, ["A", "B"])
        self.assertEqual([(e[0], round(e[1], 2), e[2], e[3]) for e in events], [(10.0, 0.7, "SELL", 5.0), (20.0, 0.6, "SELL", 7.0)])
        self.assertEqual(sum(skipped.values()), 0)
        twice = [v2_row(10), dict(v2_row(10))]
        self.assertEqual(len(sim.to_events(twice, ["A", "B"])[0]), 1)  # same transaction_hash/token/price/size/time

    def test_different_transactions_are_not_duplicates(self):
        base = {"timestamp": 10, "price": 0.4, "side": "BUY", "size": 3.0, "token_id": "A"}
        for field in ("transaction_hash", "transactionHash"):
            with self.subTest(field=field):
                rows = [dict(base, **{field: "0x1"}), dict(base, **{field: "0x2"})]
                events, skipped = sim.to_events(rows, ["A", "B"])
                self.assertEqual((len(events), skipped["duplicate"]), (2, 0))

    def test_milliseconds_are_converted_and_events_sorted(self):
        events, _ = sim.to_events([trade(1_700_000_002_000, 0.5, "BUY", 1), trade(1_700_000_001, 0.5, "SELL", 1)], ["A", "B"])
        self.assertEqual([e[0] for e in events], [1_700_000_001.0, 1_700_000_002.0])


class SimulateTests(unittest.TestCase):
    TAPE = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 30.0), (2, 0.48, "SELL", 20.0), (3, 0.53, "BUY", 40.0)]

    def test_strict_fills_only_through_the_quote(self):
        run = sim.simulate(self.TAPE, mode="strict", **PARAMS)
        self.assertEqual((run["fills_bid"], run["fills_ask"], run["merged"]), (30.0, 40.0, 30.0))
        self.assertAlmostEqual(run["pnl_mark"], 1.4)  # 30 pairs earn 0.04 each, 10 NO shares bought at 0.48 are worth 0.50
        self.assertEqual(run["inventory_end"], 10.0)
        self.assertAlmostEqual(run["pnl_liquidated"], 1.4 - 0.01 * 10)

    def test_touch_also_fills_at_the_quote(self):
        run = sim.simulate(self.TAPE, mode="touch", **PARAMS)
        self.assertEqual((run["fills_bid"], run["fills_ask"], run["merged"]), (50.0, 40.0, 40.0))
        self.assertAlmostEqual(run["pnl_mark"], 1.8)
        self.assertEqual(run["inventory_end"], 10.0)

    def test_quotes_sit_on_the_tick_grid_away_from_the_middle(self):
        # reference 0.50, distance 0.025: the raw quotes 0.475 / 0.525 become 0.47 / 0.53, so the two modes can differ
        params = dict(PARAMS, distance=0.025)
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 10.0), (2, 0.53, "BUY", 10.0)]
        strict = sim.simulate(tape, mode="strict", tick=0.01, **params)
        touch = sim.simulate(tape, mode="touch", tick=0.01, **params)
        self.assertEqual((strict["fills_bid"], strict["fills_ask"]), (0.0, 0.0))
        self.assertEqual((touch["fills_bid"], touch["fills_ask"]), (10.0, 10.0))
        below = sim.simulate([(0, 0.50, "BUY", 1.0), (1, 0.46, "SELL", 10.0), (2, 0.54, "BUY", 10.0)], mode="strict", tick=0.01, **params)
        self.assertEqual((below["fills_bid"], below["fills_ask"]), (10.0, 10.0))
        self.assertAlmostEqual(below["pnl_mark"], 10 * (0.50 - 0.47) + 10 * (0.53 - 0.50) - 0.0, places=6)  # filled at the grid prices

    def test_a_window_ending_exactly_at_midnight_has_no_extra_day(self):
        base = 1_781_049_600  # a UTC midnight
        tape = [(base + 100, 0.50, "BUY", 1.0)]
        for end, days in ((base + 2 * 86_400, 2), (base + 2 * 86_400 - 1, 2), (base + 2 * 86_400 + 1, 3), (base + 86_400, 1)):
            with self.subTest(end=end):
                run = sim.simulate(tape, mode="strict", distance=0.02, size=100.0, start=base, end=end)
                self.assertEqual((run["days"], len(run["daily_pnl"])), (days, days))

    def test_without_a_grid_the_raw_quote_is_used(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 10.0)]
        run = sim.simulate(tape, mode="strict", distance=0.025, size=100.0, start=0, end=86_400, requote_seconds=60.0)
        self.assertEqual(run["fills_bid"], 10.0)  # raw bid 0.475: a trade at 0.47 goes through it (on the grid it only touches 0.47)

    def test_a_quote_fills_partially_and_never_beyond_its_size(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 30.0), (2, 0.47, "SELL", 90.0), (3, 0.47, "SELL", 90.0)]
        run = sim.simulate(tape, mode="strict", **PARAMS)
        self.assertEqual(run["fills_bid"], 100.0)

    def test_inventory_cap_stops_a_side_and_the_requote_refills_it(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 500.0), (100, 0.47, "SELL", 50.0)]
        capped = sim.simulate(tape, mode="strict", inventory_cap_multiple=1.0, **PARAMS)
        self.assertEqual(capped["fills_bid"], 100.0)  # at the cap after the first fill: the second fill is refused
        roomy = sim.simulate(tape, mode="strict", inventory_cap_multiple=2.0, **PARAMS)
        self.assertEqual(roomy["fills_bid"], 150.0)

    def test_quotes_are_stale_between_requotes(self):
        params = dict(PARAMS, alpha=1.0)
        early = [(0, 0.50, "BUY", 1.0), (10, 0.40, "SELL", 10.0), (30, 0.46, "SELL", 10.0)]
        late = [(0, 0.50, "BUY", 1.0), (10, 0.40, "SELL", 10.0), (100, 0.46, "SELL", 10.0)]
        self.assertEqual(sim.simulate(early, mode="strict", **params)["fills_bid"], 20.0)  # stale 0.48 bid still resting
        self.assertEqual(sim.simulate(late, mode="strict", **params)["fills_bid"], 10.0)   # re-centred at 0.40: bid 0.38

    def test_requote_resets_the_remaining_size(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 100.0), (70, 0.47, "SELL", 40.0)]
        self.assertEqual(sim.simulate(tape, mode="strict", inventory_cap_multiple=5.0, **PARAMS)["fills_bid"], 140.0)

    def test_quotes_outside_the_price_range_are_not_placed(self):
        tape = [(0, 0.01, "BUY", 1.0), (1, 0.001, "SELL", 50.0)]
        self.assertEqual(sim.simulate(tape, mode="touch", **PARAMS)["fills_bid"], 0.0)  # bid would be -0.01
        tape = [(0, 0.99, "BUY", 1.0), (1, 0.999, "BUY", 50.0)]
        self.assertEqual(sim.simulate(tape, mode="touch", **PARAMS)["fills_ask"], 0.0)  # ask would be 1.01

    def test_reference_price_follows_trades(self):
        tape = [(0, 0.50, "SELL", 1.0), (100, 0.60, "SELL", 1.0), (200, 0.50, "SELL", 5.0)]
        following = sim.simulate(tape, mode="strict", **dict(PARAMS, alpha=0.5))
        # ref 0.50 -> 0.55 after the 0.60 print; the third requote puts the bid at 0.53, so the 0.50 print fills 5 shares
        self.assertEqual(following["fills_bid"], 5.0)
        self.assertAlmostEqual(following["pnl_mark"], -5 * 0.53 + 5 * 0.525)  # marked at the new reference 0.525
        frozen = sim.simulate(tape, mode="strict", **dict(PARAMS, alpha=0.0))
        self.assertEqual(frozen["fills_bid"], 0.0)  # bid stays at 0.48

    def test_ask_boundary_strict_versus_touch(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.52, "BUY", 10.0)]
        self.assertEqual(sim.simulate(tape, mode="strict", **PARAMS)["fills_ask"], 0.0)  # prints at, not through, the ask
        self.assertEqual(sim.simulate(tape, mode="touch", **PARAMS)["fills_ask"], 10.0)

    def test_a_trade_on_the_wrong_side_never_fills(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.40, "BUY", 50.0), (2, 0.60, "SELL", 50.0)]
        for mode in ("strict", "touch"):
            run = sim.simulate(tape, mode=mode, **PARAMS)
            self.assertEqual((run["fills_bid"], run["fills_ask"]), (0.0, 0.0))

    def test_ask_side_inventory_cap(self):
        tape = [(0, 0.50, "SELL", 1.0), (1, 0.53, "BUY", 500.0), (100, 0.53, "BUY", 50.0)]
        capped = sim.simulate(tape, mode="strict", inventory_cap_multiple=1.0, **PARAMS)
        self.assertEqual(capped["fills_ask"], 100.0)
        self.assertEqual(sim.simulate(tape, mode="strict", inventory_cap_multiple=2.0, **PARAMS)["fills_ask"], 150.0)

    def test_no_quote_is_placed_within_a_tenth_of_a_cent_of_the_edges(self):
        low = [(0, 0.0205, "BUY", 1.0), (1, 0.0004, "SELL", 10.0)]
        self.assertEqual(sim.simulate(low, mode="strict", **PARAMS)["fills_bid"], 0.0)  # the bid would sit at 0.0005
        high = [(0, 0.9795, "SELL", 1.0), (1, 0.9996, "BUY", 10.0)]
        self.assertEqual(sim.simulate(high, mode="strict", **PARAMS)["fills_ask"], 0.0)  # the ask would sit at 0.9995

    def test_leftover_no_shares_are_marked_at_one_minus_the_reference(self):
        run = sim.simulate([(0, 0.60, "SELL", 1.0), (1, 0.63, "BUY", 10.0)], mode="strict", **PARAMS)
        # 10 NO shares bought at 1 - 0.62 = 0.38, worth 1 - 0.60 = 0.40 each
        self.assertEqual(run["fills_ask"], 10.0)
        self.assertAlmostEqual(run["pnl_mark"], 10 * (0.40 - 0.38))

    def test_daily_buckets_fill_forward_empty_days(self):
        tape = [(0, 0.50, "BUY", 1.0), (1, 0.47, "SELL", 30.0), (2 * 86_400 + 5, 0.50, "BUY", 1.0)]
        run = sim.simulate(tape, mode="strict", distance=0.02, size=100.0, alpha=0.0, start=0, end=4 * 86_400)
        self.assertEqual(run["days"], 4)
        self.assertEqual(len(run["daily_pnl"]), 4)
        self.assertAlmostEqual(run["daily_pnl"][0], 30 * (0.50 - 0.48))  # 30 YES bought at 0.48, marked at 0.50
        self.assertAlmostEqual(run["daily_pnl"][1], 0.0)
        self.assertAlmostEqual(run["daily_pnl"][3], 0.0)
        self.assertAlmostEqual(sum(run["daily_pnl"]), run["pnl_mark"])

    def test_empty_tape_and_bad_mode(self):
        run = sim.simulate([], mode="strict", **PARAMS)
        self.assertEqual((run["pnl_mark"], run["events"], run["days"]), (0.0, 0, 1))
        with self.assertRaises(ValueError):
            sim.simulate(self.TAPE, mode="hopeful", **PARAMS)


class StatsTests(unittest.TestCase):
    def test_day_stats(self):
        stats = sim.day_stats([1.0, 2.0, 3.0])
        self.assertAlmostEqual(stats["mean"], 2.0)
        self.assertAlmostEqual(stats["sd"], 1.0)
        self.assertAlmostEqual(stats["t"], 2.0 / (1.0 / 3 ** 0.5), places=2)
        self.assertEqual(stats["worst"], 1.0)
        self.assertEqual(sim.day_stats([5.0, 5.0, 5.0])["t"], None)
        two = sim.day_stats([1.0, -1.0])
        self.assertEqual((two["days"], two["sd"], two["t"], two["worst"]), (2, None, None, -1.0))
        self.assertEqual(sim.day_stats([])["days"], 0)


def v2_row(stamp, price=0.5, side_="BUY", size=1.0, token="A"):
    return {"timestamp": stamp, "price": price, "side": side_, "size": size, "token_id": token, "transaction_hash": f"0x{stamp}{token}",
            "condition_id": "0xc1"}


def v2_page(stamps, *, more=True, cursor="next"):
    return {"data": [v2_row(stamp) for stamp in stamps],
            "pagination": {"limit": 3, "offset": 0, "has_more": more, "next_cursor": cursor if more else None}}


class FeedGetter:
    """A fake Data API v2 feed: page 0 for the first request, page int(cursor) afterwards."""

    def __init__(self, pages, *, reject_limits_above=None, fail_on_request=None, error="HTTP Error 400: Bad Request"):
        self.pages, self.queries = pages, []
        self.reject_limits_above, self.fail_on_request, self.error = reject_limits_above, fail_on_request, error

    def __call__(self, url, *, timeout):
        query = {key: values[0] for key, values in parse_qs(urlparse(url).query).items()}
        self.queries.append(query)
        if self.fail_on_request is not None and len(self.queries) == self.fail_on_request:
            raise OSError(self.error)
        if self.reject_limits_above is not None and int(query.get("limit", 0)) > self.reject_limits_above:
            raise OSError(self.error)
        index = int(query["cursor"]) if "cursor" in query else 0
        return self.pages[index] if index < len(self.pages) else v2_page([], more=False)


class FetchTradesTests(unittest.TestCase):
    def test_pages_are_walked_back_until_one_is_older_than_the_window(self):
        feed = FeedGetter([v2_page([100, 99, 98], cursor="1"), v2_page([97, 96, 95], cursor="2"), v2_page([94, 93, 92], cursor="3")])
        rows, info = sim.fetch_trades("0xc1", 95, 101, getter=feed)
        self.assertEqual([row["timestamp"] for row in rows], [100, 99, 98, 97, 96, 95])
        self.assertEqual((info["requests"], info["pages"], info["truncated"], info["errors"], info["covered_from"]), (3, 3, False, 0, None))
        self.assertEqual(feed.queries[0], {"condition": "0xc1", "taker_only": "true", "limit": "1000"})
        self.assertEqual(feed.queries[1], {"condition": "0xc1", "taker_only": "true", "cursor": "1"})  # the cursor carries the page size

    def test_the_walk_stops_when_the_feed_has_no_more_pages(self):
        feed = FeedGetter([v2_page([100, 99], more=False)])
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=feed)
        self.assertEqual((len(rows), info["requests"], info["truncated"], info["covered_from"]), (2, 1, False, None))

    def test_a_missing_cursor_also_stops_the_walk(self):
        feed = FeedGetter([{"data": [v2_row(100)], "pagination": {"has_more": True, "next_cursor": None}}])
        self.assertEqual(sim.fetch_trades("0xc1", 0, 1_000, getter=feed)[1]["requests"], 1)

    def test_has_more_false_stops_even_when_a_cursor_is_present(self):
        feed = FeedGetter([{"data": [v2_row(100)], "pagination": {"has_more": False, "next_cursor": "1"}}, v2_page([90], more=False)])
        self.assertEqual(sim.fetch_trades("0xc1", 0, 1_000, getter=feed)[1]["requests"], 1)

    def test_an_empty_page_stops_the_walk_even_if_it_claims_more(self):
        feed = FeedGetter([{"data": [], "pagination": {"has_more": True, "next_cursor": "1"}}, v2_page([90], more=False)])
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=feed)
        self.assertEqual((rows, info["requests"], info["errors"]), ([], 1, 0))

    def test_only_the_first_page_has_to_be_ordered(self):
        feed = FeedGetter([v2_page([100, 99], cursor="1"), v2_page([90, 95], more=False)])
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=feed)
        self.assertEqual((len(rows), info["errors"]), (4, 0))

    def test_newer_rows_than_the_end_are_dropped(self):
        rows, _ = sim.fetch_trades("0xc1", 0, 150, getter=FeedGetter([v2_page([200, 150, 100], more=False)]))
        self.assertEqual([row["timestamp"] for row in rows], [100])

    def test_millisecond_timestamps_are_understood(self):
        page = {"data": [dict(v2_row(1_700_000_005_000)), dict(v2_row(1_700_000_001_000))], "pagination": {"has_more": False}}
        rows, _ = sim.fetch_trades("0xc1", 1_700_000_000, 1_700_000_100, getter=FeedGetter([page]))
        self.assertEqual(len(rows), 2)

    def test_the_request_budget_reports_how_far_back_it_got(self):
        pages = [v2_page([100 - 3 * k, 99 - 3 * k, 98 - 3 * k], cursor=str(k + 1)) for k in range(10)]
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=FeedGetter(pages), max_requests=2)
        self.assertEqual((info["requests"], info["truncated"], info["covered_from"], len(rows)), (2, True, 95, 6))

    def test_a_feed_that_is_not_newest_first_is_rejected(self):
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=FeedGetter([v2_page([90, 95, 100])]))
        self.assertEqual((rows, info["errors"], info["requests"]), ([], 1, 1))
        self.assertIn("not newest-first", info["last_error"])

    def test_a_rejected_page_size_falls_back_and_is_remembered(self):
        feed = FeedGetter([v2_page([100, 99, 98], cursor="1"), v2_page([97, 96], more=False)], reject_limits_above=500)
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=feed)
        self.assertEqual(len(rows), 5)
        self.assertEqual([q.get("limit") for q in feed.queries], ["1000", "500", None])
        self.assertEqual((info["errors"], info["limit_fallbacks"], info["limit"]), (0, 1, 500))
        self.assertIn("HTTP Error 400", info["last_error"])

    def test_every_page_size_rejected_is_one_error(self):
        feed = FeedGetter([], reject_limits_above=0)
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=feed)
        self.assertEqual((rows, info["errors"], info["requests"], info["limit"]), ([], 1, 3, 100))  # 1000 -> 500 -> 100, then give up

    def test_a_failure_mid_walk_keeps_the_rows_read_and_does_not_retry_smaller(self):
        feed = FeedGetter([v2_page([100, 99, 98], cursor="1"), v2_page([97])], fail_on_request=2, error="HTTP Error 503")
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=feed)
        self.assertEqual((len(rows), info["errors"], info["requests"], info["limit_fallbacks"]), (3, 1, 2, 0))
        self.assertIn("HTTP Error 503", info["last_error"])

    def test_a_gone_endpoint_is_reported(self):
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=FeedGetter([], reject_limits_above=0, error="HTTP Error 410: Gone"))
        self.assertIn("HTTP Error 410: Gone", info["last_error"])

    def test_malformed_answers_are_errors(self):
        for payload in ([{"timestamp": 1}], {"oops": 1}, {"data": "x"}, "text"):
            with self.subTest(payload=str(payload)[:20]):
                rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=lambda url, *, timeout, p=payload: p)
                self.assertEqual((rows, info["errors"]), ([], 1))
                self.assertIn("unexpected payload", info["last_error"])

    def test_an_empty_first_page_is_not_an_error(self):
        rows, info = sim.fetch_trades("0xc1", 0, 1_000, getter=FeedGetter([v2_page([], more=False)]))
        self.assertEqual((rows, info["errors"], info["last_error"]), ([], 0, None))


class TickTests(unittest.TestCase):
    def test_the_coarsest_grid_all_prices_sit_on_is_chosen(self):
        self.assertEqual(sim.infer_tick([]), 0.01)
        self.assertEqual(sim.infer_tick([(1, 0.57, "BUY", 1.0), (2, 0.43, "SELL", 1.0)]), 0.01)
        self.assertEqual(sim.infer_tick([(1, 0.57, "BUY", 1.0), (2, 0.505, "SELL", 1.0)]), 0.001)
        self.assertEqual(sim.infer_tick([(1, 0.5005, "BUY", 1.0)]), 0.0001)
        self.assertEqual(sim.infer_tick([(1, 0.50001, "BUY", 1.0)]), 0.0001)  # finest grid is the fallback

    def test_a_no_trade_price_is_rounded_back_onto_the_grid(self):
        events, _ = sim.to_events([{"timestamp": 10, "price": 0.43, "side": "BUY", "size": 1.0, "token_id": "B"}], ["A", "B"])
        self.assertEqual(events[0][1], 0.57)  # not 0.5700000000000001
        self.assertEqual(sim.infer_tick(events), 0.01)

    def test_grid_rounding_goes_away_from_the_middle(self):
        self.assertEqual(sim._grid(0.475, 0.01, up=False), 0.47)
        self.assertEqual(sim._grid(0.525, 0.01, up=True), 0.53)
        self.assertEqual(sim._grid(0.47, 0.01, up=False), 0.47)  # already on the grid (0.5 - 0.03 is 0.47 up to float noise)
        self.assertEqual(sim._grid(0.5 - 0.03, 0.01, up=False), 0.47)
        self.assertEqual(sim._grid(0.53, 0.01, up=True), 0.53)
        self.assertEqual(sim._grid(0.5 + 0.03, 0.01, up=True), 0.53)
        self.assertEqual(sim._grid(0.4749, 0.001, up=False), 0.474)
        self.assertEqual(sim._grid(0.475, 0.0, up=False), 0.475)


class EvaluateTests(unittest.TestCase):
    def setup_market(self):
        market = rs.parse_market(raw_market(), TODAY)
        record, _ = rs.estimate(market, BOOKS)
        return market, record

    def test_net_is_trading_plus_reward_for_both_modes(self):
        market, record = self.setup_market()
        rows = [trade(1000, 0.50, "BUY", 1), trade(1001, 0.47, "SELL", 30), trade(1002, 0.48, "SELL", 20), trade(1003, 0.53, "BUY", 40)]
        result = sim.evaluate_market(market, record, rows, start=0, end=86_400)
        reward = record["quotes"]["0.5"]
        self.assertEqual(result["events"], 4)
        for mode in ("strict", "touch"):  # one day in the window: the daily series is kept for pooling and equals the mean
            self.assertEqual(result[mode]["daily_pnl"], [result[mode]["trading_daily_mean_usd"]])
        self.assertEqual(result["size"], 100)
        self.assertAlmostEqual(result["distance"], 0.02)
        self.assertAlmostEqual(result["strict"]["fills_bid"], 30.0)
        self.assertAlmostEqual(result["touch"]["fills_bid"], 50.0)
        # the policy runs with the real EWMA (alpha 0.2), so only the structure is asserted here
        for mode in ("strict", "touch"):
            self.assertAlmostEqual(result[mode]["net_daily_usd"], result[mode]["trading_daily_mean_usd"] + reward["daily_usd"], places=3)
            self.assertAlmostEqual(result[mode]["net_daily_return"], result[mode]["net_daily_usd"] / reward["capital_usd"], places=5)
        self.assertEqual(result["reward_daily_usd"], reward["daily_usd"])

    def test_the_tick_is_inferred_and_reported(self):
        market, record = self.setup_market()
        result = sim.evaluate_market(market, record, [trade(1000, 0.50, "BUY", 1), trade(1001, 0.505, "SELL", 5)], start=0, end=86_400)
        self.assertEqual(result["tick"], 0.001)

    def test_a_distance_between_grid_points_makes_the_modes_differ(self):
        market, record = self.setup_market()  # max spread 0.04 -> distance 0.02 on a 0.01 grid: the quote is on the grid already
        market = dict(market, max_spread=0.05)  # distance 0.025: bid 0.47 (grid) instead of 0.475
        record = sim.reward_scan.estimate(market, BOOKS)[0] or record
        rows = [trade(1000, 0.50, "BUY", 1), trade(1001, 0.47, "SELL", 30)]
        result = sim.evaluate_market(market, record, rows, start=0, end=86_400)
        self.assertEqual((result["strict"]["fills_bid"], result["touch"]["fills_bid"]), (0.0, 30.0))

    def test_no_trades_leaves_only_the_reward(self):
        market, record = self.setup_market()
        result = sim.evaluate_market(market, record, [], start=0, end=2 * 86_400)
        self.assertEqual(result["events"], 0)
        self.assertEqual(result["strict"]["trading_daily_mean_usd"], 0.0)
        self.assertAlmostEqual(result["strict"]["net_daily_usd"], record["quotes"]["0.5"]["daily_usd"], places=3)


def fake_market_result(question, events, strict_net, touch_net, reward=5.0):
    block = lambda net: {"net_daily_usd": net, "trading_daily_mean_usd": net - reward, "net_daily_return": net / 100.0,
                         "worst_day_usd": -1.0, "inventory_end": 0.0}
    return {"question": question, "events": events, "size": 100.0, "reward_daily_usd": reward, "strict": block(strict_net), "touch": block(touch_net)}


def with_daily(market, strict, touch=None, capital=100.0):
    market = dict(market, capital_usd=capital)
    market["strict"] = dict(market["strict"], daily_pnl=strict)
    market["touch"] = dict(market["touch"], daily_pnl=touch if touch is not None else strict)
    return market


class PooledAndConcentrationTests(unittest.TestCase):
    def digest(self):
        a = with_daily(fake_market_result("Big pool", 500, 505.0, 505.0, reward=500.0), [1.0, 2.0, 3.0])
        b = with_daily(fake_market_result("B", 400, 6.0, 6.0, reward=5.0), [1.0, -1.0, 1.0])
        c = with_daily(fake_market_result("C", 300, 1.0, 1.0, reward=3.0), [0.0, 4.0], capital=50.0)  # one day shorter than the others
        return sim.summarize([a, b, c], days=7, fraction=0.5)["modes"]["strict"]

    def test_days_are_pooled_across_markets_aligned_on_the_most_recent_days(self):
        pooled = self.digest()["pooled_trading"]
        # last two days of every market: A [2, 3], B [-1, 1], C [0, 4] -> [1.0, 8.0]
        self.assertEqual((pooled["days"], pooled["mean"], pooled["worst"]), (2, 4.5, 1.0))
        self.assertEqual(self.digest()["total_capital_usd"], 250.0)

    def test_three_pooled_days_give_a_t_statistic_two_do_not(self):
        a = with_daily(fake_market_result("A", 500, 1.0, 1.0), [1.0, 2.0, 4.0])
        b = with_daily(fake_market_result("B", 500, 1.0, 1.0), [1.0, 0.0, 1.0])
        pooled = sim.summarize([a, b], days=3, fraction=0.5)["modes"]["strict"]["pooled_trading"]
        self.assertEqual((pooled["days"], pooled["mean"]), (3, 3.0))  # pooled [2, 2, 5]
        self.assertEqual(pooled["t"], 3.0)  # mean 3 / (sd sqrt(3) / sqrt(3))
        two = sim.summarize([with_daily(fake_market_result("A", 500, 1.0, 1.0), [1.0, 2.0]),
                             with_daily(fake_market_result("B", 500, 1.0, 1.0), [1.0, 0.0])], days=2, fraction=0.5)
        self.assertIsNone(two["modes"]["strict"]["pooled_trading"]["t"])

    def test_no_daily_series_means_no_pooled_result(self):
        digest = sim.summarize([fake_market_result("A", 500, 1.0, 1.0), fake_market_result("B", 500, 1.0, 1.0)], days=3, fraction=0.5)
        self.assertIsNone(digest["modes"]["strict"]["pooled_trading"])

    def test_the_biggest_reward_is_set_aside_and_its_share_reported(self):
        rest = self.digest()["without_top_reward"]
        self.assertEqual((rest["top_question"], rest["top_reward_daily_usd"], rest["markets"]), ("Big pool", 500.0, 2))
        self.assertAlmostEqual(rest["top_reward_share"], 500 / 508, places=3)
        self.assertAlmostEqual(rest["total_reward_daily_usd"], 8.0)
        self.assertAlmostEqual(rest["total_trading_daily_usd"], (6.0 - 5.0) + (1.0 - 3.0))  # trading = net - reward in the fake rows
        self.assertAlmostEqual(rest["total_net_daily_usd"], rest["total_trading_daily_usd"] + rest["total_reward_daily_usd"], places=3)

    def test_a_single_market_has_nothing_to_compare_with(self):
        digest = sim.summarize([fake_market_result("A", 500, 1.0, 1.0)], days=3, fraction=0.5)
        self.assertIsNone(digest["modes"]["strict"]["without_top_reward"])

    def test_the_report_shows_both_lines(self):
        text = "\n".join(sim.render_report(sim.summarize(
            [with_daily(fake_market_result("Big pool", 500, 505.0, 505.0, reward=500.0), [1.0, 2.0, 3.0]),
             with_daily(fake_market_result("B", 400, 6.0, 6.0, reward=5.0), [1.0, 1.0, 1.0])], days=7, fraction=0.5)))
        self.assertIn("trading alone, markets pooled per day", text)
        self.assertIn("without the biggest reward estimate (Big pool: 500.00 USD/day = 99% of all reward)", text)


class SummaryTests(unittest.TestCase):
    def test_aggregates_count_only_markets_with_enough_trades(self):
        markets = [fake_market_result("A", 500, 3.0, 4.0), fake_market_result("B", 400, -2.0, 1.0), fake_market_result("C", 10, 99.0, 99.0)]
        digest = sim.summarize(markets, days=7, fraction=0.5)
        self.assertEqual((digest["markets"], digest["markets_with_enough_trades"]), (3, 2))
        strict = digest["modes"]["strict"]
        self.assertEqual((strict["markets_net_positive"], strict["markets"]), (1, 2))
        self.assertAlmostEqual(strict["total_net_daily_usd"], 1.0)
        self.assertAlmostEqual(strict["total_reward_daily_usd"], 10.0)
        self.assertAlmostEqual(strict["total_trading_daily_usd"], -9.0)
        self.assertAlmostEqual(strict["median_net_daily_usd"], 0.5)
        self.assertEqual(digest["modes"]["touch"]["markets_net_positive"], 2)
        self.assertEqual([m["question"] for m in digest["top"]], ["C", "A", "B"])

    def test_fetch_diagnostics_are_totalled(self):
        a = dict(fake_market_result("A", 500, 3.0, 4.0), fetch={"requests": 7, "errors": 1, "truncated": True, "last_error": "OSError: x"})
        b = dict(fake_market_result("B", 0, 0.0, 0.0), fetch={"requests": 5, "errors": 5, "truncated": False, "last_error": "HTTPError: 403"})
        c = dict(fake_market_result("C", 80, 0.0, 0.0), fetch={"requests": 3, "errors": 0, "truncated": False, "last_error": None})
        fetch = sim.summarize([a, b, c], days=7, fraction=0.5)["fetch"]
        self.assertEqual(fetch, {"requests": 15, "errors": 6, "truncated_markets": 1, "markets_with_trades": 2, "last_error": "OSError: x"})
        text = "\n".join(sim.render_report(sim.summarize([a, b, c], days=7, fraction=0.5)))
        self.assertIn("trade fetch: requests=15 errors=6 truncated markets=1 markets with trades=2/3 last_error=OSError: x", text)
        clean = "\n".join(sim.render_report(sim.summarize([c], days=7, fraction=0.5)))
        self.assertIn("markets with trades=1/1", clean)
        self.assertNotIn("last_error", clean)

    def test_empty_and_render(self):
        digest = sim.summarize([], days=7, fraction=0.5)
        self.assertEqual(digest["status"], "no_markets")
        self.assertIn("no_markets", "\n".join(sim.render_report(digest)))
        text = "\n".join(sim.render_report(sim.summarize([fake_market_result("Q", 500, 3.0, 4.0)], days=7, fraction=0.5)))
        for needle in ("reward-quoting backtest", "strict:", "touch:", "net positive in 1/1", "Q |", "note:"):
            self.assertIn(needle, text)


class RunTests(unittest.TestCase):
    def tape(self):
        base = int(NOW.timestamp()) - 3 * 86_400
        rows = [v2_row(base + k * 600, 0.50 + (0.03 if k % 2 else -0.03), "BUY" if k % 2 else "SELL", 40.0) for k in range(200)]
        rows.append(v2_row(base - 10))  # older than the window: must be ignored
        return sorted(rows, key=lambda row: -row["timestamp"])

    @staticmethod
    def feed_for(rows, big="0xbig"):
        def getter(url, *, timeout):
            query = parse_qs(urlparse(url).query)
            data = rows if query["condition"][0] == big else []
            return {"data": data, "pagination": {"has_more": False, "next_cursor": None}}
        return getter

    def test_end_to_end_with_fakes(self):
        raws = [raw_market(condition_id="0xbig", rewards_config=[{"asset_address": "a", "rate_per_day": 500}]),
                raw_market(condition_id="0xsmall", rewards_config=[{"asset_address": "a", "rate_per_day": 50}]),
                raw_market(condition_id="0xnopool", rewards_config=[])]
        digest = sim.run(markets_limit=5, days=3, now=NOW, markets_fetcher=lambda: raws,
                         book_fetcher=lambda token: BOOKS[token], trades_getter=self.feed_for(self.tape()))
        self.assertEqual(digest["status"], "ok")
        self.assertEqual(digest["markets"], 2)  # the market without an active pool never reaches the simulation
        self.assertEqual(digest["top"][0]["condition_id"], "0xbig")
        self.assertEqual(digest["top"][0]["events"], 200)  # the older row is outside the 3-day window
        self.assertEqual(digest["top"][0]["window_days"], 3.0)
        self.assertEqual(digest["skipped"], {"no_reward_estimate": 0, "no_trades": 1})
        self.assertEqual(digest["fetch"]["markets_with_trades"], 1)
        self.assertEqual(digest["generated_at"], NOW.isoformat())

    def test_a_truncated_walk_shrinks_the_window_to_what_was_read(self):
        covered = int(NOW.timestamp()) - 86_400
        info = {"requests": 60, "pages": 60, "truncated": True, "errors": 0, "last_error": None, "limit_fallbacks": 0, "covered_from": covered}
        with mock.patch.object(sim, "fetch_trades", return_value=(self.tape(), info)):
            digest = sim.run(markets_limit=1, days=3, now=NOW, markets_fetcher=lambda: [raw_market()],
                             book_fetcher=lambda token: BOOKS[token])
        self.assertEqual(digest["top"][0]["window_days"], 1.0)
        self.assertEqual(digest["fetch"]["truncated_markets"], 1)

    def test_markets_without_a_reward_estimate_are_skipped(self):
        digest = sim.run(markets_limit=5, days=1, now=NOW, markets_fetcher=lambda: [raw_market()],
                         book_fetcher=lambda token: {"error": "x"}, trades_getter=self.feed_for([]))
        self.assertEqual(digest["status"], "no_markets")
        self.assertEqual(digest["skipped"]["no_reward_estimate"], 1)

    def test_market_limit_is_respected(self):
        raws = [raw_market(condition_id=f"0x{k}", rewards_config=[{"asset_address": "a", "rate_per_day": 100 + k}]) for k in range(6)]
        digest = sim.run(markets_limit=2, days=1, now=NOW, markets_fetcher=lambda: raws,
                         book_fetcher=lambda token: BOOKS[token], trades_getter=self.feed_for([]))
        self.assertEqual(digest["markets"], 2)
        self.assertEqual({m["condition_id"] for m in digest["top"]}, {"0x5", "0x4"})  # the two biggest pools


class CliTests(unittest.TestCase):
    def test_main_prints_and_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "sim.json"
            with mock.patch.object(sim, "run", return_value=sim.summarize([fake_market_result("Q", 500, 1.0, 2.0)], days=7, fraction=0.5)):
                with mock.patch("builtins.print") as printed:
                    self.assertEqual(sim.main(["--out", str(out), "--markets", "3", "--days", "5"]), 0)
            self.assertEqual(json.loads(out.read_text())["status"], "ok")
            self.assertIn("reward-quoting backtest", printed.call_args[0][0])

    def test_argument_validation(self):
        for argv in (["--markets", "0"], ["--days", "100"], ["--fraction", "0.9"]):
            with self.subTest(argv=argv):
                with self.assertRaises(SystemExit):
                    sim.main(argv)


if __name__ == "__main__":
    unittest.main()
