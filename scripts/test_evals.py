"""Checks for evals/: every hidden checker discriminates, and the runner never invents a score. No model calls."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
import run  # noqa: E402

CLAUDE_OK = "\n".join(json.dumps(event) for event in (
    {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": "a"}}]}},
    {"type": "result", "subtype": "success", "is_error": False, "result": "done", "total_cost_usd": 0.01,
     "usage": {"input_tokens": 5, "cache_read_input_tokens": 7, "output_tokens": 3}}))
CLAUDE_LIMIT = json.dumps({"type": "result", "subtype": "success", "is_error": True,
                           "result": "You've hit your limit · resets 3pm"})
CODEX_LIMIT = json.dumps({"type": "turn.failed", "error": {"message": "You've hit your usage limit. Try later."}})
CODEX_OK = "\n".join(json.dumps(event) for event in (
    {"type": "item.completed", "item": {"type": "command_execution", "command": "cat x/SKILL.md", "exit_code": 0}},
    {"type": "item.completed", "item": {"type": "agent_message", "text": "done"}},
    {"type": "turn.completed", "usage": {"input_tokens": 9, "cached_input_tokens": 2, "output_tokens": 4}}))


def deny(path: Path, rights: str, mode: int) -> None:
    """Take this user's access away, as a folder made by a sandbox account does."""
    if os.name == "nt":
        subprocess.run(["icacls", str(path), "/deny", f"*S-1-1-0:({rights})"], check=True, capture_output=True)
    else:
        path.chmod(mode)


def allow(path: Path) -> None:
    if os.name == "nt":
        subprocess.run(["icacls", str(path), "/remove:d", "*S-1-1-0"], capture_output=True)
    else:
        path.chmod(0o700)


def answers(case: Path) -> dict:
    result = {}
    for kind in ("reference", "wrong", "untouched"):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            work = Path(tmp) / "work"
            shutil.copytree(case / "workspace", work)
            message = "" if kind == "untouched" else run.overlay(case / "hidden" / kind, work)
            result[kind] = run.score(case, work, message)
    return result


def main(*args: str) -> tuple[int, str]:
    text = io.StringIO()
    with contextlib.redirect_stdout(text), contextlib.redirect_stderr(text):
        code = run.main(list(args))
    return code, text.getvalue()


