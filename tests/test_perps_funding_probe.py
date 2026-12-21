from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import perps_funding_probe as probe
from perps_market_data import PerpsAPIError

END = 1_800_000_000_000  # ms


def inst(symbol: str, category: str, instrument_id: int, **extra) -> dict:
    return {"instrument_id": instrument_id, "symbol": symbol, "category": category, "instrument_type": "perpetual",
            "settlement": None, **extra}


def funding_rows(start_ms: int, end_ms: int, period_s: int, cap: int | None = None):
    stamps = list(range(((start_ms // 1000) // period_s + 1) * period_s, end_ms // 1000 + 1, period_s))
    rows = [{"timestamp": stamp, "funding_rate": "0.0001"} for stamp in stamps]
    more = False
    if cap is not None and len(rows) > cap:
        rows, more = rows[:cap], True
    return {"data": rows, "more": more}


class StubProvider:
    """Hourly instruments page at ``cap`` rows; 8-hour instruments never do."""

    def __init__(self, instruments, periods=None, cap=100, funding_error_ids=(), instrument_error=None):
        self.instruments = instruments
        self.periods = periods or {}
        self.cap = cap
        self.funding_error_ids = set(funding_error_ids)
        self.instrument_error = instrument_error
        self.calls: list[tuple[str, dict | None]] = []

    def _get_json(self, path, params=None):
        self.calls.append((path, params))
        if path == "/v1/info/instruments":
            if self.instrument_error:
                raise self.instrument_error
            return self.instruments
        assert path == "/v1/info/funding", path
        instrument_id = params["instrument_id"]
        if instrument_id in self.funding_error_ids:
            raise PerpsAPIError("Perps API returned HTTP 400")
        period = self.periods.get(instrument_id, 3600)
        return funding_rows(params["start_timestamp"], params["end_timestamp"], period, self.cap)


class PickInstrumentsTests(unittest.TestCase):
    def test_first_by_symbol_per_category_sorted_by_category(self):
        raw = [inst("SOL-USD", "crypto", 3), inst("BTC-USD", "Crypto", 2), inst("NVDA-USD", "equity", 5), inst("GOLD-USD", "commodity", 7)]
        picked = probe.pick_instruments(raw)
        self.assertEqual([row["symbol"] for row in picked], ["GOLD-USD", "BTC-USD", "NVDA-USD"])
        self.assertEqual(picked[1], {"instrument_id": 2, "symbol": "BTC-USD", "category": "crypto"})

    def test_per_category_count_and_limit(self):
        raw = [inst(f"C{i}-USD", "crypto", i) for i in range(5)] + [inst("E-USD", "equity", 9)]
        self.assertEqual(len(probe.pick_instruments(raw, per_category=2)), 3)
        self.assertEqual(len(probe.pick_instruments(raw, per_category=3, limit=2)), 2)

    def test_invalid_rows_skipped(self):
        raw = [
            "junk",
            inst("SETTLED-USD", "crypto", 1, settlement={"price": "1"}),
            {"instrument_id": 2, "symbol": "SPOT", "category": "crypto", "instrument_type": "spot"},
            {"instrument_id": True, "symbol": "BOOL", "category": "crypto"},
            {"instrument_id": -1, "symbol": "NEG", "category": "crypto"},
            {"instrument_id": 3, "symbol": "", "category": "crypto"},
            {"id": 4, "symbol": "ALT-ID-USD", "category": "crypto"},
        ]
        self.assertEqual([row["symbol"] for row in probe.pick_instruments(raw)], ["ALT-ID-USD"])

    def test_id_zero_is_valid_and_non_integer_ids_are_not(self):
        raw = [inst("ZERO", "crypto", 0), {"instrument_id": 1.5, "symbol": "FLOAT", "category": "equity"},
               {"instrument_id": "7", "symbol": "STR", "category": "index"}]
        self.assertEqual([row["symbol"] for row in probe.pick_instruments(raw)], ["ZERO"])

    def test_missing_category_labelled_and_not_a_list(self):
        self.assertEqual(probe.pick_instruments([inst("A", "", 1)])[0]["category"], "missing")
        self.assertEqual(probe.pick_instruments({"a": 1}), [])


class SummarizePayloadTests(unittest.TestCase):
    def test_rows_more_spacing_and_bounds(self):
        payload = {"data": [{"timestamp": 1_800_000_000 + 3600 * i, "funding_rate": "1"} for i in range(4)], "more": False}
        summary = probe.summarize_payload(payload)
        self.assertEqual((summary["rows"], summary["more"], summary["median_spacing_s"]), (4, False, 3600.0))
        self.assertEqual(summary["first_timestamp_ms"], 1_800_000_000_000)
        self.assertEqual(summary["last_timestamp_ms"], 1_800_000_000_000 + 3 * 3_600_000)
        self.assertEqual(summary["row_keys"], ["funding_rate", "timestamp"])

    def test_millisecond_timestamps_and_unsorted_rows(self):
        payload = {"data": [{"timestamp": 1_800_000_000_000 + 28_800_000}, {"timestamp": 1_800_000_000_000}], "more": True}
        summary = probe.summarize_payload(payload)
        self.assertEqual(summary["median_spacing_s"], 28_800.0)
        self.assertIs(summary["more"], True)

    def test_timestamp_unit_boundaries(self):
        def first(value):
            return probe.summarize_payload({"data": [{"timestamp": value}]})["first_timestamp_ms"]

        self.assertEqual(first(1_000_000_000), 1_000_000_000_000)  # lowest seconds value
        self.assertEqual(first(9_999_999_999), 9_999_999_999_000)  # highest seconds value
        self.assertIsNone(first(10_000_000_000))  # ambiguous gap between the two units
        self.assertEqual(first(1_000_000_000_000), 1_000_000_000_000)  # lowest milliseconds value
        self.assertEqual(first(9_999_999_999_999), 9_999_999_999_999)  # highest milliseconds value
        self.assertIsNone(first(10_000_000_000_000))
        self.assertIsNone(first(999_999_999))

    def test_empty_and_unparseable_rows(self):
        empty = probe.summarize_payload({"data": [], "more": False})
        self.assertEqual((empty["rows"], empty["median_spacing_s"], empty["row_keys"]), (0, None, []))
        odd = probe.summarize_payload({"data": [{"timestamp": "x"}, {"timestamp": True}, "junk"]})
        self.assertEqual(odd["rows"], 3)
        self.assertIsNone(odd["first_timestamp_ms"])

    def test_unexpected_shapes(self):
        self.assertEqual(probe.summarize_payload([1]), {"shape": "list"})
        self.assertEqual(probe.summarize_payload({"data": {}, "x": 1})["shape"], "object_without_data_list")


class ProbeTests(unittest.TestCase):
    def provider(self, **kwargs):
        instruments = [inst("BTC-USD", "crypto", 1), inst("NVDA-USD", "equity", 2)]
        return StubProvider(instruments, periods={1: 3600, 2: 28800}, **kwargs)

    def run_probe(self, stub, **kwargs):
        sleeps: list[float] = []
        digest = probe.probe(stub, now_ms=END, sleep=sleeps.append, **kwargs)
        return digest, sleeps

    def test_hourly_instrument_truncates_long_window_but_eight_hourly_does_not(self):
        digest, _ = self.run_probe(self.provider(cap=100))
        by_symbol = {row["symbol"]: {w["hours"]: w for w in row["windows"]} for row in digest["instruments"]}
        self.assertFalse(by_symbol["BTC-USD"][24]["more"])
        self.assertEqual(by_symbol["BTC-USD"][24]["rows"], 24)
        self.assertTrue(by_symbol["BTC-USD"][336]["more"])
        self.assertEqual(by_symbol["BTC-USD"][336]["rows"], 100)
        self.assertEqual(by_symbol["NVDA-USD"][336]["rows"], 42)
        self.assertFalse(by_symbol["NVDA-USD"][336]["more"])
        self.assertEqual(digest["verdict"]["complete_by_window_hours"], {24: 2, 72: 2, 336: 1})
        self.assertEqual(digest["verdict"]["truncated_by_window_hours"], {24: 0, 72: 0, 336: 1})
        self.assertEqual(digest["verdict"]["errors_by_window_hours"], {24: 0, 72: 0, 336: 0})

    def test_requests_use_epoch_milliseconds_and_exact_window(self):
        stub = self.provider()
        self.run_probe(stub, windows_hours=(24,))
        funding_calls = [params for path, params in stub.calls if path == "/v1/info/funding"]
        self.assertEqual(len(funding_calls), 2)
        self.assertEqual(funding_calls[0]["end_timestamp"], END)
        self.assertEqual(funding_calls[0]["start_timestamp"], END - 24 * 3_600_000)

    def test_default_end_is_the_current_time_in_milliseconds(self):
        stub = self.provider()
        with mock.patch.object(probe.time, "time", return_value=1_800_000_000.0):
            probe.probe(stub, windows_hours=(24,), sleep=lambda _: None)
        funding_calls = [params for path, params in stub.calls if path == "/v1/info/funding"]
        self.assertEqual(funding_calls[0]["end_timestamp"], 1_800_000_000_000)

    def test_pauses_between_requests(self):
        _, sleeps = self.run_probe(self.provider(), windows_hours=(24, 72))
        self.assertEqual(sleeps, [probe.PAUSE_SECONDS] * 4)

    def test_http_error_is_recorded_per_request_with_short_message(self):
        digest, _ = self.run_probe(self.provider(funding_error_ids={1}), windows_hours=(24,))
        btc = next(row for row in digest["instruments"] if row["symbol"] == "BTC-USD")
        self.assertEqual(btc["windows"][0]["error"], "PerpsAPIError: Perps API returned HTTP 400")
        self.assertEqual(digest["verdict"]["errors_by_window_hours"], {24: 1})
        self.assertEqual(digest["verdict"]["complete_by_window_hours"], {24: 1})

    def test_message_is_truncated(self):
        class Boom(StubProvider):
            def _get_json(self, path, params=None):
                if path == "/v1/info/funding":
                    raise PerpsAPIError("x" * 500)
                return super()._get_json(path, params)

        digest, _ = self.run_probe(Boom([inst("A", "crypto", 1)]), windows_hours=(24,))
        self.assertLessEqual(len(digest["instruments"][0]["windows"][0]["error"]), len("PerpsAPIError: ") + 120)

    def test_instrument_endpoint_failure_is_reported_not_raised(self):
        digest, sleeps = self.run_probe(self.provider(instrument_error=OSError("down")))
        self.assertEqual(digest["error"], "instrument_endpoint:OSError")
        self.assertNotIn("instruments", digest)
        self.assertEqual(sleeps, [])

    def test_digest_is_research_only_and_serialisable(self):
        digest, _ = self.run_probe(self.provider())
        self.assertTrue(digest["research_only"])
        self.assertEqual(digest["execution"], "none")
        self.assertEqual(digest["windows_hours"], [24, 72, 336])
        json.dumps(digest)

    def test_only_two_public_paths_are_read(self):
        stub = self.provider()
        self.run_probe(stub)
        self.assertEqual({path for path, _ in stub.calls}, {"/v1/info/instruments", "/v1/info/funding"})


class VerdictTests(unittest.TestCase):
    def test_truncated_window_not_counted_complete(self):
        results = [{"windows": [{"hours": 24, "shape": "object", "more": True}, {"hours": 72, "shape": "object", "more": False}]}]
        verdict = probe.verdict(results)
        self.assertEqual(verdict["complete_by_window_hours"], {24: 0, 72: 1})
        self.assertEqual(verdict["truncated_by_window_hours"], {24: 1, 72: 0})

    def test_malformed_response_counts_as_neither(self):
        verdict = probe.verdict([{"windows": [{"hours": 24, "shape": "list"}]}])
        self.assertEqual(verdict["complete_by_window_hours"], {24: 0})
        self.assertEqual(verdict["truncated_by_window_hours"], {24: 0})
        self.assertEqual(verdict["errors_by_window_hours"], {24: 0})


class RenderAndMainTests(unittest.TestCase):
    def digest(self):
        stub = StubProvider([inst("BTC-USD", "crypto", 1), inst("ERR-USD", "equity", 2)], funding_error_ids={2})
        return probe.probe(stub, now_ms=END, sleep=lambda _: None, windows_hours=(24, 336))

    def test_render_lists_rows_more_errors_and_verdict(self):
        text = probe.render(self.digest())
        self.assertIn("BTC-USD [crypto] id=1", text)
        self.assertIn("24h: rows=24 more=False median spacing 3600.0 s", text)
        self.assertIn("336h: rows=100 more=True", text)
        self.assertIn("24h: ERROR PerpsAPIError: Perps API returned HTTP 400", text)
        self.assertIn('"truncated_by_window_hours": {"24": 0, "336": 1}', text)

    def test_render_error(self):
        digest = probe.probe(StubProvider([], instrument_error=PerpsAPIError("x")), sleep=lambda _: None)
        self.assertIn("error: instrument_endpoint:PerpsAPIError", probe.render(digest))

    def test_main_writes_json_and_prints(self):
        stub = StubProvider([inst("BTC-USD", "crypto", 1)])
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(probe, "PerpsPublicMarketDataProvider", return_value=stub), \
                mock.patch.object(probe.time, "sleep"):
            out = Path(tmp) / "funding_probe.json"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                self.assertEqual(probe.main(["--out", str(out)]), 0)
            self.assertEqual(json.loads(out.read_text())["instruments"][0]["symbol"], "BTC-USD")
            self.assertIn("funding-history probe", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
