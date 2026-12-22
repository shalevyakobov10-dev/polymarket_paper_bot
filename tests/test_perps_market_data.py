import os
import unittest
from unittest import mock
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from perps_market_data import (
    FUNDING_CHUNK_MS,
    FUNDING_MAX_WINDOW_MS,
    PerpsAPIError,
    PerpsNoUsableMarkets,
    PerpsPublicMarketDataProvider,
    _normalize_book,
    _normalize_fee_schedule,
    _normalize_instrument,
    _normalize_ticker,
    _funding_timestamp_ms,
)


NOW = datetime(2026, 11, 22, 8, 0, 0, tzinfo=timezone.utc)
NOW_MS = int(NOW.timestamp() * 1000)


def instrument(instrument_id=7, *, close_only=False):
    return {
        "instrument_id": instrument_id,
        "instrument_type": "perpetual",
        "symbol": "BTC-PERP",
        "display_symbol": "BTC",
        "category": "crypto",
        "base_asset": "BTC",
        "quote_asset": "USD",
        "funding_interval": "1h",
        "close_only": close_only,
        "settlement": None,
        "isolated_only": False,
        "min_notional": "10",
        "max_market_notional": "100000",
        "max_limit_notional": "1000000",
        "max_leverage": 20,
        "quantity_decimals": 4,
        "price_decimals": 2,
        "price_bounds": "0.1",
        "liquidation_fee": "0.01",
        "risk_tiers": [
            {"lower_bound": "0", "max_leverage": 20},
            {"lower_bound": "100000", "max_leverage": 10},
        ],
    }


def ticker(instrument_id=7, *, timestamp=None):
    return {
        "instrument_id": instrument_id,
        "symbol": "BTC-PERP",
        "index_price": "65000.00",
        "mark_price": "65010.00",
        "last_price": "65005.00",
        "mid_price": "65002.50",
        "open_interest": "125.4",
        "funding_rate": "0.0001",
        "next_funding": NOW_MS + 3_600_000,
        "timestamp": NOW_MS if timestamp is None else timestamp,
    }


def book(instrument_id=7, *, timestamp=None):
    return {
        "instrument_id": instrument_id,
        "bids": [["65000.00", "0.75"], ["64999.50", "1.2"]],
        "asks": [["65005.00", "0.6"], ["65005.50", "1.1"]],
        "timestamp": NOW_MS if timestamp is None else timestamp,
        "sequence": 123456,
    }


class FakePerpsProvider(PerpsPublicMarketDataProvider):
    def __init__(self, instruments, tickers, books, **kwargs):
        fees_payload = kwargs.pop("fees_payload", {
            "fee_schedule": [{
                "instrument_type": "perpetual", "category": "crypto",
                "taker_fee_rate": "0.0004", "maker_fee_rate": "0.000125",
                "tiers": [
                    {"min_volume_30d": "0", "taker_fee_rate": "0.0004", "maker_fee_rate": "0.000125"},
                    {"min_volume_30d": "1000000", "taker_fee_rate": "0.0003", "maker_fee_rate": "0.0001"},
                ],
            }]
        })
        super().__init__(**kwargs)
        self.instruments_payload = instruments
        self.tickers_payload = tickers
        self.books_payload = books
        self.fees_payload = fees_payload
        self.calls = []

    def _get_json(self, path, params=None):
        self.calls.append((path, params))
        if path == "/v1/info/instruments":
            return self.instruments_payload
        if path == "/v1/info/tickers":
            return self.tickers_payload
        if path == "/v1/info/fees":
            return self.fees_payload
        if path == "/v1/info/funding":
            return {
                "data": [
                    {"funding_rate": "0.000125", "timestamp": 1795334400},
                    {"funding_rate": "-0.00005", "timestamp": 1795338000000},
                ],
                "more": False,
            }
        if path == "/v1/info/book":
            return self.books_payload[params["instrument_id"]]
        raise AssertionError(f"unexpected endpoint {path}")


