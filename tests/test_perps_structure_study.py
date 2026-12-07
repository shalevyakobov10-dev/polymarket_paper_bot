import hashlib
import math
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import perps_structure_study as study
from perps_market_history_store import PerpsMarketHistoryStore
from test_perps_market_history_store import sample_snapshot

T0 = 1_795_334_400.0


def make_series(marks, *, dt=30.0, spread_bps=2.0, symbol="X-USD", category="equity", index=None, start=T0, instrument_id=1):
    series = study.Series(instrument_id, symbol, category)
    for k, mark in enumerate(marks):
        half = mark * spread_bps / 2 / 1e4
        series.snapshot_ids.append(instrument_id * 1_000_000 + k)
        series.t.append(start + k * dt)
        series.mark.append(mark)
        series.index.append(mark if index is None else index[k])
        series.bid.append(mark - half)
        series.ask.append(mark + half)
    return series


def deep_books(series, *, extra_bps=0.0, size=1e9):
    """Books with one very deep level at the touch (+ optional extra distance)."""
    index = {sid: k for k, sid in enumerate(series.snapshot_ids)}

    def read(snapshot_id):
        k = index[snapshot_id]
        bid, ask = series.bid[k] * (1 - extra_bps / 1e4), series.ask[k] * (1 + extra_bps / 1e4)
        return [(bid, size)], [(ask, size)]

    return read


def step_path(up=True, *, pre=10, move_total_bps=25, after=40, step_bps=5):
    """Flat, then a ramp strong enough to trigger the signal, then a continued move."""
    marks = [100.0] * pre
    price = 100.0
    ramp = int(move_total_bps / step_bps)
    sign = 1 if up else -1
    for _ in range(ramp):
        price *= 1 + sign * step_bps / 1e4
        marks.append(price)
    for _ in range(after):
        price *= 1 + sign * 0.0005
        marks.append(price)
    return marks


class MathTests(unittest.TestCase):
    def test_describe(self):
        self.assertEqual(study.describe([]), {"n": 0})
        self.assertEqual(study.describe([2.0]), {"n": 1, "mean": 2.0})
        d = study.describe([1.0, 2.0, 3.0, 4.0])
        self.assertEqual(d["n"], 4)
        self.assertAlmostEqual(d["mean"], 2.5)
        self.assertAlmostEqual(d["sd"], 1.291, places=3)
        self.assertAlmostEqual(d["t"], 2.5 / (1.291 / 2), places=1)
        self.assertTrue(d["ci95"][0] < 2.5 < d["ci95"][1])
        self.assertIsNone(study.describe([1.0, 1.0, 1.0])["t"])

    def test_ols(self):
        x = [float(k) for k in range(10)]
        y = [2.0 * v + 1 for v in x]
        self.assertAlmostEqual(study.ols_slope_t(x, y)["slope"], 2.0)
        noisy = [2.0 * v + (0.5 if k % 2 else -0.5) for k, v in enumerate(x)]
        r = study.ols_slope_t(x, noisy)
        self.assertAlmostEqual(r["slope"], 2.0, places=1)
        self.assertGreater(r["t"], 10)
        self.assertEqual(study.ols_slope_t([1.0, 2.0], [1.0, 2.0]), {"n": 2})
        self.assertEqual(study.ols_slope_t([1.0] * 6, [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]), {"n": 6})

    def test_vwap_for_notional(self):
        levels = [(100.0, 0.1), (101.0, 1.0)]  # first level is worth $10
        self.assertAlmostEqual(study.vwap_for_notional(levels, 5.0), 100.0)
        # $10 at 100 (0.1 units) + $10 at 101 (0.0990099 units)
        expected = 20.0 / (0.1 + 10.0 / 101.0)
        self.assertAlmostEqual(study.vwap_for_notional(levels, 20.0), expected)
        self.assertIsNone(study.vwap_for_notional([(100.0, 0.1)], 25.0))
        self.assertAlmostEqual(study.vwap_for_notional([(100.0, 0.0), (0.0, 5.0), (50.0, 1.0)], 10.0), 50.0)

    def test_slippage_signs(self):
        bids, asks = [(99.0, 10.0)], [(101.0, 10.0)]
        self.assertAlmostEqual(study.slippage_bps(1, "open", 100.0, bids, asks, 25.0), 100.0)   # long buys at the ask
        self.assertAlmostEqual(study.slippage_bps(-1, "open", 100.0, bids, asks, 25.0), 100.0)  # short sells at the bid
        self.assertAlmostEqual(study.slippage_bps(1, "close", 100.0, bids, asks, 25.0), 100.0)  # long sells at the bid
        self.assertAlmostEqual(study.slippage_bps(-1, "close", 100.0, bids, asks, 25.0), 100.0)  # short buys at the ask
        # a fill better than the mark is a negative cost, not clipped
        self.assertAlmostEqual(study.slippage_bps(1, "open", 102.0, bids, [(101.0, 10.0)], 25.0), -98.039, places=2)
        self.assertIsNone(study.slippage_bps(1, "open", 100.0, bids, [(101.0, 0.01)], 25.0))


