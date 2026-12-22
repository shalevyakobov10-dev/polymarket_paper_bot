from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError, URLError

import perps_accounts_probe as probe

NOW = 1_800_000_000_000  # ms
DAY = 86_400_000
ADDRESSES = {rank: f"0x{rank:040x}" for rank in range(1, 1001)}


def entry(rank: int) -> dict:
    return {"rank": rank, "account": ADDRESSES[rank], "pnl": "123456.78", "notional": "987654.32",
            "account_value": "55555.55", "roi": "0.4242"}


class StubApi:
    """The documented shapes: a leaderboard, and per account histories, fills and a portfolio."""

    def __init__(self, *, errors=None, history_days=30):
        self.errors, self.history_days = errors or {}, history_days
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, path, params):
        self.calls.append((path, dict(params)))
        if path in self.errors:
            raise probe.ProbeError(self.errors[path])
        if path == "/v1/info/leaderboard":
            first = params["offset"] + 1
            return {"window": params["window"], "sort_by": params["sort_by"], "timestamp": NOW, "total": 15234,
                    "entries": [entry(rank) for rank in range(first, first + params["limit"])]}
        if path == "/v1/info/portfolio":
            return {"account": params["address"], "equity": "77777.77",
                    "positions": [{"instrument_id": 1, "size": "88888.88", "entry_price": "1"}], "orders": []}
        if path == "/v1/info/fills":
            return {"data": [{"trade_id": 9, "price": "33333.33", "timestamp": NOW - DAY}], "more": True}
        return {"data": [[NOW - age * DAY, "44444.44"] for age in range(self.history_days, 0, -1)], "more": False}


def run(api: StubApi) -> dict:
    return probe.probe(api, now_ms=NOW, sleep=lambda _seconds: None)


class PrivacyTests(unittest.TestCase):
    def test_neither_an_address_nor_an_amount_reaches_the_digest(self):
        digest = run(StubApi())
        text = json.dumps(digest) + probe.render(digest)
        self.assertNotIn("0x", text)
        for amount in ("123456.78", "987654.32", "55555.55", "0.4242", "77777.77", "88888.88", "33333.33", "44444.44"):
            self.assertNotIn(amount, text)

    def test_an_address_echoed_by_an_api_error_is_masked(self):
        digest = run(StubApi(errors={"/v1/info/pnl": f"HTTP 404: account {ADDRESSES[1]} is not registered"}))
        text = json.dumps(digest) + probe.render(digest)
        self.assertNotIn(ADDRESSES[1], text)
        self.assertEqual(digest["accounts"][0]["endpoints"]["pnl_1d"], {"error": "HTTP 404: account <address> is not registered"})

    def test_an_address_used_as_a_field_name_is_masked(self):
        api = StubApi()
        portfolio = {"balances": {ADDRESSES[7]: "1"}}
        digest = probe.probe(lambda path, params: portfolio if path == "/v1/info/portfolio" else api(path, params),
                             now_ms=NOW, sleep=lambda _seconds: None)
        self.assertEqual(digest["accounts"][0]["endpoints"]["portfolio"]["nested_fields"], {"balances": ["<address>"]})


