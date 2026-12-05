import json
import os
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from urllib.request import urlopen as http_urlopen
from urllib.parse import parse_qs, urlparse

import app
from supervisor_status import build_supervisor_status, write_supervisor_status


class ParserTests(unittest.TestCase):
    def test_fetch_markets_sorts_by_volume_and_limits_tracked_markets(self):
        payload = [
            {"id": "low", "volume24hr": "2"},
            {"id": "high", "volume24hr": "200"},
            {"id": "mid", "volume24hr": "50"},
        ]

        class FakeResponse:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps(payload).encode("utf-8")

        with patch.dict(os.environ, {"GAMMA_DISCOVERY_LIMIT": "100", "MARKETS_TO_TRACK": "2"}):
            with patch.object(app, "urlopen", return_value=FakeResponse()) as mocked:
                markets = app.fetch_markets()
        self.assertEqual([market["id"] for market in markets], ["high", "mid"])
        query = parse_qs(urlparse(mocked.call_args.args[0].full_url).query)
        self.assertEqual(query["limit"], ["100"])
        self.assertEqual(query["active"], ["true"])
        self.assertEqual(query["closed"], ["false"])


    def test_fetch_markets_paginates_and_deduplicates_market_ids(self):
        first_page = [
            {"id": f"market-{i}", "volume24hr": str(i)}
            for i in range(20)
        ]
        second_page = [
            {"id": "market-19", "volume24hr": "19"},
            {"id": "market-20", "volume24hr": "100"},
        ]

        class FakeResponse:
            status = 200
            def __init__(self, payload):
                self.payload = payload
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps(self.payload).encode("utf-8")

        with patch.dict(os.environ, {
            "GAMMA_DISCOVERY_LIMIT": "20",
            "GAMMA_DISCOVERY_PAGES": "2",
            "MARKETS_TO_TRACK": "100",
        }):
            with patch.object(
                app, "urlopen",
                side_effect=[FakeResponse(first_page), FakeResponse(second_page)],
            ) as mocked:
                markets = app.fetch_markets()

        self.assertEqual(mocked.call_count, 2)
        offsets = [
            parse_qs(urlparse(call.args[0].full_url).query)["offset"][0]
            for call in mocked.call_args_list
        ]
        self.assertEqual(offsets, ["0", "20"])
        self.assertEqual(len(markets), 21)
        self.assertEqual(markets[0]["id"], "market-20")
        self.assertEqual(sum(m["id"] == "market-19" for m in markets), 1)

    def test_parses_gamma_outcome_prices(self):
        markets = [{
            "id": "123",
            "question": "Will this happen?",
            "outcomes": '["Yes", "No"]',
            "outcomePrices": '["0.62", "0.38"]',
            "clobTokenIds": '["yes-token", "no-token"]',
            "volume24hr": 10,
            "feesEnabled": True,
            "feeType": "general_fees",
            "feeSchedule": {"rate": 0.05, "exponent": 1, "takerOnly": True},
        }]
        rows = app.parse_outcomes(markets)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["observed_price"], 0.62)
        self.assertEqual(rows[0]["token_id"], "yes-token")
        self.assertEqual(rows[1]["outcome"], "No")
        self.assertTrue(rows[0]["fees_enabled"])
        self.assertEqual(rows[0]["fee_type"], "general_fees")
        self.assertEqual(rows[0]["fee_schedule"]["rate"], 0.05)

    def test_skips_invalid_prices(self):
        rows = app.parse_outcomes([{
            "outcomes": ["Yes", "No", "Maybe"],
            "outcomePrices": ["not-a-price", "1.2", "0.5"],
        }])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["observed_price"], 0.5)

    def test_bad_json_list_fields_are_empty(self):
        self.assertEqual(app._list_field("not json"), [])
        self.assertEqual(app._list_field('{"not":"list"}'), [])

    def test_append_jsonl_writes_one_valid_record(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "record.jsonl"
            app.append_jsonl(target, {"observed_price": 0.5})
            self.assertEqual(json.loads(target.read_text().strip()), {"observed_price": 0.5})

    def test_poll_records_price_change_candidate_without_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            markets = [
                {"id": "m1", "question": "Test?", "outcomes": '["Yes"]',
                 "outcomePrices": '["0.50"]', "clobTokenIds": '["token-1"]'},
                {"id": "m1", "question": "Test?", "outcomes": '["Yes"]',
                 "outcomePrices": '["0.55"]', "clobTokenIds": '["token-1"]'},
            ]
            old_previous = dict(app._previous)
            old_total = app._state["signals_total"]
            old_feature_timestamps = dict(app._research_feature_last_written)
            old_feature_schedule_loaded = app._research_feature_schedule_loaded
            try:
                app._previous.clear()
                app._state["signals_total"] = 0
                app._research_feature_last_written.clear()
                app._research_feature_schedule_loaded = False
                with patch.object(app, "DATA_DIR", root), \
                     patch.object(app, "SNAPSHOTS", root / "snapshots.jsonl"), \
                     patch.object(app, "SIGNALS", root / "signals.jsonl"), \
                     patch.object(app, "RESEARCH_FEATURES", root / "research_features.jsonl"), \
                     patch.object(app, "fetch_markets", side_effect=[[markets[0]], [markets[1]]]), \
                     patch.object(app, "fetch_order_books", return_value={}):
                    first = app.poll_once()
                    app._research_feature_last_written["m1"] = (
                        datetime.now(timezone.utc).timestamp()
                        - app.RESEARCH_FEATURES_SNAPSHOT_SECONDS - 1
                    )
                    second = app.poll_once()
                self.assertEqual(first["candidates"], 0)
                self.assertEqual(second["candidates"], 1)
                record = json.loads((root / "signals.jsonl").read_text().strip())
                self.assertEqual(record["signal"], "momentum_up")
                self.assertEqual(record["execution"], "none")
                self.assertEqual(len((root / "snapshots.jsonl").read_text().splitlines()), 2)
                feature_records = [json.loads(line) for line in (root / "research_features.jsonl").read_text().splitlines()]
                self.assertEqual(first["research_features_written"], 1)
                self.assertEqual(second["research_features_written"], 1)
                self.assertEqual(len(feature_records), 2)
                self.assertEqual(feature_records[-1]["gamma_yes_probability"], 0.55)
                self.assertIsNone(feature_records[-1]["forecast"])
            finally:
                app._previous.clear()
                app._previous.update(old_previous)
                app._state["signals_total"] = old_total
                app._research_feature_last_written.clear()
                app._research_feature_last_written.update(old_feature_timestamps)
                app._research_feature_schedule_loaded = old_feature_schedule_loaded


    def test_forecast_evaluation_endpoint_is_available_without_resolved_samples(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old_snapshots = app.SNAPSHOTS
            old_resolutions = app.RESOLUTIONS
            old_collector = app._resolution_collector
            try:
                app.SNAPSHOTS = root / "market_snapshots.jsonl"
                app.RESOLUTIONS = root / "resolved_markets.jsonl"
                app._resolution_collector = None
                report = app.forecast_evaluation_payload()
                self.assertEqual(report["mode"], "RESOLVED_MARKET_FORECAST_EVALUATION")
                self.assertEqual(report["eligible_samples"], 0)
                self.assertIsNone(report["metrics"]["brier_score"])
            finally:
                app.SNAPSHOTS = old_snapshots
                app.RESOLUTIONS = old_resolutions
                app._resolution_collector = old_collector

    def test_health_requires_worker_and_recent_success(self):
        now = datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
        fresh = {
            "worker_running": True,
            "last_success_at": (now - timedelta(seconds=30)).isoformat(),
            "last_error": None,
        }
        healthy, payload = app.health_payload(fresh, now)
        self.assertTrue(healthy)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["seconds_since_success"], 30.0)

        stale = {**fresh, "last_success_at": (now - timedelta(seconds=app.POLL_SECONDS * 4)).isoformat()}
        healthy, payload = app.health_payload(stale, now)
        self.assertFalse(healthy)
        self.assertFalse(payload["ok"])


    def test_health_reports_optional_collector_degradation_without_hiding_core_health(self):
        now = datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
        core = {
            "worker_running": True,
            "last_success_at": (now - timedelta(seconds=30)).isoformat(),
            "last_error": None,
        }
        news = {
            "worker_running": True,
            "last_success_at": (now - timedelta(hours=2)).isoformat(),
            "last_error": "all feeds unavailable",
        }
        stream = {
            "worker_running": True,
            "connected": False,
            "last_connect_at": (now - timedelta(minutes=10)).isoformat(),
            "last_message_at": None,
            "last_error": "connection dropped",
        }
        resolutions = {
            "worker_running": False,
            "last_success_at": None,
            "last_error": None,
        }
        gdelt = {
            "last_success_at": (now - timedelta(hours=3)).isoformat(),
            "last_error": "GDELT request timed out",
            "items_total_recent": 0,
            "query_window": "last_1_hour",
        }
        healthy, payload = app.health_payload(
            core, now, news_snapshot=news,
            stream_snapshot=stream, resolution_snapshot=resolutions,
            gdelt_snapshot=gdelt,
        )
        self.assertTrue(healthy)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["status"], "degraded")
        self.assertEqual(payload["components"]["market_data"]["status"], "healthy")
        self.assertEqual(payload["components"]["news"]["status"], "stale")
        self.assertEqual(payload["components"]["market_stream"]["status"], "disconnected")
        self.assertEqual(payload["components"]["resolutions"]["status"], "stopped")
        self.assertEqual(payload["components"]["gdelt"]["status"], "stale")
        self.assertEqual(payload["components"]["gdelt"]["items_total_recent"], 0)
        self.assertEqual(
            payload["degraded_components"],
            ["news", "resolutions", "gdelt", "market_stream"],
        )

    def test_health_reports_event_paper_worker_freshness_and_degradation(self):
        now = datetime(2026, 11, 7, 12, 0, tzinfo=timezone.utc)
        core = {
            "worker_running": True,
            "last_success_at": (now - timedelta(seconds=30)).isoformat(),
            "last_error": None,
        }
        paper = {
            "worker_state": "running",
            "last_success_at": (now - timedelta(seconds=60)).isoformat(),
            "cycles": 8,
            "consecutive_failures": 0,
            "total_failures": 1,
            "heartbeat_fresh": True,
            "news_feeds_configured_last_cycle": 28,
            "news_feeds_succeeded_last_cycle": 25,
            "news_feeds_failed_last_cycle": 3,
            "news_items_considered_last_cycle": 412,
            "news_non_english_items_unscored_last_cycle": 138,
            "gdelt_topics_configured_last_cycle": 18,
            "gdelt_topics_succeeded_last_cycle": 4,
            "gdelt_topics_failed_last_cycle": 0,
            "gdelt_items_added_last_cycle": 87,
            "gdelt_error_type": None,
            "news_languages_seen": ["en", "ar", "es", "hi", "ja"],
            "news_regions_seen": ["global", "east_asia", "latin_america"],
            "gdelt_topics_seen_in_archive_count": 9,
            "gdelt_network_requests_made_last_cycle": 0,
        }
        healthy, payload = app.health_payload(core, now, paper_worker_snapshot=paper)
        self.assertTrue(healthy)
        self.assertEqual(payload["components"]["event_paper_worker"]["status"], "healthy")
        self.assertEqual(payload["components"]["event_paper_worker"]["news_feeds_succeeded_last_cycle"], 25)
        self.assertEqual(payload["components"]["event_paper_worker"]["gdelt_topics_succeeded_last_cycle"], 4)
        self.assertEqual(payload["components"]["event_paper_worker"]["news_languages_seen"], ["en", "ar", "es", "hi", "ja"])
        self.assertEqual(payload["components"]["event_paper_worker"]["news_non_english_items_unscored_last_cycle"], 138)
        self.assertEqual(payload["components"]["event_paper_worker"]["gdelt_topics_seen_in_archive_count"], 9)
        self.assertEqual(payload["components"]["event_paper_worker"]["gdelt_network_requests_made_last_cycle"], 0)
        self.assertNotIn("event_paper_worker", payload["degraded_components"])

        backup_degraded = {**paper, "backup_error_type": "OSError",
                           "backup_consecutive_failures": 1,
                           "backup_retry_delay_seconds": 60}
        healthy, payload = app.health_payload(
            core, now, paper_worker_snapshot=backup_degraded
        )
        self.assertFalse(healthy)
        self.assertEqual(payload["status"], "unhealthy")
        self.assertEqual(payload["components"]["event_paper_worker"]["status"], "degraded")
        self.assertIn("event_paper_worker", payload["required_component_failures"])
        self.assertEqual(
            payload["components"]["event_paper_worker"]["backup_error_type"], "OSError"
        )

        journal_not_backed_up = {
            **paper,
            "event_order_journal_present": True,
            "event_order_journal_path_valid": True,
            "event_order_journal_backed_up": False,
        }
        healthy, payload = app.health_payload(
            core, now, paper_worker_snapshot=journal_not_backed_up
        )
        self.assertFalse(healthy)
        self.assertEqual(
            payload["components"]["event_paper_worker"]["event_order_journal_present"],
            True,
        )
        self.assertFalse(
            payload["components"]["event_paper_worker"]["event_order_journal_backed_up"]
        )
        self.assertEqual(
            payload["components"]["event_paper_worker"]["status"], "degraded"
        )
        self.assertIn("event_paper_worker", payload["required_component_failures"])

        degraded = {**paper, "worker_state": "degraded", "consecutive_failures": 2}
        healthy, payload = app.health_payload(core, now, paper_worker_snapshot=degraded)
        self.assertFalse(healthy)
        self.assertEqual(payload["status"], "unhealthy")
        self.assertEqual(payload["components"]["event_paper_worker"]["status"], "degraded")
        self.assertIn("event_paper_worker", payload["required_component_failures"])

        stale = {
            **paper,
            "last_success_at": (now - timedelta(hours=1)).isoformat(),
            "heartbeat_fresh": False,
        }
        healthy, payload = app.health_payload(core, now, paper_worker_snapshot=stale)
        self.assertFalse(healthy)
        self.assertEqual(payload["status"], "unhealthy")
        self.assertEqual(payload["components"]["event_paper_worker"]["status"], "stale")

        hung = {
            **paper,
            "last_success_at": (now - timedelta(seconds=60)).isoformat(),
            "heartbeat_fresh": False,
        }
        healthy, payload = app.health_payload(core, now, paper_worker_snapshot=hung)
        self.assertFalse(healthy)
        self.assertEqual(payload["components"]["event_paper_worker"]["status"], "stale")

    def test_health_requires_read_only_perps_account_supervisor_when_enabled(self):
        now = datetime(2026, 11, 22, 18, 0, tzinfo=timezone.utc)
        core = {
            "worker_running": True,
            "last_success_at": (now - timedelta(seconds=30)).isoformat(),
            "last_error": None,
        }
        account = {
            "enabled": True,
            "worker_state": "healthy",
            "process_supervisor_state": "running",
            "heartbeat_fresh": True,
            "heartbeat_age_seconds": 2.0,
            "read_only_preflight_passed": True,
            "blocked_reasons": [],
            "recovered_interrupted_submissions": 0,
            "observations": {
                "unresolved_order_count": 0,
                "unknown_remote_open_orders": 0,
                "missing_remote_open_orders": 0,
            },
            "process_restart_count": 0,
        }
        healthy, payload = app.health_payload(
            core, now, perps_account_supervisor_snapshot=account
        )
        self.assertTrue(healthy)
        self.assertIn("perps_account_supervisor", payload["required_components"])
        self.assertEqual(
            payload["components"]["perps_account_supervisor"]["status"],
            "healthy",
        )

        blocked = {
            **account,
            "worker_state": "degraded",
            "read_only_preflight_passed": False,
            "blocked_reasons": ["unmanaged_or_mismatched_remote_open_orders"],
            "observations": {
                "unresolved_order_count": 0,
                "unknown_remote_open_orders": 1,
                "missing_remote_open_orders": 0,
            },
        }
        healthy, payload = app.health_payload(
            core, now, perps_account_supervisor_snapshot=blocked
        )
        self.assertFalse(healthy)
        self.assertIn(
            "perps_account_supervisor",
            payload["required_component_failures"],
        )
        self.assertEqual(
            payload["components"]["perps_account_supervisor"]["unknown_remote_open_orders"],
            1,
        )

        restarting = {
            **account,
            "process_supervisor_state": "restarting",
        }
        healthy, payload = app.health_payload(
            core, now, perps_account_supervisor_snapshot=restarting
        )
        self.assertFalse(healthy)
        self.assertEqual(
            payload["components"]["perps_account_supervisor"]["status"],
            "restarting",
        )

    def test_health_reports_model_learning_worker_freshness(self):
        now = datetime(2026, 11, 3, 12, tzinfo=timezone.utc)
        core = {
            "worker_running": True,
            "last_success_at": (now - timedelta(seconds=30)).isoformat(),
            "last_error": None,
        }
        learning = {
            "worker_running": True,
            "last_success_at": (now - timedelta(minutes=5)).isoformat(),
            "last_error": None,
            "model_status": "model_fitted",
            "training_markets": 100,
            "feedback_forecasts_scored_total": 42,
        }
        healthy, payload = app.health_payload(core, now, learning_snapshot=learning)
        self.assertTrue(healthy)
        self.assertEqual(payload["components"]["model_learning"]["status"], "healthy")
        self.assertEqual(payload["components"]["model_learning"]["training_markets"], 100)
        self.assertEqual(
            payload["components"]["model_learning"]["feedback_forecasts_scored_total"], 42
        )
        self.assertNotIn("model_learning", payload["degraded_components"])

    def test_health_rejects_future_and_invalid_component_timestamps(self):
        now = datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
        future = {
            "worker_running": True,
            "last_success_at": (now + timedelta(minutes=5)).isoformat(),
        }
        healthy, payload = app.health_payload(future, now)
        self.assertFalse(healthy)
        self.assertEqual(payload["components"]["market_data"]["status"], "future_timestamp")

        invalid = {"worker_running": True, "last_success_at": "not-a-timestamp"}
        healthy, payload = app.health_payload(invalid, now)
        self.assertFalse(healthy)
        self.assertEqual(payload["components"]["market_data"]["status"], "invalid_timestamp")

    def test_health_is_unhealthy_before_first_success_or_when_worker_stops(self):
        now = datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
        healthy, payload = app.health_payload({"worker_running": True, "last_success_at": None}, now)
        self.assertFalse(healthy)
        self.assertIsNone(payload["seconds_since_success"])

        stopped = {
            "worker_running": False,
            "last_success_at": now.isoformat(),
            "last_error": None,
        }
        healthy, payload = app.health_payload(stopped, now)
        self.assertFalse(healthy)



    def test_execution_readiness_reports_live_kill_switch_status_read_only(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        with tempfile.TemporaryDirectory() as directory, patch(
            "live_kill_switch.os.geteuid",
            return_value=os.stat(directory).st_uid + 10000,
        ), patch.dict(os.environ, {
            "EVENT_LIVE_KILL_SWITCH_PATH": str(Path(directory) / "event-live-kill-switch.json"),
            "EVENT_LIVE_KILL_SWITCH_OWNER_UID": str(os.stat(directory).st_uid),
            "DATA_DIR": directory,
        }):
            switch_path = Path(os.environ["EVENT_LIVE_KILL_SWITCH_PATH"])
            try:
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/execution-readiness"
                with http_urlopen(address, timeout=3) as response:
                    missing = json.loads(response.read().decode("utf-8"))
                self.assertFalse(missing["event_live_kill_switch"]["verified"])
                self.assertTrue(missing["event_live_kill_switch"]["engaged"])
                self.assertFalse(missing["event_live_kill_switch"]["order_submission_allowed"])

                switch_path.write_text(json.dumps({
                    "schema_version": 1,
                    "state": "DISARMED",
                    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
                    "reason_code": "operator_review",
                }), encoding="utf-8")
                switch_path.chmod(0o444)
                with http_urlopen(address, timeout=3) as response:
                    disarmed = json.loads(response.read().decode("utf-8"))
                self.assertTrue(disarmed["event_live_kill_switch"]["verified"])
                self.assertFalse(disarmed["event_live_kill_switch"]["engaged"])
                self.assertEqual(disarmed["event_live_kill_switch"]["state"], "disarmed")
                self.assertFalse(disarmed["event_live_kill_switch"]["order_submission_allowed"])
                self.assertTrue(switch_path.exists(), "readiness endpoint must never delete or rewrite switch")
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_event_order_status_endpoint_shows_local_journal_only(self):
        from order_journal import OrderJournal
        from order_lifecycle import create_order_intent

        with tempfile.TemporaryDirectory() as directory:
            journal_path = Path(directory) / "orders.sqlite3"
            journal = OrderJournal(journal_path)
            journal.create_intent(create_order_intent(
                client_order_id="ambiguous-status-1",
                token_id="public-token",
                side="BUY",
                limit_price="0.4",
                size="5",
            ))
            journal.begin_submission("ambiguous-status-1")
            journal.record_submission_response(
                "ambiguous-status-1",
                outcome="ambiguous",
                reason_code="transport_timeout",
            )
            server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            try:
                thread.start()
                with patch.dict(os.environ, {
                    "ORDER_JOURNAL_DB": str(journal_path),
                    "DATA_DIR": directory,
                }):
                    with http_urlopen(
                        f"http://127.0.0.1:{server.server_port}/event-order-status",
                        timeout=3,
                    ) as response:
                        payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["status"], "degraded")
                self.assertEqual(payload["unresolved_order_count"], 1)
                self.assertEqual(
                    payload["unresolved_order_status_counts"]["submission_unknown"], 1
                )
                self.assertEqual(
                    payload["unresolved_reason_counts"]["transport_timeout"], 1
                )
                self.assertFalse(payload["order_identifiers_exposed"])
                self.assertNotIn("ambiguous-status-1", repr(payload))
                self.assertFalse(payload["venue_open_orders_checked"])
                self.assertFalse(payload["venue_status_verified"])
                self.assertFalse(payload["order_submission_allowed"])
                self.assertFalse(payload["order_cancellation_allowed"])
                self.assertFalse(payload["automatic_retry_permitted"])
                self.assertNotIn("public-token", repr(payload))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_event_order_status_endpoint_reports_missing_journal_as_unavailable(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        with tempfile.TemporaryDirectory() as directory:
            try:
                thread.start()
                with patch.dict(os.environ, {
                    "ORDER_JOURNAL_DB": str(Path(directory) / "missing.sqlite3"),
                    "DATA_DIR": directory,
                }):
                    try:
                        http_urlopen(
                            f"http://127.0.0.1:{server.server_port}/event-order-status",
                            timeout=3,
                        )
                    except Exception as exc:
                        from urllib.error import HTTPError
                        self.assertIsInstance(exc, HTTPError)
                        self.assertEqual(exc.code, 503)
                        payload = json.loads(exc.read().decode("utf-8"))
                    else:
                        self.fail("missing order journal must not look like an empty venue")
                self.assertFalse(payload["available"])
                self.assertFalse(payload["snapshot_complete"])
                self.assertFalse(payload["venue_status_verified"])
                self.assertFalse(payload["order_submission_allowed"])
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_unified_paper_risk_endpoint_reports_read_only_snapshot_and_never_authorizes_entries(self):
        from types import SimpleNamespace

        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        snapshot = {
            "captured_at_utc": "2026-11-28T16:00:00+00:00",
            "utc_day": "2026-11-28",
            "polymarket_equity": "100",
            "perps_equity": "1000",
            "combined_equity": "1100",
            "combined_starting_capital": None,
            "polymarket_peak_equity": "105",
            "perps_peak_equity": "1010",
            "combined_peak_equity": None,
            "combined_drawdown_pct": None,
            "polymarket_daily_pnl": "1",
            "perps_daily_pnl": "-2",
            "combined_daily_pnl": "-1",
            "polymarket_realized_today": "2",
            "perps_realized_today": "0",
            "polymarket_unrealized_pnl": "-1",
            "perps_unrealized_pnl": "-2",
            "polymarket_open_exposure": "20",
            "perps_open_notional": "30",
            "perps_margin_used": "15",
            "combined_open_exposure": "50",
            "combined_open_positions": 2,
            "freshest_mark_age_seconds": "1",
            "stalest_mark_age_seconds": "2",
            "cross_venue_mark_skew_seconds": "1",
            "perps_halted": False,
            "marks_fresh": True,
            "snapshot_complete": True,
            "execution": "none",
        }
        try:
            thread.start()
            with patch.object(
                app, "build_unified_paper_risk_snapshot",
                return_value=SimpleNamespace(as_dict=lambda: dict(snapshot)),
            ):
                with http_urlopen(
                    f"http://127.0.0.1:{server.server_port}/unified-paper-risk",
                    timeout=3,
                ) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(payload["status"], "healthy")
            self.assertTrue(payload["available"])
            self.assertEqual(payload["combined_equity"], "1100")
            self.assertIsNone(payload["combined_drawdown_pct"])
            self.assertFalse(payload["shared_admission_gate_connected"])
            self.assertFalse(payload["order_admission_allowed"])
            self.assertFalse(payload["live_execution_enabled"])
            self.assertEqual(payload["execution"], "none")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_unified_paper_risk_endpoint_fails_closed_when_source_ledgers_unavailable(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        try:
            thread.start()
            with patch.object(
                app, "build_unified_paper_risk_snapshot",
                side_effect=RuntimeError("private path must not be exposed"),
            ):
                try:
                    http_urlopen(
                        f"http://127.0.0.1:{server.server_port}/unified-paper-risk",
                        timeout=3,
                    )
                except Exception as exc:
                    from urllib.error import HTTPError
                    self.assertIsInstance(exc, HTTPError)
                    self.assertEqual(exc.code, 503)
                    payload = json.loads(exc.read().decode("utf-8"))
                else:
                    self.fail("unavailable combined snapshot must return HTTP 503")
            self.assertFalse(payload["available"])
            self.assertFalse(payload["snapshot_complete"])
            self.assertFalse(payload["shared_admission_gate_connected"])
            self.assertFalse(payload["order_admission_allowed"])
            self.assertNotIn("private path", repr(payload))
            self.assertEqual(payload["reason_code"], "RuntimeError")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_event_paper_endpoint_reports_disabled_state_without_enabling_execution(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_supervisor = app.SUPERVISOR_STATUS_FILE
        old_worker = app.EVENT_PAPER_WORKER_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.SUPERVISOR_STATUS_FILE = Path(directory) / "supervisor.json"
                app.EVENT_PAPER_WORKER_STATUS_FILE = Path(directory) / "worker.json"
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=False,
                        monitor_state="disabled",
                        event_paper_worker_enabled=False,
                        event_paper_worker_state="disabled",
                    ),
                )
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/event-paper"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["worker_state"], "disabled")
                self.assertTrue(payload["research_only"])
                self.assertFalse(payload["live_execution_enabled"])
                self.assertEqual(payload["execution"], "none")
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_supervisor
                app.EVENT_PAPER_WORKER_STATUS_FILE = old_worker

    def test_perps_account_supervisor_endpoint_is_sanitized_and_never_authorizes_orders(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_path = app.PERPS_ACCOUNT_SUPERVISOR_STATUS_FILE
        old_supervisor_path = app.SUPERVISOR_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.SUPERVISOR_STATUS_FILE = Path(directory) / "supervisor.json"
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=False,
                        monitor_state="disabled",
                        perps_account_supervisor_enabled=True,
                        perps_account_supervisor_state="running",
                    ),
                )
                status_path = Path(directory) / "perps-account-supervisor.json"
                status_path.write_text(json.dumps({
                    "schema_version": 1,
                    "mode": "PERPS_ACCOUNT_READ_ONLY_SUPERVISOR",
                    "enabled": True,
                    "worker_state": "degraded",
                    "last_heartbeat_at": datetime.now(timezone.utc).isoformat(),
                    "last_preflight_at": datetime.now(timezone.utc).isoformat(),
                    "last_error_code": None,
                    "consecutive_failures": 0,
                    "recovery_completed": True,
                    "recovered_interrupted_submissions": 1,
                    "read_only_preflight_passed": False,
                    "blocked_reasons": ["unmanaged_or_mismatched_remote_open_orders"],
                    "observations": {
                        "unknown_remote_open_orders": 1,
                        "private_key": "must-not-leak",
                    },
                    "poll_interval_seconds": 30,
                    "cycle_timeout_seconds": 60,
                    "private_key": "must-not-leak",
                }), encoding="utf-8")
                app.PERPS_ACCOUNT_SUPERVISOR_STATUS_FILE = status_path
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/perps-account-supervisor"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))

                self.assertEqual(payload["mode"], "PERPS_ACCOUNT_READ_ONLY_SUPERVISOR")
                self.assertEqual(payload["worker_state"], "degraded")
                self.assertTrue(payload["process_supervisor_enabled"])
                self.assertEqual(payload["process_supervisor_state"], "running")
                self.assertTrue(payload["heartbeat_fresh"])
                self.assertLessEqual(payload["heartbeat_age_seconds"], 2)
                self.assertEqual(payload["recovered_interrupted_submissions"], 1)
                self.assertEqual(
                    payload["blocked_reasons"],
                    ["unmanaged_or_mismatched_remote_open_orders"],
                )
                self.assertEqual(payload["observations"]["unknown_remote_open_orders"], 1)
                self.assertNotIn("private_key", payload)
                self.assertNotIn("private_key", payload["observations"])
                self.assertEqual(payload["read_only_enforcement"], "application_allowlist_only")
                self.assertEqual(
                    payload["credential_write_capability"],
                    "delegated_session_may_sign_write_operations",
                )
                self.assertFalse(payload["credential_scope_enforced_by_venue"])
                self.assertFalse(payload["same_uid_process_isolation_verified"])
                self.assertTrue(payload["read_only"])
                self.assertFalse(payload["order_submission_allowed"])
                self.assertFalse(payload["order_signing_allowed"])
                self.assertFalse(payload["new_order_permission"])
                self.assertEqual(payload["execution"], "none")
                self.assertNotIn("must-not-leak", json.dumps(payload))
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)
                app.PERPS_ACCOUNT_SUPERVISOR_STATUS_FILE = old_path
                app.SUPERVISOR_STATUS_FILE = old_supervisor_path

    def test_perps_live_release_gate_endpoint_stays_closed_even_with_runtime_flags_set(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        environment = {
            "DRY_RUN": "false",
            "PERPS_LIVE_EXECUTION_ENABLED": "true",
            "PERPS_LIVE_TRADING_ARMED": "true",
            "PERPS_LIVE_CONFIRMATION": "I_ACCEPT_REAL_MONEY_RISK",
            "POLYMARKET_PRIVATE_KEY": "must-not-be-read",
        }
        try:
            with patch.dict(os.environ, environment):
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/perps-live-gate"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(payload["mode"], "PERPS_LIVE_RELEASE_GATE_ONLY")
            self.assertFalse(payload["all_release_gates_passed"])
            self.assertTrue(payload["runtime_flags_passed"])
            self.assertFalse(payload["eligible_for_separate_gateway_review"])
            self.assertFalse(payload["order_submission_allowed"])
            self.assertFalse(payload["live_execution_enabled"])
            self.assertFalse(payload["private_credentials_loaded"])
            self.assertFalse(payload["order_signing_allowed"])
            self.assertEqual(payload["execution"], "none")
            self.assertNotIn("must-not-be-read", json.dumps(payload))
            self.assertTrue(all(
                item["passed"] is False
                for item in payload["release_gates"].values()
            ))
        finally:
            server.shutdown()
            server.server_close()
            if thread.is_alive():
                thread.join(timeout=2)

    def test_perps_paper_endpoint_reports_disabled_state_without_worker_status(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_supervisor = app.SUPERVISOR_STATUS_FILE
        old_perps_worker = app.PERPS_MARKET_WORKER_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.SUPERVISOR_STATUS_FILE = Path(directory) / "supervisor.json"
                app.PERPS_MARKET_WORKER_STATUS_FILE = Path(directory) / "missing-worker.json"
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=False,
                        monitor_state="disabled",
                        perps_market_worker_enabled=False,
                        perps_market_worker_state="disabled",
                    ),
                )
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/perps-paper"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["worker_state"], "disabled")
                self.assertFalse(payload["enabled"])
                self.assertIsNone(payload["degraded_reason"])
                self.assertEqual(payload["markets_in_last_snapshot"], 0)
                self.assertEqual(payload["fee_coverage_status"], "unavailable")
                self.assertFalse(payload["fee_verified_entry_path_available"])
                self.assertTrue(payload["research_only"])
                self.assertFalse(payload["live_execution_enabled"])
                self.assertFalse(payload["order_submission_allowed"])
                self.assertEqual(payload["execution"], "none")
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_supervisor
                app.PERPS_MARKET_WORKER_STATUS_FILE = old_perps_worker

    def test_perps_paper_endpoint_rejects_stale_healthy_file_while_supervisor_restarts(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_supervisor = app.SUPERVISOR_STATUS_FILE
        old_perps_worker = app.PERPS_MARKET_WORKER_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                root = Path(directory)
                app.SUPERVISOR_STATUS_FILE = root / "supervisor.json"
                app.PERPS_MARKET_WORKER_STATUS_FILE = root / "perps-worker.json"
                now = datetime.now(timezone.utc)
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=False,
                        monitor_state="disabled",
                        perps_market_worker_enabled=True,
                        perps_market_worker_state="restarting",
                        perps_market_worker_restart_count=1,
                        perps_market_worker_next_restart_at=(
                            now + timedelta(seconds=30)
                        ).isoformat(),
                    ),
                )
                # The prior process left a fresh-looking healthy file. It must
                # not be mistaken for a running worker during a restart window.
                app.PERPS_MARKET_WORKER_STATUS_FILE.write_text(json.dumps({
                    "schema_version": 1,
                    "enabled": True,
                    "worker_state": "healthy",
                    "last_heartbeat_at": now.isoformat(),
                    "heartbeat_timeout_seconds": 250,
                    "last_success_at": now.isoformat(),
                    "consecutive_failures": 0,
                    "markets_in_last_snapshot": 10,
                    "markets_with_fee_schedule": 10,
                    "history_rows": 10,
                    "paper_engine_enabled": True,
                    "paper_engine_state": "healthy",
                    "paper_engine": {
                        "mode": "POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER",
                        "cash": "1000",
                        "open_positions": 0,
                        "closed_positions": 0,
                        "halted": False,
                    },
                }), encoding="utf-8")
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/perps-paper"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["worker_state"], "restarting")
                self.assertEqual(payload["degraded_reason"], "supervisor_worker_restarting")
                self.assertFalse(payload["fee_verified_entry_path_available"])
                self.assertTrue(payload["research_only"])
                self.assertFalse(payload["live_execution_enabled"])
                self.assertFalse(payload["order_submission_allowed"])
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_supervisor
                app.PERPS_MARKET_WORKER_STATUS_FILE = old_perps_worker

    def test_perps_paper_endpoint_reports_fee_gated_degraded_state(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_supervisor = app.SUPERVISOR_STATUS_FILE
        old_perps_worker = app.PERPS_MARKET_WORKER_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                root = Path(directory)
                app.SUPERVISOR_STATUS_FILE = root / "supervisor.json"
                app.PERPS_MARKET_WORKER_STATUS_FILE = root / "perps-worker.json"
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=False,
                        monitor_state="disabled",
                        perps_market_worker_enabled=True,
                        perps_market_worker_state="running",
                    ),
                )
                app.PERPS_MARKET_WORKER_STATUS_FILE.write_text(json.dumps({
                    "schema_version": 1,
                    "enabled": True,
                    "worker_state": "healthy",
                    "last_heartbeat_at": datetime.now(timezone.utc).isoformat(),
                    "last_success_at": datetime.now(timezone.utc).isoformat(),
                    "consecutive_failures": 0,
                    "markets_in_last_snapshot": 10,
                    "markets_with_fee_schedule": 0,
                    "history_rows": 10,
                    "paper_engine_enabled": True,
                    "paper_engine_state": "degraded",
                    "paper_engine_degraded_reason": "no_verified_fee_schedule",
                    "paper_engine": {
                        "mode": "POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER",
                        "cash": "1000",
                        "open_positions": 0,
                        "closed_positions": 0,
                        "halted": False,
                    },
                }), encoding="utf-8")
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/perps-paper"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["worker_state"], "degraded")
                self.assertEqual(payload["degraded_reason"], "no_verified_fee_schedule")
                self.assertEqual(payload["markets_in_last_snapshot"], 10)
                self.assertEqual(payload["markets_with_verified_fee_schedule"], 0)
                self.assertEqual(payload["fee_coverage_status"], "unavailable")
                self.assertFalse(payload["fee_verified_entry_path_available"])
                self.assertFalse(payload["live_execution_enabled"])
                self.assertFalse(payload["order_submission_allowed"])
                self.assertEqual(payload["execution"], "none")
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_supervisor
                app.PERPS_MARKET_WORKER_STATUS_FILE = old_perps_worker

    def test_service_supervisor_endpoint_reports_sanitized_process_status(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_path = app.SUPERVISOR_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.SUPERVISOR_STATUS_FILE = Path(directory) / "supervisor.json"
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=True,
                        monitor_state="restarting",
                        restart_count=2,
                        last_exit_code=7,
                        next_restart_at="2026-11-04T20:00:05+00:00",
                    ),
                )
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/service-supervisor"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertTrue(payload["supervised"])
                self.assertTrue(payload["status_fresh"])
                self.assertIsNotNone(payload["status_age_seconds"])
                self.assertEqual(payload["service_state"], "running")
                self.assertEqual(payload["monitor_state"], "restarting")
                self.assertEqual(payload["monitor_restart_count"], 2)
                self.assertEqual(payload["monitor_last_exit_code"], 7)
                self.assertTrue(payload["read_only"])
                self.assertFalse(payload["order_submission_allowed"])
                self.assertFalse(payload["order_signing_allowed"])
                self.assertEqual(payload["execution"], "none")
                self.assertIsNone(payload["app_exit_code"])
                self.assertNotIn("POLYMARKET_PRIVATE_KEY", payload)
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_path

    def test_service_supervisor_nested_account_status_applies_heartbeat_freshness(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_supervisor = app.SUPERVISOR_STATUS_FILE
        old_account = app.PERPS_ACCOUNT_SUPERVISOR_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.SUPERVISOR_STATUS_FILE = Path(directory) / "supervisor.json"
                write_supervisor_status(
                    app.SUPERVISOR_STATUS_FILE,
                    build_supervisor_status(
                        service_state="running",
                        monitor_enabled=False,
                        monitor_state="disabled",
                        perps_account_supervisor_enabled=True,
                        perps_account_supervisor_state="running",
                    ),
                )
                account_path = Path(directory) / "account-supervisor.json"
                old_stamp = (datetime.now(timezone.utc) - timedelta(seconds=120)).isoformat()
                account_path.write_text(json.dumps({
                    "schema_version": 1,
                    "mode": "PERPS_ACCOUNT_READ_ONLY_SUPERVISOR",
                    "enabled": True,
                    "worker_state": "healthy",
                    "last_heartbeat_at": old_stamp,
                    "last_preflight_at": old_stamp,
                    "last_error_code": None,
                    "consecutive_failures": 0,
                    "recovery_completed": True,
                    "recovered_interrupted_submissions": 0,
                    "read_only_preflight_passed": True,
                    "blocked_reasons": [],
                    "observations": {
                        "portfolio_fresh": True,
                        "auto_cancel_armed": True,
                        "fee_schedule_fresh": True,
                        "account_fee_tier": 0,
                        "margin_available": "100",
                    },
                    "poll_interval_seconds": 30,
                    "cycle_timeout_seconds": 60,
                }), encoding="utf-8")
                app.PERPS_ACCOUNT_SUPERVISOR_STATUS_FILE = account_path
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/service-supervisor"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))

                nested = payload["perps_account_supervisor"]
                self.assertEqual(nested["worker_state"], "stale")
                self.assertFalse(nested["heartbeat_fresh"])
                self.assertGreater(nested["heartbeat_age_seconds"], 90)
                self.assertFalse(nested["order_submission_allowed"])
                self.assertFalse(nested["live_execution_enabled"])
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_supervisor
                app.PERPS_ACCOUNT_SUPERVISOR_STATUS_FILE = old_account

    def test_service_supervisor_endpoint_is_explicit_when_not_supervised(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_path = app.SUPERVISOR_STATUS_FILE
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.SUPERVISOR_STATUS_FILE = Path(directory) / "not-created.json"
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/service-supervisor"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertFalse(payload["supervised"])
                self.assertEqual(payload["service_state"], "unknown")
                self.assertEqual(payload["status_error"], "status_file_missing")
                self.assertFalse(payload["order_submission_allowed"])
                self.assertEqual(payload["execution"], "none")
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.SUPERVISOR_STATUS_FILE = old_path


    def test_news_endpoint_returns_status_and_attributed_items(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_state = dict(app._news_state)
        old_items = list(app._news_items_cache)
        old_matches = list(app._news_matches_cache)
        try:
            with app._news_lock:
                app._news_state.update({
                    "worker_running": True,
                    "feeds_configured": 1,
                    "feeds_succeeded": 1,
                    "feeds_failed": 0,
                    "last_success_at": app.utc_now(),
                    "last_error": None,
                })
                app._news_items_cache[:] = [{
                    "id": "test-id",
                    "source": "Example News",
                    "title": "A test headline",
                    "url": "https://example.org/story",
                }]
                app._news_matches_cache[:] = [{
                    "news_title": "A test headline",
                    "market_question": "Will this happen?",
                    "research_only": True,
                    "execution": "none",
                }]
            thread.start()
            address = f"http://127.0.0.1:{server.server_port}/news"
            with http_urlopen(address, timeout=3) as response:
                payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(payload["feeds_succeeded"], 1)
            self.assertEqual(payload["items"][0]["source"], "Example News")
            self.assertEqual(payload["items"][0]["url"], "https://example.org/story")
            with http_urlopen(f"http://127.0.0.1:{server.server_port}/matches", timeout=3) as response:
                matches = json.loads(response.read().decode("utf-8"))
            self.assertTrue(matches["research_only"])
            self.assertEqual(matches["execution"], "none")
            self.assertEqual(matches["items"][0]["news_title"], "A test headline")
            self.assertEqual(matches["freshness_summary"]["candidate_count"], 1)
            self.assertEqual(
                matches["freshness_summary"]["counts_by_status"]["unknown_timestamp"], 1
            )
            self.assertNotIn("news_age_seconds", app._news_matches_cache[0])
        finally:
            server.shutdown()
            server.server_close()
            if thread.is_alive():
                thread.join(timeout=2)
            with app._news_lock:
                app._news_state.clear()
                app._news_state.update(old_state)
                app._news_items_cache[:] = old_items
                app._news_matches_cache[:] = old_matches


    def test_research_features_endpoint_returns_latest_snapshot_per_market(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        old_path = app.RESEARCH_FEATURES
        with tempfile.TemporaryDirectory() as directory:
            try:
                app.RESEARCH_FEATURES = Path(directory) / "research_features.jsonl"
                app.RESEARCH_FEATURES.write_text(
                    json.dumps({
                        "market_id": "m1", "observed_at": "2026-10-30T11:00:00+00:00",
                        "gamma_yes_probability": 0.4, "clob_book_usable": True,
                        "clob_book_quality_eligible": True, "news_match_count_24h": 0,
                    }) + "\n" +
                    json.dumps({
                        "market_id": "m1", "observed_at": "2026-10-30T12:00:00+00:00",
                        "gamma_yes_probability": 0.6, "clob_book_usable": False,
                        "clob_book_quality_eligible": False, "news_match_count_24h": 2,
                    }) + "\n",
                    encoding="utf-8",
                )
                thread.start()
                address = f"http://127.0.0.1:{server.server_port}/research-features"
                with http_urlopen(address, timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["mode"], "RESEARCH_FEATURES_V1")
                self.assertEqual(payload["markets_with_latest_features"], 1)
                self.assertEqual(payload["items"][0]["gamma_yes_probability"], 0.6)
                self.assertEqual(payload["summary"]["news_matches_24h_total"], 2)
                self.assertIsNone(payload["forecast"])
                self.assertEqual(payload["execution"], "none")
            finally:
                server.shutdown()
                server.server_close()
                if thread.is_alive():
                    thread.join(timeout=2)
                app.RESEARCH_FEATURES = old_path


    def test_independent_model_evaluation_reports_insufficient_data_without_fitting(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old_features = app.RESEARCH_FEATURES
            old_resolutions = app.RESOLUTIONS
            old_collector = app._resolution_collector
            try:
                app.RESEARCH_FEATURES = root / "research_features.jsonl"
                app.RESOLUTIONS = root / "resolved_markets.jsonl"
                app._resolution_collector = None
                report = app.independent_model_evaluation_payload()
                self.assertEqual(report["mode"], "INDEPENDENT_FEATURE_MODEL_EVALUATION_V1")
                self.assertEqual(report["status"], "insufficient_data")
                self.assertEqual(report["eligible_markets"], 0)
                self.assertTrue(report["research_only"])
                self.assertIsNone(report["forecast"])
                self.assertEqual(report["execution"], "none")
                self.assertEqual(report["real_money_execution"], "not_implemented")
                self.assertEqual(report["walk_forward_validation"]["status"], "insufficient_data")
                self.assertFalse(report["walk_forward_validation"]["live_execution_enabled"])
                self.assertEqual(report["execution"], "none")
            finally:
                app.RESEARCH_FEATURES = old_features
                app.RESOLUTIONS = old_resolutions
                app._resolution_collector = old_collector


    def test_feature_snapshot_schedule_restores_latest_timestamps_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old_path = app.RESEARCH_FEATURES
            old_timestamps = dict(app._research_feature_last_written)
            old_loaded = app._research_feature_schedule_loaded
            try:
                app.RESEARCH_FEATURES = root / "research_features.jsonl"
                older = datetime(2026, 10, 30, 10, tzinfo=timezone.utc)
                newer = datetime(2026, 10, 30, 11, tzinfo=timezone.utc)
                rotated = app.RESEARCH_FEATURES.with_name("research_features.jsonl.1")
                rotated.write_text(json.dumps({
                    "market_id": "m1", "observed_at": older.isoformat(),
                }) + "\n", encoding="utf-8")
                app.RESEARCH_FEATURES.write_text(
                    json.dumps({"market_id": "m1", "observed_at": newer.isoformat()}) + "\n"
                    + "{malformed json}\n",
                    encoding="utf-8",
                )
                app._research_feature_last_written.clear()
                app._research_feature_schedule_loaded = False
                app.load_research_feature_schedule()
                self.assertTrue(app._research_feature_schedule_loaded)
                self.assertEqual(app._research_feature_last_written["m1"], newer.timestamp())
            finally:
                app.RESEARCH_FEATURES = old_path
                app._research_feature_last_written.clear()
                app._research_feature_last_written.update(old_timestamps)
                app._research_feature_schedule_loaded = old_loaded

    def test_settle_open_paper_positions_combines_fetched_and_retained_records(self):
        class FakeTrader:
            def __init__(self):
                self.settled = None
            def snapshot(self):
                return {"positions_list": [
                    {"market_id": "market-a"}, {"market_id": "market-b"},
                ]}
            def settle_resolved_positions(self, rows):
                self.settled = rows
                return {"settled_count": len(rows), "settled": rows}

        class FakeCollector:
            def load_resolutions(self, market_ids):
                self.asserted_ids = market_ids
                return [{
                    "market_id": "market-b", "resolved_yes": 0,
                    "resolved_at": "2026-10-30T12:00:00+00:00",
                }]

        trader = FakeTrader()
        collector = FakeCollector()
        result = app.settle_open_paper_positions(
            collector, trader, [{
                "market_id": "market-a", "resolved_yes": 1,
                "resolved_at": "2026-10-30T11:00:00+00:00",
            }],
        )
        self.assertEqual(collector.asserted_ids, {"market-a", "market-b"})
        self.assertEqual(result["settled_count"], 2)
        self.assertEqual({row["market_id"] for row in trader.settled}, {"market-a", "market-b"})


    def test_settle_open_paper_positions_blocks_conflicts_between_retained_and_fresh_results(self):
        class FakeTrader:
            def __init__(self):
                self.received = None
            def snapshot(self):
                return {"positions_list": [
                    {"market_id": "market-conflict"},
                    {"market_id": "market-valid"},
                ]}
            def settle_resolved_positions(self, rows):
                self.received = rows
                return {"settled_count": len(rows), "settled": rows, "skipped": {}}

        class FakeCollector:
            def load_resolutions(self, market_ids):
                return [
                    {"market_id": "market-conflict", "resolved_yes": 0,
                     "resolved_at": "2026-10-30T12:00:00+00:00"},
                ]

        trader = FakeTrader()
        result = app.settle_open_paper_positions(
            FakeCollector(), trader, [
                {"market_id": "market-conflict", "resolved_yes": 1,
                 "resolved_at": "2026-10-30T13:00:00+00:00"},
                {"market_id": "market-valid", "resolved_yes": 1,
                 "resolved_at": "2026-10-30T13:00:00+00:00"},
            ],
        )
        self.assertEqual(result["settled_count"], 1)
        self.assertEqual([row["market_id"] for row in trader.received], ["market-valid"])
        self.assertEqual(result["skipped"]["conflicting_persisted_resolution"], 1)
        self.assertEqual(result["conflicting_market_ids"], ["market-conflict"])


    def test_resolution_settlement_diagnostics_are_visible_in_resolution_endpoint(self):
        from app import _resolution_state, Handler
        original = dict(_resolution_state)
        try:
            _resolution_state.update({
                "paper_positions_settled_last_poll": 1,
                "paper_settlements_total_reported": 4,
                "paper_settlement_skipped_last_poll": {
                    "conflicting_persisted_resolution": 1,
                    "invalid_resolution": 0,
                },
                "paper_settlement_conflicts_last_poll": ["market-conflict"],
                "paper_settlement_warning": "conflicting resolution evidence",
            })
            payload = {
                **_resolution_state,
                "research_only": True,
                "execution": "none",
            }
            self.assertEqual(payload["paper_positions_settled_last_poll"], 1)
            self.assertEqual(payload["paper_settlements_total_reported"], 4)
            self.assertEqual(payload["paper_settlement_conflicts_last_poll"], ["market-conflict"])
            self.assertIn("conflicting", payload["paper_settlement_warning"])
        finally:
            _resolution_state.clear()
            _resolution_state.update(original)

    def test_settle_open_paper_positions_ignores_unrelated_resolutions(self):
        class FakeTrader:
            def snapshot(self):
                return {"positions_list": [{"market_id": "market-open"}]}
            def settle_resolved_positions(self, rows):
                return {"settled_count": len(rows), "settled": rows}

        class FakeCollector:
            def load_resolutions(self, market_ids):
                return [{
                    "market_id": "not-open", "resolved_yes": 1,
                    "resolved_at": "2026-10-30T12:00:00+00:00",
                }]

        result = app.settle_open_paper_positions(
            FakeCollector(), FakeTrader(), [{
                "market_id": "other", "resolved_yes": 1,
                "resolved_at": "2026-10-30T12:00:00+00:00",
            }],
        )
        self.assertEqual(result["settled_count"], 0)


    def test_current_model_forecasts_payload_is_research_only(self):
        with patch.object(app, "forecast_current_feature_files", return_value={
            "mode": "CURRENT_FEATURE_MODEL_FORECASTS_V1",
            "status": "insufficient_data",
            "research_only": True,
            "decision": "NO_ACTION_RESEARCH_ONLY",
            "execution": "none",
            "live_execution_enabled": False,
        }) as forecast:
            payload = app.current_model_forecasts_payload()
        self.assertEqual(payload["mode"], "CURRENT_FEATURE_MODEL_FORECASTS_V1")
        self.assertEqual(payload["decision"], "NO_ACTION_RESEARCH_ONLY")
        self.assertFalse(payload["live_execution_enabled"])
        forecast.assert_called_once()

    def test_event_live_gate_endpoint_is_fail_closed_and_read_only(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        try:
            thread.start()
            address = f"http://127.0.0.1:{server.server_port}/event-live-gate"
            with http_urlopen(address, timeout=3) as response:
                payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.status, 200)
            self.assertEqual(payload["mode"], "EVENT_MARKET_LIVE_RELEASE_GATE_ONLY")
            self.assertFalse(payload["all_release_gates_passed"])
            self.assertFalse(payload["eligible_for_separate_gateway_review"])
            self.assertFalse(payload["order_submission_allowed"])
            self.assertFalse(payload["order_signing_allowed"])
            self.assertTrue(payload["read_only"])
            self.assertFalse(payload["private_credentials_loaded"])
        finally:
            server.shutdown()
            server.server_close()
            if thread.is_alive():
                thread.join(timeout=2)

    def test_control_center_serves_read_only_dashboard_with_security_headers(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        try:
            thread.start()
            address = f"http://127.0.0.1:{server.server_port}/control-center"
            with http_urlopen(address, timeout=3) as response:
                html = response.read().decode("utf-8")
                self.assertEqual(response.status, 200)
                self.assertIn("text/html", response.headers.get("Content-Type", ""))
                self.assertEqual(response.headers.get("X-Frame-Options"), "DENY")
                self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
                self.assertEqual(response.headers.get("Cache-Control"), "no-store")
                policy = response.headers.get("Content-Security-Policy", "")
                self.assertIn("connect-src 'self'", policy)
                self.assertIn("frame-ancestors 'none'", policy)
            self.assertIn("Polymarket Bot Control Center", html)
            self.assertIn("Read-only monitoring", html)
            self.assertIn("/news", html)
            self.assertIn("Global news intelligence", html)
            self.assertIn("Languages succeeded", html)
            self.assertIn("GDELT source countries seen", html)
            self.assertIn("Directional analysis languages", html)
            self.assertIn("/perps-paper", html)
            self.assertIn("/perps-live-gate", html)
            self.assertIn("/event-live-gate", html)
            self.assertIn("Event-market live release gates", html)
            self.assertIn("/perps-account-supervisor", html)
            self.assertIn("Perps account supervision", html)
            self.assertIn("RSS data path", html)
            self.assertIn("RSS live poll succeeded / configured", html)
            self.assertIn("RSS requests made by Paper worker", html)
            self.assertIn("RSS articles available in shared archive", html)
            self.assertIn("GDELT archive lanes represented / configured", html)
            self.assertIn("GDELT API requests made by Paper worker", html)
            self.assertIn("Non-English articles kept unscored", html)
            self.assertIn("Coverage tags (regions / countries)", html)
            self.assertIn("Gamma candidates discovered", html)
            self.assertIn("Gamma pages attempted / succeeded", html)
            self.assertIn("Gamma pages failed", html)
            self.assertIn("Gamma discovery complete", html)
            self.assertIn("Category quota", html)
            self.assertIn("Markets selected for book checks", html)
            self.assertIn("Fresh two-sided market snapshots", html)
            self.assertIn("CLOB outcome-token book requests", html)
            self.assertIn("Market categories represented", html)
            self.assertIn("d.read_only_enforcement", html)
            self.assertIn("d.credential_scope_enforced_by_venue", html)
            self.assertIn("d.credential_write_capability", html)
            self.assertIn("d.same_uid_process_isolation_verified", html)
            self.assertIn("perps_order_journal_present", html)
            self.assertIn("perps_order_journal_backed_up", html)
            self.assertIn("backup_files_expected_last_run", html)
            self.assertIn("Live order submission and signing remain disabled", html)
            self.assertNotIn("<input", html.lower())
            self.assertNotIn("type=\"password\"", html.lower())
            self.assertNotIn("submit_limit_order", html)
            self.assertNotIn("PERPS_LIVE_CONFIRMATION", html)
        finally:
            server.shutdown()
            server.server_close()
            if thread.is_alive():
                thread.join(timeout=2)


class WorkerRetryIntegrationTests(unittest.TestCase):
    def test_worker_retry_delay_grows_to_shared_cap(self):
        with patch("app.random.random", return_value=0.5):
            delays = [
                app._worker_retry_delay(RuntimeError("upstream unavailable"), count, base_seconds=60)
                for count in (1, 2, 3, 4, 5)
            ]
        self.assertEqual(delays, [60.0, 120.0, 240.0, 480.0, 900.0])

    def test_worker_retry_delay_respects_http_retry_after(self):
        from email.message import Message
        from urllib.error import HTTPError

        headers = Message()
        headers["Retry-After"] = "180"
        error = HTTPError("https://example.invalid", 429, "rate limited", headers, None)
        with patch("app.random.random", return_value=0.5):
            delay = app._worker_retry_delay(error, 1, base_seconds=60)
        self.assertEqual(delay, 180.0)

    def test_worker_retry_delay_never_exceeds_shared_cap(self):
        from email.message import Message
        from urllib.error import HTTPError

        headers = Message()
        headers["Retry-After"] = "3600"
        error = HTTPError("https://example.invalid", 429, "rate limited", headers, None)
        with patch("app.random.random", return_value=0.5):
            delay = app._worker_retry_delay(error, 1, base_seconds=60)
        self.assertEqual(delay, 900.0)


class PerpsPaperBackupHealthTests(unittest.TestCase):
    def test_recent_verified_pair_is_healthy(self):
        now = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
        snapshot = {
            "backup_interval_hours": 6,
            "last_backup_at": (now - timedelta(hours=1)).isoformat(),
            "backup_files_last_run": 2,
            "backup_error_type": None,
            "backup_consecutive_failures": 0,
            "last_backup_manifest_name": "perps-backup-manifest.json",
        }
        result = app.perps_backup_health_component(snapshot, now)
        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["backup_files_last_run"], 2)
        self.assertEqual(result["stale_after_seconds"], 8 * 3600)

    def test_missing_or_stale_backup_fails_closed(self):
        now = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
        missing = app.perps_backup_health_component({}, now)
        self.assertEqual(missing["status"], "starting")
        stale = app.perps_backup_health_component({
            "backup_interval_hours": 6,
            "last_backup_at": (now - timedelta(hours=10)).isoformat(),
            "backup_files_last_run": 2,
            "backup_consecutive_failures": 0,
        }, now)
        self.assertEqual(stale["status"], "stale")

    def test_incomplete_backup_and_backup_errors_are_degraded(self):
        now = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
        base = {
            "last_backup_at": (now - timedelta(minutes=10)).isoformat(),
            "backup_files_last_run": 1,
            "backup_consecutive_failures": 0,
        }
        self.assertEqual(app.perps_backup_health_component(base, now)["status"], "degraded")
        failed = {
            **base,
            "backup_files_last_run": 2,
            "backup_error_type": "OSError",
            "backup_consecutive_failures": 1,
        }
        self.assertEqual(app.perps_backup_health_component(failed, now)["status"], "degraded")

    def test_existing_perps_order_journal_must_be_in_the_verified_backup_set(self):
        now = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
        base = {
            "backup_interval_hours": 6,
            "last_backup_at": (now - timedelta(minutes=10)).isoformat(),
            "last_backup_manifest_name": "perps-backup-manifest.json",
            "backup_consecutive_failures": 0,
            "perps_order_journal_present": True,
            "perps_order_journal_backed_up": False,
            "backup_files_last_run": 2,
            "backup_files_expected_last_run": 2,
        }
        missing_journal_copy = app.perps_backup_health_component(base, now)
        self.assertEqual(missing_journal_copy["status"], "degraded")
        self.assertTrue(missing_journal_copy["perps_order_journal_present"])
        self.assertFalse(missing_journal_copy["perps_order_journal_backed_up"])

        complete = {
            **base,
            "perps_order_journal_backed_up": True,
            "backup_files_last_run": 3,
            "backup_files_expected_last_run": 3,
        }
        verified = app.perps_backup_health_component(complete, now)
        self.assertEqual(verified["status"], "healthy")
        self.assertEqual(verified["backup_files_last_run"], 3)
        self.assertEqual(verified["backup_files_expected_last_run"], 3)

    def test_order_journal_appearing_after_previous_two_database_backup_is_degraded(self):
        now = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
        snapshot = {
            "backup_interval_hours": 6,
            "last_backup_at": (now - timedelta(minutes=10)).isoformat(),
            "last_backup_manifest_name": "perps-backup-manifest.json",
            "backup_consecutive_failures": 0,
            "backup_files_last_run": 2,
            "backup_files_expected_last_run": 2,
            "perps_order_journal_present": True,
            "perps_order_journal_backed_up": False,
        }
        result = app.perps_backup_health_component(snapshot, now)
        self.assertEqual(result["status"], "degraded")

    def test_future_dated_backup_is_invalid(self):
        now = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)
        result = app.perps_backup_health_component({
            "last_backup_at": (now + timedelta(minutes=5)).isoformat(),
            "backup_files_last_run": 2,
        }, now)
        self.assertEqual(result["status"], "invalid")


class PaperAdmissionStatusEndpointTests(unittest.TestCase):
    def test_paper_admission_endpoint_is_read_only_and_reports_unresolved_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "admission.sqlite3"
            lock = root / "admission.lock"
            connection = sqlite3.connect(database)
            connection.execute("""
                CREATE TABLE portfolio_admissions (
                    admission_id TEXT PRIMARY KEY, venue TEXT NOT NULL,
                    exposure_usd TEXT NOT NULL, positions INTEGER NOT NULL,
                    status TEXT NOT NULL, created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL, reconciled_at TEXT,
                    ledger_entry_id TEXT
                )
            """)
            connection.execute(
                "INSERT INTO portfolio_admissions VALUES "
                "('opaque-id','POLYMARKET','10',1,'AWAITING_RECONCILIATION',"
                "'2026-12-05T00:00:00+00:00','2026-12-05T00:00:00+00:00',NULL,NULL)"
            )
            connection.commit()
            connection.close()
            lock.write_text("", encoding="utf-8")
            lock.chmod(0o600)

            server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            try:
                thread.start()
                with patch.dict(os.environ, {
                    "DATA_DIR": directory,
                    "PAPER_ADMISSION_DB": str(database),
                    "PAPER_ADMISSION_LOCK_PATH": str(lock),
                }):
                    with http_urlopen(
                        f"http://127.0.0.1:{server.server_port}/paper-admission",
                        timeout=3,
                    ) as response:
                        payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["status"], "degraded")
                self.assertEqual(payload["awaiting_reconciliation_count"], 1)
                self.assertEqual(payload["unresolved_count"], 1)
                self.assertFalse(payload["runtime_integrated_into_event_engine"])
                self.assertFalse(payload["runtime_integrated_into_perps_engine"])
                self.assertFalse(payload["order_admission_allowed"])
                self.assertFalse(payload["live_execution_enabled"])
                self.assertNotIn("opaque-id", repr(payload))
                self.assertNotIn(directory, repr(payload))
                self.assertEqual(
                    connection_is_read_only(database), 1
                )
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_paper_admission_endpoint_returns_503_when_coordinator_database_is_missing(self):
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.sqlite3"
            try:
                thread.start()
                with patch.dict(os.environ, {
                    "DATA_DIR": directory,
                    "PAPER_ADMISSION_DB": str(missing),
                    "PAPER_ADMISSION_LOCK_PATH": str(Path(directory) / "missing.lock"),
                }):
                    try:
                        http_urlopen(
                            f"http://127.0.0.1:{server.server_port}/paper-admission",
                            timeout=3,
                        )
                    except Exception as exc:
                        from urllib.error import HTTPError
                        self.assertIsInstance(exc, HTTPError)
                        self.assertEqual(exc.code, 503)
                        payload = json.loads(exc.read().decode("utf-8"))
                    else:
                        self.fail("missing coordinator database must return HTTP 503")
                self.assertFalse(payload["available"])
                self.assertFalse(missing.exists())
                self.assertFalse(payload["order_admission_allowed"])
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


def connection_is_read_only(path: Path) -> int:
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return int(connection.execute("PRAGMA query_only").fetchone()[0])
    finally:
        connection.close()


if __name__ == "__main__":
    unittest.main()