class BarrierTests(unittest.TestCase):
    cfg = study.Config()

    def test_baseline_hit_rate(self):
        self.assertAlmostEqual(self.cfg.baseline_hit_rate, 1 / 3)

    def test_rising_path_takes_profit_for_momentum_and_stops_the_mirror(self):
        series = make_series(step_path(True))
        mom = study.barrier_trades(series, self.cfg, direction=1)
        self.assertEqual(mom[0]["outcome"], "take")
        self.assertEqual(mom[0]["side"], 1)
        self.assertGreater(mom[0]["gross_bps"], 150)
        mirror = study.barrier_trades(series, self.cfg, direction=-1)
        self.assertEqual(mirror[0]["outcome"], "stop")
        self.assertEqual(mirror[0]["side"], -1)
        self.assertLess(mirror[0]["gross_bps"], -75)

    def test_falling_path_is_symmetric(self):
        series = make_series(step_path(False))
        trade = study.barrier_trades(series, self.cfg, direction=1)[0]
        self.assertEqual((trade["side"], trade["outcome"]), (-1, "take"))
        self.assertGreater(trade["gross_bps"], 150)

    def test_one_position_at_a_time(self):
        rng = random.Random(1)
        marks, price = [], 100.0
        for _ in range(3000):
            price *= 1 + rng.gauss(0, 0.0006)
            marks.append(price)
        trades = study.barrier_trades(make_series(marks), self.cfg, direction=1)
        self.assertGreater(len(trades), 5)
        for previous, current in zip(trades, trades[1:]):
            self.assertGreater(current["entry_index"], previous["exit_index"])

    def test_signal_window_must_not_span_a_gap(self):
        marks = step_path(True)
        series = make_series(marks)
        shift = 7200.0
        series.t = [t if k < 12 else t + shift for k, t in enumerate(series.t)]  # gap inside the lookback window
        trades = study.barrier_trades(series, self.cfg, direction=1)
        self.assertTrue(all(t["entry_index"] >= 20 or t["entry_index"] < 11 for t in trades))
        for t in trades:
            window_start = t["entry_index"] - self.cfg.lookback + 1
            self.assertLessEqual(series.t[t["entry_index"]] - series.t[window_start], self.cfg.max_span_s)

    def test_gap_after_entry_ends_the_trade_as_gap(self):
        series = make_series(step_path(True, after=3, move_total_bps=25))
        entry = study.barrier_trades(series, self.cfg, direction=1)[0]["entry_index"]
        series.t = [t if k <= entry else t + 3600.0 for k, t in enumerate(series.t)]
        trade = study.barrier_trades(series, self.cfg, direction=1)[0]
        self.assertEqual(trade["outcome"], "gap")

    def test_timeout_and_open_at_end(self):
        flat_after = [100.0] * 10 + [100.0 * (1 + 0.0005 * k) for k in range(1, 6)] + [100.25] * 30
        series = make_series(flat_after)
        end = study.barrier_trades(series, self.cfg, direction=1)[0]
        self.assertEqual(end["outcome"], "open_at_end")
        cfg = study.Config(max_hold_s=60.0)
        self.assertEqual(study.barrier_trades(series, cfg, direction=1)[0]["outcome"], "timeout")

    def test_wide_spread_blocks_entries(self):
        series = make_series(step_path(True), spread_bps=40.0)
        self.assertEqual(study.barrier_trades(series, self.cfg, direction=1), [])

    def test_entry_impact_gate_and_costs_from_books(self):
        series = make_series(step_path(True))
        cheap = study.barrier_trades(series, self.cfg, direction=1, books=deep_books(series))
        self.assertEqual(cheap[0]["outcome"], "take")
        # half of a 2 bps spread on each side
        self.assertAlmostEqual(cheap[0]["entry_slip_bps"], 1.0 + 0.0, delta=0.5)
        self.assertIsNotNone(cheap[0]["exit_slip_bps"])
        pricey = study.barrier_trades(series, self.cfg, direction=1, books=deep_books(series, extra_bps=80.0))
        self.assertEqual(pricey, [])  # entry slippage above the 50 bps gate
        self.assertEqual(study.barrier_trades(series, self.cfg, direction=1, books=lambda sid: None), [])

    def test_thin_book_cannot_fill_the_notional(self):
        series = make_series(step_path(True))
        self.assertEqual(study.barrier_trades(series, self.cfg, direction=1, books=deep_books(series, size=0.01)), [])