class ProbeTests(unittest.TestCase):
    def test_accounts_come_from_the_all_time_volume_board_at_fixed_ranks(self):
        api = StubApi()
        digest = run(api)
        self.assertEqual([row["volume_rank"] for row in digest["accounts"]], list(probe.RANKS))
        boards = [params for path, params in api.calls if path == "/v1/info/leaderboard"]
        self.assertTrue(all(params["window"] == "all" and params["sort_by"] == "notional" for params in boards))
        asked = [params["address"] for path, params in api.calls if path == "/v1/info/portfolio"]
        self.assertEqual(asked, [ADDRESSES[rank] for rank in probe.RANKS])

    def test_leaderboard_facts_say_how_many_accounts_can_be_listed(self):
        board = run(StubApi())["leaderboard"]
        self.assertEqual(board, {"total": 15234, "first_page_rows": 100, "last_page_rows": 100,
                                 "fields": ["account", "account_value", "notional", "pnl", "rank", "roi"]})

    def test_history_facts_are_rows_order_reach_and_field_names(self):
        facts = run(StubApi(history_days=30))["accounts"][0]["endpoints"]
        self.assertEqual({key: facts["equity_1d"][key] for key in ("rows", "more", "order", "columns", "oldest_days_ago")},
                         {"rows": 30, "more": False, "order": "asc", "columns": 2, "oldest_days_ago": 30.0})
        self.assertEqual(facts["fills_latest"]["fields"], ["price", "timestamp", "trade_id"])
        self.assertTrue(facts["fills_latest"]["more"])

    def test_history_is_asked_from_long_before_the_launch(self):
        api = StubApi()
        run(api)
        params = next(params for path, params in api.calls if path == "/v1/info/equity")
        self.assertEqual((params["interval"], params["start_timestamp"], params["end_timestamp"]), ("1d", NOW - 730 * DAY, NOW))

    def test_portfolio_facts_are_field_names_only(self):
        facts = run(StubApi())["accounts"][0]["endpoints"]["portfolio"]
        self.assertEqual(facts, {"fields": ["account", "equity", "orders", "positions"],
                                 "nested_fields": {"positions": ["entry_price", "instrument_id", "size"]}})

    def test_one_failing_endpoint_does_not_hide_the_others(self):
        facts = run(StubApi(errors={"/v2/info/pnl": "HTTP 404: not found"}))["accounts"][0]["endpoints"]
        self.assertEqual(facts["total_pnl_1d"], {"error": "HTTP 404: not found"})
        self.assertEqual(facts["pnl_1d"]["rows"], 30)

    def test_no_leaderboard_is_reported_and_asks_nothing_else(self):
        api = StubApi(errors={"/v1/info/leaderboard": "HTTP 503: warming"})
        digest = run(api)
        self.assertEqual((digest["leaderboard"], digest["accounts"]), ({"error": "HTTP 503: warming"}, []))
        self.assertEqual({path for path, _ in api.calls}, {"/v1/info/leaderboard"})


class FetchTests(unittest.TestCase):
    def response(self, body: bytes):
        handle = mock.MagicMock()
        handle.__enter__.return_value.read.return_value = body
        return handle

    def test_get_sends_the_query_and_decodes_json(self):
        with mock.patch.object(probe, "urlopen", return_value=self.response(b'{"data": []}')) as opened:
            self.assertEqual(probe.fetch("/v1/info/pnl", {"interval": "1d"}), {"data": []})
        request = opened.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/v1/info/pnl?interval=1d"))
        self.assertEqual(request.get_method(), "GET")

    def test_the_api_explanation_of_a_refusal_is_kept(self):
        error = HTTPError("u", 400, "Bad", {}, io.BytesIO(b'{"error": "interval must be one of 1h, 1d"}'))
        with mock.patch.object(probe, "urlopen", side_effect=error), self.assertRaises(probe.ProbeError) as caught:
            probe.fetch("/v1/info/pnl", {})
        self.assertEqual(str(caught.exception), "HTTP 400: interval must be one of 1h, 1d")

    def test_network_and_format_failures_become_probe_errors(self):
        for failure, message in ((URLError("down"), "URLError"), (TimeoutError(), "TimeoutError")):
            with mock.patch.object(probe, "urlopen", side_effect=failure), self.assertRaises(probe.ProbeError) as caught:
                probe.fetch("/v1/info/pnl", {})
            self.assertEqual(str(caught.exception), message)
        with mock.patch.object(probe, "urlopen", return_value=self.response(b"<html>")), self.assertRaises(probe.ProbeError):
            probe.fetch("/v1/info/pnl", {})


class MainTests(unittest.TestCase):
    def test_main_prints_the_summary_and_writes_json(self):
        api = StubApi()
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(probe, "fetch", api), \
                mock.patch.object(probe.time, "sleep"), contextlib.redirect_stdout(io.StringIO()) as output:
            path = Path(folder) / "digest.json"
            self.assertEqual(probe.main(["--out", str(path)]), 0)
            self.assertTrue(json.loads(path.read_text())["research_only"])
        self.assertIn("volume rank 1", output.getvalue())
        asked_until = next(params["end_timestamp"] for path, params in api.calls if path == "/v1/info/pnl")
        self.assertTrue(1_700_000_000_000 < asked_until < 4_000_000_000_000, "the clock must be in milliseconds")


if __name__ == "__main__":
    unittest.main()
