from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPTS = (
    Path(__file__).resolve().parents[2] / "AgentForge/subagent-driven-development/scripts"
)
GIT = shutil.which("git")
GIT_BASH = Path(GIT).parent.parent / "bin/bash.exe" if GIT else None
BASH = shutil.which("bash") if os.name != "nt" else None
if os.name == "nt" and GIT_BASH and GIT_BASH.is_file():
    BASH = str(GIT_BASH)


@unittest.skipUnless(GIT and BASH, "requires Git and Bash")
class SddHelperTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "--quiet")
        self.git("commit", "--allow-empty", "-m", "base")
        self.plan = self.repo / "plan.md"
        self.plan.write_text(
            "# Plan\n\n**Goal:** Exercise helpers.\n\n"
            "**Global Constraints:** Keep test data local.\n\n"
            "### Task 1: Create report\n\nRead fixture.\n\n"
            "### Task 2: Check report\n\nVerify fixture.\n",
            encoding="utf-8",
        )

    def git(self, *args):
        return subprocess.run(
            [GIT, "-c", "user.name=Test fixture", "-c", "user.email=fixture@example.com", *args],
            cwd=self.repo, check=True, capture_output=True, text=True, timeout=10,
        ).stdout.strip()

    def helper(self, name, *args):
        return subprocess.run(
            [BASH, str(SCRIPTS / name), "-C", self.repo.as_posix(), *args],
            capture_output=True, text=True, encoding="utf-8", timeout=12,
        )

    def test_missing_task_preserves_preexisting_brief(self):
        brief = self.repo / "brief.md"
        command = [self.plan.name, "1", brief.name]
        result = self.helper("task-brief", *command)
        self.assertEqual(result.returncode, 0, result.stderr)
        before = brief.read_bytes()
        self.assertIn(b"Keep test data local.", before)
        self.assertIn(b"Task 1: Create report", before)
        self.assertNotIn(b"Task 2", before)
        self.plan.write_text("### Task 2: Changed plan\n\nVerify fixture.\n", encoding="utf-8")
        result = self.helper("task-brief", *command)
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertEqual(brief.read_bytes(), before)

    def test_same_named_plans_claim_distinct_workspaces(self):
        plans = [self.repo / name / self.plan.name for name in ("first", "second")]
        for plan in plans:
            plan.parent.mkdir()
            shutil.copyfile(self.plan, plan)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda plan: self.helper("sdd-workspace", plan.as_posix()), plans))
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len({result.stdout.strip() for result in results}), 2)

    def test_review_package_includes_full_commit_messages(self):
        self.git("add", "--", self.plan.name)
        self.git("commit", "-m", "Add the plan", "-m", "Detailed commit rationale")
        review = self.repo / "review.diff"
        result = self.helper("review-package", self.plan.name, "HEAD~1", "HEAD", review.name)
        self.assertEqual(result.returncode, 0, result.stderr)
        contents = review.read_text(encoding="utf-8")
        self.assertIn("Detailed commit rationale", contents)
        self.assertIn("diff --git a/plan.md b/plan.md", contents)
        result = self.helper("review-package", self.plan.name, "HEAD:plan.md", "HEAD", review.name)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(review.read_text(encoding="utf-8"), contents)
