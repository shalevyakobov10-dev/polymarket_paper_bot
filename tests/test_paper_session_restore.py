"""Runs the restore and check scripts of paper-session.yml, as written there, against a pretend ``gh``."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "paper-session.yml"

# ``list`` prints the run ids in $FAKE/listed. ``download`` serves $FAKE/runs/<id>/. Both first fail as often as $FAKE/refuse/ says.
GH = """#!/bin/bash
echo "$*" >> "$FAKE/calls"
case "$1 $2" in
  "run list")
    LEFT=$(cat "$FAKE/refuse/list" 2>/dev/null || echo 0)
    if [ "$LEFT" -gt 0 ]; then echo $((LEFT - 1)) > "$FAKE/refuse/list"; echo "HTTP 502" >&2; exit 1; fi
    cat "$FAKE/listed" ;;
  "run download")
    ID="$3"; DIR=""; while [ $# -gt 0 ]; do [ "$1" = "--dir" ] && DIR="$2"; shift; done
    LEFT=$(cat "$FAKE/refuse/$ID" 2>/dev/null || echo 0)
    if [ "$LEFT" -gt 0 ]; then echo $((LEFT - 1)) > "$FAKE/refuse/$ID"; echo "no valid artifacts found to download" >&2; exit 1; fi
    [ -d "$FAKE/runs/$ID" ] || exit 1
    mkdir -p "$DIR"; cp -r "$FAKE/runs/$ID/." "$DIR/" ;;
  *) exit 2 ;;
esac
"""
SLEEP = '#!/bin/bash\necho "sleep $1" >> "$FAKE/calls"\necho "$1" >> "$FAKE/slept"\n'


def step(name: str) -> str:
    """The shell script of one workflow step."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    begin = lines.index(f"      - name: {name}")
    begin = next(index for index in range(begin, len(lines)) if lines[index].strip() == "run: |") + 1
    end = next((index for index in range(begin, len(lines)) if lines[index].strip() and not lines[index].startswith(" " * 10)), len(lines))
    return textwrap.dedent("\n".join(lines[begin:end])) + "\n"


@unittest.skipUnless(shutil.which("bash") and shutil.which("zstd"), "needs bash and zstd")
class WorkflowScriptCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.fake, self.work = self.root / "fake", self.root / "work"
        for path in (self.fake / "runs", self.fake / "refuse", self.root / "bin", self.root / "tmp", self.work / "data"):
            path.mkdir(parents=True)
        (self.fake / "listed").write_text("")
        for name, text in (("gh", GH), ("sleep", SLEEP)):
            (self.root / "bin" / name).write_text(text)
            (self.root / "bin" / name).chmod(0o755)

    def saved(self, run_id, *, name="paper-data", packed=True, refuse=0, damaged=False):
        """The artifact of one session; its state holds the id of the session."""
        target = self.fake / "runs" / str(run_id)
        source = self.root / f"state-{run_id}" / "data"
        source.mkdir(parents=True)
        (source / "account.txt").write_text(str(run_id))
        target.mkdir()
        if packed:
            subprocess.run(["tar", "-I", "zstd", "-cf", str(target / "state.tar.zst"), "data"], cwd=source.parent, check=True)
        else:
            shutil.copy(source / "account.txt", target / "account.txt")
        if damaged:
            (target / "state.tar.zst").write_bytes(b"not an archive")
        (self.fake / "refuse" / str(run_id)).write_text(str(refuse))

    def run_step(self, name, **env):
        script = self.root / "step.sh"
        script.write_text(step(name))
        path = f"{self.root / 'bin'}:{os.environ['PATH']}"
        return subprocess.run(["bash", "-e", str(script)], cwd=self.work, capture_output=True, text=True, timeout=60,
                              env={"PATH": path, "FAKE": str(self.fake), "RUNNER_TEMP": str(self.root / "tmp"), "HOME": str(self.root), **env})

    def slept(self):
        path = self.fake / "slept"
        return [int(line) for line in path.read_text().split()] if path.exists() else []