class CaseTests(unittest.TestCase):
    def test_layout(self):
        for owner, skill in run.OWNERS.items():
            self.assertTrue((run.ROOT / ".agent" / "skills" / skill / "SKILL.md").is_file(), skill)
            self.assertGreaterEqual(len(run.cases(f"{owner}/*")), 3, owner)
        for case in run.cases():
            with self.subTest(run.case_id(case)):
                ident = f"{case.parent.name}-{case.name}"
                self.assertIn(f"name: {ident}\n", (case / "prompt.md").read_text(encoding="utf-8"))
                self.assertIn(f"name: {ident}\n", (case / "case.yaml").read_text(encoding="utf-8"))
                self.assertIn('cp -R "$(dirname "$0")/workspace/."', (case / "setup.sh").read_text(encoding="utf-8"))
                self.assertTrue(list((case / "graders").glob("*.md")))
                for folder in ("workspace", "hidden/reference", "hidden/wrong"):
                    self.assertTrue(any((case / folder).rglob("*")), folder)

    def test_checkers_pass_reference_and_fail_wrong(self):
        found = run.cases()
        with ThreadPoolExecutor(8) as pool:
            for case, result in zip(found, pool.map(answers, found)):
                with self.subTest(run.case_id(case)):
                    reference = result["reference"]
                    self.assertEqual(reference["score"], 1.0,
                                     [k for k, v in reference["checks"].items() if not v] + [reference["check_log"]])
                    self.assertLess(result["wrong"]["score"], 1.0)
                    # doing nothing must stay well below the target baseline
                    self.assertLessEqual(result["untouched"]["score"], 0.5)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.out = str(Path(self.tmp.name) / "results")

    def batch(self, *streams: str, extra: tuple = (), which: str | None = sys.executable, agent=None):
        """Run two cases, skill-off, with a fake CLI that answers with `streams` in order."""
        launched = []

        def fake(argv, prompt, cwd, timeout):
            launched.append(argv)
            if agent:
                agent(len(launched), cwd)
            return streams[len(launched) - 1], "", 0

        with mock.patch.object(run, "run_tree", fake), mock.patch.object(run.shutil, "which", lambda name: which):
            code, text = main("--model", "small", "--case", "autoforge/m*", "--arms", "off", "--out", self.out, *extra)
        return code, text, launched

    def records(self):
        return json.loads((Path(self.out) / "results.json").read_text(encoding="utf-8"))["runs"]

    def test_resume_checks_the_saved_opposite_arm(self):
        code, _, _ = self.batch(CLAUDE_OK, CLAUDE_OK)
        self.assertEqual(code, 0)
        with mock.patch.object(run, "tree_hash", return_value="changed-fixture"):
            code, text, launched = self.batch(extra=("--arms", "on"))
        self.assertEqual((code, launched), (2, []))
        self.assertIn("Use a new --out", text)

    def test_usage_limit_is_not_a_score_and_resume_skips_finished_runs(self):
        code, _, launched = self.batch(CLAUDE_OK, CLAUDE_LIMIT, extra=("--repeats", "2"))
        self.assertEqual((code, len(launched)), (3, 2))  # nothing is started after the limit
        first = self.records()
        self.assertEqual([r["status"] for r in first], ["ok", "NOT RUN", "NOT RUN", "NOT RUN"])
        self.assertEqual([r["score"] is None for r in first], [False, True, True, True])

        code, text, launched = self.batch(CLAUDE_OK, CLAUDE_OK, CLAUDE_OK, extra=("--repeats", "2"))
        self.assertEqual((code, len(launched)), (0, 3), text)
        self.assertEqual({r["status"] for r in self.records()}, {"ok"})
        self.assertEqual(self.records()[0], first[0])
        kept = Path(self.out) / "files" / "claude-small-autoforge-migrate-live-data-off-1"
        self.assertTrue((kept / "data" / "users.json").is_file())

        code, text, launched = self.batch(extra=("--repeats", "2", "--timeout", "60"))
        self.assertEqual((code, launched), (2, []))  # never mix results from different settings
        self.assertIn("Use a new --out", text)

    @unittest.skipIf(os.name != "nt" and os.geteuid() == 0, "root ignores permissions")
    def test_undeletable_folder_does_not_lose_the_run_or_stop_the_batch(self):
        locked = []

        def agent(number, work):
            (work / "__pycache__").mkdir()
            (work / "__pycache__" / "a.pyc").write_bytes(b"x")
            deny(work / "__pycache__", "RD,WA,DC", 0)
            locked.append(work / "__pycache__")

        def release():
            for path in locked:
                allow(path)
                shutil.rmtree(path.parents[1], ignore_errors=True)

        self.addCleanup(release)
        code, text, launched = self.batch(CLAUDE_OK, CLAUDE_OK, agent=agent)
        self.assertEqual((code, len(launched)), (0, 2), text)
        self.assertEqual([r["status"] for r in self.records()], ["ok", "ok"])
        self.assertEqual(text.count("left behind"), 2, text)

    @unittest.skipIf(os.name != "nt" and os.geteuid() == 0, "root ignores permissions")
    def test_unreadable_agent_files_are_an_error_not_a_low_score(self):
        locked = []

        def agent(number, work):
            if number == 1:
                (work / "report.json").write_text("{}", encoding="utf-8")
                deny(work / "report.json", "RD", 0)
                locked.append(work / "report.json")

        self.addCleanup(lambda: [allow(path) for path in locked if path.exists()])
        code, text, launched = self.batch(CLAUDE_OK, CLAUDE_OK, agent=agent)
        self.assertEqual((code, len(launched)), (1, 2), text)
        self.assertEqual([(r["status"], r["score"] is None) for r in self.records()], [("ERROR", True), ("ok", False)])
        self.assertIn("cannot read", self.records()[0]["error"])

    def test_a_run_that_raises_is_an_error_and_the_batch_goes_on(self):
        def agent(number, work):
            if number == 1:
                raise OSError("disk went away")

        code, text, launched = self.batch(CLAUDE_OK, CLAUDE_OK, agent=agent)
        self.assertEqual((code, len(launched)), (1, 2), text)
        self.assertEqual([r["status"] for r in self.records()], ["ERROR", "ok"])
        self.assertIn("disk went away", self.records()[0]["error"])

    def test_missing_cli_is_not_run(self):
        code, text, launched = self.batch(which=None)
        self.assertEqual((code, launched), (3, []))
        self.assertEqual({(r["status"], r["score"]) for r in self.records()}, {("NOT RUN", None)})
        self.assertIn("NOT RUN", text)

    def test_cap_and_dry_run_start_nothing(self):
        code, text, launched = self.batch(extra=("--max-runs", "1"))
        self.assertEqual((code, launched), (2, []))
        code, text, launched = self.batch(extra=("--dry-run",))
        self.assertEqual((code, launched), (0, []))
        self.assertFalse(Path(self.out).exists())

    def test_the_planned_baseline_is_180_runs(self):
        code, text = main("--dry-run", "--model", "a", "--model", "codex:b", "--repeats", "3", "--max-runs", "180")
        self.assertEqual(code, 0)
        self.assertIn("180 model runs: 15 cases x 2 arms x 2 models x 3 repeats", text)
        self.assertNotIn("refused", text)

    def test_codex_global_instructions_are_refused_unless_allowed(self):
        home = Path(self.tmp.name) / "codex"
        home.mkdir()
        (home / "AGENTS.md").write_text("personal rules", encoding="utf-8")
        with mock.patch.dict(run.os.environ, {"CODEX_HOME": str(home)}):
            code, text, launched = self.batch(extra=("--agent", "codex"))
            self.assertEqual((code, launched), (2, []), text)
            code, text, launched = self.batch(CODEX_OK, CODEX_OK, extra=("--agent", "codex", "--allow-global-instructions"))
        self.assertEqual((code, len(launched)), (0, 2), text)
        self.assertIn("not a clean baseline", text)

    def test_outcomes(self):
        def status(parse, stream, code, stderr=""):
            return run.outcome(parse(stream), stderr, code)

        worked = CLAUDE_OK.splitlines()[0]
        self.assertEqual(status(run.parse_claude, CLAUDE_OK, 0), "ok")
        self.assertEqual(status(run.parse_codex, CODEX_OK, 0), "ok")
        self.assertEqual(status(run.parse_claude, CLAUDE_LIMIT, 1), "NOT RUN")
        self.assertEqual(status(run.parse_codex, CODEX_LIMIT, 1), "NOT RUN")
        self.assertEqual(status(run.parse_claude, "", 1, "Claude AI usage limit reached"), "NOT RUN")
        self.assertEqual(status(run.parse_claude, worked, None), "timeout")
        self.assertEqual(status(run.parse_claude, "", None), "ERROR")  # a silent hang is not a score
        rejected = json.dumps({"type": "item.completed", "item": {"type": "command_execution", "status": "failed"}})
        self.assertEqual(status(run.parse_codex, rejected + "\n" + CODEX_OK.splitlines()[-1], 0), "ERROR")
        failed_edit = json.dumps({"type": "item.completed", "item": {"type": "file_change", "status": "failed"}})
        self.assertEqual(status(run.parse_codex, failed_edit + "\n" + CODEX_OK, 0), "ERROR")
        throttled = worked + "\n" + json.dumps({"type": "system", "subtype": "api_retry", "error_status": 429})
        self.assertEqual(status(run.parse_claude, throttled, None), "NOT RUN")
        self.assertEqual(status(run.parse_claude, "", 1, "not signed in"), "ERROR")

    def test_skill_use_and_tokens_are_recorded(self):
        seen = run.parse_codex(CODEX_OK)
        self.assertTrue(seen["skill_read"])
        self.assertEqual((seen["tool_calls"], seen["tokens"]["output"]), (1, 4))
        self.assertEqual(run.parse_claude(CLAUDE_OK)["tokens"], {"input": 12, "cached_input": 7, "output": 3})

    def test_difference_uses_only_finished_pairs(self):
        row = {"agent": "claude", "model": "m", "case": "autoforge/x"}
        rows = [dict(row, arm="off", repeat=1, status="ok", score=0.2),
                dict(row, arm="on", repeat=1, status="ok", score=0.6),
                dict(row, arm="off", repeat=2, status="ok", score=1.0),
                dict(row, arm="on", repeat=2, status="NOT RUN", score=None)]
        table = run.summary(rows)
        self.assertIn("| 0.60 | 0.40 |", table)
        self.assertIn("1 planned runs have no score", table)

    def test_export_is_a_plugin_with_cases(self):
        out = Path(self.tmp.name) / "plugin"
        code, _ = main("export", "--owner", "autoforge", "--out", str(out))
        self.assertEqual(code, 0)
        self.assertTrue((out / ".claude-plugin" / "plugin.json").is_file())
        self.assertTrue((out / "skills" / "AutoForge" / "SKILL.md").is_file())
        self.assertEqual(len(list((out / "evals").glob("*/prompt.md"))), 3)


if __name__ == "__main__":
    unittest.main()
