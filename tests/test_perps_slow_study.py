from __future__ import annotations

import random
import unittest
from pathlib import Path

import perps_slow_study as slow
from perps_structure_study import Series

HOUR = 3600.0


def series(instrument_id, marks, start_hour=0):
    s = Series(instrument_id, f"S{instrument_id}", "crypto")
    for k, mark in enumerate(marks):
        s.snapshot_ids.append(k)
        s.t.append((start_hour + k) * HOUR)
        s.mark.append(mark)
    return s


def path(returns_bps, start=100.0):
    marks = [start]
    for r in returns_bps:
        marks.append(marks[-1] * (1 + r / 1e4))
    return marks


def cell(series_list, *, h=1, construction="ts", direction=1, cost=0.0, funding=0.0, min_instruments=1):
    windows = slow.windows_by_instrument(series_list, h)
    return slow.portfolio_returns(windows, h, construction, direction, cost_bps=cost, long_funding_bps_per_h=funding,
                                  min_instruments=min_instruments)


class FrozenRuleTests(unittest.TestCase):
    def test_constants_match_the_registered_hypothesis(self):
        self.assertEqual((slow.HORIZONS_H, slow.COST_BPS, slow.DECISION_COST_BPS), ((1, 4, 12, 24, 72, 168), (9.0, 16.0), 16.0))
        self.assertEqual((slow.LONG_FUNDING_BPS_PER_H, slow.MIN_INSTRUMENTS, slow.MIN_WINDOWS), (0.125, 10, 20))
        self.assertEqual((slow.FLAG_T, slow.DISCOVERY_SHARE), (3.0, 0.6))
        registry = (Path(__file__).resolve().parents[1] / "research" / "hypotheses-registry-he.md").read_text(encoding="utf-8")
        row = next(line for line in registry.splitlines() if line.startswith("| H12 |"))
        for fact in ("1/4/12/24/72/168", "24 תאים", "16 bps", "0.125 bps", "t ≥ 3", "60%", "לפחות 10 חוזים", "לפחות 20 חלונות"):
            self.assertIn(fact, row)


class PortfolioTests(unittest.TestCase):
    def test_momentum_earns_a_steady_trend_and_the_mirror_loses_it(self):
        trend = [series(1, path([10.0] * 5))]
        self.assertEqual([round(v, 6) for v in cell(trend).values()], [10.0] * 4)
        self.assertEqual([round(v, 6) for v in cell(trend, direction=-1).values()], [-10.0] * 4)

    def test_cost_is_paid_on_entry_and_on_each_direction_change_only(self):
        flips = [series(1, path([10, 10, 10, -10, -10, -10]))]
        paid = [round(net - gross, 6) for net, gross in zip(cell(flips, cost=16).values(), cell(flips).values())]
        self.assertEqual(paid, [-16.0, 0.0, 0.0, -16.0, 0.0])

    def test_a_missing_window_closes_the_position_so_reentry_pays_again(self):
        s = series(1, path([10.0] * 9))
        for column in (s.t, s.mark, s.snapshot_ids):
            del column[4]  # hour 4 is missing: windows that touch it do not exist
        net, gross = cell([s], cost=16), cell([s])
        self.assertEqual({k: round(net[k] - gross[k], 6) for k in net}, {1: -16.0, 2: -16.0 + 16.0, 6: -16.0, 7: 0.0, 8: 0.0})

    def test_only_longs_pay_the_funding_drag_for_the_whole_holding_time(self):
        up, down = [series(1, path([20.0] * 9))], [series(1, path([-20.0] * 9))]
        gap = lambda data: {round(b - a, 6) for a, b in zip(cell(data, h=2).values(), cell(data, h=2, funding=0.125).values())}
        self.assertEqual(gap(up), {-0.25})
        self.assertEqual(gap(down), {0.0})

    def test_cross_section_ignores_a_common_move_and_ts_does_not(self):
        common = [30, -50, 40, -20, 60, -10]
        relative = {1: 5, 2: 0, 3: -5}
        data = [series(i, path([c + r for c in common])) for i, r in relative.items()]
        self.assertEqual([round(v, 1) for v in cell(data, construction="xs").values()], [5.0] * 5)  # long the leader, short the laggard
        self.assertNotEqual({round(v, 0) for v in cell(data, construction="ts").values()}, {5.0})

    def test_windows_with_too_few_instruments_are_dropped(self):
        data = [series(1, path([10.0] * 6)), series(2, path([10.0] * 3))]
        self.assertEqual(len(cell(data, min_instruments=2)), 2)


class StudyTests(unittest.TestCase):
    def market(self, drift_bps, hours, noise=5.0, instruments=12):
        """Half the instruments drift up and half down, persistently: relative momentum works at every horizon."""
        rng = random.Random(7)
        return [series(i, path([(drift_bps if i % 2 else -drift_bps) + rng.gauss(0, noise) for _ in range(hours)]))
                for i in range(instruments)]

    def test_a_real_persistent_effect_is_a_candidate_and_its_mirror_is_not(self):
        digest = slow.study(self.market(3.0, 24 * 40))
        by = {(c["horizon_h"], c["construction"], c["direction"]): c for c in digest["cells"]}
        self.assertEqual(len(by), 24)
        self.assertEqual(by[(12, "xs", "momentum")]["verdict"], "candidate")
        self.assertEqual(by[(12, "xs", "contrarian")]["verdict"], "not_supported")
        self.assertEqual(by[(72, "xs", "momentum")]["verdict"], "insufficient")
        self.assertIn("12h xs momentum", " ".join(digest["candidates"]))

    def test_noise_without_an_effect_has_no_candidate(self):
        self.assertEqual(slow.study(self.market(0.0, 24 * 60, noise=60.0))["candidates"], [])

    def test_an_effect_that_dies_in_the_holdout_is_not_a_candidate(self):
        values = [50.0] * 60 + [-1.0] * 40
        self.assertEqual(slow.verdict(values), "not_supported")
        self.assertEqual(slow.verdict([50.0, 51.0] * 50), "candidate")
        self.assertEqual(slow.verdict([-1.0] * 60 + [50.0] * 40), "not_supported")
        self.assertEqual(slow.verdict([50.0, 51.0] * 9 + [50.0]), "insufficient")  # 19 windows
        self.assertEqual(slow.verdict([50.0, 51.0] * 10), "candidate")  # exactly 20
        self.assertEqual(slow.verdict([10.0, -9.0] * 50), "not_supported")

    def test_empty_input_and_render(self):
        self.assertEqual(slow.study([])["status"], "no_data")
        self.assertIn("no_data", "\n".join(slow.render(slow.study([]))))
        text = "\n".join(slow.render(slow.study(self.market(3.0, 24 * 40))))
        self.assertIn("12h xs momentum", text)
        self.assertIn("candidates: ", text)


if __name__ == "__main__":
    unittest.main()
