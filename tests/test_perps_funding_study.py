from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import perps_funding_study as study


BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)
EIGHT_HOURS_MS = 8 * 60 * 60 * 1000


def iso_from_ms(timestamp_ms: int) -> str:
    return datetime.fromtimestamp(timestamp_ms / 1000.0, timezone.utc).isoformat()


def create_archive(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE perps_funding_history (
            instrument_id INTEGER NOT NULL,
            funding_timestamp_ms INTEGER NOT NULL,
            funding_rate TEXT NOT NULL,
            received_at TEXT NOT NULL,
            PRIMARY KEY(instrument_id, funding_timestamp_ms)
        );
        CREATE TABLE perps_funding_conflicts (
            instrument_id INTEGER NOT NULL,
            funding_timestamp_ms INTEGER NOT NULL,
            observed_rates_json TEXT NOT NULL DEFAULT '[]',
            first_detected_at TEXT NOT NULL DEFAULT '',
            last_detected_at TEXT NOT NULL DEFAULT '',
            PRIMARY KEY(instrument_id, funding_timestamp_ms)
        );
        CREATE TABLE perps_market_snapshots (
            snapshot_id INTEGER PRIMARY KEY,
            instrument_id INTEGER NOT NULL,
            symbol TEXT NOT NULL,
            category TEXT NOT NULL,
            received_at TEXT NOT NULL,
            ticker_timestamp_ms INTEGER NOT NULL,
            mark_price TEXT NOT NULL,
            instrument_json TEXT NOT NULL
        );
        """
    )
    return connection


def seed_instrument(
    connection: sqlite3.Connection,
    *,
    instrument_id: int = 7,
    symbol: str = "BTC-PERP",
    count: int = 32,
    base: datetime = BASE,
) -> list[int]:
    base_ms = int(base.timestamp() * 1000)
    prices: list[float] = []
    price = 100.0
    funding_timestamps: list[int] = []
    snapshot_id = 1

    for index in range(count):
        funding_ms = base_ms + index * EIGHT_HOURS_MS
        receipt_ms = funding_ms + 60_000
        sign = 1.0 if index % 2 == 0 else -1.0
        # Alternate small and larger settlements to exercise 9/16 bps costs.
        rate = 0.0002 if index % 2 == 0 else -0.0012
        connection.execute(
            """
            INSERT INTO perps_funding_history
            (instrument_id,funding_timestamp_ms,funding_rate,received_at)
            VALUES (?,?,?,?)
            """,
            (instrument_id, funding_ms, str(rate), iso_from_ms(receipt_ms)),
        )
        funding_timestamps.append(funding_ms)

        # Signal-time Mark Price snapshot.
        connection.execute(
            """
            INSERT INTO perps_market_snapshots
            (snapshot_id,instrument_id,symbol,category,received_at,
             ticker_timestamp_ms,mark_price,instrument_json)
            VALUES (?,?,?,?,?,?,?,?)
            """,
            (
                snapshot_id, instrument_id, symbol, "crypto",
                iso_from_ms(receipt_ms), receipt_ms, str(price),
                json.dumps({"funding_interval": "8h"}),
            ),
        )
        snapshot_id += 1

        # One-hour forward mark: sign(funding) is deliberately predictive in
        # this synthetic fixture, with non-constant returns (avoids r == 1).
        one_hour_bps = sign * (1.0 + (index % 3))
        one_hour_price = price * (1.0 + one_hour_bps / study.BPS)
        one_hour_ms = receipt_ms + 60 * 60 * 1000
        connection.execute(
            """
            INSERT INTO perps_market_snapshots
            (snapshot_id,instrument_id,symbol,category,received_at,
             ticker_timestamp_ms,mark_price,instrument_json)
            VALUES (?,?,?,?,?,?,?,?)
            """,
            (
                snapshot_id, instrument_id, symbol, "crypto",
                iso_from_ms(one_hour_ms), one_hour_ms, str(one_hour_price),
                json.dumps({"funding_interval": "8h"}),
            ),
        )
        snapshot_id += 1

        # The next eight-hour baseline doubles as this observation's 8h
        # target. Use the next signal's funding sign for a varied return.
        eight_hour_bps = sign * (8.0 + (index % 3) * 2.0)
        price = price * (1.0 + eight_hour_bps / study.BPS)
        prices.append(price)

    final_ms = base_ms + count * EIGHT_HOURS_MS + 60_000
    connection.execute(
        """
        INSERT INTO perps_market_snapshots
        (snapshot_id,instrument_id,symbol,category,received_at,
         ticker_timestamp_ms,mark_price,instrument_json)
        VALUES (?,?,?,?,?,?,?,?)
        """,
        (
            snapshot_id, instrument_id, symbol, "crypto",
            iso_from_ms(final_ms), final_ms, str(price),
            json.dumps({"funding_interval": "8h"}),
        ),
    )
    connection.commit()
    return funding_timestamps


class FundingStudyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "perps-history.sqlite3"

    def test_funding_stats_cost_coverage_and_read_only_behavior(self):
        connection = create_archive(self.path)
        try:
            seed_instrument(connection)
        finally:
            connection.close()

        before = self.path.read_bytes()
        digest = study.run(self.path)
        after = self.path.read_bytes()

        self.assertEqual(before, after)
        self.assertEqual(digest["status"], "ok")
        self.assertEqual(digest["summary"]["instruments_with_funding"], 1)
        self.assertEqual(
            digest["summary"]["funding_universe_scope"],
            "bounded_discovered_market_sample_not_full_venue_census",
        )
        row = digest["instruments"][0]
        self.assertEqual(row["status"], "ok")
        self.assertEqual(row["funding_observations"], 32)
        self.assertEqual(row["funding_period_source"], "instrument_metadata")
        self.assertEqual(row["funding_period_seconds_estimate"], 28_800.0)
        self.assertAlmostEqual(row["mean_absolute_rate_bps"], 7.0, places=5)
        self.assertEqual(row["sign_reversal_share"], 1.0)
        self.assertAlmostEqual(
            row["cost_coverage"]["9"]["share_single_periods_covering_cost"],
            0.5,
        )
        self.assertEqual(
            row["cost_coverage"]["16"]["share_single_periods_covering_cost"],
            0.0,
        )

    def test_forward_sign_relation_uses_non_overlapping_60m_and_8h_windows(self):
        connection = create_archive(self.path)
        try:
            seed_instrument(connection)
        finally:
            connection.close()

        row = study.run(self.path)["instruments"][0]
        one_hour = row["forward"]["60m"]
        eight_hours = row["forward"]["480m"]

        self.assertEqual(one_hour["sampling"], "non_overlapping_received_at_windows")
        self.assertEqual(eight_hours["sampling"], "non_overlapping_received_at_windows")
        self.assertEqual(one_hour["n"], 32)
        self.assertEqual(eight_hours["n"], 32)
        self.assertGreater(one_hour["correlation"], 0.9)
        self.assertGreater(eight_hours["correlation"], 0.9)
        self.assertIsNotNone(one_hour["t_statistic_non_overlapping"])
        self.assertIsNotNone(eight_hours["t_statistic_non_overlapping"])

    def test_backfilled_rows_in_one_receipt_batch_are_one_predictive_signal(self):
        connection = create_archive(self.path)
        try:
            timestamps = seed_instrument(connection)
            shared_receipt = iso_from_ms(timestamps[1] + 60_000)
            connection.execute(
                "UPDATE perps_funding_history SET received_at=? "
                "WHERE instrument_id=7 AND funding_timestamp_ms=?",
                (shared_receipt, timestamps[0]),
            )
            connection.commit()
        finally:
            connection.close()

        row = study.run(self.path)["instruments"][0]
        self.assertEqual(row["funding_observations"], 32)
        self.assertEqual(row["forward_signal_batches"], 31)
        self.assertLessEqual(row["forward"]["60m"]["n"], 31)
        self.assertLessEqual(row["forward"]["480m"]["n"], 31)

    def test_less_than_30_unconflicted_observations_withholds_all_metrics(self):
        connection = create_archive(self.path)
        try:
            seed_instrument(connection, count=29)
        finally:
            connection.close()

        row = study.run(self.path)["instruments"][0]
        self.assertEqual(row["status"], "insufficient_sample")
        self.assertEqual(row["funding_observations"], 29)
        self.assertIsNone(row["mean_rate_bps"])
        self.assertIsNone(row["annualized_mean_rate_pct_simple"])
        self.assertIsNone(row["sign_reversal_share"])
        self.assertEqual(row["forward"]["60m"]["status"], "insufficient_sample")
        self.assertIsNone(row["forward"]["60m"]["correlation"])
        self.assertIsNone(row["forward"]["480m"]["t_statistic_non_overlapping"])

    def test_conflicted_settlement_is_excluded_before_sample_threshold(self):
        connection = create_archive(self.path)
        try:
            timestamps = seed_instrument(connection, count=30)
            connection.execute(
                """
                INSERT INTO perps_funding_conflicts
                (instrument_id,funding_timestamp_ms,observed_rates_json,
                 first_detected_at,last_detected_at)
                VALUES (?,?,?,?,?)
                """,
                (7, timestamps[0], '["0.0002","0.0003"]',
                 iso_from_ms(timestamps[0] + 60_000),
                 iso_from_ms(timestamps[0] + 120_000)),
            )
            connection.commit()
        finally:
            connection.close()

        digest = study.run(self.path)
        self.assertEqual(digest["summary"]["conflicted_rows"], 1)
        row = digest["instruments"][0]
        self.assertEqual(row["funding_observations"], 29)
        self.assertEqual(row["status"], "insufficient_sample")
        self.assertIsNone(row["median_rate_bps"])

    def test_invalid_rate_and_naive_received_timestamp_are_counted_as_invalid(self):
        connection = create_archive(self.path)
        try:
            timestamps = seed_instrument(connection, count=30)
            connection.execute(
                """
                INSERT INTO perps_funding_history
                (instrument_id,funding_timestamp_ms,funding_rate,received_at)
                VALUES (?,?,?,?)
                """,
                (7, timestamps[-1] + EIGHT_HOURS_MS, "not-a-rate",
                 iso_from_ms(timestamps[-1] + EIGHT_HOURS_MS + 60_000)),
            )
            connection.execute(
                """
                INSERT INTO perps_funding_history
                (instrument_id,funding_timestamp_ms,funding_rate,received_at)
                VALUES (?,?,?,?)
                """,
                (7, timestamps[-1] + 2 * EIGHT_HOURS_MS, "0.0001",
                 "2026-01-20T00:00:00"),
            )
            connection.commit()
        finally:
            connection.close()

        digest = study.run(self.path)
        self.assertEqual(digest["summary"]["invalid_rows"], 2)
        self.assertEqual(digest["instruments"][0]["funding_observations"], 30)
        self.assertEqual(digest["instruments"][0]["status"], "ok")

    def test_missing_required_table_returns_schema_incomplete(self):
        connection = sqlite3.connect(self.path)
        connection.execute(
            "CREATE TABLE perps_funding_history "
            "(instrument_id INTEGER,funding_timestamp_ms INTEGER,funding_rate TEXT,received_at TEXT)"
        )
        connection.commit()
        connection.close()

        digest = study.run(self.path)
        self.assertEqual(digest["status"], "schema_incomplete")
        self.assertIn("perps_funding_conflicts", digest["reason"])

    def test_missing_database_is_reported_without_creation(self):
        missing = Path(self.temp.name) / "does-not-exist.sqlite3"
        digest = study.run(missing)
        self.assertEqual(digest["status"], "database_missing")
        self.assertFalse(missing.exists())

    def test_no_funding_rows_returns_no_data(self):
        connection = create_archive(self.path)
        connection.close()

        digest = study.run(self.path)
        self.assertEqual(digest["status"], "no_data")
        self.assertEqual(digest["instruments"], [])

    def test_metadata_interval_parser_supports_common_units(self):
        self.assertEqual(study._funding_interval_seconds("8h"), 28_800.0)
        self.assertEqual(study._funding_interval_seconds("30m"), 1_800.0)
        self.assertEqual(study._funding_interval_seconds("PT8H"), 28_800.0)
        self.assertIsNone(study._funding_interval_seconds("unknown"))

    def test_funding_study_config_rejects_invalid_thresholds_and_timing(self):
        invalid_configs = (
            {"min_funding_observations": 0},
            {"min_funding_observations": True},
            {"min_forward_observations": 2},
            {"min_forward_observations": False},
            {"forward_horizons_min": ()},
            {"forward_horizons_min": (60, 60)},
            {"forward_horizons_min": (60, 0)},
            {"forward_horizons_min": (True,)},
            {"round_trip_cost_bps": ()},
            {"round_trip_cost_bps": (float("nan"),)},
            {"round_trip_cost_bps": (-1.0,)},
            {"round_trip_cost_bps": (True,)},
            {"round_trip_cost_bps": ("9",)},
            {"max_signal_snapshot_delay_seconds": "90"},
            {"max_signal_snapshot_delay_seconds": float("inf")},
            {"max_signal_snapshot_delay_seconds": 0},
            {"max_snapshot_age_seconds": float("nan")},
            {"max_snapshot_age_seconds": False},
        )
        for values in invalid_configs:
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    study.FundingStudyConfig(**values)

    def test_funding_study_config_accepts_valid_custom_thresholds(self):
        config = study.FundingStudyConfig(
            min_funding_observations=45,
            min_forward_observations=8,
            round_trip_cost_bps=(5.0, 12.5),
            forward_horizons_min=(30, 120, 1440),
            max_signal_snapshot_delay_seconds=90.0,
            max_snapshot_age_seconds=120.0,
        )
        self.assertEqual(config.min_funding_observations, 45)
        self.assertEqual(config.forward_horizons_min, (30, 120, 1440))

    def test_render_calls_results_descriptive_not_significant(self):
        connection = create_archive(self.path)
        try:
            seed_instrument(connection)
        finally:
            connection.close()

        digest = study.run(self.path)
        rendered = "\n".join(study.render(digest))
        self.assertIn("not multiplicity-adjusted", rendered)
        self.assertIn("funding rows follow the worker's bounded discovered-market sample", rendered)
        self.assertIn("BTC-PERP#7", rendered)
        self.assertNotIn("statistically significant", rendered.lower())


if __name__ == "__main__":
    unittest.main()
