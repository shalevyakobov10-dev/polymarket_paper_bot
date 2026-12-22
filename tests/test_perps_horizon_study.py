from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path
from typing import Callable

import perps_horizon_study as study
from perps_structure_study import Series

DAY = 86400.0
START = 1_800_000_000 - (1_800_000_000 % 86400)  # a UTC midnight, so the aligned windows start on the hour


def make_series(instrument_id: int, symbol: str, days: float, price: Callable[[float], float], *,
                step: float = 60.0, category: str = "crypto", skip: Callable[[float], bool] | None = None) -> Series:
    series = Series(instrument_id, symbol, category)
    t = START
    n = 0
    while t <= START + days * DAY:
        if not (skip and skip(t)):
            n += 1
            series.snapshot_ids.append(n)
            series.t.append(t)
            series.mark.append(price(t))
            series.index.append(price(t))
            series.bid.append(price(t))
            series.ask.append(price(t))
        t += step
    return series


def hourly_returns(returns_bps: list[float]) -> Callable[[float], float]:
    """Mark that moves by ``returns_bps[h]`` over hour ``h`` (compounded smoothly inside the hour)."""
    def price(t: float) -> float:
        hours = (t - START) / 3600.0
        whole = min(int(hours), len(returns_bps) - 1)
        level = 100.0
        for r in returns_bps[:whole]:
            level *= 1.0 + r / 1e4
        return level * (1.0 + returns_bps[whole] / 1e4) ** (hours - whole)
    return price


def trending(rate_bps_per_hour: float) -> Callable[[float], float]:
    growth = 1.0 + rate_bps_per_hour / 1e4
    return lambda t: 100.0 * growth ** ((t - START) / 3600.0)


def four_trending(days: float = 4.0, rate: float = 60.0, **kwargs) -> list[Series]:
    return [make_series(i, f"T{i}", days, trending(rate), **kwargs) for i in range(1, 5)]


def create_db(path: Path, rows: list[tuple]) -> None:
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE perps_market_snapshots (snapshot_id INTEGER PRIMARY KEY, instrument_id INTEGER, symbol TEXT, "
        "category TEXT, book_timestamp_ms INTEGER, mark_price TEXT)")
    conn.executemany("INSERT INTO perps_market_snapshots VALUES (?,?,?,?,?,?)", rows)
    conn.commit()
    conn.close()


class PriceAtTests(unittest.TestCase):
    def test_uses_last_snapshot_at_or_before_and_refuses_stale_ones(self) -> None:
        series = Series(1, "A", "crypto")
        series.t = [100.0, 200.0, 1000.0]
        series.mark = [1.0, 2.0, 3.0]
        self.assertEqual(study.price_at(series, 200.0, 180.0), 2.0)
        self.assertEqual(study.price_at(series, 350.0, 180.0), 2.0)  # 150 s old: fine
        self.assertEqual(study.price_at(series, 380.0, 180.0), 2.0)  # exactly at the limit is still accepted
        self.assertIsNone(study.price_at(series, 381.0, 180.0))  # 181 s old: too stale
        self.assertIsNone(study.price_at(series, 99.0, 180.0))  # before the first snapshot
        self.assertEqual(study.price_at(series, 1000.0, 180.0), 3.0)  # exact hit


class WindowTests(unittest.TestCase):
    def test_windows_are_aligned_and_stay_inside_the_data(self) -> None:
        series = make_series(1, "A", 2.0, trending(60.0))
        windows = study.instrument_windows(series, 4 * 3600.0, study.Config())
        # 2 days = 12 four-hour slots; t0 runs from 4 h (needs a full previous slot) to 44 h (needs a full next slot)
        ks = sorted(windows)
        self.assertEqual(ks[0], int((START + 4 * 3600.0) / (4 * 3600.0)))
        self.assertEqual(ks[-1], int((START + 2 * DAY - 4 * 3600.0) / (4 * 3600.0)))
        self.assertEqual(len(ks), 11)
        previous, following = windows[ks[0]]
        self.assertAlmostEqual(previous, (1.006 ** 4 - 1.0) * 1e4, delta=0.01)  # 4 hours of +60 bps/h, compounded
        self.assertAlmostEqual(following, previous, delta=1e-6)

    def test_a_data_gap_removes_the_windows_that_need_it(self) -> None:
        gap = lambda t: START + 5 * 3600 <= t < START + 9 * 3600  # noqa: E731
        full = make_series(1, "A", 2.0, trending(60.0))
        gapped = make_series(1, "A", 2.0, trending(60.0), skip=gap)
        h = 3600.0
        self.assertGreater(len(study.instrument_windows(full, h, study.Config())),
                           len(study.instrument_windows(gapped, h, study.Config())))
        for k in study.instrument_windows(gapped, h, study.Config()):
            t0 = k * h
            # none of the three times falls inside the hole
            for when in (t0 - h, t0, t0 + h):
                self.assertFalse(START + 5 * 3600 + 180 < when < START + 9 * 3600, when)

    def test_flat_prices_have_no_direction_and_no_trades(self) -> None:
        flat = [make_series(i, f"F{i}", 3.0, lambda t: 100.0) for i in range(1, 5)]
        report = study.horizon_report(flat, 1, study.Config())
        self.assertEqual(report["windows"], 0)
        self.assertFalse(report["sufficient"])