class RestoreTests(WorkflowScriptCase):
    def restore(self, *listed, event="workflow_dispatch", previous="", fresh="", list_fails=0, code=0):
        (self.fake / "listed").write_text("".join(f"{run_id}\n" for run_id in listed))
        (self.fake / "refuse" / "list").write_text(str(list_fails))
        result = self.run_step("Restore previous paper state", EVENT=event, PREVIOUS=str(previous), FRESH=fresh)
        self.assertEqual(result.returncode, code, result.stderr)
        account = self.work / "data" / "account.txt"
        return account.read_text() if account.exists() else None, result.stdout

    def test_a_session_continues_from_the_one_that_started_it_even_if_the_list_does_not_show_it_yet(self):
        # 2026-12-18: the list did not hold the session that had ended 27 seconds before, and 5.8 hours were lost without a word
        self.saved(1)
        self.saved(2)
        state, output = self.restore(1, previous=2)
        self.assertEqual(state, "2")
        self.assertIn("restored paper state from run 2", output)
        self.assertNotIn("::warning::", output)

    def test_it_waits_for_a_state_that_is_not_listed_yet(self):
        self.saved(1)
        self.saved(2, refuse=5)
        self.assertEqual(self.restore(1, previous=2)[0], "2")
        self.assertGreaterEqual(sum(self.slept()), 50)

    def test_a_state_that_never_appears_is_reported_and_the_newest_other_one_is_used(self):
        self.saved(1)
        self.saved(2, refuse=1000)
        state, output = self.restore(2, 1, previous=2)
        self.assertEqual(state, "1")
        self.assertIn("::warning::", output)
        self.assertGreaterEqual(sum(self.slept()), 120)

    def test_a_damaged_state_is_skipped_at_once(self):
        self.saved(1)
        self.saved(2, damaged=True)
        state, output = self.restore(2, 1, previous=2)
        self.assertEqual((state, self.slept()), ("1", []))
        self.assertIn("could not be unpacked", output)

    def test_a_scheduled_session_gives_the_list_time_to_show_a_session_that_just_ended(self):
        self.saved(1)
        self.saved(2)
        self.assertEqual(self.restore(2, 1, event="schedule")[0], "2")
        self.assertGreaterEqual(sum(self.slept()), 60)
        self.assertTrue((self.fake / "calls").read_text().startswith("sleep"))  # before it asks for the list

    def test_a_pull_request_does_not_wait(self):
        self.saved(1, packed=False)
        self.assertEqual(self.restore(3, 1, event="pull_request")[0], "1")
        self.assertEqual(self.slept(), [])

    def test_a_download_that_fails_once_does_not_bring_back_an_older_state(self):
        self.saved(1)
        self.saved(2, refuse=1)
        self.assertEqual(self.restore(3, 2, 1, event="schedule")[0], "2")

    def test_the_list_is_asked_again_when_github_does_not_answer(self):
        self.saved(1)
        self.assertEqual(self.restore(1, event="schedule", list_fails=4)[0], "1")

    def test_the_main_chain_never_starts_empty_unless_it_is_told_to(self):
        for options in ({"list_fails": 1000}, {}):
            state, output = self.restore(3, event="schedule", code=1, **options)
            self.assertIsNone(state)
            self.assertIn("::error::", output)
        state, output = self.restore(3, event="workflow_dispatch", fresh="true")
        self.assertIsNone(state)
        self.assertIn("starting from an empty state", output)

    def test_no_state_at_all_starts_empty(self):
        state, output = self.restore(3, event="pull_request")
        self.assertIsNone(state)
        self.assertTrue((self.work / "data").is_dir())
        self.assertIn("starting from an empty state", output)


class ChainTests(unittest.TestCase):
    def test_a_session_tells_the_next_one_who_it_was(self):
        self.assertIn('-f previous="$GITHUB_RUN_ID"', step("Start the next session"))
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("      previous:\n", text)
        self.assertIn("PREVIOUS: ${{ inputs.previous }}", text)

    def test_nothing_is_saved_after_a_restore_that_did_not_finish(self):
        # 2026-12-23: a session that was cancelled while it restored went on to the steps that save, with half a state in data/
        lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[lines.index("      - name: Restore previous paper state") + 1].strip(), "id: restore")
        for name in ("Pack paper state", "Save paper state for the next session"):
            self.assertEqual(lines[lines.index(f"      - name: {name}") + 1].strip(), "if: always() && steps.restore.outcome == 'success'")


class SavedStateCheckTests(WorkflowScriptCase):
    def check(self, **kwargs):
        self.saved(7, name="paper-data-smoke", **kwargs)
        (self.work / "packed").mkdir()
        shutil.copy(self.fake / "runs" / "7" / "state.tar.zst", self.work / "packed" / "state.tar.zst")
        (self.work / "data" / "account.txt").write_text("7")
        shutil.copystat(self.root / "state-7" / "data" / "account.txt", self.work / "data" / "account.txt")
        shutil.copystat(self.root / "state-7" / "data", self.work / "data")
        return self.run_step("Check that the saved state can be restored (pull requests only)", GITHUB_RUN_ID="7")

    def test_the_artifact_may_take_a_moment_to_be_listed(self):
        result = self.check(refuse=3)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("the saved state matches the session's files", result.stdout)

    def test_an_artifact_that_never_appears_fails_the_check(self):
        self.assertNotEqual(self.check(refuse=1000).returncode, 0)


if __name__ == "__main__":
    unittest.main()
