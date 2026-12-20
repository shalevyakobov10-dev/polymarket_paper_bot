from __future__ import annotations

import json
import unittest

import perps_fee_probe as probe
from perps_market_data import PerpsAPIError


def fee_row(category: str, taker: str = "0.0004", maker: str = "0.000125", instrument_type: str = "perpetual",
            tiers: list | None = None) -> dict:
    return {
        "instrument_type": instrument_type,
        "category": category,
        "taker_fee_rate": taker,
        "maker_fee_rate": maker,
        "tiers": tiers if tiers is not None else [
            {"min_volume_30d": "1000000", "taker_fee_rate": "0.0003", "maker_fee_rate": "0.0001"},
            {"min_volume_30d": "1000000000", "taker_fee_rate": "0.0002", "maker_fee_rate": "-0.00005"},
        ],
    }


def instrument(symbol: str, category: str, **extra) -> dict:
    return {"symbol": symbol, "category": category, "instrument_type": "perpetual", "settlement": None, **extra}


class StubProvider:
    def __init__(self, fees=None, instruments=None, fee_error=None, instrument_error=None):
        self.fees = fees
        self.instruments = instruments
        self.fee_error = fee_error
        self.instrument_error = instrument_error
        self.paths: list[str] = []

    def _get_json(self, path, params=None):
        self.paths.append(path)
        if path == "/v1/info/fees":
            if self.fee_error:
                raise self.fee_error
            return self.fees
        if path == "/v1/info/instruments":
            if self.instrument_error:
                raise self.instrument_error
            return self.instruments
        raise AssertionError(f"unexpected path {path}")


class SummarizeFeeRowsTests(unittest.TestCase):
    def test_rows_counted_by_type_and_perpetual_categories_listed(self):
        raw = {"fee_schedule": [fee_row("Equity"), fee_row("crypto"), fee_row("rates", instrument_type="spot")]}
        summary = probe.summarize_fee_rows(raw)
        self.assertEqual(summary["rows"], 3)
        self.assertEqual(summary["rows_by_instrument_type"], {"perpetual": 2, "spot": 1})
        self.assertEqual(summary["perpetual_categories"], ["crypto", "equity"])  # lower-cased, non-perpetual excluded
        self.assertEqual(summary["duplicate_perpetual_categories"], [])

    def test_row_details_include_rates_tiers_and_keys(self):
        summary = probe.summarize_fee_rows({"fee_schedule": [fee_row("equity")]})
        row = summary["rows_reported"][0]
        self.assertEqual((row["taker_fee_rate"], row["maker_fee_rate"], row["tiers"]), ("0.0004", "0.000125", 2))
        self.assertEqual(row["tier_taker_rates"], ["0.0003", "0.0002"])
        self.assertIn("taker_fee_rate", row["keys"])

    def test_duplicate_perpetual_category_flagged(self):
        summary = probe.summarize_fee_rows({"fee_schedule": [fee_row("equity"), fee_row("EQUITY")]})
        self.assertEqual(summary["duplicate_perpetual_categories"], ["equity"])

    def test_non_perpetual_duplicate_not_flagged(self):
        summary = probe.summarize_fee_rows({"fee_schedule": [fee_row("equity"), fee_row("equity", instrument_type="spot")]})
        self.assertEqual(summary["duplicate_perpetual_categories"], [])

    def test_missing_labels_and_non_object_rows(self):
        summary = probe.summarize_fee_rows({"fee_schedule": [{"taker_fee_rate": "0.1"}, "junk", None]})
        self.assertEqual(summary["rows_by_instrument_type"], {"missing": 1, "non_object": 2})
        self.assertEqual(summary["rows_reported"][0]["category"], "missing")

    def test_bool_and_none_rates_become_none(self):
        row = fee_row("equity")
        row["taker_fee_rate"] = True
        row["maker_fee_rate"] = None
        summary = probe.summarize_fee_rows({"fee_schedule": [row]})
        self.assertIsNone(summary["rows_reported"][0]["taker_fee_rate"])
        self.assertIsNone(summary["rows_reported"][0]["maker_fee_rate"])

    def test_tiers_not_a_list_is_reported_as_none(self):
        row = fee_row("equity")
        row["tiers"] = "x"
        summary = probe.summarize_fee_rows({"fee_schedule": [row]})
        self.assertIsNone(summary["rows_reported"][0]["tiers"])
        self.assertNotIn("tier_taker_rates", summary["rows_reported"][0])

    def test_empty_or_non_object_tiers_have_no_tier_rates(self):
        for tiers in ([], ["x", "y"], [{"taker_fee_rate": "0.1"}, "y"]):
            summary = probe.summarize_fee_rows({"fee_schedule": [fee_row("equity", tiers=tiers)]})
            self.assertEqual(summary["rows_reported"][0]["tiers"], len(tiers))
            self.assertNotIn("tier_taker_rates", summary["rows_reported"][0], tiers)

    def test_report_is_bounded(self):
        rows = [fee_row(f"c{i}") for i in range(probe.MAX_FEE_ROWS + 25)]
        summary = probe.summarize_fee_rows({"fee_schedule": rows})
        self.assertEqual(summary["rows"], len(rows))
        self.assertEqual(len(summary["rows_reported"]), probe.MAX_FEE_ROWS)
        self.assertEqual(len(summary["perpetual_categories"]), len(rows))  # categories are not truncated

    def test_long_labels_are_truncated(self):
        summary = probe.summarize_fee_rows({"fee_schedule": [fee_row("x" * 200)]})
        self.assertEqual(len(summary["perpetual_categories"][0]), probe.MAX_LABEL_CHARS)

    def test_tier_rates_bounded(self):
        tiers = [{"taker_fee_rate": str(i)} for i in range(probe.MAX_TIERS_REPORTED + 5)]
        summary = probe.summarize_fee_rows({"fee_schedule": [fee_row("equity", tiers=tiers)]})
        self.assertEqual(len(summary["rows_reported"][0]["tier_taker_rates"]), probe.MAX_TIERS_REPORTED)

    def test_unexpected_shapes(self):
        self.assertEqual(probe.summarize_fee_rows([1, 2])["shape"], "list")
        no_list = probe.summarize_fee_rows({"fee_schedule": {"a": 1}, "extra": 1})
        self.assertEqual(no_list["shape"], "object_without_fee_schedule_list")
        self.assertEqual(no_list["top_level_keys"], ["extra", "fee_schedule"])
        self.assertEqual(probe.summarize_fee_rows({"fee_schedule": []})["rows"], 0)

    def test_summary_is_json_serialisable(self):
        json.dumps(probe.summarize_fee_rows({"fee_schedule": [fee_row("equity"), {"x": object().__class__.__name__}]}))