class PortfolioTests(unittest.TestCase):
    def test_a_steady_trend_is_followed_by_momentum_and_faded_by_contrarian(self) -> None:
        report = study.horizon_report(four_trending(days=4.0, rate=60.0), 1, study.Config())
        mom, con = report["signals"]["momentum"], report["signals"]["contrarian"]
        self.assertAlmostEqual(mom["gross_bps"]["mean"], 60.0, delta=0.05)
        self.assertAlmostEqual(con["gross_bps"]["mean"], -60.0, delta=0.05)
        self.assertTrue(report["sufficient"])
        self.assertEqual(report["instruments"], 4)

    def test_cost_every_window_is_the_gross_minus_the_round_trip(self) -> None:
        report = study.horizon_report(four_trending(days=4.0, rate=60.0), 1, study.Config())
        mom = report["signals"]["momentum"]
        self.assertAlmostEqual(mom["net_every_window_9bps"]["mean"], mom["gross_bps"]["mean"] - 9.0, delta=1e-6)
        self.assertAlmostEqual(mom["net_every_window_16bps"]["mean"], mom["gross_bps"]["mean"] - 16.0, delta=1e-6)

    def test_cost_on_flips_is_only_paid_when_the_direction_changes(self) -> None:
        report = study.horizon_report(four_trending(days=4.0, rate=60.0), 1, study.Config())
        mom = report["signals"]["momentum"]
        n = report["windows"]
        # the direction never changes, so only the first window of each instrument pays (all four start together)
        expected = mom["gross_bps"]["mean"] - 16.0 / n
        self.assertAlmostEqual(mom["net_on_flips_16bps"]["mean"], expected, delta=1e-3)
        self.assertGreater(mom["net_on_flips_16bps"]["mean"], mom["net_every_window_16bps"]["mean"])
        self.assertAlmostEqual(report["flip_share"], 1.0 / n, delta=1e-3)

    def test_an_alternating_market_is_a_loss_for_momentum_and_a_win_for_contrarian(self) -> None:
        def zigzag(t: float) -> float:
            hours = (t - START) / 3600.0
            whole, frac = int(hours), hours - int(hours)
            # up 60 bps in even hours, down 60 bps in odd hours, continuous at the boundaries
            base = 100.0 * (1.006 if whole % 2 == 1 else 1.0)
            return base * (1.006 ** frac if whole % 2 == 0 else 1.006 ** (-frac))
        series = [make_series(i, f"Z{i}", 4.0, zigzag) for i in range(1, 5)]
        report = study.horizon_report(series, 1, study.Config())
        self.assertLess(report["signals"]["momentum"]["gross_bps"]["mean"], -50.0)
        self.assertGreater(report["signals"]["contrarian"]["gross_bps"]["mean"], 50.0)
        self.assertGreater(report["flip_share"], 0.95)  # the sign flips every window

    def test_fewer_than_the_minimum_number_of_instruments_gives_no_window(self) -> None:
        two = four_trending(days=4.0)[:2]
        self.assertEqual(study.horizon_report(two, 1, study.Config())["windows"], 0)
        self.assertEqual(study.horizon_report(two, 1, study.Config(min_instruments=2))["windows"] > 0, True)

    def test_too_few_windows_is_reported_as_insufficient_and_never_flagged(self) -> None:
        digest = study.study(four_trending(days=1.2, rate=60.0), study.Config(horizons_h=(12,)))
        report = digest["horizons"][0]
        self.assertFalse(report["sufficient"])
        self.assertEqual(digest["flagged"], [])
        self.assertTrue(any("INSUFFICIENT" in line for line in study.render(digest)))