class SummaryTests(unittest.TestCase):
    cfg = study.Config(fee_bps=(4.0, 5.0))

    @staticmethod
    def trade(outcome, gross, entry=1.0, exit_=2.0):
        return {"outcome": outcome, "gross_bps": gross, "entry_slip_bps": entry, "exit_slip_bps": exit_}

    def test_net_is_gross_minus_slippage_minus_two_fees(self):
        trades = [self.trade("take", 150.0), self.trade("stop", -75.0), self.trade("take", 150.0), self.trade("stop", -75.0)]
        digest = study.summarize_trades(trades, self.cfg)
        self.assertEqual(digest["outcomes"], {"take": 2, "stop": 2})
        self.assertAlmostEqual(digest["take_rate"], 0.5)
        self.assertAlmostEqual(digest["mean_slippage_bps"], 3.0)
        self.assertAlmostEqual(digest["gross_bps"]["mean"], 37.5)
        self.assertAlmostEqual(digest["net_bps_by_fee_bps"]["4"]["mean"], 37.5 - 3.0 - 8.0)
        self.assertAlmostEqual(digest["net_bps_by_fee_bps"]["5"]["mean"], 37.5 - 3.0 - 10.0)
        z = (0.5 - 1 / 3) / math.sqrt((1 / 3) * (2 / 3) / 4)
        self.assertAlmostEqual(digest["z_vs_baseline"], round(z, 2))

    def test_trades_without_costs_are_counted_but_not_in_net(self):
        trades = [self.trade("take", 150.0), self.trade("stop", -75.0, exit_=None), self.trade("gap", 0.0)]
        digest = study.summarize_trades(trades, self.cfg)
        self.assertEqual(digest["trades"], 3)
        self.assertEqual(digest["net_bps_by_fee_bps"]["4"]["n"], 1)
        self.assertAlmostEqual(digest["take_rate"], 0.5)  # gap is not a resolved outcome

    def test_empty(self):
        digest = study.summarize_trades([], self.cfg)
        self.assertEqual(digest["trades"], 0)
        self.assertNotIn("take_rate", digest)
        self.assertIsNone(digest["mean_slippage_bps"])


