import contextlib
import io
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import paper_session_tools as tools

RAILWAY = Path(__file__).resolve().parents[1] / ".railway" / "railway.ts"

SAMPLE = '''
export default x(() => {
  const worker = service("w", {
    env: {
      DATA_DIR: "/app/data",
      // a comment line is fine
      DRY_RUN: "true",
      LIVE_EXECUTION_ENABLED: "false",
      LIVE_TRADING_ENABLED: "false",
      LIVE_TRADING_ARMED: "false",
      ENABLE_USER_ORDER_MONITOR: "false",
      RAILWAY_DEPLOYMENT_DRAINING_SECONDS: "30",
      PAPER_DATABASE_PATH: "/app/data/paper.sqlite3",
      POLL_SECONDS: "60"
    }
  });
});
'''


class ServiceBudgetTests(unittest.TestCase):
    """The job is stopped at 355 minutes; a slow start has to shorten the service, never the save after it."""

    def test_a_normal_start_keeps_the_planned_length(self):
        self.assertEqual(tools.service_seconds(325, job_started=1000, now=1000 + 5 * 60), 325 * 60)

    def test_a_slow_restore_shortens_the_service_and_leaves_the_reserve(self):
        late = 12 * 60
        seconds = tools.service_seconds(325, job_started=1000, now=1000 + late)
        self.assertEqual(late + seconds + tools.RESERVE_MIN * 60, tools.JOB_LIMIT_MIN * 60)
        self.assertLess(seconds, 325 * 60)

    def test_a_short_session_is_never_stretched_and_a_hopeless_one_still_runs_a_minute(self):
        self.assertEqual(tools.service_seconds(3, job_started=0, now=600), 180)
        self.assertEqual(tools.service_seconds(325, job_started=0, now=400 * 60), 60)

    def test_the_limits_are_those_of_the_workflow(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "paper-session.yml").read_text(encoding="utf-8")
        self.assertIn(f"timeout-minutes: {tools.JOB_LIMIT_MIN}\n    steps:", workflow)

    def test_the_command_prints_the_seconds(self):
        with contextlib.redirect_stdout(io.StringIO()) as output, mock.patch.object(tools.time, "time", return_value=1060.0):
            self.assertEqual(tools.main(["service-seconds", "--minutes", "10", "--job-started", "1000"]), 0)
        self.assertEqual(output.getvalue().strip(), "600")


class ParseTests(unittest.TestCase):
    def test_parses_the_env_block_only(self):
        env = tools.parse_railway_env(SAMPLE)
        self.assertEqual(env["POLL_SECONDS"], "60")
        self.assertEqual(env["PAPER_DATABASE_PATH"], "/app/data/paper.sqlite3")
        self.assertNotIn("worker", env)

    def test_rejects_missing_unclosed_empty_duplicate_and_unknown_shapes(self):
        for bad in ("no env here", 'env: {\n A: "1",\n', 'env: {\n}\n', 'env: {\n A: "1",\n A: "2"\n}\n',
                    'env: {\n A: someFunction(),\n}\n'):
            with self.assertRaises(ValueError, msg=bad):
                tools.parse_railway_env(bad)

    def test_the_real_railway_file_parses_and_is_a_paper_configuration(self):
        env = tools.parse_railway_env(RAILWAY.read_text(encoding="utf-8"))
        session = tools.to_session_env(env, "/work/data")
        self.assertEqual(session["DATA_DIR"], "/work/data")
        self.assertTrue(all(v == "/work/data" or v.startswith("/work/data/")
                            for k, v in session.items() if k.endswith(("_DB", "_PATH", "_FILE", "_DIRECTORY"))))
        self.assertFalse(any("/app/data" in v for v in session.values()))


class SessionEnvTests(unittest.TestCase):
    def railway(self, **overrides):
        env = tools.parse_railway_env(SAMPLE)
        env.update(overrides)
        return env

    def test_paths_are_rewritten_and_platform_variables_dropped(self):
        session = tools.to_session_env(self.railway(), "/runner/data")
        self.assertEqual(session["PAPER_DATABASE_PATH"], "/runner/data/paper.sqlite3")
        self.assertNotIn("RAILWAY_DEPLOYMENT_DRAINING_SECONDS", session)

    def test_a_session_keeps_two_local_backups_because_its_artifact_is_one(self):
        railway = tools.parse_railway_env(RAILWAY.read_text(encoding="utf-8"))
        self.assertEqual((railway["PERPS_BACKUP_RETAIN"], railway["PAPER_BACKUP_RETAIN"]), ("30", "30"))  # a server keeps its own week
        session = tools.to_session_env(railway, "/d")
        self.assertEqual((session["PERPS_BACKUP_RETAIN"], session["PAPER_BACKUP_RETAIN"]), ("2", "2"))
        self.assertNotIn("PERPS_BACKUP_RETAIN", tools.to_session_env(self.railway(), "/d"))

    def test_every_live_or_account_switch_must_be_off(self):
        for flag, bad in (("DRY_RUN", "false"), ("LIVE_EXECUTION_ENABLED", "true"),
                          ("LIVE_TRADING_ENABLED", "true"), ("LIVE_TRADING_ARMED", "true"),
                          ("ENABLE_USER_ORDER_MONITOR", "true")):
            with self.assertRaises(tools.UnsafeSessionError, msg=flag):
                tools.to_session_env(self.railway(**{flag: bad}), "/d")

    def test_missing_safety_flag_is_unsafe_not_assumed_off(self):
        env = self.railway()
        del env["LIVE_TRADING_ARMED"]
        with self.assertRaises(tools.UnsafeSessionError):
            tools.to_session_env(env, "/d")

    def test_credentials_can_never_enter_a_session(self):
        with self.assertRaises(tools.UnsafeSessionError):
            tools.to_session_env(self.railway(POLYMARKET_PRIVATE_KEY="x"), "/d")

    def test_github_env_file_rejects_multiline_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "env"
            tools.write_github_env({"A": "1", "B": "two"}, target)
            self.assertEqual(target.read_text(), "A=1\nB=two\n")
            with self.assertRaises(ValueError):
                tools.write_github_env({"A": "1\nINJECT=1"}, target)

    def test_cli_env_writes_file_and_refuses_unsafe_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "railway.ts"
            good.write_text(SAMPLE, encoding="utf-8")
            out = Path(tmp) / "gh_env"
            self.assertEqual(tools.main(["env", "--railway", str(good), "--data-dir", "/r/data", "--github-env", str(out)]), 0)
            self.assertIn("DATA_DIR=/r/data\n", out.read_text())
            bad = Path(tmp) / "bad.ts"
            bad.write_text(SAMPLE.replace('DRY_RUN: "true"', 'DRY_RUN: "false"'), encoding="utf-8")
            with self.assertRaises(tools.UnsafeSessionError):
                tools.main(["env", "--railway", str(bad), "--data-dir", "/r/data", "--github-env", str(out)])