class SummarizeInstrumentsTests(unittest.TestCase):
    def test_groups_by_category_and_sorts_symbols(self):
        raw = [instrument("SOL-USD", "Crypto"), instrument("BTC-USD", "crypto"), instrument("NVDA-USD", "equity")]
        self.assertEqual(probe.summarize_instruments(raw), {"crypto": ["BTC-USD", "SOL-USD"], "equity": ["NVDA-USD"]})

    def test_settled_and_non_perpetual_instruments_are_skipped(self):
        raw = [
            instrument("OLD-USD", "crypto", settlement={"price": "1"}),
            {"symbol": "SPOT", "category": "crypto", "instrument_type": "spot"},
            instrument("BTC-USD", "crypto"),
            "junk",
        ]
        self.assertEqual(probe.summarize_instruments(raw), {"crypto": ["BTC-USD"]})

    def test_missing_instrument_type_defaults_to_perpetual(self):
        self.assertEqual(probe.summarize_instruments([{"symbol": "A", "category": "equity"}]), {"equity": ["A"]})

    def test_missing_category_is_labelled(self):
        self.assertEqual(probe.summarize_instruments([instrument("A", "")]), {"missing": ["A"]})

    def test_not_a_list(self):
        self.assertEqual(probe.summarize_instruments({"a": 1}), {})
        self.assertEqual(probe.summarize_instruments(None), {})


class CoverageTests(unittest.TestCase):
    def test_partial_coverage_lists_uncovered_symbols(self):
        fee = {"perpetual_categories": ["equity"]}
        result = probe.coverage(fee, {"equity": ["NVDA"], "crypto": ["SOL", "BTC"], "commodity": ["SILVER"]})
        self.assertEqual(result["verdict"], "partial")
        self.assertEqual((result["instruments"], result["instruments_covered"]), (4, 1))
        self.assertEqual(result["uncovered_symbols"], ["BTC", "SILVER", "SOL"])
        self.assertEqual(result["per_category"]["equity"], {"instruments": 1, "has_perpetual_fee_row": True})
        self.assertEqual(result["per_category"]["crypto"], {"instruments": 2, "has_perpetual_fee_row": False})

    def test_full_none_and_empty_verdicts(self):
        self.assertEqual(probe.coverage({"perpetual_categories": ["a", "b"]}, {"a": ["x"], "b": ["y"]})["verdict"], "full")
        self.assertEqual(probe.coverage({"perpetual_categories": []}, {"a": ["x"]})["verdict"], "none")
        self.assertEqual(probe.coverage({"perpetual_categories": ["a"]}, {})["verdict"], "no_instruments")

    def test_fee_rows_without_instruments_listed(self):
        result = probe.coverage({"perpetual_categories": ["equity", "rates"]}, {"equity": ["A"]})
        self.assertEqual(result["fee_categories_without_instruments"], ["rates"])
        self.assertEqual(result["verdict"], "full")

    def test_uncovered_symbols_bounded(self):
        symbols = [f"S{i:03d}" for i in range(probe.MAX_UNCOVERED_SYMBOLS + 10)]
        result = probe.coverage({"perpetual_categories": []}, {"crypto": symbols})
        self.assertEqual(len(result["uncovered_symbols"]), probe.MAX_UNCOVERED_SYMBOLS)
        self.assertEqual(result["instruments"], len(symbols))  # counts are not truncated