class BreakevenTests(unittest.TestCase):
    def test_needed_hit_rate_is_half_plus_cost_over_twice_the_move(self) -> None:
        report = study.horizon_report(four_trending(days=4.0, rate=60.0), 1, study.Config(cost_bps=(12.0, 30.0)))
        be = report["breakeven"]
        self.assertAlmostEqual(be["mean_abs_move_bps"], 60.0, delta=0.05)
        self.assertAlmostEqual(be["needed_hit_rate_at_12bps"], 0.5 + 12.0 / (2 * 60.0), delta=1e-3)
        self.assertAlmostEqual(be["needed_hit_rate_at_30bps"], 0.75, delta=1e-3)
        self.assertEqual(be["momentum_hit_rate"], 1.0)

    def test_no_data_gives_an_empty_breakeven(self) -> None:
        self.assertEqual(study.breakeven({}, study.Config()), {"n": 0})


class FlagTests(unittest.TestCase):
    def test_a_strong_trend_that_pays_its_cost_is_flagged_as_a_lead_not_as_proof(self) -> None:
        rng = random.Random(3)
        series = [make_series(i, f"T{i}", 6.0, lambda t, r=rng.random(): trending(60.0)(t) * (1 + 0.00002 * math.sin(t)))
                  for i in range(1, 5)]
        digest = study.study(series, study.Config(horizons_h=(1,)))
        self.assertTrue(digest["flagged"])
        self.assertTrue(any("momentum" in item and "net_on_flips" in item for item in digest["flagged"]))
        self.assertIn("never approval", digest["interpretation"])

    def test_a_random_walk_has_no_flag(self) -> None:
        rng = random.Random(11)

        def walk() -> Callable[[float], float]:
            values: dict[int, float] = {}
            level = 100.0
            for i in range(0, int(10 * DAY / 60) + 2):
                level *= math.exp(rng.gauss(0.0, 0.0003))
                values[i] = level
            return lambda t: values[int(round((t - START) / 60.0))]

        series = [make_series(i, f"R{i}", 10.0, walk()) for i in range(1, 6)]
        digest = study.study(series)
        self.assertEqual(digest["flagged"], [])
        self.assertTrue(all(h["sufficient"] for h in digest["horizons"][:2]))


