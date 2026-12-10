import json
import shutil
import tempfile
import unittest
from pathlib import Path

import limits_lock_check as lock_check

ROOT = Path(__file__).resolve().parent.parent


def copy_tree(destination: Path) -> Path:
    lock = json.loads((ROOT / lock_check.LOCK_FILE).read_text(encoding="utf-8"))
    files = {entry["file"] for entry in lock["constants"]} | set(lock["env"]) | {e["file"] for e in lock["must_contain"]}
    files.add(lock_check.LOCK_FILE)
    for name in files:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, target)
    return destination


def edit(root: Path, name: str, old: str, new: str) -> None:
    path = root / name
    text = path.read_text(encoding="utf-8")
    assert text.count(old) >= 1, f"{old!r} not in {name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


class RepositoryLockTests(unittest.TestCase):
    def test_the_repository_respects_its_own_lock(self):
        self.assertEqual(lock_check.check(ROOT), [])

    def test_cli_reports_ok_and_failure(self):
        self.assertEqual(lock_check.main([str(ROOT)]), 0)
        with tempfile.TemporaryDirectory() as directory:
            root = copy_tree(Path(directory))
            edit(root, "live_order_preflight.py", "LIVE_ORDER_SUBMISSION_IMPLEMENTED = False", "LIVE_ORDER_SUBMISSION_IMPLEMENTED = True")
            self.assertEqual(lock_check.main([str(root)]), 1)


