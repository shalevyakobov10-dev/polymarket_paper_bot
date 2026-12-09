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


class FetchTradesTests(unittest.TestCase):
    @staticmethod
    def params(url):
        query = parse_qs(urlparse(url).query)
        return int(query["start"][0]), int(query["end"][0]), query

    def test_a_saturated_window_is_split_until_it_fits(self):
        calls = []

        def getter(url, *, timeout):
            lo, hi, _ = self.params(url)
            calls.append((lo, hi))
            return [{"id": f"{lo}-{k}"} for k in range(3 if hi - lo > 43_200 else 2)]

        rows, info = sim.fetch_trades("0xc1", 0, 86_400, getter=getter, limit=3)
        self.assertEqual(len(rows), 4)
        self.assertEqual(calls, [(0, 86_400), (0, 43_200), (43_200, 86_400)])
        self.assertEqual((info["requests"], info["truncated"], info["errors"]), (3, False, 0))

    def test_saturation_at_the_smallest_window_is_flagged_not_dropped(self):
        rows, info = sim.fetch_trades("0xc1", 0, 7_200, getter=lambda url, *, timeout: [{"a": 1}] * 3, limit=3, window=7_200, min_window=3_600)
        self.assertTrue(info["truncated"])
        self.assertEqual(len(rows), 6)  # two hourly halves, each kept although saturated

    def test_query_has_the_public_filters_and_day_windows(self):
        seen = []

        def getter(url, *, timeout):
            seen.append(self.params(url))
            return []

        sim.fetch_trades("0xabc", 0, 2 * 86_400 + 10, getter=getter)
        self.assertEqual([(lo, hi) for lo, hi, _ in seen], [(0, 86_400), (86_400, 172_800), (172_800, 172_810)])
        query = seen[0][2]
        self.assertEqual(query["market"], ["0xabc"])
        self.assertEqual(query["takerOnly"], ["true"])
        self.assertEqual(query["limit"], ["10000"])

    def test_a_rejected_page_size_falls_back_and_is_remembered(self):
        limits = []

        def picky(url, *, timeout):
            limit = int(parse_qs(urlparse(url).query)["limit"][0])
            limits.append(limit)
            if limit > 500:
                raise OSError("HTTP Error 400: Bad Request")
            return [{"id": limit}]

        rows, info = sim.fetch_trades("0xc1", 0, 3 * 86_400, getter=picky)
        self.assertEqual(len(rows), 3)
        self.assertEqual(limits, [10_000, 1_000, 500, 500, 500])  # the working size is kept for the later windows
        self.assertEqual((info["errors"], info["limit_fallbacks"], info["limit"]), (0, 2, 500))
        self.assertIn("HTTP Error 400", info["last_error"])

    def test_saturation_is_judged_against_the_page_size_that_works(self):
        def picky(url, *, timeout):
            query = parse_qs(urlparse(url).query)
            limit, lo, hi = int(query["limit"][0]), int(query["start"][0]), int(query["end"][0])
            if limit > 500:
                raise OSError("HTTP Error 400: Bad Request")
            return [{"id": f"{lo}-{k}"} for k in range(500 if hi - lo > 43_200 else 10)]  # a full 500-row page for the whole day

        rows, info = sim.fetch_trades("0xc1", 0, 86_400, getter=picky)
        self.assertEqual(len(rows), 20)  # the saturated 500-row day was split in two halves of 10 rows
        self.assertEqual((info["limit"], info["truncated"]), (500, False))

    def test_errors_and_the_request_budget(self):
        def failing(url, *, timeout):
            raise OSError("down")

        rows, info = sim.fetch_trades("0xc1", 0, 3 * 86_400, getter=failing)
        self.assertEqual((rows, info["errors"]), ([], 3))  # each window is only counted once, after the smallest page size also failed
        self.assertEqual(info["requests"], 3 + 3)  # the first window walks 10000 -> 1000 -> 500 -> 100, the others start at 100
        self.assertEqual(info["limit"], 100)
        self.assertIn("OSError: down", info["last_error"])
        rows, info = sim.fetch_trades("0xc1", 0, 5 * 86_400, getter=lambda url, *, timeout: [], max_requests=2)
        self.assertEqual((info["requests"], info["truncated"]), (2, True))
        rows, info = sim.fetch_trades("0xc1", 0, 86_400, getter=lambda url, *, timeout: {"error": "bad window"})
        self.assertEqual((rows, info["errors"]), ([], 1))
        self.assertIn("unexpected payload: {'error': 'bad window'}", info["last_error"])
        self.assertIsNone(sim.fetch_trades("0xc1", 0, 86_400, getter=lambda url, *, timeout: [])[1]["last_error"])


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
        self.assertEqual(result["size"], 100)
        self.assertAlmostEqual(result["distance"], 0.02)
        self.assertAlmostEqual(result["strict"]["fills_bid"], 30.0)
        self.assertAlmostEqual(result["touch"]["fills_bid"], 50.0)
        # the policy runs with the real EWMA (alpha 0.2), so only the structure is asserted here
        for mode in ("strict", "touch"):
            self.assertAlmostEqual(result[mode]["net_daily_usd"], result[mode]["trading_daily_mean_usd"] + reward["daily_usd"], places=3)
            self.assertAlmostEqual(result[mode]["net_daily_return"], result[mode]["net_daily_usd"] / reward["capital_usd"], places=5)
        self.assertEqual(result["reward_daily_usd"], reward["daily_usd"])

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
        rows = [trade(0, 0.50, "BUY", 1)]
        base = int(NOW.timestamp()) - 3 * 86_400
        rows = [trade(base + k * 600, 0.50 + (0.03 if k % 2 else -0.03), "BUY" if k % 2 else "SELL", 40, tx=f"0x{k}") for k in range(200)]
        return rows

    def test_end_to_end_with_fakes(self):
        rows = self.tape()
        raws = [raw_market(condition_id="0xbig", rewards_config=[{"asset_address": "a", "rate_per_day": 500}]),
                raw_market(condition_id="0xsmall", rewards_config=[{"asset_address": "a", "rate_per_day": 50}]),
                raw_market(condition_id="0xnopool", rewards_config=[])]
        seen, starts, ends = [], [], []

        def getter(url, *, timeout):
            query = parse_qs(urlparse(url).query)
            starts.append(int(query["start"][0]))
            ends.append(int(query["end"][0]))
            seen.append(query["market"][0])
            return rows if parse_qs(urlparse(url).query)["market"][0] == "0xbig" else []

        digest = sim.run(markets_limit=5, days=3, now=NOW, markets_fetcher=lambda: raws,
                         book_fetcher=lambda token: BOOKS[token], trades_getter=getter)
        self.assertEqual(digest["status"], "ok")
        self.assertEqual(digest["markets"], 2)  # the market without an active pool never reaches the simulation
        self.assertEqual(digest["top"][0]["condition_id"], "0xbig")
        self.assertEqual(digest["skipped"], {"no_reward_estimate": 0, "no_trades": 1})
        self.assertEqual(set(seen), {"0xbig", "0xsmall"})
        self.assertEqual(starts[0], int(NOW.timestamp()) - 3 * 86_400)  # the look-back is `days` full days
        self.assertEqual(ends[-1], int(NOW.timestamp()))
        self.assertEqual(digest["generated_at"], NOW.isoformat())

    def test_markets_without_a_reward_estimate_are_skipped(self):
        digest = sim.run(markets_limit=5, days=1, now=NOW, markets_fetcher=lambda: [raw_market()],
                         book_fetcher=lambda token: {"error": "x"}, trades_getter=lambda url, *, timeout: [])
        self.assertEqual(digest["status"], "no_markets")
        self.assertEqual(digest["skipped"]["no_reward_estimate"], 1)

    def test_market_limit_is_respected(self):
        raws = [raw_market(condition_id=f"0x{k}", rewards_config=[{"asset_address": "a", "rate_per_day": 100 + k}]) for k in range(6)]
        digest = sim.run(markets_limit=2, days=1, now=NOW, markets_fetcher=lambda: raws,
                         book_fetcher=lambda token: BOOKS[token], trades_getter=lambda url, *, timeout: [])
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