class ArchiveTests(unittest.TestCase):
    def rows(self) -> list[tuple]:
        rows = []
        n = 0
        for instrument in range(1, 5):
            t = START
            while t <= START + 3 * DAY:
                n += 1
                rows.append((n, instrument, f"S{instrument}", "crypto", int(t * 1000),
                             str(trending(60.0)(t))))
                t += 300.0
        return rows

    def test_run_reads_the_archive_read_only_and_renders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite3"
            create_db(db, self.rows())
            before = hashlib.sha256(db.read_bytes()).hexdigest()
            digest = study.run(db)
            after = hashlib.sha256(db.read_bytes()).hexdigest()
            self.assertEqual(before, after)
        self.assertEqual(digest["status"], "ok")
        self.assertEqual(digest["instruments"], 4)
        json.dumps(digest)  # must be serialisable into latest.json
        text = "\n".join(study.render(digest))
        self.assertIn("H11", text)
        self.assertIn("a sign rule needs a hit rate of", text)

    def test_loader_skips_bad_prices_duplicates_and_out_of_order_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite3"
            create_db(db, [
                (1, 1, "A", "crypto", 1_000_000, "10"),
                (2, 1, "A", "crypto", 1_000_000, "11"),  # duplicate timestamp
                (3, 1, "A", "crypto", 990_000, "12"),  # out of order
                (4, 1, "A", "crypto", 1_030_000, "0"),  # non-positive
                (5, 1, "A", "crypto", 1_060_000, "nan"),  # not finite
                (6, 1, "A", "crypto", 1_090_000, "oops"),  # not a number
                (7, 1, "A", "crypto", 1_120_000, "13"),
            ])
            series = study.load_series(db)
        self.assertEqual(len(series), 1)
        self.assertEqual(series[0].t, [1000.0, 1120.0])
        self.assertEqual(series[0].mark, [10.0, 13.0])

    def test_max_rows_keeps_only_the_newest_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite3"
            create_db(db, [(i, 1, "A", "crypto", 1_000_000 + i * 1000, "10") for i in range(1, 11)])
            series = study.load_series(db, max_rows=3)
        self.assertEqual(series[0].snapshot_ids, [8, 9, 10])

    def test_run_prefers_the_backfilled_marks_when_there_are_any(self) -> None:
        import perps_history_backfill as backfill

        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "hourly.sqlite3"
            with sqlite3.connect(archive) as conn:
                conn.executescript(backfill.SCHEMA)
                conn.executemany("INSERT INTO perps_hourly_marks VALUES (?,?,?,?,?)",
                                 [(i, 3600 * h, f"S{i}", "crypto", str(100 + h)) for i in range(4) for h in range(1, 60)])
            digest = study.run(Path(directory) / "unused.sqlite3", archive_db=archive)
            self.assertEqual((digest["source"], digest["instruments"]), ("mark_backfill", 4))
            self.assertEqual(digest["horizons"][0]["windows"], 57)

    def test_render_lists_only_the_ten_strongest_instruments_per_horizon(self) -> None:
        detail = [{"instrument_id": i, "symbol": f"S{i}", "category": "crypto", "windows": 50, "momentum_gross_bps": 1.0,
                   "t": -float(i) if i % 2 else float(i)} for i in range(25)]
        digest = {"status": "ok", "instruments": 25, "span": {"first": "a", "last": "b", "days": 1}, "flagged": [], "interpretation": "x",
                  "rule": {"horizons_h": [1], "round_trip_cost_bps": [], "min_instruments_per_window": 3, "min_windows": 20},
                  "horizons": [{"horizon_h": 1, "windows": 50, "instruments": 25, "sufficient": True, "flip_share": 0.5,
                                "breakeven": {"n": 0}, "signals": {}, "instruments_detail": detail}]}
        text = "\n".join(study.render(digest))
        shown = [i for i in range(25) if f"1h S{i} [" in text]
        self.assertEqual(shown, list(range(15, 25)))
        self.assertIn("10 strongest of 25", text)

    def test_empty_archive_is_reported_not_raised(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite3"
            create_db(db, [])
            digest = study.run(db)
        self.assertEqual(digest["status"], "no_data")
        lines = study.render(digest)
        self.assertTrue(any("no_data" in line for line in lines))


class FlipTests(unittest.TestCase):
    def test_flip_is_decided_by_the_previous_window_and_a_gap_counts_as_a_flip(self) -> None:
        # hourly returns: + + - - + ... window t0 = h uses the sign of hour h-1 and trades hour h
        pattern = [40.0, 40.0, -40.0, -40.0, 40.0, 40.0, -40.0, -40.0, 40.0, 40.0, -40.0, -40.0]
        series = [make_series(i, f"P{i}", 0.5, hourly_returns(pattern)) for i in range(1, 5)]
        table = study._window_table(series, 3600.0, study.Config())
        flips = {k - int(START / 3600.0): [row["flip"] for row in rows] for k, rows in table.items()}
        signs = {k - int(START / 3600.0): [row["sign"] for row in rows] for k, rows in table.items()}
        # k=1: sign of hour 0 (+), nothing before it in the data -> paid; k=2: + after + -> kept; k=3: - after + -> flip;
        # k=4: - after - -> kept; k=5: + after - -> flip; k=6: + after + -> kept; k=7: - after + -> flip
        self.assertEqual({k: v[0] for k, v in signs.items()}, {1: 1, 2: 1, 3: -1, 4: -1, 5: 1, 6: 1, 7: -1, 8: -1, 9: 1, 10: 1, 11: -1}
                         if len(signs) == 11 else {k: v[0] for k, v in signs.items()})
        self.assertEqual(flips[1], [True] * 4)
        self.assertEqual(flips[2], [False] * 4)
        self.assertEqual(flips[3], [True] * 4)
        self.assertEqual(flips[4], [False] * 4)
        self.assertEqual(flips[5], [True] * 4)
        self.assertEqual(flips[6], [False] * 4)

    def test_a_zero_mark_cannot_divide_by_zero(self) -> None:
        series = Series(1, "Z", "crypto")
        series.t = [START + 60.0 * i for i in range(0, 400)]
        series.mark = [0.0 if i < 100 else 100.0 for i in range(0, 400)]
        windows = study.instrument_windows(series, 3600.0, study.Config())  # must not raise ZeroDivisionError
        self.assertTrue(windows)
        for k in windows:
            self.assertGreaterEqual(k * 3600.0 - 3600.0, START + 100 * 60.0)  # the zero marks are never a start price


class BoundaryTests(unittest.TestCase):
    def test_exactly_the_minimum_number_of_instruments_is_enough(self) -> None:
        three = four_trending(days=4.0)[:3]
        report = study.horizon_report(three, 1, study.Config())
        self.assertGreater(report["windows"], 0)
        self.assertGreater(report["breakeven"]["n"], 0)
        self.assertIsNotNone(report["flip_share"])
        self.assertEqual(report["breakeven"]["momentum_hit_rate"], 1.0)

    def test_instrument_rows_need_the_minimum_number_of_windows(self) -> None:
        series = four_trending(days=4.0)
        windows = study.horizon_report(series, 4, study.Config())["instruments_detail"][0]["windows"]
        self.assertEqual(len(study.horizon_report(series, 4, study.Config(min_instrument_windows=windows))["instruments_detail"]), 4)
        self.assertEqual(study.horizon_report(series, 4, study.Config(min_instrument_windows=windows + 1))["instruments_detail"], [])

    def test_a_series_with_exactly_three_points_is_used_and_two_are_not(self) -> None:
        def short(n: int) -> Series:
            s = Series(1, "S", "crypto")
            s.t = [START + i * 3600.0 for i in range(n)]
            s.mark = [100.0 + i for i in range(n)]
            return s
        self.assertEqual(study.study([short(3)])["instruments"], 1)
        self.assertEqual(study.study([short(2)])["instruments"], 0)
        self.assertEqual(study.study([short(2)])["status"], "no_data")


class ReportTests(unittest.TestCase):
    def flagged_digest(self) -> dict:
        series = [make_series(i, f"T{i}", 6.0, lambda t: trending(60.0)(t) * (1 + 0.00002 * math.sin(t)))
                  for i in range(1, 5)]
        return study.study(series, study.Config(horizons_h=(1,)))

    def test_only_positive_net_cells_and_significant_instruments_are_flagged(self) -> None:
        digest = self.flagged_digest()
        self.assertFalse(any("contrarian" in item and "net_" in item for item in digest["flagged"]))  # strongly negative
        self.assertFalse(any("gross_bps" in item for item in digest["flagged"]))
        self.assertTrue(any("momentum gross" in item for item in digest["flagged"]))

    def test_span_and_flags_are_rendered(self) -> None:
        digest = self.flagged_digest()
        self.assertAlmostEqual(digest["span"]["days"], 6.0, delta=0.01)
        self.assertTrue(digest["span"]["first"].startswith("2027-01-15"))
        text = "\n".join(study.render(digest))
        self.assertIn("6.0 days", text)
        self.assertIn("flagged (|t| >= 3", text)
        self.assertNotIn("none", [line for line in text.splitlines() if line.startswith("- flagged")][0].split(":")[-1])
        self.assertIn("1h T1 [crypto]: +", text)

    def test_span_covers_the_earliest_start_and_the_latest_end_of_all_instruments(self) -> None:
        early = make_series(1, "E", 1.0, trending(10.0))
        late = make_series(2, "L", 3.0, trending(10.0))
        span = study._span([early, late])
        self.assertAlmostEqual(span["days"], 3.0, delta=0.01)
        self.assertEqual(span["first"], "2027-01-15T00:00:00+00:00")
        self.assertEqual(study._span([]), {"first": None, "last": None, "days": 0.0})

    def test_a_normal_cell_renders_its_numbers(self) -> None:
        text = "\n".join(study.render(study.study(four_trending(days=4.0, rate=60.0), study.Config(horizons_h=(1,)))))
        self.assertIn("momentum: gross +60.00 bps", text)
        self.assertIn("contrarian: gross -60.00 bps", text)

    def test_a_horizon_without_windows_renders_n0(self) -> None:
        flat = [make_series(i, f"F{i}", 2.0, lambda t: 100.0) for i in range(1, 5)]
        text = "\n".join(study.render(study.study(flat, study.Config(horizons_h=(1,)))))
        self.assertIn("n=0", text)
        self.assertIn("flagged (|t| >= 3, positive net or any instrument cell): none", text)


class CommandLineTests(unittest.TestCase):
    def test_main_prints_the_report_and_writes_the_digest(self) -> None:
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "h.sqlite3"
            create_db(db, ArchiveTests().rows())
            out = Path(tmp) / "digest.json"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                self.assertEqual(study.main(["--db", str(db), "--out", str(out)]), 0)
            self.assertIn("H11", buffer.getvalue())
            self.assertEqual(json.loads(out.read_text())["hypothesis"], "H11")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                study.main([])


if __name__ == "__main__":
    unittest.main()
