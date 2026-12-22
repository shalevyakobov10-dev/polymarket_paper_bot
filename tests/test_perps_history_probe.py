from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import perps_history_probe as probe
from perps_market_data import PerpsAPIError

NOW = 1_800_000_000_000  # ms
DAY = 86_400_000
HOUR = 3_600_000
STEP = {"1d": DAY, "1h": HOUR, "1m": 60_000}


def inst(symbol: str, category: str, instrument_id: int, **extra) -> dict:
    return {"instrument_id": instrument_id, "symbol": symbol, "category": category, "instrument_type": "perpetual",
            "settlement": None, **extra}


class StubProvider:
    """An API that keeps ``depth_days`` of history and returns the oldest (or newest) ``cap`` rows of a window."""

    def __init__(self, instruments, *, depth_days=100, cap=1000, newest_first=False, errors=(), trades=None):
        self.instruments, self.depth_days, self.cap = instruments, depth_days, cap
        self.newest_first, self.errors, self.trades = newest_first, set(errors), trades
        self.calls: list[tuple[str, dict | None]] = []

    def _get_json(self, path, params=None):
        self.calls.append((path, params))
        if path in self.errors:
            raise PerpsAPIError("Perps API returned HTTP 400")
        if path == "/v1/info/instruments":
            return self.instruments
        if path == "/v1/info/trades":
            return self.trades if self.trades is not None else {"data": [], "more": False}
        step = STEP[params["interval"]]
        start = max(params["start_timestamp"], NOW - self.depth_days * DAY)
        stamps = list(range(-(-start // step) * step, NOW + 1, step))
        more = len(stamps) > self.cap
        stamps = stamps[-self.cap:][::-1] if self.newest_first else stamps[:self.cap]
        if path == "/v1/info/klines":
            return {"data": [[s, "1", "2", "0.5", "1.5", "10", 3] for s in stamps], "more": more}
        assert path == "/v1/info/mark-history", path
        return {"data": [[s, "1.5"] for s in stamps], "more": more}


def trade(ts, price, side):
    return {"trade_id": ts, "instrument_id": 1, "side": side, "price": str(price), "quantity": "1", "timestamp": ts}


class PickTargetsTests(unittest.TestCase):
    def test_prefers_the_liquid_symbol_and_falls_back_to_the_first_of_a_category(self):
        raw = [inst("AAVE-USD", "crypto", 1), inst("BTC-USD", "crypto", 2), inst("AAPL-USD", "equity", 3),
               inst("NVDA-USD", "equity", 4), inst("ZZZ-USD", "pre_ipo", 6), inst("AAA-USD", "pre_ipo", 5)]
        self.assertEqual([row["symbol"] for row in probe.pick_targets(raw)], ["BTC-USD", "NVDA-USD", "AAA-USD"])

    def test_skips_settled_dated_and_malformed_rows(self):
        raw = [inst("OLD-USD", "crypto", 1, settlement={"price": "1"}), inst("FUT", "crypto", 2, instrument_type="future"),
               "x", inst("BAD", "crypto", True), inst("OK-USD", "crypto", 9)]
        self.assertEqual([row["instrument_id"] for row in probe.pick_targets(raw)], [9])
        self.assertEqual(probe.pick_targets({"not": "a list"}), [])


class SummarizeTests(unittest.TestCase):
    def test_array_rows_report_order_span_spacing_and_truncation(self):
        payload = {"data": [[NOW - 2 * HOUR, "1"], [NOW - HOUR, "1"], [NOW, "1"]], "more": True}
        digest = probe.summarize_rows(payload, now_ms=NOW)
        self.assertEqual((digest["rows"], digest["more"], digest["order"], digest["columns"]), (3, True, "asc", 2))
        self.assertEqual(digest["median_spacing_s"], 3600.0)
        self.assertEqual((digest["oldest_days_ago"], digest["newest_days_ago"]), (round(2 / 24, 2), 0.0))

    def test_descending_and_unsorted_rows_are_told_apart(self):
        rows = [[NOW, "1"], [NOW - HOUR, "1"], [NOW - 2 * HOUR, "1"]]
        self.assertEqual(probe.summarize_rows({"data": rows}, now_ms=NOW)["order"], "desc")
        self.assertEqual(probe.summarize_rows({"data": [rows[1], rows[0], rows[2]]}, now_ms=NOW)["order"], "mixed")

    def test_unexpected_shapes_are_described_not_raised(self):
        self.assertEqual(probe.summarize_rows([1, 2], now_ms=NOW), {"shape": "list"})
        self.assertEqual(probe.summarize_rows({"rows": []}, now_ms=NOW)["shape"], "object_without_data_list")
        empty = probe.summarize_rows({"data": [], "more": False}, now_ms=NOW)
        self.assertEqual((empty["rows"], empty["order"], empty["oldest_days_ago"]), (0, None, None))


class SideMeaningTests(unittest.TestCase):
    def test_long_on_upticks_means_the_side_is_the_taker(self):
        trades = [trade(1, 100, "long"), trade(2, 101, "long"), trade(3, 100, "short"), trade(4, 100, "short"), trade(5, 102, "long")]
        self.assertEqual(probe.tick_test(trades), {"price_changes": 3, "side_matches_tick": 3, "share": 1.0})

    def test_order_of_the_response_does_not_change_the_answer(self):
        trades = [trade(1, 100, "long"), trade(2, 101, "short"), trade(3, 100, "short")]
        self.assertEqual(probe.tick_test(trades), probe.tick_test(trades[::-1]))
        self.assertEqual(probe.tick_test(trades)["share"], 0.5)

    def test_no_price_change_or_bad_rows_give_no_share(self):
        self.assertEqual(probe.tick_test([trade(1, 100, "long"), trade(2, 100, "long"), {"price": None}, "x"]),
                         {"price_changes": 0, "side_matches_tick": 0, "share": None})


class ProbeTests(unittest.TestCase):
    def run_probe(self, provider):
        return probe.probe(provider, now_ms=NOW, sleep=lambda _s: None)

    def test_asks_every_series_for_every_target_from_far_in_the_past(self):
        provider = StubProvider([inst("BTC-USD", "crypto", 1)], trades={"data": [trade(NOW - 5, 100, "long"), trade(NOW, 101, "long")], "more": True})
        digest = self.run_probe(provider)
        series = digest["instruments"][0]["series"]
        self.assertEqual(series["klines_1d"]["oldest_days_ago"], 99.33)  # first UTC midnight inside the kept 100 days
        self.assertEqual((series["klines_1h"]["rows"], series["klines_1h"]["more"]), (1000, True))
        self.assertEqual(series["mark_1h"]["columns"], 2)
        self.assertEqual(series["trades_latest"]["tick_test"]["share"], 1.0)
        self.assertIn("trades_old", series)
        old = [params for path, params in provider.calls if path == "/v1/info/trades" and "end_timestamp" in params]
        self.assertEqual(old, [{"instrument_id": 1, "start_timestamp": NOW - 14 * DAY, "end_timestamp": NOW - 14 * DAY + HOUR}])

    def test_a_failing_endpoint_is_recorded_and_the_rest_still_runs(self):
        digest = self.run_probe(StubProvider([inst("BTC-USD", "crypto", 1)], errors={"/v1/info/mark-history"}))
        series = digest["instruments"][0]["series"]
        self.assertEqual(series["mark_1h"], {"error": "PerpsAPIError: Perps API returned HTTP 400"})
        self.assertGreater(series["klines_1d"]["rows"], 0)

    def test_an_instrument_endpoint_failure_is_reported_without_raising(self):
        digest = self.run_probe(StubProvider([], errors={"/v1/info/instruments"}))
        self.assertEqual(digest["error"], "instrument_endpoint:PerpsAPIError")

    def test_render_and_main_print_one_line_per_series_and_write_json(self):
        provider = StubProvider([inst("BTC-USD", "crypto", 1)], newest_first=True)
        text = probe.render(self.run_probe(provider))
        self.assertIn("BTC-USD [crypto] id=1", text)
        self.assertIn("klines_1h: rows=1000 more=True order=desc", text)
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(probe, "PerpsPublicMarketDataProvider", return_value=provider), \
                mock.patch.object(probe.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            out = Path(directory) / "probe.json"
            self.assertEqual(probe.main(["--out", str(out)]), 0)
            self.assertTrue(json.loads(out.read_text())["research_only"])


if __name__ == "__main__":
    unittest.main()
