import itertools
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from perps_market_data import PerpsAPIError
from perps_market_worker import FUNDING_RESUME_OVERLAP_MS, read_perps_worker_status, run_worker


class FakeStopEvent:
    def __init__(self):
        self.waits = []

    def is_set(self):
        return False

    def wait(self, seconds):
        self.waits.append(seconds)
        return True


class RunningStopEvent(FakeStopEvent):
    """Never stops by itself: run_worker ends only through ``max_cycles``."""

    def wait(self, seconds):
        self.waits.append(seconds)
        return False


class FakeProvider:
    def __init__(self, snapshots=None, error=None, discovery_pool_size=None):
        self.snapshots = snapshots or [{
            "instrument": {
                "instrument_id": 1, "symbol": "BTC-PERP", "category": "crypto"
            },
            "ticker": {
                "instrument_id": 1, "timestamp_ms": 1795334400000,
                "index_price": "100", "mark_price": "100",
                "last_price": "100", "mid_price": "100",
                "open_interest": "10", "funding_rate": "0.0001",
            },
            "book": {
                "instrument_id": 1, "timestamp_ms": 1795334400000,
                "sequence": 1, "best_bid": "99", "best_ask": "101",
                "bids": [{"price": "99", "quantity": "1"}],
                "asks": [{"price": "101", "quantity": "1"}],
            },
            "received_at": "2026-11-22T08:00:00+00:00",
        }]
        self.error = error
        self.discovery_pool_size = (
            max(1, len(self.snapshots))
            if discovery_pool_size is None else discovery_pool_size
        )
        self.last_priority_instrument_ids = []
        self.last_discovery_offset = None

    def load(self, *, priority_instrument_ids=None, discovery_offset=0):
        self.last_priority_instrument_ids = list(priority_instrument_ids or [])
        self.last_discovery_offset = discovery_offset
        if self.error:
            raise self.error
        selected = [
            row["instrument"]["instrument_id"]
            for row in self.snapshots
            if isinstance(row, dict) and isinstance(row.get("instrument"), dict)
        ]
        pool_size = max(1, int(self.discovery_pool_size))
        offset = discovery_offset % pool_size
        metadata = {
            "universe_instrument_count": pool_size,
            "discovery_pool_size": pool_size,
            "discovery_offset": offset,
            "discovery_next_offset": (offset + len(selected)) % pool_size,
            "discovery_selected_instrument_ids": selected,
            "rotation_enabled": pool_size > len(selected),
            "selection_order": "volume_24h_then_open_interest",
        }
        return [{**row, "discovery": metadata} for row in self.snapshots]


class FakeStore:
    def __init__(self):
        self.rows = []
        self.closed = False

    def count(self):
        return len(self.rows)

    def record_snapshots(self, rows):
        self.rows.extend(rows)
        return {
            "inserted": len(rows), "total_snapshots": len(self.rows)
        }

    def close(self):
        self.closed = True


class FakePaperEngine:
    def __init__(self, open_ids=None):
        self.processed = []
        self.entry_permissions = []
        self.open_ids = list(open_ids or [])
        self.flatten_log = []  # ("flatten", bool) and ("process", id), in call order
        self.on_process = None

    def set_flatten_requested(self, requested):
        self.flatten_log.append(("flatten", requested))

    def open_instrument_ids(self):
        return list(self.open_ids)

    def funding_requirements(self, snapshots):
        return []

    def process_snapshot(self, snapshot, history_store, *, allow_new_entries=True):
        self.processed.append(snapshot["instrument"]["instrument_id"])
        self.entry_permissions.append(allow_new_entries)
        self.flatten_log.append(("process", snapshot["instrument"]["instrument_id"]))
        if self.on_process is not None:
            self.on_process()

    def summary(self):
        return {
            "cash": "975",
            "equity": "1000",
            "peak_equity": "1000",
            "isolated_margin_reserved": "25",
            "unrealized_pnl": "0",
            "open_positions": 1,
            "closed_positions": 0,
            "closed_net_pnl": "0",
            "halted": False,
            "halt_reason": None,
            "max_leverage": "2",
            "max_position_notional": "25",
            "max_total_notional": "75",
            "taker_fee_rate_assumption": "0.0005",
            "liquidation_fee_rate_assumption": "0.01",
            "event_counts": {"PAPER_POSITION_OPENED": 1},
            "entry_blocked_reasons": {"spread_too_wide": 7, "max_open_positions": 3},
            "research_only": True,
            "live_execution_enabled": False,
            "order_submission_allowed": False,
            "execution": "none",
            "POLYMARKET_PRIVATE_KEY": "must-not-leak",
        }