class LoosenedValuesAreCaught(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.root = copy_tree(Path(self._dir.name))

    def problems(self):
        return lock_check.check(self.root)

    def test_a_release_gate_flipped_true(self):
        edit(self.root, "perps_live_release_gate.py", '("strategy_out_of_sample_validation", False)', '("strategy_out_of_sample_validation", True)')
        self.assertTrue(any("RELEASE_GATES" in p for p in self.problems()))

    def test_a_required_gate_removed_from_the_preflight(self):
        edit(self.root, "live_order_preflight.py", '    "explicit_release_approved",\n', "")
        self.assertTrue(any("REQUIRED_RELEASE_GATES" in p for p in self.problems()))

    def test_the_submission_flag_flipped(self):
        edit(self.root, "live_order_preflight.py", "LIVE_ORDER_SUBMISSION_IMPLEMENTED = False", "LIVE_ORDER_SUBMISSION_IMPLEMENTED = True")
        self.assertTrue(any("LIVE_ORDER_SUBMISSION_IMPLEMENTED" in p for p in self.problems()))

    def test_a_safety_flag_in_the_session_tools(self):
        edit(self.root, "paper_session_tools.py", '"LIVE_TRADING_ARMED": "false"', '"LIVE_TRADING_ARMED": "true"')
        self.assertTrue(any("SAFETY_FLAGS" in p for p in self.problems()))

    def test_railway_flags_must_stay_closed(self):
        for name in ("LIVE_TRADING_ENABLED", "LIVE_TRADING_ARMED", "LIVE_EXECUTION_ENABLED"):
            with self.subTest(name=name):
                fresh = tempfile.TemporaryDirectory()
                self.addCleanup(fresh.cleanup)
                root = copy_tree(Path(fresh.name))
                edit(root, ".railway/railway.ts", f'{name}: "false"', f'{name}: "true"')
                self.assertTrue(any(name in p for p in lock_check.check(root)))
        edit(self.root, ".railway/railway.ts", 'DRY_RUN: "true"', 'DRY_RUN: "false"')
        self.assertTrue(any("DRY_RUN" in p for p in self.problems()))

    def test_a_risk_cap_raised_fails_but_lowering_passes(self):
        edit(self.root, ".railway/railway.ts", 'PERPS_PAPER_MAX_POSITION_NOTIONAL: "25"', 'PERPS_PAPER_MAX_POSITION_NOTIONAL: "26"')
        found = self.problems()
        self.assertEqual(len(found), 1)
        self.assertIn("above the locked cap", found[0])
        edit(self.root, ".railway/railway.ts", 'PERPS_PAPER_MAX_POSITION_NOTIONAL: "26"', 'PERPS_PAPER_MAX_POSITION_NOTIONAL: "10"')
        self.assertEqual(self.problems(), [])
        edit(self.root, ".railway/railway.ts", 'PERPS_PAPER_MAX_LEVERAGE: "2"', 'PERPS_PAPER_MAX_LEVERAGE: "3"')
        self.assertEqual(len(self.problems()), 1)

    def test_a_non_numeric_cap_is_a_violation(self):
        edit(self.root, ".railway/railway.ts", 'PAPER_DAILY_LOSS_LIMIT_USD: "1.25"', 'PAPER_DAILY_LOSS_LIMIT_USD: "none"')
        self.assertTrue(any("not a number" in p for p in self.problems()))

    def test_a_removed_or_renamed_locked_item_fails_closed(self):
        edit(self.root, ".railway/railway.ts", "PAPER_MAX_OPEN_POSITIONS", "PAPER_MAX_OPEN_POS")
        self.assertTrue(any("missing" in p for p in self.problems()))
        edit(self.root, "live_order_preflight.py", "REQUIRED_RELEASE_GATES = (", "REQUIRED_GATES = (")
        self.assertTrue(any("REQUIRED_RELEASE_GATES" in p and "missing" in p for p in self.problems()))

    def test_an_edited_constant_that_is_no_longer_a_literal_fails(self):
        edit(self.root, "live_order_preflight.py", "LIVE_ORDER_SUBMISSION_IMPLEMENTED = False", "LIVE_ORDER_SUBMISSION_IMPLEMENTED = bool(1)")
        self.assertTrue(any("no longer a plain literal" in p for p in self.problems()))

    def test_a_fail_closed_default_replaced(self):
        edit(self.root, "live_execution_gateway.py", '_env_bool("LIVE_TRADING_ENABLED", False)', '_env_bool("LIVE_TRADING_ENABLED", True)')
        self.assertTrue(any("fail-closed default" in p for p in self.problems()))
        edit(self.root, "perps_live_release_gate.py", '"DRY_RUN", default=True', '"DRY_RUN", default=False')
        self.assertEqual(sum("fail-closed default" in p for p in self.problems()), 2)

    def test_missing_files_and_lock_are_violations(self):
        (self.root / "live_execution_gateway.py").unlink()
        self.assertTrue(any("live_execution_gateway.py is missing" in p for p in self.problems()))
        (self.root / lock_check.LOCK_FILE).unlink()
        self.assertEqual(len(lock_check.check(self.root)), 1)


class CustomLockTests(unittest.TestCase):
    def run_lock(self, text, rules):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "env.ts").write_text(text, encoding="utf-8")
            return lock_check.check(root, {"env": {"env.ts": rules}})

    def test_a_floor_is_enforced_in_the_other_direction(self):
        rules = {"MIN_RESERVE": {"min": 10}}
        self.assertEqual(self.run_lock('MIN_RESERVE: "10",\n', rules), [])
        self.assertEqual(self.run_lock('MIN_RESERVE: "25",\n', rules), [])
        found = self.run_lock('MIN_RESERVE: "9.5",\n', rules)
        self.assertEqual(len(found), 1)
        self.assertIn("below the locked floor", found[0])

    def test_every_definition_of_a_name_is_checked(self):
        text = 'web: { MAX_SIZE: "5" }\nworker: { MAX_SIZE: "500" }\n'
        found = self.run_lock(text, {"MAX_SIZE": {"max": 5}})
        self.assertEqual(len(found), 1)
        self.assertIn("500", found[0])
        found = self.run_lock('FLAG: "false"\nFLAG: "true"\n', {"FLAG": {"equals": "false"}})
        self.assertEqual(len(found), 1)

    def test_a_longer_name_is_not_mistaken_for_the_locked_one(self):
        text = 'PERPS_MAX_OPEN: "3",\nMAX_OPEN: "3"\n'
        self.assertEqual(self.run_lock(text, {"MAX_OPEN": {"max": 3}}), [])
        found = self.run_lock('PERPS_MAX_OPEN: "99",\nMAX_OPEN: "3"\n', {"MAX_OPEN": {"max": 3}})
        self.assertEqual(found, [])


class SecretScanTests(unittest.TestCase):
    def check_text(self, text, name="module.py", directory=""):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / directory
            folder.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")
            lock = {"forbidden": json.loads((ROOT / lock_check.LOCK_FILE).read_text())["forbidden"]}
            return lock_check.check(root, lock)

    def test_key_assignments_are_flagged(self):
        key = "0x" + "ab12" * 16
        for line in (f'POLYMARKET_PRIVATE_KEY = "{key}"', f"api_secret: '{key[2:]}'", f"PRIVATE_KEY={key}"):
            with self.subTest(line=line):
                self.assertEqual(len(self.check_text(line + "\n")), 1)

    def test_condition_ids_and_env_lookups_are_not_flagged(self):
        condition = "0x" + "cd34" * 16
        self.assertEqual(self.check_text(f'CONDITION = "{condition}"\n'), [])
        self.assertEqual(self.check_text('key = os.environ["POLYMARKET_PRIVATE_KEY"]\n'), [])
        self.assertEqual(self.check_text('FORBIDDEN_ENV_NAMES = ("POLYMARKET_PRIVATE_KEY", "PRIVATE_KEY")\n'), [])

    def test_tests_directory_is_not_scanned(self):
        self.assertEqual(self.check_text('PRIVATE_KEY = "' + "0x" + "11" * 32 + '"\n', directory="tests"), [])


if __name__ == "__main__":
    unittest.main()