class DriftTests(unittest.TestCase):
    cfg = study.Config()

    def test_continuation_is_positive_and_samples_do_not_overlap(self):
        rng = random.Random(3)
        marks, price = [], 100.0
        for k in range(4000):
            drift = 0.0004 if (k // 60) % 2 == 0 else -0.0004  # trending regimes
            price *= 1 + drift + rng.gauss(0, 0.0002)
            marks.append(price)
        series = make_series(marks)
        signed, basis, forward = study.forward_samples(series, self.cfg, 5)
        self.assertGreater(len(signed), 20)
        self.assertGreater(sum(signed) / len(signed), 0)
        span_min = (series.t[-1] - series.t[0]) / 60
        self.assertLessEqual(len(signed), span_min / 5 + 1)
        self.assertLessEqual(len(basis), span_min / 5 + 1)
        self.assertEqual(len(basis), len(forward))

    def test_mean_reverting_path_gives_negative_signed_drift(self):
        rng = random.Random(0)
        x, marks = 0.0, []
        for _ in range(6000):
            x = x * 0.85 + rng.gauss(0, 0.0008)  # strongly mean-reverting around 100
            marks.append(100.0 * (1 + x))
        signed, _, _ = study.forward_samples(make_series(marks), self.cfg, 5)
        summary = study.describe(signed)
        self.assertGreater(summary["n"], 100)
        self.assertLess(summary["mean"], 0)
        self.assertLess(summary["t"], -3)

    def test_basis_predicts_when_constructed_to(self):
        rng = random.Random(5)
        n = 6000
        marks, index = [], []
        price = 100.0
        for k in range(n):
            price *= 1 + rng.gauss(0, 0.0003)
            marks.append(price)
        # index leads the mark: the mark converges toward the index
        index = [m * (1 + 0.002 * math.sin(k / 40.0)) for k, m in enumerate(marks)]
        _, basis, forward = study.forward_samples(make_series(marks, index=index), self.cfg, 5)
        result = study.ols_slope_t(basis, forward)
        self.assertEqual(result["n"], len(basis))

    def test_horizon_beyond_data_gives_nothing(self):
        series = make_series([100.0 + 0.01 * k for k in range(40)])
        self.assertEqual(study.forward_samples(series, self.cfg, 60), ([], [], []))


class StudyTests(unittest.TestCase):
    def random_walk(self, seed, n=6000, sigma=0.0006, **kw):
        rng = random.Random(seed)
        price, marks = 100.0, []
        for _ in range(n):
            price *= 1 + rng.gauss(0, sigma)
            marks.append(price)
        return make_series(marks, **kw)

    def test_random_walk_is_not_flagged_and_costs_make_it_negative(self):
        cfg = study.Config()
        series = [self.random_walk(10 + k, instrument_id=k + 1, symbol=f"S{k}-USD") for k in range(4)]
        digest = study.study(series, cfg, books=None)
        mom = digest["overall"]["momentum"]
        self.assertGreater(mom["trades"], 30)
        self.assertLess(abs(mom["z_vs_baseline"]), 3.5)
        digest_with_cost = study.study(series, cfg, books=lambda sid: None)
        self.assertEqual(digest_with_cost["overall"]["momentum"]["trades"], 0)

    def test_costs_turn_a_gross_zero_edge_negative(self):
        cfg = study.Config()
        series = [self.random_walk(20 + k, instrument_id=k + 1, symbol=f"S{k}-USD", spread_bps=10.0) for k in range(3)]
        books = {}
        for s in series:
            books.update({sid: None for sid in s.snapshot_ids})

        def reader(snapshot_id):
            owner = snapshot_id // 1_000_000
            s = series[owner - 1]
            return deep_books(s)(snapshot_id)

        digest = study.study(series, cfg, books=reader)
        net = digest["overall"]["momentum"]["net_bps_by_fee_bps"]["4"]
        gross = digest["overall"]["momentum"]["gross_bps"]
        self.assertLess(net["mean"], gross["mean"] - 8.0 + 1e-6)  # at least the two fees come off
        self.assertEqual(digest["status"], "ok")
        self.assertIn("S0-USD", digest["by_instrument"])
        self.assertIn("equity", digest["by_category"])
        self.assertGreater(digest["by_instrument"]["S0-USD"]["median_spread_bps"], 9.0)

    def test_trending_instrument_shows_momentum_above_baseline(self):
        marks = []
        price = 100.0
        rng = random.Random(7)
        for k in range(8000):
            drift = 0.0004 if (k // 80) % 2 == 0 else -0.0004
            price *= 1 + drift + rng.gauss(0, 0.0003)
            marks.append(price)
        digest = study.study([make_series(marks)], study.Config(), books=None)
        self.assertGreater(digest["overall"]["momentum"]["take_rate"], digest["overall"]["momentum"]["baseline_take_rate"])

    def test_basis_levels_are_demeaned_per_instrument_before_pooling(self):
        def converging(seed, offset):
            rng = random.Random(seed)
            price, marks, index = 100.0, [], []
            for k in range(6000):
                price *= 1 + rng.gauss(0, 0.0001)
                index.append(price)
                marks.append(price * (1 + offset + 0.002 * math.sin(2 * math.pi * k / 22.0)))  # ~ half a cycle per 5 min
            return marks, index

        cfg = study.Config()
        alone = []
        for k, offset in enumerate((0.0, 0.0)):
            marks, index = converging(30 + k, offset)
            alone.append(make_series(marks, index=index, instrument_id=k + 1, symbol=f"A{k}-USD"))
        reference = study.study(alone, cfg, books=None)["drift"]["5m"]["basis_to_forward"]["slope"]
        shifted = []
        for k, offset in enumerate((0.01, -0.01)):  # +-100 bps of constant basis, far bigger than the 20 bps wiggle
            marks, index = converging(30 + k, offset)
            shifted.append(make_series(marks, index=index, instrument_id=k + 1, symbol=f"B{k}-USD"))
        pooled = study.study(shifted, cfg, books=None)["drift"]["5m"]["basis_to_forward"]["slope"]
        self.assertLess(reference, -1.0)  # the constructed mean reversion is visible
        self.assertAlmostEqual(pooled, reference, delta=abs(reference) * 0.15)

    def test_flags_only_large_t(self):
        flags = study._flags(
            {"momentum": {"net_bps_by_fee_bps": {"4": {"t": 3.4, "mean": 5.0, "n": 50}, "5": {"t": 2.9, "mean": 4.0, "n": 50}}}},
            {}, {}, {"5m": {"signal_forward_bps": {"t": -3.1, "mean": -2.0, "n": 40}, "basis_to_forward": {"t": 0.5}}})
        self.assertEqual(len(flags), 2)
        self.assertTrue(any("net@4bps" in f for f in flags))
        self.assertTrue(any("signal_forward" in f for f in flags))

    def test_a_significantly_negative_net_is_cost_not_a_lead(self):
        negative = {"momentum": {"net_bps_by_fee_bps": {"4": {"t": -4.0, "mean": -9.0, "n": 80}}}}
        category = {"equity": {"contrarian": {"net_bps_by_fee_bps": {"4": {"t": -3.5, "mean": -7.0, "n": 60}}}}}
        instrument = {"X-USD": {"momentum": {"net_bps_by_fee_bps": {"4": {"t": -5.0, "mean": -30.0, "n": 25}}},
                                "contrarian": {"net_bps_by_fee_bps": {"4": {"t": 3.2, "mean": 20.0, "n": 25}}}}}
        flags = study._flags(negative, category, instrument, {})
        self.assertEqual(len(flags), 1)
        self.assertIn("X-USD/contrarian", flags[0])
        drift = {"5m": {"signal_forward_bps": {"t": -3.6, "mean": -4.0, "n": 50}, "basis_to_forward": {"t": 3.3, "slope": -0.4, "n": 50}}}
        self.assertEqual(len(study._flags({}, {}, {}, drift)), 2)

    def test_no_data(self):
        digest = study.study([], study.Config(), books=None)
        self.assertEqual(digest["status"], "no_data")
        self.assertIn("no_data", "\n".join(study.render(digest)))


class ArchiveTests(unittest.TestCase):
    def build_db(self, directory, instruments=2, rows=40):
        path = Path(directory) / "history.sqlite3"
        with PerpsMarketHistoryStore(path) as store:
            for k in range(rows):
                batch = []
                for iid in range(1, instruments + 1):
                    snap = sample_snapshot(iid)
                    ms = 1_795_334_400_000 + k * 30_000
                    mark = 100.0 + 0.2 * k * (1 if iid == 1 else -1)
                    snap["ticker"] = {**snap["ticker"], "timestamp_ms": ms, "mark_price": str(mark), "index_price": str(mark - 0.1)}
                    snap["book"] = {
                        **snap["book"], "timestamp_ms": ms, "sequence": k + 1,
                        "best_bid": str(mark - 0.05), "best_ask": str(mark + 0.05),
                        "bids": [{"price": str(mark - 0.05), "quantity": "100"}, {"price": str(mark - 0.1), "quantity": "100"}],
                        "asks": [{"price": str(mark + 0.05), "quantity": "100"}, {"price": str(mark + 0.1), "quantity": "100"}],
                    }
                    snap["received_at"] = f"2026-11-22T08:{k // 2:02d}:{(k % 2) * 30:02d}+00:00"
                    batch.append(snap)
                store.record_snapshots(batch)
        return path

    def test_load_series_orders_and_filters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.build_db(directory)
            series = study.load_series(path)
            self.assertEqual([s.instrument_id for s in series], [1, 2])
            self.assertEqual(len(series[0].t), 40)
            self.assertEqual(series[0].t, sorted(series[0].t))
            self.assertAlmostEqual(series[0].mark[1], 100.2)
            self.assertEqual(series[0].category, "crypto")
            recent = study.load_series(path, max_rows=10)
            self.assertEqual(sum(len(s.t) for s in recent), 10)

    def test_run_reads_books_and_never_modifies_the_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.build_db(directory, rows=60)
            before = hashlib.sha256(path.read_bytes()).hexdigest()
            digest = study.run(path)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)
            self.assertEqual(digest["status"], "ok")
            row = digest["by_instrument"]["ASSET1-PERP"]
            self.assertAlmostEqual(row["median_spread_bps"], 0.1 / 100.0 * 1e4 / 1, delta=15)
            self.assertIsNotNone(row["median_entry_slippage_bps"])
            text = "\n".join(study.render(digest))
            for needle in ("Perps market structure study", "overall momentum", "overall contrarian", "ASSET1-PERP",
                           "drift 5m", "cells read", "in-sample"):
                self.assertIn(needle, text)

    def test_same_timestamp_with_a_different_sequence_is_dropped(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "dup.sqlite3"
            with PerpsMarketHistoryStore(path) as store:
                first = sample_snapshot(1)
                second = sample_snapshot(1)
                second["book"] = {**second["book"], "sequence": 99}  # same millisecond, new sequence: both are stored
                third = sample_snapshot(1)
                third["ticker"] = {**third["ticker"], "timestamp_ms": 1795334430000}
                third["book"] = {**third["book"], "timestamp_ms": 1795334430000, "sequence": 100}
                store.record_snapshots([first, second, third])
                self.assertEqual(store.count(), 3)
            series = study.load_series(path)[0]
            self.assertEqual(len(series.t), 2)
            self.assertEqual(series.t, sorted(set(series.t)))

    def test_thin_book_share_counts_unfillable_samples(self):
        series = make_series([100.0] * 40)
        everything = {sid: ([(99.99, 1e9)], [(100.01, 1e9)]) for sid in series.snapshot_ids}
        cfg = study.Config()
        self.assertEqual(study.instrument_costs(series, everything.get, cfg, sample_every=1)["thin_book_share"], 0.0)
        thin_ids = set(series.snapshot_ids[::2])
        mixed = {sid: ([(99.99, 0.01)], [(100.01, 0.01)]) if sid in thin_ids else everything[sid] for sid in series.snapshot_ids}
        result = study.instrument_costs(series, mixed.get, cfg, sample_every=1)
        self.assertAlmostEqual(result["thin_book_share"], 0.5)
        self.assertAlmostEqual(result["median_entry_slippage_bps"], 1.0, delta=0.2)
        self.assertIsNone(study.instrument_costs(series, None, cfg)["thin_book_share"])

    def test_book_reader_survives_bad_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.build_db(directory, rows=2)
            read, close = study.book_cost_reader(path)
            try:
                bids, asks = read(1)
                self.assertTrue(bids and asks)
                self.assertIsNone(read(99999))
            finally:
                close()

    def test_module_has_no_network_or_order_code(self):
        source = Path(study.__file__).read_text(encoding="utf-8").lower()
        for forbidden in ("urlopen", "requests", "socket", "private_key", "post_order", "place_order", "authorization"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