class PerpsMarketWorkerTests(unittest.TestCase):
    def test_worker_records_market_data_and_publishes_healthy_status(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            store = FakeStore()
            result = run_worker(
                provider=FakeProvider(),
                store=store,
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                max_cycles=1,
            )
            self.assertEqual(result, 0)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["worker_state"], "healthy")
            self.assertEqual(raw["markets_in_last_snapshot"], 1)
            self.assertGreaterEqual(raw["heartbeat_timeout_seconds"], 365)
            self.assertEqual(raw["markets_with_fee_schedule"], 0)
            self.assertEqual(raw["history_rows"], 1)
            self.assertFalse(raw["live_execution_enabled"])
            self.assertEqual(raw["execution"], "none")
            self.assertEqual(len(store.rows), 1)

    def test_worker_restores_rotating_discovery_cursor_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            first_provider = FakeProvider(discovery_pool_size=4)
            first = run_worker(
                provider=first_provider, store=FakeStore(),
                stop_event=FakeStopEvent(), status_path=target,
                poll_interval_seconds=15, max_cycles=1, backup_function=None,
            )
            self.assertEqual(first, 0)
            self.assertEqual(first_provider.last_discovery_offset, 0)
            raw_first = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw_first["discovery_next_offset"], 1)
            self.assertEqual(raw_first["universe_instrument_count"], 4)

            second_provider = FakeProvider(discovery_pool_size=4)
            second = run_worker(
                provider=second_provider, store=FakeStore(),
                stop_event=FakeStopEvent(), status_path=target,
                poll_interval_seconds=15, max_cycles=1, backup_function=None,
            )
            self.assertEqual(second, 0)
            self.assertEqual(second_provider.last_discovery_offset, 1)
            raw_second = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw_second["discovery_offset"], 1)
            self.assertEqual(raw_second["discovery_next_offset"], 2)

    def _run_one_cycle(self, provider, *, rotating_slots, previous_status=None):
        env = {"PERPS_ROTATING_SLOTS": str(rotating_slots)}
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            if previous_status is not None:
                target.write_text(json.dumps(previous_status), encoding="utf-8")
            with patch.dict(os.environ, env):
                for name in ("PERPS_MARKET_LIMIT", "PERPS_WORKER_HEARTBEAT_TIMEOUT_SECONDS"):
                    os.environ.pop(name, None)
                result = run_worker(
                    provider=provider, store=FakeStore(), stop_event=FakeStopEvent(),
                    status_path=target, poll_interval_seconds=15, max_cycles=1,
                    backup_function=None,
                )
            return result, json.loads(target.read_text(encoding="utf-8"))

    def test_worker_heartbeat_budget_includes_the_rotating_slots(self):
        # 15 s interval x 3 + (20 stable + 10 open positions + 30 rotating) x 8 + 80.
        _, raw = self._run_one_cycle(FakeProvider(), rotating_slots=30)
        self.assertEqual(raw["heartbeat_timeout_seconds"], 605)
        _, raw = self._run_one_cycle(FakeProvider(), rotating_slots=0)
        self.assertEqual(raw["heartbeat_timeout_seconds"], 365)

    def test_worker_builds_the_default_provider_with_the_rotating_slots_setting(self):
        built = []

        class RecordingProvider:
            def __init__(self, **kwargs):
                built.append(kwargs)

            def load(self, *, priority_instrument_ids=None, discovery_offset=0):
                return FakeProvider().load()

        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"PERPS_ROTATING_SLOTS": "5", "PERPS_MARKET_LIMIT": "12"}):
                with patch("perps_market_worker.PerpsPublicMarketDataProvider", RecordingProvider):
                    run_worker(
                        store=FakeStore(), stop_event=FakeStopEvent(),
                        status_path=Path(directory) / "status.json",
                        poll_interval_seconds=15, max_cycles=1, backup_function=None,
                    )
        self.assertEqual(len(built), 1)
        self.assertEqual(built[0]["market_limit"], 12)
        self.assertEqual(built[0]["rotating_slots"], 5)

    def test_worker_advances_a_missing_metadata_cursor_by_the_rotating_slots_only(self):
        class NoMetadataProvider:
            def load(self, *, priority_instrument_ids=None, discovery_offset=0):
                return [
                    {key: value for key, value in row.items() if key != "discovery"}
                    for row in FakeProvider().load()
                ]

        for slots in (0, 3):
            with self.subTest(slots=slots):
                _, raw = self._run_one_cycle(NoMetadataProvider(), rotating_slots=slots)
                self.assertEqual(raw["discovery_next_offset"], slots)

    def test_worker_advances_the_cursor_by_the_rotating_slots_after_a_failed_poll(self):
        for slots in (0, 3):
            with self.subTest(slots=slots):
                result, raw = self._run_one_cycle(
                    FakeProvider(error=RuntimeError("public feed unavailable")),
                    rotating_slots=slots,
                )
                self.assertEqual(result, 1)
                self.assertEqual(raw["discovery_next_offset"], slots)

    def test_worker_rejects_more_than_fifty_contracts_per_poll_but_accepts_exactly_fifty(self):
        def run_with(limit, slots):
            with tempfile.TemporaryDirectory() as directory:
                env = {"PERPS_MARKET_LIMIT": str(limit), "PERPS_ROTATING_SLOTS": str(slots)}
                with patch.dict(os.environ, env):
                    os.environ.pop("PERPS_WORKER_HEARTBEAT_TIMEOUT_SECONDS", None)
                    return run_worker(
                        provider=FakeProvider(), store=FakeStore(), stop_event=FakeStopEvent(),
                        status_path=Path(directory) / "status.json",
                        poll_interval_seconds=15, max_cycles=1, backup_function=None,
                    )

        self.assertEqual(run_with(30, 20), 0)
        with self.assertRaisesRegex(ValueError, "must not exceed 50"):
            run_with(30, 21)

    def _run_engine_cycles(self, engine, *, flatten_file, cycles=1):
        env = {}
        if flatten_file is not None:
            env["PERPS_PAPER_FLATTEN_REQUEST_FILE"] = str(flatten_file)
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, env):
                if flatten_file is None:
                    os.environ.pop("PERPS_PAPER_FLATTEN_REQUEST_FILE", None)
                return run_worker(
                    provider=FakeProvider(), store=FakeStore(), paper_engine=engine,
                    paper_engine_enabled=True,
                    stop_event=RunningStopEvent() if cycles > 1 else FakeStopEvent(),
                    status_path=Path(directory) / "status.json",
                    poll_interval_seconds=15, max_cycles=cycles, backup_function=None,
                )

    def test_worker_passes_the_flatten_request_file_state_to_the_engine_before_processing(self):
        with tempfile.TemporaryDirectory() as directory:
            flag = Path(directory) / "flatten"
            engine = FakePaperEngine()
            self._run_engine_cycles(engine, flatten_file=flag)
            self.assertEqual(engine.flatten_log[0], ("flatten", False))
            self.assertIn(("process", 1), engine.flatten_log)
            flag.write_text("", encoding="utf-8")
            engine = FakePaperEngine()
            self._run_engine_cycles(engine, flatten_file=flag)
            self.assertEqual(engine.flatten_log[0], ("flatten", True))
            self.assertLess(
                engine.flatten_log.index(("flatten", True)), engine.flatten_log.index(("process", 1))
            )

    def test_worker_follows_the_flatten_request_file_as_it_appears_and_is_withdrawn(self):
        with tempfile.TemporaryDirectory() as directory:
            flag = Path(directory) / "flatten"
            engine = FakePaperEngine()
            cycle = {"n": 0}

            def toggle():
                cycle["n"] += 1
                if cycle["n"] == 1:
                    flag.write_text("", encoding="utf-8")
                elif cycle["n"] == 2:
                    flag.unlink()

            engine.on_process = toggle
            self._run_engine_cycles(engine, flatten_file=flag, cycles=3)
            requests = [value for kind, value in engine.flatten_log if kind == "flatten"]
            self.assertEqual(requests, [False, True, False])

    def test_worker_without_a_flatten_request_file_never_touches_the_engine_flag(self):
        engine = FakePaperEngine()
        self._run_engine_cycles(engine, flatten_file=None)
        self.assertEqual([kind for kind, _ in engine.flatten_log], ["process"])

    def test_worker_ignores_a_flatten_path_that_is_not_a_file_and_old_engines_without_the_method(self):
        with tempfile.TemporaryDirectory() as directory:
            engine = FakePaperEngine()
            self._run_engine_cycles(engine, flatten_file=Path(directory))  # a directory, not a file
            self.assertEqual(engine.flatten_log[0], ("flatten", False))

            class LegacyEngine(FakePaperEngine):
                set_flatten_requested = None

            legacy = LegacyEngine()
            flag = Path(directory) / "flatten"
            flag.write_text("", encoding="utf-8")
            self.assertEqual(self._run_engine_cycles(legacy, flatten_file=flag), 0)
            self.assertEqual(legacy.processed, [1])

    def test_worker_reports_rotation_as_disabled_when_no_rotating_slots_are_configured(self):
        provider = FakeProvider(error=RuntimeError("public feed unavailable"))
        previous = {
            "schema_version": 1, "discovery_next_offset": 2, "discovery_pool_size": 40,
        }
        _, raw = self._run_one_cycle(provider, rotating_slots=0, previous_status=previous)
        self.assertFalse(raw["discovery_rotation_enabled"])
        _, raw = self._run_one_cycle(
            FakeProvider(error=RuntimeError("public feed unavailable")),
            rotating_slots=4, previous_status=previous,
        )
        self.assertTrue(raw["discovery_rotation_enabled"])

    def test_status_reader_rejects_malformed_discovery_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            target.write_text(json.dumps({
                "schema_version": 1,
                "enabled": True,
                "worker_state": "healthy",
                "discovery_pool_size": 4,
                "discovery_selected_instrument_ids": [1, True],
                "universe_coverage_pct": 101.0,
            }), encoding="utf-8")
            result = read_perps_worker_status(target)
            self.assertEqual(result["worker_state"], "unknown")
            self.assertEqual(result["last_error"], "status_file_invalid")

    def test_worker_runs_optional_perps_paper_engine_after_archiving_public_snapshots(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            store = FakeStore()
            engine = FakePaperEngine()
            result = run_worker(
                provider=FakeProvider(snapshots=[{
                    **FakeProvider().snapshots[0],
                    "fees": {
                        "taker_fee_rate": "0.0004",
                        "maker_fee_rate": "0.0001",
                        "source": "public_perps_fee_schedule",
                    },
                }]),
                store=store,
                paper_engine=engine,
                paper_engine_enabled=True,
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                max_cycles=1,
            )
            self.assertEqual(result, 0)
            self.assertEqual(engine.processed, [1])
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertTrue(raw["paper_engine_enabled"])
            self.assertEqual(raw["paper_engine_state"], "healthy")
            self.assertEqual(raw["paper_engine"]["open_positions"], 1)
            self.assertFalse(raw["paper_engine"]["live_execution_enabled"])
            sanitized = read_perps_worker_status(target)
            self.assertEqual(sanitized["paper_engine_state"], "healthy")
            self.assertEqual(sanitized["paper_engine"]["equity"], "1000")
            self.assertFalse(sanitized["paper_engine"]["order_submission_allowed"])
            self.assertNotIn("POLYMARKET_PRIVATE_KEY", sanitized["paper_engine"])
            # The /perps-paper endpoint serves this sanitized view, so the reasons must survive it end to end.
            self.assertEqual(
                sanitized["paper_engine"]["entry_blocked_reasons"],
                {"spread_too_wide": 7, "max_open_positions": 3},
            )

    def test_worker_reports_fee_coverage_by_category_and_missing_symbols(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            missing = {
                **FakeProvider().snapshots[0],
                "instrument": {
                    **FakeProvider().snapshots[0]["instrument"],
                    "symbol": "BTC-PERP",
                    "category": "crypto",
                },
                "fees": {},
            }
            verified = {
                **FakeProvider().snapshots[0],
                "instrument": {
                    **FakeProvider().snapshots[0]["instrument"],
                    "instrument_id": 2,
                    "symbol": "ETH-PERP",
                    "category": "crypto",
                },
                "fees": {
                    "taker_fee_rate": "0.0004",
                    "source": "public_perps_fee_schedule",
                },
            }
            result = run_worker(
                provider=FakeProvider(snapshots=[missing, verified]),
                store=FakeStore(),
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                max_cycles=1,
                backup_function=None,
            )
            self.assertEqual(result, 0)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(
                raw["fee_coverage_by_category"],
                {"crypto": {"markets": 2, "verified": 1, "missing": 1}},
            )
            self.assertEqual(
                raw["markets_missing_fee_schedule"],
                [{"symbol": "BTC-PERP", "category": "crypto"}],
            )
            safe = read_perps_worker_status(target)
            self.assertEqual(safe["fee_coverage_by_category"], raw["fee_coverage_by_category"])
            self.assertEqual(safe["markets_missing_fee_schedule"], raw["markets_missing_fee_schedule"])
            self.assertFalse(safe["live_execution_enabled"])

    def test_status_reader_drops_invalid_fee_coverage_and_limits_missing_symbols(self):
        from perps_market_worker import _sanitize_fee_coverage_by_category, _sanitize_missing_fee_markets

        self.assertEqual(
            _sanitize_fee_coverage_by_category({
                "crypto": {"markets": 3, "verified": 2, "missing": 1},
                "bad-count": {"markets": True, "verified": 1, "missing": 0},
                "bad-sum": {"markets": 3, "verified": 2, "missing": 0},
                "bad-shape": ["ignored"],
            }),
            {"crypto": {"markets": 3, "verified": 2, "missing": 1}},
        )
        rows = [{"symbol": f"COIN{i}-PERP", "category": "crypto"} for i in range(25)]
        rows.append({"symbol": "ignored", "category": 7})
        cleaned = _sanitize_missing_fee_markets(rows)
        self.assertEqual(len(cleaned), 20)
        self.assertEqual(cleaned[0], {"symbol": "COIN0-PERP", "category": "crypto"})

    def test_activity_summary_reports_coverage_and_distribution_without_guessing_units(self):
        from decimal import Decimal
        from perps_market_worker import _summarize_market_activity, _sanitize_market_activity

        digest = _summarize_market_activity([
            {"ticker": {"volume_24h": "1000", "open_interest": "250"}},
            {"ticker": {"volume_24h": "3000", "open_interest": "750"}},
            {"ticker": {"volume_24h": None, "open_interest": "bad"}},
        ])
        self.assertEqual(digest["markets_scanned"], 3)
        self.assertEqual(digest["markets_with_both"], 2)
        self.assertEqual(digest["markets_missing_any"], 1)
        self.assertEqual(digest["volume_24h"]["median"], "2000")
        self.assertEqual(digest["open_interest"]["median"], "500")
        self.assertIn("not normalized", digest["source_units"])
        sanitized = _sanitize_market_activity(digest)
        self.assertEqual(sanitized["volume_24h"]["max"], "3000")
        self.assertEqual(sanitized["open_interest"]["count"], 2)

    def test_activity_summary_ignores_negative_boolean_nan_and_malformed_values(self):
        from perps_market_worker import _summarize_market_activity

        digest = _summarize_market_activity([
            {"ticker": {"volume_24h": "-1", "open_interest": True}},
            {"ticker": {"volume_24h": "NaN", "open_interest": "Infinity"}},
            {"ticker": {"volume_24h": "5", "open_interest": "10"}},
        ])
        self.assertEqual(digest["volume_24h"]["count"], 1)
        self.assertEqual(digest["open_interest"]["count"], 1)
        self.assertEqual(digest["markets_with_both"], 1)
        self.assertEqual(digest["markets_missing_any"], 2)

    def test_sanitizer_keeps_only_well_formed_entry_blocked_reasons(self):
        from perps_market_worker import _sanitize_paper_summary

        many = {f"reason_{index:02d}": index for index in range(20)}
        cleaned = _sanitize_paper_summary({
            "entry_blocked_reasons": {
                **many, "negative": -1, "boolean": True, "text": "5", ("tuple",): 3, "x" * 200: 4,
            },
        })
        reasons = cleaned["entry_blocked_reasons"]
        self.assertLessEqual(len(reasons), 12)
        self.assertTrue(all(isinstance(k, str) and len(k) <= 80 for k in reasons))
        self.assertTrue(all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in reasons.values()))
        self.assertNotIn("negative", reasons)
        self.assertNotIn("boolean", reasons)
        self.assertNotIn("text", reasons)
        self.assertNotIn("entry_blocked_reasons", _sanitize_paper_summary({"entry_blocked_reasons": ["a"]}))

    def test_worker_prioritizes_open_positions_and_blocks_all_new_entries_if_one_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            snapshot = {
                **FakeProvider().snapshots[0],
                "fees": {
                    "taker_fee_rate": "0.0004",
                    "maker_fee_rate": "0.0001",
                    "source": "public_perps_fee_schedule",
                },
            }
            provider = FakeProvider(snapshots=[snapshot])
            engine = FakePaperEngine(open_ids=[2])
            result = run_worker(
                provider=provider,
                store=FakeStore(),
                paper_engine=engine,
                paper_engine_enabled=True,
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                max_cycles=1,
                backup_function=None,
            )

            self.assertEqual(result, 0)
            self.assertEqual(provider.last_priority_instrument_ids, [2])
            self.assertEqual(engine.processed, [1])
            self.assertEqual(engine.entry_permissions, [False])
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["paper_engine_state"], "degraded")
            self.assertEqual(
                raw["paper_engine_degraded_reason"],
                "open_position_market_data_missing",
            )
            self.assertEqual(raw["open_position_instruments_missing"], [2])
            safe = read_perps_worker_status(target)
            self.assertEqual(safe["open_position_instruments_missing"], [2])
            self.assertEqual(safe["paper_engine_state"], "degraded")

    def test_enabled_paper_engine_degrades_when_no_verified_fee_schedule_is_available(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            engine = FakePaperEngine()
            result = run_worker(
                provider=FakeProvider(),  # no public fee metadata
                store=FakeStore(),
                paper_engine=engine,
                paper_engine_enabled=True,
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                max_cycles=1,
                backup_function=None,
            )
            self.assertEqual(result, 0)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["worker_state"], "healthy")
            self.assertEqual(raw["paper_engine_state"], "degraded")
            self.assertEqual(raw["paper_engine_degraded_reason"], "no_verified_fee_schedule")
            self.assertEqual(raw["markets_with_fee_schedule"], 0)
            safe = read_perps_worker_status(target)
            self.assertEqual(safe["paper_engine_state"], "degraded")
            self.assertEqual(safe["paper_engine_degraded_reason"], "no_verified_fee_schedule")
            self.assertFalse(safe["paper_engine"]["order_submission_allowed"])

    def test_worker_backups_perps_position_ledger_and_funding_history_together(self):
        import os
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "status.json"
            paper_db = root / "perps_paper.sqlite3"
            market_db = root / "perps_market_history.sqlite3"
            journal_db = root / "perps_order_journal.sqlite3"
            paper_db.write_bytes(b"paper database placeholder")
            market_db.write_bytes(b"market history placeholder")
            journal_db.write_bytes(b"perps order journal placeholder")
            store = FakeStore()
            engine = FakePaperEngine()
            calls = []

            def fake_backup(paths, backup_directory, *, retain):
                calls.append((list(paths), Path(backup_directory), retain))
                return {
                    "created_at": "2026-11-22T08:00:00+00:00",
                    "manifest_name": "perps-backup-manifest.json",
                    "files": [
                        {"source_name": paper_db.name, "backup_name": "paper.sqlite3"},
                        {"source_name": market_db.name, "backup_name": "history.sqlite3"},
                        {"source_name": journal_db.name, "backup_name": "perps-journal.sqlite3"},
                    ],
                    "skipped_missing_sources": [],
                }

            with patch.dict(os.environ, {
                "PERPS_PAPER_DB": str(paper_db),
                "PERPS_MARKET_HISTORY_DB": str(market_db),
                "PERPS_ORDER_JOURNAL_DB": str(journal_db),
                "PERPS_BACKUP_DIRECTORY": str(root / "backups"),
            }, clear=False):
                result = run_worker(
                    provider=FakeProvider(),
                    store=store,
                    paper_engine=engine,
                    paper_engine_enabled=True,
                    backup_function=fake_backup,
                    stop_event=FakeStopEvent(),
                    status_path=target,
                    poll_interval_seconds=15,
                    backup_interval_hours=6,
                    backup_retain=7,
                    max_cycles=1,
                )

            self.assertEqual(result, 0)
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0][0], [paper_db, market_db, journal_db])
            self.assertEqual(calls[0][1], root / "backups")
            self.assertEqual(calls[0][2], 7)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["backup_files_last_run"], 3)
            self.assertEqual(raw["backup_files_expected_last_run"], 3)
            self.assertTrue(raw["perps_order_journal_present"])
            self.assertTrue(raw["perps_order_journal_backed_up"])
            self.assertEqual(raw["last_backup_manifest_name"], "perps-backup-manifest.json")
            self.assertIsNone(raw["backup_error_type"])
            safe = read_perps_worker_status(target)
            self.assertEqual(safe["backup_files_last_run"], 3)
            self.assertEqual(safe["backup_files_expected_last_run"], 3)
            self.assertTrue(safe["perps_order_journal_present"])
            self.assertTrue(safe["perps_order_journal_backed_up"])
            self.assertEqual(safe["backup_consecutive_failures"], 0)

    def test_worker_keeps_the_optional_uninitialized_perps_journal_out_of_backup_sources(self):
        import os
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paper_db = root / "perps_paper.sqlite3"
            market_db = root / "perps_market_history.sqlite3"
            journal_db = root / "perps_order_journal.sqlite3"
            paper_db.write_bytes(b"paper database placeholder")
            market_db.write_bytes(b"market history placeholder")
            calls = []

            def fake_backup(paths, backup_directory, *, retain):
                calls.append(list(paths))
                return {
                    "created_at": "2026-11-22T08:00:00+00:00",
                    "manifest_name": "perps-backup-manifest.json",
                    "files": [
                        {"source_name": paper_db.name, "backup_name": "paper.sqlite3"},
                        {"source_name": market_db.name, "backup_name": "history.sqlite3"},
                    ],
                    "skipped_missing_sources": [],
                }

            with patch.dict(os.environ, {
                "PERPS_PAPER_DB": str(paper_db),
                "PERPS_MARKET_HISTORY_DB": str(market_db),
                "PERPS_ORDER_JOURNAL_DB": str(journal_db),
            }, clear=False):
                result = run_worker(
                    provider=FakeProvider(),
                    store=FakeStore(),
                    paper_engine=FakePaperEngine(),
                    paper_engine_enabled=True,
                    backup_function=fake_backup,
                    stop_event=FakeStopEvent(),
                    status_path=root / "status.json",
                    poll_interval_seconds=15,
                    max_cycles=1,
                )

            self.assertEqual(result, 0)
            self.assertEqual(calls, [[paper_db, market_db]])
            status = read_perps_worker_status(root / "status.json")
            self.assertFalse(status["perps_order_journal_present"])
            self.assertFalse(status["perps_order_journal_backed_up"])
            self.assertEqual(status["backup_files_last_run"], 2)
            self.assertEqual(status["backup_files_expected_last_run"], 2)
            self.assertIsNone(status["backup_error_type"])

    def test_newly_created_perps_journal_triggers_backup_before_six_hour_interval(self):
        import os
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paper_db = root / "perps_paper.sqlite3"
            market_db = root / "perps_market_history.sqlite3"
            journal_db = root / "perps_order_journal.sqlite3"
            paper_db.write_bytes(b"paper database placeholder")
            market_db.write_bytes(b"market history placeholder")

            class CreateJournalAfterFirstCycle:
                def __init__(self):
                    self.wait_calls = 0

                def is_set(self):
                    return False

                def wait(self, seconds):
                    self.wait_calls += 1
                    if self.wait_calls == 1:
                        journal_db.write_bytes(b"newly created perps order journal")
                        return False
                    return True

            calls = []

            def fake_backup(paths, backup_directory, *, retain):
                source_paths = list(paths)
                calls.append(source_paths)
                return {
                    "created_at": f"2026-11-22T08:00:0{len(calls)}+00:00",
                    "manifest_name": f"perps-backup-{len(calls)}.json",
                    "files": [
                        {"source_name": path.name, "backup_name": f"{path.stem}-{len(calls)}.sqlite3"}
                        for path in source_paths
                    ],
                    "skipped_missing_sources": [],
                }

            with patch.dict(os.environ, {
                "PERPS_PAPER_DB": str(paper_db),
                "PERPS_MARKET_HISTORY_DB": str(market_db),
                "PERPS_ORDER_JOURNAL_DB": str(journal_db),
            }, clear=False):
                result = run_worker(
                    provider=FakeProvider(),
                    store=FakeStore(),
                    paper_engine=FakePaperEngine(),
                    paper_engine_enabled=True,
                    backup_function=fake_backup,
                    stop_event=CreateJournalAfterFirstCycle(),
                    status_path=root / "status.json",
                    poll_interval_seconds=15,
                    backup_interval_hours=6,
                    max_cycles=2,
                )

            self.assertEqual(result, 0)
            self.assertEqual(calls, [
                [paper_db, market_db],
                [paper_db, market_db, journal_db],
            ])
            status = read_perps_worker_status(root / "status.json")
            self.assertTrue(status["perps_order_journal_present"])
            self.assertTrue(status["perps_order_journal_backed_up"])
            self.assertEqual(status["backup_files_last_run"], 3)
            self.assertEqual(status["backup_files_expected_last_run"], 3)
            self.assertEqual(status["last_backup_manifest_name"], "perps-backup-2.json")

    def test_worker_fetches_and_persists_exact_funding_before_engine_processing(self):
        class OrderedProvider(FakeProvider):
            def __init__(self):
                super().__init__()
                self.order = []

            def load_funding_history(self, instrument_id, *, start_timestamp_ms, end_timestamp_ms):
                self.order.append("fetch_funding")
                self.asserted_window = (instrument_id, start_timestamp_ms, end_timestamp_ms)
                return [{
                    "instrument_id": instrument_id,
                    "timestamp_ms": start_timestamp_ms,
                    "funding_rate": "0.00025",
                }]

        class OrderedStore(FakeStore):
            def __init__(self, order):
                super().__init__()
                self.order = order
                self.funding_rows = []

            def record_funding_history(self, instrument_id, entries, *, received_at=None):
                self.order.append("persist_funding")
                self.funding_rows.extend(entries)
                return {"received": len(entries), "inserted": len(entries), "duplicates": 0}

        class OrderedEngine(FakePaperEngine):
            def __init__(self, order):
                super().__init__()
                self.order = order

            def funding_requirements(self, snapshots):
                return [{
                    "instrument_id": 1,
                    "start_timestamp_ms": 1795334400000,
                    "end_timestamp_ms": 1795338000000,
                }]

            def process_snapshot(self, snapshot, history_store, *, allow_new_entries=True):
                self.order.append("process_snapshot")
                super().process_snapshot(
                    snapshot,
                    history_store,
                    allow_new_entries=allow_new_entries,
                )

        with tempfile.TemporaryDirectory() as directory:
            order = []
            provider = OrderedProvider()
            store = OrderedStore(order)
            engine = OrderedEngine(order)
            provider.order = order
            result = run_worker(
                provider=provider,
                store=store,
                paper_engine=engine,
                paper_engine_enabled=True,
                stop_event=FakeStopEvent(),
                status_path=Path(directory) / "status.json",
                poll_interval_seconds=15,
                max_cycles=1,
                backup_function=None,
            )
            self.assertEqual(result, 0)
            self.assertEqual(order, ["fetch_funding", "persist_funding", "process_snapshot"])
            self.assertEqual(store.funding_rows[0]["funding_rate"], "0.00025")

    def test_worker_deduplicates_exact_funding_requirements_per_cycle(self):
        class CountingProvider(FakeProvider):
            def __init__(self):
                super().__init__()
                self.funding_calls = []

            def load_funding_history(self, instrument_id, *, start_timestamp_ms, end_timestamp_ms):
                self.funding_calls.append((instrument_id, start_timestamp_ms, end_timestamp_ms))
                return [{
                    "instrument_id": instrument_id,
                    "timestamp_ms": start_timestamp_ms,
                    "funding_rate": "0.00025",
                }]

        class DuplicateRequirementEngine(FakePaperEngine):
            def funding_requirements(self, snapshots):
                request = {
                    "instrument_id": 1,
                    "start_timestamp_ms": 1795334400000,
                    "end_timestamp_ms": 1795338000000,
                }
                return [request, dict(request)]

        with tempfile.TemporaryDirectory() as directory:
            provider = CountingProvider()
            store = FakeStore()

            def persist(instrument_id, entries, *, received_at=None):
                store.persisted_funding = list(entries)
                return {"received": len(entries), "inserted": len(entries), "duplicates": 0}

            store.record_funding_history = persist
            result = run_worker(
                provider=provider,
                store=store,
                paper_engine=DuplicateRequirementEngine(),
                paper_engine_enabled=True,
                backup_function=None,
                stop_event=FakeStopEvent(),
                status_path=Path(directory) / "status.json",
                poll_interval_seconds=15,
                max_cycles=1,
            )
            self.assertEqual(result, 0)
            self.assertEqual(len(provider.funding_calls), 1)
            self.assertEqual(len(store.persisted_funding), 1)

    def test_perps_backup_failure_is_reported_with_bounded_retry(self):
        import os
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paper_db = root / "perps_paper.sqlite3"
            market_db = root / "perps_market_history.sqlite3"
            paper_db.write_bytes(b"paper")
            market_db.write_bytes(b"history")
            status_file = root / "status.json"

            def failed_backup(*args, **kwargs):
                raise OSError("simulated disk full")

            with patch.dict(os.environ, {
                "PERPS_PAPER_DB": str(paper_db),
                "PERPS_MARKET_HISTORY_DB": str(market_db),
            }, clear=False):
                result = run_worker(
                    provider=FakeProvider(),
                    store=FakeStore(),
                    paper_engine=FakePaperEngine(),
                    paper_engine_enabled=True,
                    backup_function=failed_backup,
                    stop_event=FakeStopEvent(),
                    status_path=status_file,
                    poll_interval_seconds=15,
                    max_cycles=1,
                )

            self.assertEqual(result, 0)
            raw = json.loads(status_file.read_text(encoding="utf-8"))
            self.assertEqual(raw["backup_error_type"], "OSError")
            self.assertEqual(raw["backup_consecutive_failures"], 1)
            self.assertEqual(raw["backup_retry_delay_seconds"], 60)
            safe = read_perps_worker_status(status_file)
            self.assertEqual(safe["backup_error_type"], "OSError")
            self.assertEqual(safe["backup_retry_delay_seconds"], 60)

    def test_worker_exits_after_bounded_consecutive_failures_for_supervisor_restart(self):
        class ContinueStopEvent:
            def is_set(self):
                return False

            def wait(self, seconds):
                return False

        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            result = run_worker(
                provider=FakeProvider(error=RuntimeError("persistent upstream outage")),
                store=FakeStore(),
                stop_event=ContinueStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                backup_function=None,
                max_consecutive_failures=2,
            )
            self.assertEqual(result, 1)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["worker_state"], "degraded")
            self.assertEqual(raw["consecutive_failures"], 2)
            self.assertIn("persistent upstream outage", raw["last_error"])

    def test_worker_counts_only_snapshots_with_public_fee_schedule(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = FakeProvider(snapshots=[
                {
                    **FakeProvider().snapshots[0],
                    "fees": {
                        "source": "public_perps_fee_schedule",
                        "taker_fee_rate": "0.0004",
                        "maker_fee_rate": "0.0001",
                    },
                },
                {**FakeProvider().snapshots[0], "instrument": {
                    "instrument_id": 2, "symbol": "ETH-PERP", "category": "crypto"
                }},
            ])
            result = run_worker(
                provider=provider,
                store=FakeStore(),
                stop_event=FakeStopEvent(),
                status_path=Path(directory) / "status.json",
                poll_interval_seconds=15,
                max_cycles=1,
            )
            self.assertEqual(result, 0)
            status = read_perps_worker_status(Path(directory) / "status.json")
            self.assertEqual(status["markets_in_last_snapshot"], 2)
            self.assertEqual(status["markets_with_fee_schedule"], 1)

    def test_worker_marks_degraded_and_returns_failure_when_data_is_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            store = FakeStore()
            result = run_worker(
                provider=FakeProvider(error=RuntimeError("public feed unavailable")),
                store=store,
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                max_cycles=1,
            )
            self.assertEqual(result, 1)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["worker_state"], "degraded")
            self.assertIn("public feed unavailable", raw["last_error"])
            self.assertEqual(raw["consecutive_failures"], 1)
            self.assertEqual(store.rows, [])

    def test_worker_records_retention_policy_and_prunes_expired_history(self):
        class RetentionStore(FakeStore):
            def __init__(self):
                super().__init__()
                self.prune_calls = []

            def prune_before(self, cutoff):
                self.prune_calls.append(cutoff)
                return {"deleted": 2, "remaining": len(self.rows)}

        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            store = RetentionStore()
            result = run_worker(
                provider=FakeProvider(),
                store=store,
                stop_event=FakeStopEvent(),
                status_path=target,
                poll_interval_seconds=15,
                history_retention_days=14,
                max_cycles=1,
            )
            self.assertEqual(result, 0)
            self.assertEqual(len(store.prune_calls), 1)
            raw = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(raw["history_retention_days"], 14)
            self.assertEqual(raw["expired_rows_pruned_total"], 2)
            self.assertEqual(raw["history_rows"], 1)

    def test_status_reader_rejects_boolean_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            target.write_text(json.dumps({
                "schema_version": 1,
                "enabled": True,
                "worker_state": "healthy",
                "consecutive_failures": True,
            }), encoding="utf-8")
            result = read_perps_worker_status(target)
            self.assertEqual(result["worker_state"], "unknown")
            self.assertEqual(result["last_error"], "status_file_invalid")

    def test_status_reader_drops_unexpected_and_sensitive_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            target.write_text(json.dumps({
                "schema_version": 1,
                "enabled": True,
                "worker_state": "healthy",
                "last_heartbeat_at": "2026-11-22T08:00:00+00:00",
                "last_success_at": "2026-11-22T08:00:00+00:00",
                "consecutive_failures": 0,
                "markets_in_last_snapshot": 3,
                "snapshots_inserted_total": 4,
                "history_rows": 4,
                "poll_interval_seconds": 30,
                "paper_engine_enabled": True,
                "paper_engine_state": "healthy",
                "paper_engine": {
                    "cash": "950.00",
                    "open_notional": "45.50",
                    "effective_leverage": "0.0479",
                    "peak_drawdown_pct": "1.25",
                    "daily_pnl_pct": "-0.75",
                    "closed_positions": 4,
                    "performance": {
                        "closed_trades": 4,
                        "winning_trades": 3,
                        "losing_trades": 1,
                        "breakeven_trades": 0,
                        "win_rate_pct": "75.00",
                        "gross_closed_pnl": "20.0",
                        "net_closed_pnl_after_fees_and_funding": "18.5",
                        "net_expectancy_per_closed_trade": "4.625",
                        "profit_factor": "3.25",
                        "profit_factor_status": "calculated",
                        "entry_fees_paid": "0.4",
                        "exit_fees_paid": "0.5",
                        "liquidation_fees_paid": "0",
                        "total_fees_paid": "0.9",
                        "funding_paid": "0.6",
                        "descriptive_only": False,
                        "out_of_sample_validated": True,
                        "live_execution_eligible": True,
                        "private_key": "must-never-pass",
                    },
                },
                "POLYMARKET_PRIVATE_KEY": "never-expose",
                "unknown_field": "discard",
            }), encoding="utf-8")
            result = read_perps_worker_status(target)
            self.assertTrue(result["enabled"])
            self.assertEqual(result["markets_in_last_snapshot"], 3)
            self.assertEqual(result["heartbeat_timeout_seconds"], 180)
            self.assertFalse(result["live_execution_enabled"])
            self.assertEqual(result["paper_engine"]["open_notional"], "45.50")
            self.assertEqual(result["paper_engine"]["effective_leverage"], "0.0479")
            self.assertEqual(result["paper_engine"]["peak_drawdown_pct"], "1.25")
            self.assertEqual(result["paper_engine"]["daily_pnl_pct"], "-0.75")
            performance = result["paper_engine"]["performance"]
            self.assertEqual(performance["closed_trades"], 4)
            self.assertEqual(performance["winning_trades"], 3)
            self.assertEqual(performance["win_rate_pct"], "75.00")
            self.assertEqual(performance["net_closed_pnl_after_fees_and_funding"], "18.5")
            self.assertEqual(performance["profit_factor"], "3.25")
            self.assertTrue(performance["descriptive_only"])
            self.assertFalse(performance["out_of_sample_validated"])
            self.assertFalse(performance["live_execution_eligible"])
            self.assertNotIn("private_key", performance)
            self.assertNotIn("POLYMARKET_PRIVATE_KEY", result)
            self.assertNotIn("unknown_field", result)

    def test_funding_research_archives_every_sampled_instrument_without_open_positions(self):
        class ResearchProvider(FakeProvider):
            def __init__(self):
                first = FakeProvider().snapshots[0]
                second = {
                    **first,
                    "instrument": {
                        **first["instrument"],
                        "instrument_id": 2,
                        "symbol": "ETH-PERP",
                    },
                    "ticker": {**first["ticker"], "instrument_id": 2},
                    "book": {**first["book"], "instrument_id": 2, "sequence": 2},
                }
                super().__init__(snapshots=[first, second])
                self.funding_calls = []

            def load_funding_history(self, instrument_id, *, start_timestamp_ms, end_timestamp_ms):
                self.funding_calls.append((instrument_id, start_timestamp_ms, end_timestamp_ms))
                return [{
                    "instrument_id": instrument_id,
                    "timestamp_ms": start_timestamp_ms,
                    "funding_rate": "0.00025",
                }]

        class ResearchStore(FakeStore):
            def __init__(self):
                super().__init__()
                self.funding_rows = []

            def record_funding_history(self, instrument_id, entries, *, received_at=None):
                self.funding_rows.extend(entries)
                return {
                    "received": len(entries),
                    "inserted": len(entries),
                    "duplicates": 0,
                    "conflicts": 0,
                }

        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            "PERPS_FUNDING_RESEARCH_ENABLED": "true",
            "PERPS_FUNDING_RESEARCH_INTERVAL_SECONDS": "300",
            "PERPS_FUNDING_RESEARCH_LOOKBACK_DAYS": "14",
        }, clear=True):
            provider = ResearchProvider()
            store = ResearchStore()
            status_path = Path(directory) / "status.json"
            result = run_worker(
                provider=provider,
                store=store,
                paper_engine_enabled=False,
                stop_event=FakeStopEvent(),
                status_path=status_path,
                poll_interval_seconds=15,
                max_cycles=1,
                backup_function=None,
            )
            self.assertEqual(result, 0)
            self.assertEqual([call[0] for call in provider.funding_calls], [1, 2])
            for _, start_ms, end_ms in provider.funding_calls:
                self.assertEqual(end_ms - start_ms, 14 * 86_400_000)
            self.assertEqual(len(store.funding_rows), 2)
            status = read_perps_worker_status(status_path)
            research = status["funding_research"]
            self.assertTrue(research["enabled"])
            self.assertEqual(research["status"], "healthy")
            self.assertEqual(research["instruments_attempted"], 2)
            self.assertEqual(research["instruments_succeeded"], 2)
            self.assertEqual(research["instruments_with_settlements"], 2)
            self.assertEqual(research["instruments_without_settlements"], 0)
            self.assertEqual(research["settlements_inserted_last_run"], 2)
            self.assertEqual(research["settlements_duplicates_last_run"], 0)
            self.assertEqual(research["settlements_conflicts_last_run"], 0)
            self.assertIsNotNone(research["last_success_at"])
            self.assertFalse(status["live_execution_enabled"])

    def _funding_cycles(self, *, latest_ms=None, cycles=3, store_has_lookup=True, lookback_days="14"):
        """Run several research cycles (monotonic clock jumps 400 s per call, interval 300 s) and return the windows asked."""
        class ResearchProvider(FakeProvider):
            def __init__(self):
                super().__init__()
                self.funding_calls = []

            def load_funding_history(self, instrument_id, *, start_timestamp_ms, end_timestamp_ms):
                self.funding_calls.append((instrument_id, start_timestamp_ms, end_timestamp_ms))
                return []

        class LookupStore(FakeStore):
            def record_funding_history(self, instrument_id, entries, *, received_at=None):
                return {"received": 0, "inserted": 0, "duplicates": 0, "conflicts": 0}

            def latest_funding_timestamp_ms(self, instrument_id):
                return latest_ms

        class PlainStore(FakeStore):
            def record_funding_history(self, instrument_id, entries, *, received_at=None):
                return {"received": 0, "inserted": 0, "duplicates": 0, "conflicts": 0}

        provider = ResearchProvider()
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            "PERPS_FUNDING_RESEARCH_ENABLED": "true",
            "PERPS_FUNDING_RESEARCH_INTERVAL_SECONDS": "300",
            "PERPS_FUNDING_RESEARCH_LOOKBACK_DAYS": lookback_days,
        }, clear=True), patch("perps_market_worker.time.monotonic", side_effect=itertools.count(1000, 400)):
            run_worker(
                provider=provider,
                store=(LookupStore() if store_has_lookup else PlainStore()),
                paper_engine_enabled=False,
                stop_event=RunningStopEvent(),
                status_path=Path(directory) / "status.json",
                poll_interval_seconds=15,
                max_cycles=cycles,
                backup_function=None,
            )
        return provider.funding_calls

    def test_funding_research_backfills_first_then_resumes_before_the_newest_stored_settlement(self):
        latest = int(time.time() * 1000) - 5 * 3_600_000
        calls = self._funding_cycles(latest_ms=latest)
        self.assertEqual(len(calls), 3)
        first_id, first_start, first_end = calls[0]
        self.assertEqual(first_end - first_start, 14 * 86_400_000)  # full lookback after a start
        for _, start_ms, end_ms in calls[1:]:
            self.assertEqual(start_ms, latest - FUNDING_RESUME_OVERLAP_MS)  # incremental afterwards
            self.assertGreater(end_ms, start_ms)

    def test_funding_research_never_resumes_before_the_lookback_or_after_now(self):
        old = self._funding_cycles(latest_ms=int(time.time() * 1000) - 40 * 86_400_000, cycles=2, lookback_days="7")
        self.assertEqual(len(old), 2)
        self.assertEqual(old[1][2] - old[1][1], 7 * 86_400_000)  # clamped to the lookback window
        future = self._funding_cycles(latest_ms=int(time.time() * 1000) + 86_400_000, cycles=2)
        self.assertEqual(len(future), 2)
        self.assertEqual(future[1][1], future[1][2])  # never starts after the end of the window

    def test_funding_research_without_stored_settlements_or_lookup_keeps_the_full_lookback(self):
        for kwargs in ({"latest_ms": None}, {"store_has_lookup": False}):
            calls = self._funding_cycles(cycles=2, **kwargs)
            self.assertEqual(len(calls), 2, kwargs)
            for _, start_ms, end_ms in calls:
                self.assertEqual(end_ms - start_ms, 14 * 86_400_000, kwargs)

    def test_funding_research_failure_text_keeps_public_api_messages_but_not_other_details(self):
        first = FakeProvider().snapshots[0]
        second = {
            **first,
            "instrument": {**first["instrument"], "instrument_id": 2, "symbol": "ETH-PERP"},
            "ticker": {**first["ticker"], "instrument_id": 2},
            "book": {**first["book"], "instrument_id": 2, "sequence": 2},
        }

        class FailingProvider(FakeProvider):
            def __init__(self):
                super().__init__(snapshots=[first, second])

            def load_funding_history(self, instrument_id, *, start_timestamp_ms, end_timestamp_ms):
                if instrument_id == 1:
                    raise PerpsAPIError("Perps funding history was truncated; refusing incomplete settlement data" + "x" * 80)
                raise RuntimeError("private details must not be copied into status")

        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            "PERPS_FUNDING_RESEARCH_ENABLED": "true",
            "PERPS_FUNDING_RESEARCH_INTERVAL_SECONDS": "300",
        }, clear=True):
            status_path = Path(directory) / "status.json"
            run_worker(
                provider=FailingProvider(), store=FakeStore(), paper_engine_enabled=False,
                stop_event=FakeStopEvent(), status_path=status_path, poll_interval_seconds=15,
                max_cycles=1, backup_function=None,
            )
            error = read_perps_worker_status(status_path)["funding_research"]["last_error"]
        self.assertIn("BTC-PERP:PerpsAPIError:Perps funding history was truncated; refusing in;", error + ";")  # bounded to 48 characters
        self.assertNotIn("incomplete", error)
        self.assertIn("ETH-PERP:RuntimeError", error)
        self.assertNotIn("private details", error)

    def test_funding_research_partial_failures_and_conflicts_do_not_stop_market_worker(self):
        first = FakeProvider().snapshots[0]
        second = {
            **first,
            "instrument": {**first["instrument"], "instrument_id": 2, "symbol": "ETH-PERP"},
            "ticker": {**first["ticker"], "instrument_id": 2},
            "book": {**first["book"], "instrument_id": 2, "sequence": 2},
        }

        class PartiallyUnavailableProvider(FakeProvider):
            def __init__(self):
                super().__init__(snapshots=[first, second])

            def load_funding_history(self, instrument_id, *, start_timestamp_ms, end_timestamp_ms):
                if instrument_id == 1:
                    return [{
                        "instrument_id": instrument_id,
                        "timestamp_ms": start_timestamp_ms,
                        "funding_rate": "0.00025",
                    }]
                raise RuntimeError("private details must not be copied into status")

        class ConflictStore(FakeStore):
            def record_funding_history(self, instrument_id, entries, *, received_at=None):
                return {
                    "received": len(entries),
                    "inserted": len(entries),
                    "duplicates": 0,
                    "conflicts": 1 if instrument_id == 1 else 0,
                }

        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            "PERPS_FUNDING_RESEARCH_ENABLED": "true",
            "PERPS_FUNDING_RESEARCH_INTERVAL_SECONDS": "300",
            "PERPS_FUNDING_RESEARCH_LOOKBACK_DAYS": "7",
        }, clear=True):
            status_path = Path(directory) / "status.json"
            result = run_worker(
                provider=PartiallyUnavailableProvider(),
                store=ConflictStore(),
                paper_engine_enabled=False,
                stop_event=FakeStopEvent(),
                status_path=status_path,
                poll_interval_seconds=15,
                max_cycles=1,
                backup_function=None,
            )
            self.assertEqual(result, 0)
            status = read_perps_worker_status(status_path)
            self.assertEqual(status["worker_state"], "healthy")
            research = status["funding_research"]
            self.assertEqual(research["status"], "partial")
            self.assertEqual(research["instruments_succeeded"], 1)
            self.assertEqual(research["instruments_failed"], 1)
            self.assertEqual(research["settlements_conflicts_last_run"], 1)
            self.assertIn("funding_conflicts:1", research["last_error"])
            self.assertNotIn("private details", research["last_error"])

    def test_funding_research_status_is_allowlisted_and_rejects_impossible_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "status.json"
            target.write_text(json.dumps({
                "schema_version": 1,
                "worker_state": "healthy",
                "funding_research": {
                    "enabled": True,
                    "status": "partial",
                    "lookback_days": 14,
                    "poll_interval_seconds": 3600,
                    "instruments_attempted": 20,
                    "instruments_succeeded": 18,
                    "instruments_failed": 2,
                    "instruments_with_settlements": 16,
                    "instruments_without_settlements": 2,
                    "settlements_received_last_run": 240,
                    "settlements_inserted_last_run": 225,
                    "settlements_duplicates_last_run": 15,
                    "settlements_conflicts_last_run": 0,
                    "last_attempt_at": "2026-12-10T20:00:00+00:00",
                    "last_success_at": "2026-12-10T20:00:01+00:00",
                    "last_error": "ETH-PERP:PerpsAPIError",
                    "api_key": "never-expose",
                },
                "private_key": "also-never-expose",
            }), encoding="utf-8")
            safe = read_perps_worker_status(target)
            research = safe["funding_research"]
            self.assertEqual(research["status"], "partial")
            self.assertEqual(research["instruments_succeeded"], 18)
            self.assertEqual(research["instruments_with_settlements"], 16)
            self.assertEqual(research["instruments_without_settlements"], 2)
            self.assertEqual(research["settlements_inserted_last_run"], 225)
            self.assertNotIn("api_key", research)
            self.assertNotIn("private_key", safe)

            raw = json.loads(target.read_text(encoding="utf-8"))
            raw["funding_research"]["instruments_succeeded"] = 21
            target.write_text(json.dumps(raw), encoding="utf-8")
            invalid = read_perps_worker_status(target)
            self.assertEqual(invalid["worker_state"], "unknown")
            self.assertEqual(invalid["funding_research"]["status"], "unknown")

    def test_missing_or_invalid_status_is_reported_as_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "missing.json"
            missing = read_perps_worker_status(target)
            self.assertEqual(missing["worker_state"], "unknown")
            self.assertEqual(missing["funding_research"]["status"], "unknown")
            target.write_text("{broken", encoding="utf-8")
            invalid = read_perps_worker_status(target)
            self.assertEqual(invalid["worker_state"], "unknown")
            self.assertEqual(invalid["funding_research"]["status"], "unknown")


if __name__ == "__main__":
    unittest.main()
