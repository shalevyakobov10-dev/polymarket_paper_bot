import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