class HourlyFundingProvider(FakePerpsProvider):
    """Real-API shape: hourly settlements, at most ``cap`` rows per response and ``more`` when a window is cut."""

    def __init__(self, *, cap=100, rate=lambda stamp_s: "0.0001", boundary_rows_in_both_chunks=True, **kwargs):
        super().__init__([instrument()], [ticker()], {7: book()}, **kwargs)
        self.cap = cap
        self.rate = rate
        self.inclusive = boundary_rows_in_both_chunks
        self.funding_requests = []

    def _get_json(self, path, params=None):
        if path != "/v1/info/funding":
            return super()._get_json(path, params)
        self.funding_requests.append((params["start_timestamp"], params["end_timestamp"]))
        first = -(-params["start_timestamp"] // 3_600_000)  # first hour boundary at or after start
        stamps = [hour * 3600 for hour in range(first, params["end_timestamp"] // 3_600_000 + 1)]
        if not self.inclusive:
            stamps = [stamp for stamp in stamps if stamp * 1000 != params["end_timestamp"]]
        rows = [{"timestamp": stamp, "funding_rate": self.rate(stamp)} for stamp in stamps]
        more = len(rows) > self.cap
        return {"data": rows[: self.cap], "more": more}


class PerpsMarketDataTests(unittest.TestCase):
    def test_normalizes_instrument_and_preserves_risk_tiers(self):
        result = _normalize_instrument(instrument())
        self.assertEqual(result["instrument_id"], 7)
        self.assertEqual(result["symbol"], "BTC-PERP")
        self.assertEqual(result["max_leverage"], "20")
        self.assertEqual(result["risk_tiers"][1]["max_leverage"], "10")
        self.assertFalse(result["close_only"])

    def test_normalizes_close_only_for_position_management_but_skips_settled(self):
        close_only = _normalize_instrument(instrument(close_only=True))
        self.assertIsNotNone(close_only)
        self.assertTrue(close_only["close_only"])
        retired = instrument()
        retired["settlement"] = {"price": "100"}
        self.assertIsNone(_normalize_instrument(retired))

    def test_rejects_invalid_or_non_monotonic_risk_tiers(self):
        invalid = instrument()
        invalid["risk_tiers"] = [{"lower_bound": "0", "max_leverage": "30"}]
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            _normalize_instrument(invalid)
        invalid["risk_tiers"] = [
            {"lower_bound": "0", "max_leverage": "20"},
            {"lower_bound": "0", "max_leverage": "10"},
        ]
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            _normalize_instrument(invalid)

    def test_rejects_missing_required_instrument_constraints(self):
        invalid = instrument()
        del invalid["min_notional"]
        with self.assertRaisesRegex(ValueError, "min_notional"):
            _normalize_instrument(invalid)

    def test_ticker_validation_requires_fresh_timestamp(self):
        result = _normalize_ticker(ticker(), 7, NOW, 10)
        self.assertEqual(result["mark_price"], "65010.00")
        self.assertEqual(result["funding_rate"], "0.0001")
        stale = ticker(timestamp=NOW_MS - 11_000)
        with self.assertRaisesRegex(ValueError, "stale or future"):
            _normalize_ticker(stale, 7, NOW, 10)

    def test_ticker_rejects_future_timestamp_and_instrument_mismatch(self):
        with self.assertRaisesRegex(ValueError, "stale or future"):
            _normalize_ticker(ticker(timestamp=NOW_MS + 3_000), 7, NOW, 10)
        with self.assertRaisesRegex(ValueError, "mismatch"):
            _normalize_ticker(ticker(instrument_id=8), 7, NOW, 10)

    def test_ticker_requires_positive_prices_and_finite_decimal_values(self):
        invalid = ticker()
        invalid["mark_price"] = "NaN"
        with self.assertRaisesRegex(ValueError, "finite"):
            _normalize_ticker(invalid, 7, NOW, 10)
        invalid = ticker()
        invalid["index_price"] = "0"
        with self.assertRaisesRegex(ValueError, "positive"):
            _normalize_ticker(invalid, 7, NOW, 10)

    def test_book_normalizes_api_array_levels_and_preserves_timestamp(self):
        result = _normalize_book(book(), 7, NOW, 10)
        self.assertEqual(result["best_bid"], "65000.00")
        self.assertEqual(result["best_ask"], "65005.00")
        self.assertEqual(result["sequence"], 123456)
        self.assertEqual(result["bids"][0], {"price": "65000.00", "quantity": "0.75"})

    def test_book_also_accepts_official_sdk_object_level_shape(self):
        raw = book()
        raw["instrumentId"] = raw.pop("instrument_id")
        raw["bids"] = [{"price": "65000.00", "quantity": "0.75"}]
        raw["asks"] = [{"price": "65005.00", "quantity": "0.6"}]
        result = _normalize_book(raw, 7, NOW, 10)
        self.assertEqual(result["best_ask"], "65005.00")

    def test_book_rejects_stale_crossed_and_out_of_order_levels(self):
        with self.assertRaisesRegex(ValueError, "stale or future"):
            _normalize_book(book(timestamp=NOW_MS - 11_000), 7, NOW, 10)
        crossed = book()
        crossed["asks"][0][0] = "65000.00"
        with self.assertRaisesRegex(ValueError, "crossed or locked"):
            _normalize_book(crossed, 7, NOW, 10)
        unsorted = book()
        unsorted["bids"].reverse()
        with self.assertRaisesRegex(ValueError, "not price ordered"):
            _normalize_book(unsorted, 7, NOW, 10)

    def test_book_rejects_malformed_depth_and_zero_quantity(self):
        invalid = book()
        invalid["asks"][0][1] = "0"
        with self.assertRaisesRegex(ValueError, "positive"):
            _normalize_book(invalid, 7, NOW, 10)
        invalid = book()
        invalid["bids"] = []
        with self.assertRaisesRegex(ValueError, "empty"):
            _normalize_book(invalid, 7, NOW, 10)

    def test_ticker_rejects_negative_24_hour_volume(self):
        raw = ticker()
        raw["volume_24h"] = "-1"
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            _normalize_ticker(raw, 7, NOW, 10)

    def test_provider_builds_fresh_snapshots_from_public_endpoints(self):
        provider = FakePerpsProvider(
            [instrument()], [ticker()], {7: book()}, market_limit=3
        )
        result = provider.load(now=NOW)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["instrument"]["symbol"], "BTC-PERP")
        self.assertEqual(result[0]["ticker"]["mark_price"], "65010.00")
        self.assertEqual(result[0]["book"]["best_bid"], "65000.00")
        self.assertTrue(result[0]["research_only"])
        self.assertEqual(result[0]["execution"], "none")
        self.assertEqual(
            [call[0] for call in provider.calls],
            ["/v1/info/instruments", "/v1/info/tickers", "/v1/info/fees", "/v1/info/book"],
        )

    def test_provider_keeps_fresh_exit_quotes_when_fee_schedule_is_unavailable(self):
        provider = FakePerpsProvider(
            [instrument()], [ticker()], {7: book()}, fees_payload={}
        )
        result = provider.load(now=NOW)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["fees"], {})
        self.assertEqual(result[0]["book"]["best_bid"], "65000.00")

    def test_provider_retains_close_only_for_exits_and_skips_stale_books(self):
        close_only = {**instrument(7, close_only=True)}
        stale = {**instrument(8), "symbol": "ETH-PERP"}
        provider = FakePerpsProvider(
            [close_only, stale],
            [ticker(7), {**ticker(8, timestamp=NOW_MS - 11_000), "symbol": "ETH-PERP"}],
            {7: book(7), 8: book(8)},
        )
        result = provider.load(now=NOW)
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["instrument"]["close_only"])
        self.assertEqual(result[0]["instrument"]["symbol"], "BTC-PERP")

    def test_provider_ranks_discovery_by_volume_then_open_interest_and_keeps_open_positions_first(self):
        instruments = [
            {**instrument(i), "symbol": f"COIN{i}-PERP"}
            for i in range(1, 5)
        ]
        tickers = [
            {**ticker(1), "symbol": "COIN1-PERP", "volume_24h": "100", "open_interest": "900"},
            {**ticker(2), "symbol": "COIN2-PERP", "volume_24h": "250", "open_interest": "10"},
            {**ticker(3), "symbol": "COIN3-PERP", "volume_24h": "250", "open_interest": "20"},
            {**ticker(4), "symbol": "COIN4-PERP", "volume_24h": "5", "open_interest": "5000"},
        ]
        provider = FakePerpsProvider(
            instruments,
            tickers,
            {i: book(i) for i in range(1, 5)},
            market_limit=2,
        )

        result = provider.load(now=NOW)
        self.assertEqual(
            [row["instrument"]["instrument_id"] for row in result],
            [3, 2],
        )
        book_requests = [
            params["instrument_id"]
            for path, params in provider.calls
            if path == "/v1/info/book"
        ]
        self.assertEqual(book_requests, [3, 2])

        prioritized = FakePerpsProvider(
            instruments,
            tickers,
            {i: book(i) for i in range(1, 5)},
            market_limit=2,
        )
        priority_result = prioritized.load(now=NOW, priority_instrument_ids=[4])
        self.assertEqual(
            [row["instrument"]["instrument_id"] for row in priority_result],
            [4, 3, 2],
        )

    def test_provider_treats_missing_or_negative_activity_as_zero_and_tie_breaks_by_id(self):
        instruments = [
            {**instrument(i), "symbol": f"COIN{i}-PERP"}
            for i in range(1, 4)
        ]
        tickers = [
            {**ticker(1), "symbol": "COIN1-PERP", "volume_24h": "-1", "open_interest": "-10"},
            {**ticker(2), "symbol": "COIN2-PERP", "open_interest": "10"},
            {**ticker(3), "symbol": "COIN3-PERP", "open_interest": "10"},
        ]
        provider = FakePerpsProvider(
            instruments,
            tickers,
            {i: book(i) for i in range(1, 4)},
            market_limit=2,
        )
        result = provider.load(now=NOW)
        self.assertEqual(
            [row["instrument"]["instrument_id"] for row in result],
            [2, 3],
        )

    def _five_coin_provider(self, **kwargs):
        # Activity rank (volume, then open interest): 3, 2, 1, 4, 5.
        instruments = [
            {**instrument(i), "symbol": f"COIN{i}-PERP"}
            for i in range(1, 6)
        ]
        tickers = [
            {**ticker(1), "symbol": "COIN1-PERP", "volume_24h": "100", "open_interest": "900"},
            {**ticker(2), "symbol": "COIN2-PERP", "volume_24h": "250", "open_interest": "10"},
            {**ticker(3), "symbol": "COIN3-PERP", "volume_24h": "250", "open_interest": "20"},
            {**ticker(4), "symbol": "COIN4-PERP", "volume_24h": "5", "open_interest": "5000"},
            {**ticker(5), "symbol": "COIN5-PERP", "volume_24h": "0", "open_interest": "0"},
        ]
        return FakePerpsProvider(
            instruments, tickers, {i: book(i) for i in range(1, 6)}, **kwargs
        )

    def test_provider_without_rotating_slots_keeps_the_historical_selection(self):
        provider = self._five_coin_provider(market_limit=2)
        ids = lambda rows: [row["instrument"]["instrument_id"] for row in rows]
        for offset in (0, 1, 2, 4):
            with self.subTest(offset=offset):
                result = provider.load(now=NOW, discovery_offset=offset)
                self.assertEqual(ids(result), [3, 2])
                self.assertFalse(result[0]["discovery"]["rotation_enabled"])
                self.assertEqual(result[0]["discovery"]["discovery_selected_instrument_ids"], [])

    def test_provider_keeps_the_stable_slice_and_rotates_extra_slots_through_the_rest(self):
        provider = self._five_coin_provider(market_limit=2, rotating_slots=2)
        ids = lambda rows: [row["instrument"]["instrument_id"] for row in rows]

        first = provider.load(now=NOW, discovery_offset=0)
        second = provider.load(now=NOW, discovery_offset=2)
        third = provider.load(now=NOW, discovery_offset=1)

        # The two most active contracts are sampled on every poll; the rest rotate.
        self.assertEqual(ids(first), [3, 2, 1, 4])
        self.assertEqual(ids(second), [3, 2, 5, 1])
        self.assertEqual(ids(third), [3, 2, 4, 5])
        meta = first[0]["discovery"]
        self.assertEqual(meta["universe_instrument_count"], 5)
        self.assertEqual(meta["discovery_pool_size"], 3)
        self.assertEqual(meta["discovery_offset"], 0)
        self.assertEqual(meta["discovery_next_offset"], 2)
        self.assertEqual(meta["discovery_selected_instrument_ids"], [1, 4])
        self.assertEqual(meta["rotating_slots"], 2)
        self.assertEqual(meta["stable_limit"], 2)
        self.assertEqual(meta["selection_order"], "volume_24h_then_open_interest")
        self.assertTrue(meta["rotation_enabled"])
        self.assertEqual(second[0]["discovery"]["discovery_next_offset"], 1)
        self.assertEqual(third[0]["discovery"]["discovery_next_offset"], 0)

    def test_provider_rotation_visits_every_contract_over_enough_polls(self):
        provider = self._five_coin_provider(market_limit=2, rotating_slots=2)
        offset = 0
        seen = set()
        for _ in range(2):
            rows = provider.load(now=NOW, discovery_offset=offset)
            seen.update(row["instrument"]["instrument_id"] for row in rows)
            offset = rows[0]["discovery"]["discovery_next_offset"]
        self.assertEqual(seen, {1, 2, 3, 4, 5})

    def test_provider_rotating_slots_never_exceed_the_remaining_pool(self):
        provider = self._five_coin_provider(market_limit=2, rotating_slots=10)
        result = provider.load(now=NOW)
        self.assertEqual(
            [row["instrument"]["instrument_id"] for row in result], [3, 2, 1, 4, 5]
        )
        self.assertEqual(result[0]["discovery"]["discovery_next_offset"], 0)

    def test_provider_rotating_discovery_keeps_open_positions_first(self):
        instruments = [
            {**instrument(i), "symbol": f"COIN{i}-PERP"}
            for i in range(1, 6)
        ]
        tickers = [
            {**ticker(1), "symbol": "COIN1-PERP", "volume_24h": "100"},
            {**ticker(2), "symbol": "COIN2-PERP", "volume_24h": "250"},
            {**ticker(3), "symbol": "COIN3-PERP", "volume_24h": "250", "open_interest": "200"},
            {**ticker(4), "symbol": "COIN4-PERP", "volume_24h": "5"},
            {**ticker(5), "symbol": "COIN5-PERP", "volume_24h": "0"},
        ]
        provider = FakePerpsProvider(
            instruments, tickers, {i: book(i) for i in range(1, 6)},
            market_limit=2, rotating_slots=1,
        )
        result = provider.load(now=NOW, priority_instrument_ids=[5], discovery_offset=1)
        # Open position 5 first, stable slice 3 and 2, then the rotating slot (pool 1, 4 at offset 1).
        self.assertEqual(
            [row["instrument"]["instrument_id"] for row in result],
            [5, 3, 2, 4],
        )
        self.assertEqual(result[0]["discovery"]["discovery_selected_instrument_ids"], [4])
        self.assertEqual(result[0]["discovery"]["discovery_pool_size"], 2)

    def test_provider_validates_rotating_slots(self):
        for value in (True, -1, 31, 1.5, "2"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "rotating_slots"):
                    FakePerpsProvider([instrument()], [ticker()], {7: book()}, rotating_slots=value)
        with self.assertRaisesRegex(ValueError, "must not exceed 50"):
            FakePerpsProvider([instrument()], [ticker()], {7: book()}, market_limit=30, rotating_slots=21)
        provider = FakePerpsProvider(
            [instrument()], [ticker()], {7: book()}, market_limit=20, rotating_slots=30
        )
        self.assertEqual(provider.rotating_slots, 30)

    def test_provider_reads_rotating_slots_from_the_environment(self):
        with mock.patch.dict(os.environ, {"PERPS_ROTATING_SLOTS": "7"}):
            self.assertEqual(
                FakePerpsProvider([instrument()], [ticker()], {7: book()}).rotating_slots, 7
            )
        with mock.patch.dict(os.environ, {"PERPS_ROTATING_SLOTS": "31"}):
            with self.assertRaisesRegex(ValueError, "PERPS_ROTATING_SLOTS"):
                FakePerpsProvider([instrument()], [ticker()], {7: book()})
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("PERPS_ROTATING_SLOTS", None)
            self.assertEqual(
                FakePerpsProvider([instrument()], [ticker()], {7: book()}).rotating_slots, 0
            )

    def test_provider_rejects_invalid_discovery_offsets(self):
        provider = FakePerpsProvider([instrument()], [ticker()], {7: book()})
        for value in (True, -1, 1.5, "2", 1_000_000_001):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "discovery_offset"):
                    provider.load(now=NOW, discovery_offset=value)

    def test_provider_prioritizes_open_positions_beyond_discovery_limit(self):
        instruments = []
        tickers = []
        books = {}
        for instrument_id in range(1, 5):
            instruments.append({
                **instrument(instrument_id),
                "symbol": f"COIN{instrument_id}-PERP",
            })
            tickers.append({
                **ticker(instrument_id),
                "symbol": f"COIN{instrument_id}-PERP",
            })
            books[instrument_id] = book(instrument_id)
        provider = FakePerpsProvider(instruments, tickers, books, market_limit=2)

        result = provider.load(now=NOW, priority_instrument_ids=[4])

        self.assertEqual(
            [row["instrument"]["instrument_id"] for row in result],
            [4, 1, 2],
        )
        book_requests = [
            params["instrument_id"]
            for path, params in provider.calls
            if path == "/v1/info/book"
        ]
        self.assertEqual(book_requests, [4, 1, 2])

    def test_provider_rejects_invalid_or_excessive_priority_ids(self):
        provider = FakePerpsProvider([instrument()], [ticker()], {7: book()})
        with self.assertRaisesRegex(ValueError, "nonnegative integers"):
            provider.load(now=NOW, priority_instrument_ids=[True])
        with self.assertRaisesRegex(ValueError, "at most ten"):
            provider.load(now=NOW, priority_instrument_ids=list(range(11)))

    def test_provider_limits_market_book_requests(self):
        instruments = []
        tickers = []
        books = {}
        for instrument_id in range(1, 5):
            instruments.append({**instrument(instrument_id), "symbol": f"COIN{instrument_id}-PERP"})
            tickers.append({**ticker(instrument_id), "symbol": f"COIN{instrument_id}-PERP"})
            books[instrument_id] = book(instrument_id)
        provider = FakePerpsProvider(instruments, tickers, books, market_limit=2)
        result = provider.load(now=NOW)
        self.assertEqual(len(result), 2)
        self.assertEqual(
            sum(1 for path, _ in provider.calls if path == "/v1/info/book"), 2
        )

    def test_provider_exposes_full_public_fee_tier_snapshot_for_account_preflight(self):
        provider = FakePerpsProvider([instrument()], [ticker()], {7: book()})
        snapshot = provider.load_fee_schedule_snapshot(retrieved_at=NOW)
        self.assertEqual(snapshot["retrieved_at"], NOW.isoformat())
        self.assertEqual(snapshot["source"], "public_perps_fee_schedule")
        self.assertEqual(snapshot["execution"], "none")
        self.assertEqual(snapshot["fee_schedule"][0]["instrument_type"], "perpetual")
        self.assertEqual(
            snapshot["fee_schedule"][0]["tiers"][1]["taker_fee_rate"],
            "0.0003",
        )
        self.assertEqual(
            [call[0] for call in provider.calls],
            ["/v1/info/fees"],
        )

    def test_provider_rejects_missing_or_malformed_full_fee_tier_snapshot(self):
        provider = FakePerpsProvider([], [], {}, fees_payload={})
        with self.assertRaisesRegex(Exception, "missing fee_schedule"):
            provider.load_fee_schedule_snapshot(retrieved_at=NOW)
        provider = FakePerpsProvider([], [], {}, fees_payload={"fee_schedule": []})
        with self.assertRaisesRegex(Exception, "no perpetual entries"):
            provider.load_fee_schedule_snapshot(retrieved_at=NOW)

    def test_fee_schedule_uses_highest_published_taker_rate(self):
        fees = _normalize_fee_schedule({
            "fee_schedule": [{
                "instrument_type": "perpetual", "category": "crypto",
                "taker_fee_rate": "0.0004", "maker_fee_rate": "0.0001",
                "tiers": [{
                    "min_volume_30d": "1000",
                    "taker_fee_rate": "0.0003", "maker_fee_rate": "0.00008",
                }],
            }]
        }, NOW)
        self.assertEqual(fees["crypto"]["taker_fee_rate"], "0.0004")
        self.assertEqual(fees["crypto"]["maker_fee_rate"], "0.0001")
        self.assertIn("highest_published_rate", fees["crypto"]["tier_assumption"])

    def _fees_of_a_crypto_market(self, *rows):
        """The fees attached to a crypto instrument when the API publishes ``(category, taker, maker)`` rows."""
        payload = {"fee_schedule": [{"instrument_type": "perpetual", "category": category, "taker_fee_rate": taker, "maker_fee_rate": maker, "tiers": []}
                                    for category, taker, maker in rows]}
        provider = FakePerpsProvider([instrument()], [ticker()], {7: book()}, fees_payload=payload)
        return provider.load(now=NOW)[0]["fees"]

    def test_the_single_perpetual_schedule_applies_to_every_category(self):
        # docs.polymarket.com/perps/trading: it applies "regardless of the entry's legacy category value"
        fees = self._fees_of_a_crypto_market(("equity", "0.0005", "0.0002"))
        self.assertEqual((fees["taker_fee_rate"], fees["maker_fee_rate"], fees["source"]), ("0.0005", "0.0002", "public_perps_fee_schedule"))

    def test_schedules_that_agree_apply_to_an_unlisted_category(self):
        fees = self._fees_of_a_crypto_market(("equity", "0.0005", "0.0002"), ("index", "0.0005", "0.0002"))
        self.assertEqual(fees["taker_fee_rate"], "0.0005")

    def test_schedules_that_differ_leave_an_unlisted_category_without_fees(self):
        for other in (("index", "0.0004", "0.0002"), ("index", "0.0005", "0.0001")):
            self.assertEqual(self._fees_of_a_crypto_market(("equity", "0.0005", "0.0002"), other), {})

    def test_a_listed_category_keeps_its_own_schedule(self):
        fees = self._fees_of_a_crypto_market(("equity", "0.0005", "0.0002"), ("crypto", "0.0007", "0.0003"))
        self.assertEqual(fees["taker_fee_rate"], "0.0007")

    def test_fee_schedule_accepts_negative_top_tier_maker_rebate(self):
        fees = _normalize_fee_schedule({
            "fee_schedule": [{
                "instrument_type": "perpetual",
                "category": "crypto",
                "taker_fee_rate": "0.0004",
                "maker_fee_rate": "0.000125",
                "tiers": [
                    {"min_volume_30d": "0", "taker_fee_rate": "0.0004", "maker_fee_rate": "0.000125"},
                    {"min_volume_30d": "1000000000", "taker_fee_rate": "0.0002", "maker_fee_rate": "-0.00005"},
                ],
            }]
        }, NOW)
        # Conservative market-taking assumption remains the $0-tier taker rate.
        self.assertEqual(fees["crypto"]["taker_fee_rate"], "0.0004")
        # We preserve the least favorable published maker rate but do not use it
        # for the engine's taker executions.
        self.assertEqual(fees["crypto"]["maker_fee_rate"], "0.000125")

    def test_fee_schedule_rejects_missing_or_invalid_rates(self):
        with self.assertRaisesRegex(Exception, "missing fee_schedule"):
            _normalize_fee_schedule({}, NOW)
        with self.assertRaisesRegex(Exception, "strictly increasing"):
            _normalize_fee_schedule({"fee_schedule": [{
                "instrument_type": "perpetual", "category": "crypto",
                "taker_fee_rate": "0.0004", "maker_fee_rate": "0.0001",
                "tiers": [
                    {"min_volume_30d": "10", "taker_fee_rate": "0.0003", "maker_fee_rate": "0.0001"},
                    {"min_volume_30d": "10", "taker_fee_rate": "0.0002", "maker_fee_rate": "0.0001"},
                ],
            }]}, NOW)

    def test_funding_timestamps_accept_documented_seconds_and_sdk_milliseconds(self):
        self.assertEqual(_funding_timestamp_ms(1795334400), 1795334400000)
        self.assertEqual(_funding_timestamp_ms(1795334400000), 1795334400000)
        with self.assertRaisesRegex(ValueError, "Unix seconds or milliseconds"):
            _funding_timestamp_ms(1234)

    def test_provider_fetches_bounded_public_funding_settlements(self):
        provider = FakePerpsProvider([instrument()], [ticker()], {7: book()})
        rows = provider.load_funding_history(
            7,
            start_timestamp_ms=1795334400000,
            end_timestamp_ms=1795338000000,
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["funding_rate"], "0.000125")
        self.assertEqual(rows[1]["funding_rate"], "-0.00005")
        call = [row for row in provider.calls if row[0] == "/v1/info/funding"][0]
        self.assertEqual(call[1]["instrument_id"], 7)
        self.assertEqual(call[1]["start_timestamp"], 1795334400000)
        self.assertEqual(call[1]["end_timestamp"], 1795338000000)

    def test_provider_rejects_truncated_public_funding_history(self):
        class TruncatedProvider(FakePerpsProvider):
            def _get_json(self, path, params=None):
                if path == "/v1/info/funding":
                    self.calls.append((path, params))
                    return {
                        "data": [{"funding_rate": "0.0001", "timestamp": 1795334400000}],
                        "more": True,
                    }
                return super()._get_json(path, params)

        provider = TruncatedProvider([instrument()], [ticker()], {7: book()})
        with self.assertRaisesRegex(PerpsAPIError, "truncated"):
            provider.load_funding_history(
                7,
                start_timestamp_ms=1795334400000,
                end_timestamp_ms=1795338000000,
            )

    def test_funding_window_up_to_one_chunk_is_a_single_request(self):
        provider = HourlyFundingProvider()
        start = 1795334400000
        rows = provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + FUNDING_CHUNK_MS)
        self.assertEqual(provider.funding_requests, [(start, start + FUNDING_CHUNK_MS)])
        self.assertEqual(len(rows), 73)  # 72 hours inclusive of both boundary settlements
        degenerate = HourlyFundingProvider()
        degenerate.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start)
        self.assertEqual(degenerate.funding_requests, [(start, start)])

    def test_funding_window_just_over_one_chunk_needs_two_requests(self):
        provider = HourlyFundingProvider()
        start = 1795334400000
        provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + FUNDING_CHUNK_MS + 1)
        self.assertEqual(len(provider.funding_requests), 2)

    def test_fourteen_day_window_is_fetched_in_contiguous_chunks_and_merged(self):
        # The real endpoint cuts one 14-day request at 100 rows (more=true); chunking returns every hourly settlement.
        start = 1795334400000
        end = start + 14 * 86_400_000
        single = HourlyFundingProvider()
        with self.assertRaisesRegex(PerpsAPIError, "truncated"):
            single._load_funding_chunk(7, start, end)  # what the old single request did
        provider = HourlyFundingProvider()
        rows = provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=end)
        self.assertEqual(len(rows), 14 * 24 + 1)
        stamps = [row["timestamp_ms"] for row in rows]
        self.assertEqual(stamps, sorted(set(stamps)))  # sorted, boundary settlements not duplicated
        self.assertEqual(stamps[0], start)
        self.assertEqual(stamps[-1], end)
        self.assertEqual(len(provider.funding_requests), 5)
        self.assertEqual(provider.funding_requests[0][0], start)
        self.assertEqual(provider.funding_requests[-1][1], end)
        for (_, previous_end), (next_start, _) in zip(provider.funding_requests, provider.funding_requests[1:]):
            self.assertEqual(previous_end, next_start)  # no gap and no overlap between chunks
        for chunk_start, chunk_end in provider.funding_requests:
            self.assertLessEqual(chunk_end - chunk_start, FUNDING_CHUNK_MS)
        self.assertTrue(all(row["instrument_id"] == 7 for row in rows))

    def test_chunking_also_works_when_the_endpoint_excludes_the_chunk_end(self):
        provider = HourlyFundingProvider(boundary_rows_in_both_chunks=False)
        start = 1795334400000
        rows = provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + 10 * 86_400_000)
        stamps = [row["timestamp_ms"] for row in rows]
        self.assertEqual(stamps, [start + hour * 3_600_000 for hour in range(10 * 24)] + [])  # each hour exactly once

    def test_a_truncated_chunk_still_fails_the_whole_call(self):
        provider = HourlyFundingProvider(cap=50)  # a 72 h chunk has 73 rows -> more=true
        start = 1795334400000
        with self.assertRaisesRegex(PerpsAPIError, "truncated"):
            provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + 14 * 86_400_000)
        self.assertEqual(len(provider.funding_requests), 1)  # stops at the first incomplete chunk

    def test_chunks_that_disagree_about_one_settlement_fail(self):
        calls = []

        def rate(stamp_s):
            calls.append(stamp_s)
            return "0.0001" if len(calls) <= 73 else "0.0002"  # the boundary settlement is repeated with another rate

        provider = HourlyFundingProvider(rate=rate)
        start = 1795334400000
        with self.assertRaisesRegex(PerpsAPIError, "conflicting"):
            provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + 5 * 86_400_000)

    def test_funding_window_is_bounded(self):
        provider = HourlyFundingProvider()
        start = 1795334400000
        with self.assertRaisesRegex(ValueError, "60 days"):
            provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + FUNDING_MAX_WINDOW_MS + 1)
        rows = provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + FUNDING_MAX_WINDOW_MS)
        self.assertEqual(len(rows), 60 * 24 + 1)
        self.assertEqual(len(provider.funding_requests), 20)  # 60 days / 72 h
        with self.assertRaisesRegex(ValueError, "start must not exceed end"):
            provider.load_funding_history(7, start_timestamp_ms=start + 1, end_timestamp_ms=start)

    def test_rows_outside_a_chunk_window_are_ignored(self):
        class StrayRowProvider(HourlyFundingProvider):
            def _get_json(self, path, params=None):
                payload = super()._get_json(path, params)
                if path == "/v1/info/funding":
                    payload["data"].append({"timestamp": (params["end_timestamp"] // 1000) + 7200, "funding_rate": "9"})
                return payload

        provider = StrayRowProvider()
        start = 1795334400000
        rows = provider.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + 6 * 3_600_000)
        self.assertNotIn("9", {row["funding_rate"] for row in rows})
        self.assertEqual(len(rows), 7)

    def test_funding_arguments_and_response_shape_are_validated(self):
        start = 1795334400000
        provider = HourlyFundingProvider()
        self.assertEqual(len(provider.load_funding_history(0, start_timestamp_ms=start, end_timestamp_ms=start)), 1)  # id 0 is valid
        for bad in (True, -1, "7", 1.5, None):
            with self.assertRaisesRegex(ValueError, "instrument_id"):
                provider.load_funding_history(bad, start_timestamp_ms=start, end_timestamp_ms=start)

        class Shaped(HourlyFundingProvider):
            payload = None

            def _get_json(self, path, params=None):
                return self.payload if path == "/v1/info/funding" else super()._get_json(path, params)

        for payload in ([], {"more": False}, {"data": {}}, {"data": [], "more": "no"}, {"data": ["junk"]}):
            shaped = Shaped()
            shaped.payload = payload
            with self.assertRaises(PerpsAPIError, msg=payload):
                shaped.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + 1000)
        missing_more = Shaped()
        missing_more.payload = {"data": [{"timestamp": start // 1000, "funding_rate": "0.0001"}]}  # no `more` key = complete
        self.assertEqual(len(missing_more.load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=start + 1000)), 1)

    def test_funding_rows_within_one_second_of_the_window_are_kept_and_others_dropped(self):
        start = 1795334400000
        end = start + 10_000

        class Edges(HourlyFundingProvider):
            def _get_json(self, path, params=None):
                if path != "/v1/info/funding":
                    return super()._get_json(path, params)
                return {"data": [
                    {"timestamp": start - 1001, "funding_rate": "1"},
                    {"timestamp": start - 1000, "funding_rate": "2"},
                    {"timestamp": end + 1000, "funding_rate": "3"},
                    {"timestamp": end + 1001, "funding_rate": "4"},
                ], "more": False}

        rows = Edges().load_funding_history(7, start_timestamp_ms=start, end_timestamp_ms=end)
        self.assertEqual([row["funding_rate"] for row in rows], ["2", "3"])

    def test_ticker_requires_nonempty_symbol(self):
        invalid = ticker()
        invalid["symbol"] = " "
        with self.assertRaisesRegex(ValueError, "symbol is required"):
            _normalize_ticker(invalid, 7, NOW, 10)

    def test_provider_rejects_naive_now(self):
        provider = FakePerpsProvider([instrument()], [ticker()], {7: book()})
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            provider.load(now=NOW.replace(tzinfo=None))

    def test_constructor_rejects_unsafe_age_and_depth(self):
        with self.assertRaisesRegex(ValueError, "max_age_seconds"):
            PerpsPublicMarketDataProvider(max_age_seconds=60)
        with self.assertRaisesRegex(ValueError, "depth"):
            PerpsPublicMarketDataProvider(depth=25)


if __name__ == "__main__":
    unittest.main()