class ProbeTests(unittest.TestCase):
    def provider(self, **kwargs):
        fees = {"fee_schedule": [fee_row("equity")]}
        instruments = [instrument("NVDA-USD", "equity"), instrument("SOL-USD", "crypto")]
        return StubProvider(fees=kwargs.pop("fees", fees), instruments=kwargs.pop("instruments", instruments), **kwargs)

    def test_full_probe_reads_only_the_two_public_endpoints(self):
        stub = self.provider()
        digest = probe.probe(stub)
        self.assertEqual(stub.paths, ["/v1/info/fees", "/v1/info/instruments"])
        self.assertEqual(digest["coverage"]["verdict"], "partial")
        self.assertEqual(digest["coverage"]["uncovered_symbols"], ["SOL-USD"])
        self.assertTrue(digest["research_only"])
        self.assertEqual(digest["execution"], "none")
        self.assertNotIn("error", digest)
        json.dumps(digest)

    def test_fee_endpoint_failure_is_reported_not_raised(self):
        stub = self.provider(fee_error=PerpsAPIError("HTTP 500"))
        digest = probe.probe(stub)
        self.assertEqual(digest["error"], "fee_endpoint:PerpsAPIError")
        self.assertNotIn("coverage", digest)
        self.assertEqual(stub.paths, ["/v1/info/fees"])

    def test_instrument_endpoint_failure_keeps_fee_summary(self):
        digest = probe.probe(self.provider(instrument_error=OSError("down")))
        self.assertEqual(digest["error"], "instrument_endpoint:OSError")
        self.assertIn("fee_endpoint", digest)
        self.assertNotIn("coverage", digest)

    def test_value_error_is_reported(self):
        digest = probe.probe(self.provider(fee_error=ValueError("bad")))
        self.assertEqual(digest["error"], "fee_endpoint:ValueError")


class RenderTests(unittest.TestCase):
    def test_render_mentions_categories_rates_and_uncovered_symbols(self):
        digest = probe.probe(StubProvider(
            fees={"fee_schedule": [fee_row("equity")]},
            instruments=[instrument("NVDA-USD", "equity"), instrument("SOL-USD", "crypto")]))
        text = probe.render(digest)
        self.assertIn("coverage: partial (1/2 instruments)", text)
        self.assertIn("perpetual/equity: taker 0.0004 maker 0.000125 tiers 2", text)
        self.assertIn("crypto: 1 instruments, perpetual fee row: False", text)
        self.assertIn("uncovered symbols: SOL-USD", text)

    def test_render_error(self):
        text = probe.render(probe.probe(StubProvider(fee_error=PerpsAPIError("x"))))
        self.assertIn("error: fee_endpoint:PerpsAPIError", text)

    def test_render_duplicate_and_extra_fee_categories(self):
        digest = probe.probe(StubProvider(
            fees={"fee_schedule": [fee_row("equity"), fee_row("equity"), fee_row("rates")]},
            instruments=[instrument("NVDA-USD", "equity")]))
        text = probe.render(digest)
        self.assertIn("duplicate perpetual categories: ['equity']", text)
        self.assertIn("fee rows without instruments: ['rates']", text)


class MainTests(unittest.TestCase):
    def test_main_writes_json_and_prints(self):
        import contextlib
        import io
        import tempfile
        from pathlib import Path
        from unittest import mock

        stub = StubProvider(fees={"fee_schedule": [fee_row("equity")]}, instruments=[instrument("NVDA-USD", "equity")])
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(probe, "PerpsPublicMarketDataProvider", return_value=stub):
            out = Path(tmp) / "probe.json"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                self.assertEqual(probe.main(["--out", str(out)]), 0)
            self.assertEqual(json.loads(out.read_text())["coverage"]["verdict"], "full")
            self.assertIn("coverage: full", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