class SummaryTests(unittest.TestCase):
    def test_summary_lists_failures_and_scalars_only(self):
        start = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)
        results = {
            "/health": {"status": 200, "payload": {"status": "ok", "nested": {"secret": "x"}, "n": 3}, "error": None},
            "/perps-paper": {"status": None, "payload": None, "error": "URLError"},
        }
        markdown, document = tools.build_summary(
            results, minutes=330, started_at=start, finished_at=start + timedelta(minutes=331), run_url="https://x/run/1")
        self.assertEqual(document["endpoints_ok"], ["/health"])
        self.assertEqual(document["endpoints_failed"], ["/perps-paper"])
        self.assertEqual(document["endpoints"]["/health"], {"status": "ok", "n": 3})
        self.assertNotIn("secret", json.dumps(document))
        self.assertIn("1/2", markdown)
        self.assertIn("paper only", markdown)

    def test_highlights_pick_the_numbers_a_human_wants_and_ignore_missing_fields(self):
        results = {
            "/perps-paper": {"status": 200, "error": None, "payload": {"portfolio": {
                "equity": "993.88", "cash": "956.4", "open_positions": 3, "closed_positions": 8,
                "closed_net_pnl": "-6.07", "halted": False, "internal_blob": {"x": 1},
                "performance": {"closed_trades": 8, "winning_trades": 1, "losing_trades": 7,
                                "win_rate_pct": "12.50", "profit_factor": "0.0543",
                                "total_fees_paid": "0.197", "out_of_sample_validated": False},
                "event_counts": {"CLOSED": 8, "ENTRY_BLOCKED": 5620},
                "entry_blocked_reasons": {"max_open_positions": 5000, "spread_too_wide": 620}}}},
            "/paper": {"status": 200, "error": None, "payload": {"metrics": {
                "equity": 100.0, "closed_trades": 0, "realized_pnl": 0.0, "secret_looking": "no"}}},
            "/event-paper": {"status": 200, "error": None, "payload": {
                "cycles": 66, "total_failures": 0, "portfolio": {"performance": {"evaluation_status": "insufficient_sample"}}}},
            "/perps-market": {"status": 200, "error": None, "payload": {"snapshots_inserted_total": 7311}},
            "/health": {"status": 200, "error": None, "payload": {"status": "degraded", "components": {
                "gdelt": {"status": "stale", "last_error": "boom"}, "market_data": {"status": "healthy"}}}},
            "/execution-readiness": {"status": 500, "error": "http_500", "payload": None},
        }
        highlights = tools.extract_highlights(results)
        self.assertEqual(highlights["perps_paper"]["perf_winning_trades"], 1)
        self.assertEqual(highlights["perps_paper"]["perf_closed_trades"], 8)
        self.assertEqual(highlights["perps_paper"]["event_counts"]["ENTRY_BLOCKED"], 5620)
        self.assertEqual(highlights["perps_paper"]["entry_blocked_reasons"]["max_open_positions"], 5000)
        self.assertNotIn("internal_blob", highlights["perps_paper"])
        self.assertEqual(highlights["event_paper_portfolio"], {"equity": 100.0, "closed_trades": 0, "realized_pnl": 0.0})
        self.assertEqual(highlights["event_worker"]["evaluation_status"], "insufficient_sample")
        self.assertEqual(highlights["health"]["components"], {"gdelt": "stale", "market_data": "healthy"})
        self.assertNotIn("boom", json.dumps(highlights))
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        markdown, document = tools.build_summary(results, minutes=330, started_at=start, finished_at=start)
        self.assertIn("## Highlights", markdown)
        self.assertIn("perf_win_rate_pct: 12.50", markdown)
        self.assertEqual(document["highlights"], highlights)

    def test_highlights_survive_empty_and_failed_endpoints(self):
        self.assertEqual(tools.extract_highlights({}), {})
        self.assertEqual(tools.extract_highlights({"/perps-paper": {"status": None, "payload": None, "error": "x"}}), {})
        self.assertEqual(tools.extract_highlights({"/perps-paper": {"status": 200, "payload": {"portfolio": None}}}), {})

    def test_highlights_never_copy_nested_values_or_trust_non_200_payloads(self):
        nested = {"/perps-paper": {"status": 200, "error": None, "payload": {"portfolio": {
            "equity": {"leak": "x"}, "cash": "1", "performance": {"win_rate_pct": ["a"]}}}}}
        found = tools.extract_highlights(nested)["perps_paper"]
        self.assertEqual(found, {"cash": "1"})
        broken = {"/perps-paper": {"status": 500, "error": "http_500", "payload": {"portfolio": {"equity": "1"}}}}
        self.assertEqual(tools.extract_highlights(broken), {})

    def test_cli_summary_needs_health_to_succeed(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            tools, "fetch_endpoints",
            return_value={"/health": {"status": 200, "payload": {"status": "ok"}, "error": None}},
        ):
            code = tools.main(["summary", "--started", "2026-12-01T06:00:00+00:00", "--minutes", "3", "--out", tmp])
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "latest.md").exists())
            self.assertTrue((Path(tmp) / "endpoints" / "health.json").exists())
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            tools, "fetch_endpoints", return_value={"/health": {"status": None, "payload": None, "error": "URLError"}},
        ):
            self.assertEqual(
                tools.main(["summary", "--started", "2026-12-01T06:00:00+00:00", "--minutes", "3", "--out", tmp]), 1)


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.db = self.dir / "perps_paper.sqlite3"
        self.log = self.dir / "reconciliations.jsonl"
        self.now = datetime(2026, 12, 2, 7, 30, tzinfo=timezone.utc)

    def make_db(self, *, halted, reason, positions=1):
        import sqlite3
        conn = sqlite3.connect(self.db)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(
            "CREATE TABLE perps_paper_account (account_id INTEGER PRIMARY KEY, cash TEXT, peak_equity TEXT,"
            " utc_day TEXT, day_start_equity TEXT, halted INTEGER, halt_reason TEXT, updated_at TEXT);"
            "CREATE TABLE perps_paper_positions (position_id INTEGER PRIMARY KEY, symbol TEXT, status TEXT, net_pnl TEXT);")
        conn.execute("INSERT INTO perps_paper_account VALUES (1,'981.8','1000.3','2026-12-01','1000',?,?,'t')",
                     (int(halted), reason))
        for i in range(positions):
            conn.execute("INSERT INTO perps_paper_positions (symbol, status, net_pnl) VALUES ('BTC','OPEN','0')")
        conn.execute("INSERT INTO perps_paper_positions (symbol, status, net_pnl) VALUES ('ETH','CLOSED','-1.5')")
        conn.execute("INSERT INTO perps_paper_positions (symbol, status, net_pnl) VALUES ('ETH','LIQUIDATED','-2.0')")
        conn.commit()
        conn.close()

    def test_funding_gap_halt_is_archived_and_logged(self):
        import sqlite3
        self.make_db(halted=True, reason="funding_history_gap")
        result = tools.reconcile_halted_perps_paper(self.db, self.log, now=self.now)
        self.assertEqual(result["action"], "archived_halted_perps_paper_account")
        self.assertFalse(self.db.exists())
        archive = self.dir / result["archive"]
        self.assertTrue(archive.exists())
        self.assertIn("funding_history_gap", archive.name)
        conn = sqlite3.connect(archive)
        self.assertEqual(conn.execute("SELECT halted, halt_reason FROM perps_paper_account").fetchone(),
                         (1, "funding_history_gap"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM perps_paper_positions").fetchone()[0], 3)
        conn.close()
        record = json.loads(self.log.read_text().splitlines()[-1])
        self.assertEqual((record["halt_reason"], record["positions_open_at_halt"], record["cash_at_halt"]),
                         ("funding_history_gap", 1, "981.8"))  # one OPEN row; CLOSED/LIQUIDATED rows are not "open"
        self.assertEqual(record["closed_trades_in_archived_epoch"], 2)
        self.assertEqual(record["net_pnl_closed_trades_in_archived_epoch_approx"], -3.5)
        self.assertEqual(tools.read_reconciliations(self.log)[-1]["archive"], archive.name)

    def test_every_funding_observation_halt_is_in_the_family_and_nothing_else_is(self):
        for reason in ("funding_history_gap", "funding_mark_observation_missing", "funding_schedule_not_advanced",
                       "published_funding_settlement_missing", "published_funding_settlement_conflict"):
            self.assertTrue(tools.is_funding_gap_halt(reason), reason)
        for reason in (None, "", "daily_drawdown_limit", "maximum_drawdown_limit", "account_halted", "manual"):
            self.assertFalse(tools.is_funding_gap_halt(reason), reason)

    def test_risk_limit_halts_are_never_bypassed(self):
        for reason in ("daily_drawdown_limit", "maximum_drawdown_limit"):
            self.make_db(halted=True, reason=reason)
            result = tools.reconcile_halted_perps_paper(self.db, self.log, now=self.now)
            self.assertEqual(result["action"], "none", reason)
            self.assertTrue(self.db.exists())
            self.assertFalse(self.log.exists())
            self.db.unlink()
            for suffix in ("-wal", "-shm"):
                Path(str(self.db) + suffix).unlink(missing_ok=True)

    def test_not_halted_missing_and_unreadable_databases_are_left_alone(self):
        self.assertEqual(tools.reconcile_halted_perps_paper(self.db, self.log)["reason"], "no_database")
        self.make_db(halted=False, reason=None)
        self.assertEqual(tools.reconcile_halted_perps_paper(self.db, self.log)["reason"], "not_halted")
        self.assertTrue(self.db.exists())
        for suffix in ("", "-wal", "-shm"):
            Path(str(self.db) + suffix).unlink(missing_ok=True)
        self.db.write_bytes(b"this is not a sqlite database at all" * 20)
        result = tools.reconcile_halted_perps_paper(self.db, self.log)
        self.assertEqual(result["action"], "none")
        self.assertTrue(result["reason"].startswith("unreadable_database"))
        self.assertTrue(self.db.exists())

    def test_halt_check_detects_only_funding_family_halts_on_the_running_service(self):
        from unittest.mock import patch
        halted = {"portfolio": {"halted": True, "halt_reason": "funding_history_gap"}}
        self.assertEqual(tools.funding_gap_halt_from_payload(halted), "funding_history_gap")
        for payload in (None, {}, {"portfolio": None}, {"portfolio": {"halted": False, "halt_reason": "funding_history_gap"}},
                        {"portfolio": {"halted": True, "halt_reason": "daily_drawdown_limit"}},
                        {"portfolio": {"halted": True}}, {"portfolio": {"halted": "yes", "halt_reason": "funding_x"}}):
            self.assertIsNone(tools.funding_gap_halt_from_payload(payload), payload)
        with patch.object(tools, "_get_json", return_value=halted):
            self.assertEqual(tools.main(["halt-check"]), 3)
        with patch.object(tools, "_get_json", return_value={"portfolio": {"halted": False}}):
            self.assertEqual(tools.main(["halt-check"]), 0)
        with patch.object(tools, "_get_json", side_effect=OSError("down")):
            self.assertEqual(tools.main(["halt-check"]), 0)

    def test_cli_reconcile_and_summary_alive_semantics_and_reconciliation_section(self):
        from unittest.mock import patch
        self.make_db(halted=True, reason="funding_mark_observation_missing", positions=0)
        self.assertEqual(tools.main(["reconcile", "--db", str(self.db), "--log", str(self.log)]), 0)
        self.assertFalse(self.db.exists())
        out = self.dir / "summary"
        # 503 from /health is an answer: the session is alive and the result is recorded, not discarded
        with patch.object(tools, "fetch_endpoints", return_value={
            "/health": {"status": 503, "payload": {"status": "unhealthy"}, "error": "http_503"},
        }):
            code = tools.main(["summary", "--started", "2026-12-02T07:00:00+00:00", "--minutes", "3",
                               "--out", str(out), "--reconciliation-log", str(self.log)])
        self.assertEqual(code, 0)
        text = (out / "latest.md").read_text()
        self.assertIn("Recent reconciliations", text)
        self.assertIn("funding_mark_observation_missing", text)
        self.assertEqual(len(json.loads((out / "latest.json").read_text())["recent_reconciliations"]), 1)



class WalkForwardSectionTests(unittest.TestCase):
    REPORT = {
        "validation_state": "insufficient_sample", "first_capture_at": "a", "last_capture_at": "b",
        "distinct_capture_timestamps": 10, "snapshots_in_requested_window": 20, "fold_count": 2,
        "walk_forward_consistency_passed": False, "out_of_sample_validated": False,
        "secret_internal_field": "x",
        "aggregate": {"paper_entry_events": 3, "closed_trades": 2, "net_closed_pnl_after_fees_and_funding": "-1.5",
                      "profit_factor": None, "minimum_sample_passed": False, "all_folds_consistent": False},
        "fold_reports": [{"fold": 1, "closed_trades": 1, "net_closed_pnl_after_fees_and_funding": "-1",
                          "profit_factor": "0.5", "peak_drawdown_pct": "0.1", "fold_consistency_passed": False,
                          "blocked_reasons": ["insufficient_closed_trades", "profit_factor_not_above_one"],
                          "ignored": 1}],
    }

    def test_digest_keeps_only_the_useful_fields_and_never_claims_validation(self):
        digest = tools.walk_forward_digest(self.REPORT)
        self.assertEqual(digest["status"], "ok")
        self.assertIs(digest["out_of_sample_validated"], False)
        self.assertNotIn("secret_internal_field", digest)
        self.assertNotIn("ignored", digest["folds"][0])
        self.assertEqual(digest["aggregate"]["closed_trades"], 2)
        self.assertIn("not validation", digest["interpretation"])

    def test_render_shows_state_folds_and_blockers(self):
        text = "\n".join(tools.render_walk_forward(tools.walk_forward_digest(self.REPORT)))
        self.assertIn("validation_state: insufficient_sample", text)
        self.assertIn("fold 1: closed=1", text)
        self.assertIn("insufficient_closed_trades,profit_factor_not_above_one", text)
        unavailable = "\n".join(tools.render_walk_forward({"status": "not_available", "reason": "too little data"}))
        self.assertIn("not available yet: too little data", unavailable)

    def test_cli_runs_the_real_evaluation_and_appends_to_the_summary(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from perps_market_history_store import PerpsMarketHistoryStore
        from test_perps_walk_forward_evaluation import market_snapshot

        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "history.sqlite3"
            with PerpsMarketHistoryStore(db) as store:
                store.record_snapshots([market_snapshot(i + 1, i * 30, f"{100 + i * 0.1:.2f}") for i in range(24)])
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# Paper session\n", encoding="utf-8")
            (out / "latest.json").write_text(json.dumps({"kind": "paper_session_summary"}), encoding="utf-8")
            self.assertEqual(tools.main(["walk-forward", "--db", str(db), "--out", str(out)]), 0)
            digest = json.loads((out / "walk_forward.json").read_text())
            self.assertEqual(digest["status"], "ok")
            self.assertEqual(digest["validation_state"], "insufficient_sample")
            self.assertIs(digest["out_of_sample_validated"], False)
            self.assertIn("## Walk-forward diagnostic", (out / "latest.md").read_text())
            self.assertEqual(json.loads((out / "latest.json").read_text())["walk_forward"]["status"], "ok")
            self.assertTrue((out / "walk_forward_full.json").exists())

    def test_the_evaluation_window_is_the_most_recent_rows(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from perps_market_history_store import PerpsMarketHistoryStore
        from test_perps_walk_forward_evaluation import market_snapshot

        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "history.sqlite3"
            snapshots = [market_snapshot(i + 1, i * 30, f"{100 + i * 0.1:.2f}") for i in range(24)]
            with PerpsMarketHistoryStore(db) as store:
                store.record_snapshots(snapshots)
            self.assertIsNone(tools.recent_window_start(db, 100))  # archive smaller than the window
            tenth_newest = tools.recent_window_start(db, 10)
            self.assertEqual(tenth_newest, snapshots[-10]["received_at"])
            self.assertEqual(tools.recent_window_start(db, 1), snapshots[-1]["received_at"])
            out = Path(directory) / "summary"
            self.assertEqual(tools.main(["walk-forward", "--db", str(db), "--out", str(out), "--max-rows", "12"]), 0)
            digest = json.loads((out / "walk_forward.json").read_text())
            self.assertEqual(digest["status"], "ok")
            self.assertEqual(digest["window"], "most recent 12 archived rows")
            self.assertEqual(digest["first_capture_at"], snapshots[-12]["received_at"])
            self.assertEqual(digest["distinct_capture_timestamps"], 12)
            self.assertEqual(tools.main(["walk-forward", "--db", str(db), "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "walk_forward.json").read_text())["window"], "all archived rows")

    def test_cli_never_fails_the_session_when_there_is_no_usable_history(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            for db in (Path(directory) / "missing.sqlite3",):
                self.assertEqual(tools.main(["walk-forward", "--db", str(db), "--out", str(out)]), 0)
            digest = json.loads((out / "walk_forward.json").read_text())
            self.assertEqual(digest["status"], "not_available")
            self.assertTrue(digest["reason"])
            self.assertFalse((out / "latest.md").exists())  # nothing to append to: no summary was written



class TradeStatsTests(unittest.TestCase):
    COLUMNS = ("symbol", "side", "status", "close_reason", "opened_at", "closed_at",
               "net_pnl", "gross_pnl", "entry_fee", "funding_paid")

    def make_db(self, directory, name, rows):
        """A database with the REAL positions table (created by the engine), then closed rows inserted by SQL."""
        from perps_paper_engine import PerpsPaperEngine

        path = Path(directory) / name
        PerpsPaperEngine(path).close()
        conn = sqlite3.connect(path)
        for index, (symbol, side, reason, net, gross) in enumerate(rows):
            conn.execute(
                "INSERT INTO perps_paper_positions (instrument_id, symbol, side, quantity, entry_price, margin_balance, "
                "entry_fee, stop_price, take_profit_price, last_mark, last_funding_rate, next_funding_ms, "
                "funding_interval_ms, maintenance_leverage, opened_at, status, close_reason, exit_price, gross_pnl, "
                "net_pnl, closed_at, funding_paid) VALUES (1,?,?,'1','100','10','0.1','99','101','100','0',0,1,'1',"
                "?, 'CLOSED', ?, '100', ?, ?, ?, '0.01')",
                (symbol, side, f"2026-12-0{1 + index // 5}T00:{index % 5:02d}:00+00:00", reason, str(gross), str(net),
                 f"2026-12-0{1 + index // 5}T01:{index % 5:02d}:00+00:00"),
            )
        conn.execute(
            "INSERT INTO perps_paper_positions (instrument_id, symbol, side, quantity, entry_price, margin_balance, "
            "entry_fee, stop_price, take_profit_price, last_mark, last_funding_rate, next_funding_ms, "
            "funding_interval_ms, maintenance_leverage, opened_at, status) VALUES "
            "(1,'OPEN-PERP','LONG','1','100','10','0.1','99','101','100','0',0,1,'1','2026-12-01T00:00:00+00:00','OPEN')")
        conn.commit()
        conn.close()
        return path

    def test_stats_are_computed_from_the_real_engine_schema_and_ignore_open_positions(self):
        rows = [("BTC-PERP", "LONG", "take_profit", 2.0, 2.2), ("BTC-PERP", "LONG", "stop_loss", -1.0, -0.8),
                ("ETH-PERP", "SHORT", "stop_loss", -1.0, -0.8), ("ETH-PERP", "SHORT", "take_profit", 3.0, 3.2)]
        with tempfile.TemporaryDirectory() as directory:
            stats = tools.trade_stats([self.make_db(directory, "a.sqlite3", rows)])
        self.assertEqual(stats["status"], "ok")
        self.assertEqual(stats["closed_trades"], 4)  # the OPEN row is not a trade
        self.assertEqual(stats["net_pnl_total"], 3.0)
        self.assertEqual(stats["win_rate_pct"], 50.0)
        self.assertEqual(stats["avg_win"], 2.5)
        self.assertEqual(stats["avg_loss"], -1.0)
        self.assertEqual(stats["payoff_ratio"], 2.5)
        self.assertEqual(stats["mean_net_per_trade"], 0.75)
        self.assertEqual(stats["median_hold_minutes"], 60.0)
        self.assertEqual(stats["by_side"]["LONG"], {"trades": 2, "net": 1.0, "win_rate_pct": 50.0})
        self.assertEqual(stats["by_close_reason"]["stop_loss"]["trades"], 2)
        self.assertEqual(stats["max_drawdown_of_closed_sequence"], 2.0)  # +2, -1, -1 => peak 2, trough 0
        self.assertIs(stats["ci95_lower_above_zero"], False)  # 4 trades: the interval includes zero
        self.assertIn("not evidence of an edge", stats["interpretation"])

    def test_a_clear_edge_is_flagged_only_when_the_interval_excludes_zero(self):
        rows = [("BTC-PERP", "LONG", "take_profit", 1.0 + (i % 3) * 0.1, 1.2) for i in range(40)]
        with tempfile.TemporaryDirectory() as directory:
            stats = tools.trade_stats([self.make_db(directory, "a.sqlite3", rows)])
        self.assertIs(stats["ci95_lower_above_zero"], True)
        self.assertGreater(stats["t_stat_mean_net"], 10)

    def test_archived_epochs_are_pooled_and_missing_files_are_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            a = self.make_db(directory, "a.sqlite3", [("BTC-PERP", "LONG", "x", 1.0, 1.0)])
            b = self.make_db(directory, "b.sqlite3", [("BTC-PERP", "LONG", "x", -2.0, -2.0)])
            stats = tools.trade_stats([a, b, Path(directory) / "missing.sqlite3"])
        self.assertEqual((stats["closed_trades"], stats["databases_read"], stats["net_pnl_total"]), (2, 2, -1.0))

    def test_no_trades_and_corrupt_files_are_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as directory:
            empty = self.make_db(directory, "e.sqlite3", [])
            self.assertEqual(tools.trade_stats([empty])["status"], "no_closed_trades")
            bad = Path(directory) / "bad.sqlite3"
            bad.write_bytes(b"not a database")
            self.assertEqual(tools.trade_stats([bad])["status"], "no_closed_trades")

    def test_cli_appends_a_section_and_never_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            db = self.make_db(directory, "perps_paper.sqlite3", [("BTC-PERP", "LONG", "x", 1.0, 1.0)])
            self.make_db(directory, "perps_paper.archived-20261202T000000Z-funding_history_gap.sqlite3",
                         [("BTC-PERP", "SHORT", "y", -0.5, -0.5)])
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            self.assertEqual(tools.main(["trade-stats", "--db", str(db), "--archived-glob-dir", directory,
                                         "--out", str(out)]), 0)
            self.assertIn("## Perps paper trade statistics", (out / "latest.md").read_text())
            self.assertEqual(json.loads((out / "latest.json").read_text())["trade_stats"]["closed_trades"], 2)
            self.assertEqual(tools.main(["trade-stats", "--db", str(Path(directory) / "none.sqlite3"),
                                         "--out", str(Path(directory) / "o2")]), 0)
            self.assertEqual(json.loads((Path(directory) / "o2" / "trade_stats.json").read_text())["status"],
                             "no_closed_trades")


class MarketStructureSectionTests(unittest.TestCase):
    def state_file(self, directory):
        import market_structure_scan as scan

        state = scan.new_state()
        scan.update_state(
            state,
            [{"kind": "complement_buy", "key": "m", "label": "Q m", "fee_type": "t", "legs": 2, "touch_gross": -0.02,
              "touch_net": -0.03, "touch_sets": 5.0, "sets": 0.0, "edge_usd": 0.0, "fee_sources": ["gamma_schedule"]}],
            [], {"token_budget": 1}, now=datetime(2026, 12, 5, tzinfo=timezone.utc), interval_seconds=300,
            events_scanned=2, books_fetched=4)
        path = Path(directory) / "market_structure.json"
        scan.save_state(path, state)
        return path

    def test_cli_appends_the_section_and_the_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            self.assertEqual(tools.main(["market-structure", "--state", str(self.state_file(directory)), "--out", str(out)]), 0)
            self.assertIn("## CLOB market structure", (out / "latest.md").read_text())
            self.assertIn("complement_buy", (out / "latest.md").read_text())
            document = json.loads((out / "latest.json").read_text())
            self.assertEqual(document["market_structure"]["status"], "ok")
            self.assertFalse(document["market_structure"]["net_positive_seen"])
            self.assertEqual(json.loads((out / "market_structure.json").read_text())["rounds"], 1)

    def test_missing_state_is_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            self.assertEqual(tools.main(["market-structure", "--state", str(Path(directory) / "none.json"), "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "market_structure.json").read_text())["status"], "no_samples")

    def test_an_unexpected_failure_never_fails_the_session(self):
        import sys
        from unittest import mock

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            with mock.patch.dict(sys.modules, {"market_structure_scan": None}):  # import raises ImportError
                self.assertEqual(tools.main(["market-structure", "--state", "x", "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "market_structure.json").read_text())["status"], "not_available")


if __name__ == "__main__":
    unittest.main()


class StructureStudySectionTests(unittest.TestCase):
    def archive(self, directory):
        sys_path = str(Path(__file__).parent)
        import sys

        if sys_path not in sys.path:
            sys.path.insert(0, sys_path)
        from perps_market_history_store import PerpsMarketHistoryStore
        from test_perps_market_history_store import sample_snapshot

        path = Path(directory) / "history.sqlite3"
        with PerpsMarketHistoryStore(path) as store:
            store.record_snapshots([sample_snapshot(1)])
        return path

    def test_cli_appends_the_section_and_the_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            db = self.archive(directory)
            self.assertEqual(tools.main(["structure-study", "--db", str(db), "--out", str(out)]), 0)
            self.assertIn("## Perps market structure study", (out / "latest.md").read_text())
            document = json.loads((out / "latest.json").read_text())
            self.assertIn(document["structure_study"]["status"], {"ok", "no_data"})
            self.assertTrue((out / "structure_study.json").exists())

    def test_missing_database_is_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            self.assertEqual(tools.main(["structure-study", "--db", str(Path(directory) / "none.sqlite3"), "--out", str(out)]), 0)
            digest = json.loads((out / "structure_study.json").read_text())
            self.assertEqual(digest["status"], "not_available")
            self.assertIn("not_available", (out / "latest.md").read_text())

    def test_an_unexpected_failure_never_fails_the_session(self):
        import sys
        from unittest import mock

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            boom = mock.Mock()
            boom.run.side_effect = RuntimeError("boom")
            with mock.patch.dict(sys.modules, {"perps_structure_study": boom}):
                self.assertEqual(tools.main(["structure-study", "--db", "x", "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "structure_study.json").read_text())["status"], "not_available")


class HorizonStudySectionTests(unittest.TestCase):
    def test_cli_appends_the_section_and_the_digest(self):
        import sys

        sys_path = str(Path(__file__).parent)
        if sys_path not in sys.path:
            sys.path.insert(0, sys_path)
        from perps_market_history_store import PerpsMarketHistoryStore
        from test_perps_market_history_store import sample_snapshot

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            db = Path(directory) / "history.sqlite3"
            with PerpsMarketHistoryStore(db) as store:
                store.record_snapshots([sample_snapshot(1)])
            self.assertEqual(tools.main(["horizon-study", "--db", str(db), "--out", str(out)]), 0)
            self.assertIn("## Perps hour-scale predictability study", (out / "latest.md").read_text())
            document = json.loads((out / "latest.json").read_text())
            self.assertIn(document["horizon_study"]["status"], {"ok", "no_data"})
            self.assertTrue((out / "horizon_study.json").exists())

    def test_missing_database_and_unexpected_failures_never_fail_the_session(self):
        import sys
        from unittest import mock

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            self.assertEqual(tools.main(["horizon-study", "--db", str(Path(directory) / "none.sqlite3"),
                                         "--out", str(out)]), 0)
            digest = json.loads((out / "horizon_study.json").read_text())
            self.assertEqual(digest["status"], "not_available")
            self.assertIn("not_available", (out / "latest.md").read_text())
            boom = mock.Mock()
            boom.run.side_effect = RuntimeError("boom")
            with mock.patch.dict(sys.modules, {"perps_horizon_study": boom}):
                self.assertEqual(tools.main(["horizon-study", "--db", "x", "--out", str(out)]), 0)
            self.assertIn("RuntimeError", json.loads((out / "horizon_study.json").read_text())["reason"])


class MarkBackfillSectionTests(unittest.TestCase):
    """mark-backfill (network) and slow-study (H12) only ever add a section; neither can fail the session."""

    def run_in(self, directory, argv):
        out = Path(directory) / "summary"
        out.mkdir(exist_ok=True)
        if not (out / "latest.md").exists():
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
        code = tools.main([*argv, "--archive", str(Path(directory) / "perps_hourly.sqlite3"), "--out", str(out)])
        return code, (out / "latest.md").read_text(encoding="utf-8"), json.loads((out / "latest.json").read_text(encoding="utf-8"))

    def test_backfill_then_study_append_their_sections(self):
        import sys
        from unittest import mock

        import perps_history_backfill as backfill
        if str(Path(__file__).parent) not in sys.path:
            sys.path.insert(0, str(Path(__file__).parent))
        from test_perps_history_backfill import HOUR, T0, StubApi

        api = StubApi({i: [(T0 + k * HOUR, str(100 + k)) for k in range(60)] for i in range(12)})
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(backfill, "PerpsPublicMarketDataProvider", return_value=api), mock.patch.object(backfill.time, "sleep"):
                code, text, document = self.run_in(directory, ["mark-backfill"])
            self.assertEqual((code, document["mark_backfill"]["stored_instruments"]), (0, 12))
            self.assertIn("## Perps hourly mark backfill", text)
            code, text, document = self.run_in(directory, ["slow-study"])
            self.assertEqual((code, document["slow_study"]["status"]), (0, "ok"))
            self.assertIn("(H12;", text)

    def test_funding_backfill_takes_its_time_budget_from_the_command_line(self):
        from unittest import mock

        import perps_funding_backfill

        with tempfile.TemporaryDirectory() as directory, mock.patch.object(perps_funding_backfill, "backfill", return_value={"status": "no_marks"}) as call:
            self.run_in(directory, ["funding-backfill", "--max-seconds", "900"])
            self.assertEqual((call.call_args.kwargs["max_seconds"], call.call_args.kwargs["first"]), (900.0, ()))
            self.run_in(directory, ["funding-backfill", "--first", "H100-USD,SKHY-USD"])
            self.assertEqual(call.call_args.kwargs["first"], ("H100-USD", "SKHY-USD"))

    def test_a_rehearsal_of_the_factor_book_starts_on_the_monday_two_weeks_ago_and_has_its_own_section(self):
        from unittest import mock

        import perps_factor_book

        now = 20_825 * 86_400 + 5  # Thursday 2027-01-07
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(tools.time, "time", return_value=now), \
                mock.patch.object(perps_factor_book, "run", return_value={"status": "no_data", "reason": "x"}) as call:
            _, _, document = self.run_in(directory, ["factor-book"])
            self.assertEqual((call.call_args.kwargs, "factor_book" in document), ({"now": now, "start": None}, True))
            _, _, document = self.run_in(directory, ["factor-book", "--rehearse-weeks", "2"])
            self.assertEqual((call.call_args.kwargs, "factor_book_rehearsal" in document), ({"now": now, "start": 20_822 - 14}, True))

    def test_failures_are_recorded_and_the_session_goes_on(self):
        from unittest import mock

        import perps_history_backfill as backfill

        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(backfill, "PerpsPublicMarketDataProvider", side_effect=RuntimeError("boom")):
                code, _, document = self.run_in(directory, ["mark-backfill"])
            self.assertEqual((code, document["mark_backfill"]["status"]), (0, "not_available"))
            self.assertIn("RuntimeError", document["mark_backfill"]["reason"])
            code, _, document = self.run_in(directory, ["slow-study"])
            self.assertEqual((code, document["slow_study"]["status"]), (0, "no_data"))
            code, text, document = self.run_in(directory, ["gpu-study"])
            self.assertEqual((code, document["gpu_study"]["status"]), (0, "no_data"))
            self.assertIn("(H13;", text)
            code, text, document = self.run_in(directory, ["carry-study"])
            self.assertEqual((code, document["carry_study"]["status"]), (0, "no_data"))
            self.assertIn("(H14;", text)
            code, text, document = self.run_in(directory, ["pairs-study"])
            self.assertEqual((code, document["pairs_study"]["status"]), (0, "no_data"))
            self.assertIn("(H16;", text)
            code, text, document = self.run_in(directory, ["factor-book"])
            self.assertEqual((code, document["factor_book"]["status"]), (0, "no_data"))
            self.assertIn("(H21;", text)
            code, _, document = self.run_in(directory, ["funding-backfill", "--max-seconds", "5"])
            self.assertEqual((code, document["funding_backfill"]["status"]), (0, "no_marks"))


class HourlyArchiveSectionTests(unittest.TestCase):
    def test_cli_extends_the_archive_and_appends_the_section(self):
        import sys

        sys_path = str(Path(__file__).parent)
        if sys_path not in sys.path:
            sys.path.insert(0, sys_path)
        from perps_market_history_store import PerpsMarketHistoryStore
        from test_perps_market_history_store import sample_snapshot

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            db = Path(directory) / "history.sqlite3"
            with PerpsMarketHistoryStore(db) as store:
                store.record_snapshots([sample_snapshot(1)])
            archive = Path(directory) / "perps_hourly.sqlite3"
            self.assertEqual(tools.main(["hourly-archive", "--db", str(db), "--archive", str(archive), "--out", str(out)]), 0)
            self.assertTrue(archive.is_file())
            self.assertIn("## Perps hourly archive", (out / "latest.md").read_text())
            self.assertIn(json.loads((out / "latest.json").read_text())["hourly_archive"]["status"], {"ok", "empty"})
            # the study accepts the archive path too (falls back to the history when the archive has no rows)
            self.assertEqual(tools.main(["horizon-study", "--db", str(db), "--archive", str(archive), "--out", str(out)]), 0)
            self.assertIn(json.loads((out / "horizon_study.json").read_text())["status"], {"ok", "no_data"})

    def test_a_missing_source_or_a_failure_never_fails_the_session(self):
        import sys
        from unittest import mock

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            self.assertEqual(tools.main(["hourly-archive", "--db", str(Path(directory) / "none.sqlite3"),
                                         "--archive", str(Path(directory) / "a.sqlite3"), "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "hourly_archive.json").read_text())["status"], "not_available")
            self.assertIn("not_available", (out / "latest.md").read_text())
            boom = mock.Mock()
            boom.update.side_effect = RuntimeError("boom")
            with mock.patch.dict(sys.modules, {"perps_hourly_archive": boom}):
                self.assertEqual(tools.main(["hourly-archive", "--db", "x", "--archive", "y", "--out", str(out)]), 0)
            self.assertIn("RuntimeError", json.loads((out / "hourly_archive.json").read_text())["reason"])


class RewardScanSectionTests(unittest.TestCase):
    def state_file(self, directory):
        import reward_scan as rewards
        from collections import Counter
        from datetime import date, datetime, timezone

        raw = {"condition_id": "0xc1", "question": "Will it happen?", "rewards_max_spread": 3.5, "rewards_min_size": 100,
               "rewards_config": [{"asset_address": "a", "rate_per_day": 100}],
               "tokens": [{"token_id": "A"}, {"token_id": "B"}]}
        market = rewards.parse_market(raw, date(2026, 12, 7))
        side = {"bids": [{"price": "0.49", "size": "200"}], "asks": [{"price": "0.51", "size": "200"}]}
        record, _ = rewards.estimate(market, {"A": side, "B": side})
        state = rewards.new_state()
        rewards.update_state(state, [(market, record)], Counter(), now=datetime(2026, 12, 7, tzinfo=timezone.utc))
        path = Path(directory) / "reward_scan.json"
        rewards.save_state(path, state)
        return path

    def test_cli_appends_the_section_and_the_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            self.assertEqual(tools.main(["reward-scan", "--state", str(self.state_file(directory)), "--out", str(out)]), 0)
            self.assertIn("## CLOB liquidity rewards", (out / "latest.md").read_text())
            self.assertIn("Will it happen?", (out / "latest.md").read_text())
            self.assertEqual(json.loads((out / "latest.json").read_text())["reward_scan"]["status"], "ok")
            self.assertEqual(json.loads((out / "reward_scan.json").read_text())["markets_scored"], 1)

    def test_missing_state_is_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            self.assertEqual(tools.main(["reward-scan", "--state", str(Path(directory) / "none.json"), "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "reward_scan.json").read_text())["status"], "no_samples")

    def test_an_unexpected_failure_never_fails_the_session(self):
        import sys
        from unittest import mock

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            boom = mock.Mock()
            boom.load_state.side_effect = RuntimeError("boom")
            with mock.patch.dict(sys.modules, {"reward_scan": boom}):
                self.assertEqual(tools.main(["reward-scan", "--state", "x", "--out", str(out)]), 0)
            self.assertEqual(json.loads((out / "reward_scan.json").read_text())["status"], "not_available")


class RewardForwardSectionTests(unittest.TestCase):
    def run_cli(self, argv, module):
        import sys
        from unittest import mock

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            with mock.patch.dict(sys.modules, {"reward_forward": module}):
                self.assertEqual(tools.main(argv + ["--out", str(out)]), 0)
            files = {path.name: path.read_text() for path in out.iterdir()}
        return files

    def test_cli_appends_the_section_and_the_digest(self):
        from unittest import mock

        fake = mock.Mock()
        fake.run.return_value = {"status": "ok", "days": 0}
        fake.render_report.return_value = ["", "## CLOB reward quoting: pre-registered forward test", "- collecting"]
        files = self.run_cli(["reward-forward", "--state", "/x/forward.json"], fake)
        fake.run.assert_called_once_with("/x/forward.json", replay_days=0.0)
        self.assertIn("## CLOB reward quoting: pre-registered forward test", files["latest.md"])
        self.assertEqual(json.loads(files["latest.json"])["reward_forward"]["status"], "ok")
        self.assertEqual(json.loads(files["reward_forward.json"])["days"], 0)
        self.assertNotIn("reward_forward_replay.json", files)

    def test_a_replay_uses_its_own_names_so_it_cannot_overwrite_the_real_result(self):
        from unittest import mock

        fake = mock.Mock()
        fake.run.return_value = {"status": "ok", "replay": True}
        fake.render_report.return_value = ["", "## replay"]
        files = self.run_cli(["reward-forward", "--state", "/x/s.json", "--replay-days", "3"], fake)
        fake.run.assert_called_once_with("/x/s.json", replay_days=3.0)
        self.assertIn("reward_forward_replay.json", files)
        self.assertNotIn("reward_forward.json", files)
        self.assertIn("reward_forward_replay", json.loads(files["latest.json"]))

    def test_an_unexpected_failure_never_fails_the_session(self):
        from unittest import mock

        boom = mock.Mock()
        boom.run.side_effect = ValueError("reward forward state has an unexpected shape")
        files = self.run_cli(["reward-forward", "--state", "/x/s.json"], boom)
        digest = json.loads(files["reward_forward.json"])
        self.assertEqual(digest["status"], "not_available")
        self.assertIn("unexpected shape", digest["reason"])
        self.assertIn("not_available", files["latest.md"])


class RewardSimSectionTests(unittest.TestCase):
    def test_cli_appends_the_section_and_the_digest(self):
        import sys
        from unittest import mock

        digest = {"status": "no_markets", "window_days": 7.0, "markets": 0}
        fake = mock.Mock()
        fake.run.return_value = digest
        fake.render_report.return_value = ["", "## CLOB reward-quoting backtest on the real trade tape", "- no_markets"]
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            (out / "latest.json").write_text("{}", encoding="utf-8")
            with mock.patch.dict(sys.modules, {"reward_quote_sim": fake}):
                self.assertEqual(tools.main(["reward-sim", "--out", str(out), "--markets", "5", "--days", "3"]), 0)
            fake.run.assert_called_once_with(markets_limit=5, days=3.0)
            self.assertIn("## CLOB reward-quoting backtest", (out / "latest.md").read_text())
            self.assertEqual(json.loads((out / "latest.json").read_text())["reward_sim"]["status"], "no_markets")
            self.assertEqual(json.loads((out / "reward_sim.json").read_text())["window_days"], 7.0)

    def test_an_unexpected_failure_never_fails_the_session(self):
        import sys
        from unittest import mock

        boom = mock.Mock()
        boom.run.side_effect = OSError("network down")
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "summary"
            out.mkdir()
            (out / "latest.md").write_text("# s\n", encoding="utf-8")
            with mock.patch.dict(sys.modules, {"reward_quote_sim": boom}):
                self.assertEqual(tools.main(["reward-sim", "--out", str(out)]), 0)
            digest = json.loads((out / "reward_sim.json").read_text())
            self.assertEqual(digest["status"], "not_available")
            self.assertIn("OSError", digest["reason"])
            self.assertIn("not_available", (out / "latest.md").read_text())

class PerpsFundingStudySectionTests(unittest.TestCase):
    def _run_cli(self, module):
        import sys
        from unittest import mock

        # Keep the temporary directory alive until unittest runs this test's
        # registered cleanups; returning its path from a with-block deletes it
        # before the assertions can inspect the generated report.
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        out = root / "summary"
        out.mkdir()
        (out / "latest.md").write_text("# session\n", encoding="utf-8")
        (out / "latest.json").write_text("{}", encoding="utf-8")
        with mock.patch.dict(sys.modules, {"perps_funding_study": module}):
            result = tools.main([
                "funding-study", "--db", str(root / "perps_history.sqlite3"),
                "--out", str(out),
            ])
        return result, out

    def test_cli_appends_funding_carry_and_forward_directionality_diagnostic(self):
        from unittest import mock

        digest = {
            "status": "ok",
            "summary": {
                "instruments_with_funding": 1,
                "instruments_meeting_minimum_sample": 0,
                "total_unconflicted_funding_observations": 18,
                "forward_cells_reported": 0,
                "forward_cells_meeting_minimum_sample": 0,
            },
        }
        fake = mock.Mock()
        fake.run.return_value = digest
        fake.render.return_value = [
            "",
            "## Perps funding carry and directionality study (read-only)",
            "- insufficient sample; no directional signal",
        ]
        result, out = self._run_cli(fake)
        self.assertEqual(result, 0)
        fake.run.assert_called_once()
        self.assertTrue(str(fake.run.call_args.args[0]).endswith("perps_history.sqlite3"))
        self.assertIn("## Perps funding carry", (out / "latest.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((out / "funding_study.json").read_text())["status"], "ok")
        self.assertEqual(json.loads((out / "latest.json").read_text())["funding_study"]["summary"]["total_unconflicted_funding_observations"], 18)

    def test_missing_or_insufficient_funding_history_is_recorded_without_failing_session(self):
        from unittest import mock

        fake = mock.Mock()
        fake.run.return_value = {
            "status": "no_data",
            "summary": {"funding_rows": 0, "conflicted_rows": 0},
        }
        fake.render.return_value = [
            "",
            "## Perps funding carry and directionality study (read-only)",
            "- no_data: no published funding observations",
        ]
        result, out = self._run_cli(fake)
        self.assertEqual(result, 0)
        self.assertEqual(json.loads((out / "funding_study.json").read_text())["status"], "no_data")

    def test_unexpected_research_failure_is_reported_not_raised(self):
        from unittest import mock

        fake = mock.Mock()
        fake.run.side_effect = OSError("archive temporarily unavailable")
        result, out = self._run_cli(fake)
        self.assertEqual(result, 0)
        digest = json.loads((out / "funding_study.json").read_text())
        self.assertEqual(digest["status"], "not_available")
        self.assertIn("OSError", digest["reason"])
        self.assertIn("not_available", (out / "latest.md").read_text(encoding="utf-8"))
