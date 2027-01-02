"""An interrupted sample plan resumes from the ledger that recovery.md describes."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SDD = SKILL.parent / "AgentForge/subagent-driven-development/scripts"
BASH = shutil.which("bash")


def bash_works():
    # Windows may resolve "bash" to a WSL launcher with no distribution behind it.
    return bool(BASH) and subprocess.run([BASH, "-c", "true"], capture_output=True).returncode == 0


class RecoveryReferenceTest(unittest.TestCase):
    def test_reference_describes_the_ledger_that_scripts_write(self):
        text = (SKILL / "references/recovery.md").read_text(encoding="utf-8")
        self.assertNotIn(".gravitas/", text)
        for name in ("sdd-workspace", "progress.md", ".superpowers/sdd/", "Circuit Breaker"):
            self.assertIn(name, text)


@unittest.skipUnless(bash_works() and shutil.which("git"), "bash or git unavailable")
class ResumeTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Sample")
        self.git("config", "user.email", "sample@example.com")
        self.git("config", "commit.gpgsign", "false")
        (self.repo / "plan.md").write_text(
            "# Plan\n\n## Task 1: first\n\nWrite one.\n\n## Task 2: second\n\nWrite two.\n", encoding="utf-8")
        self.commit("plan.md")

    def run_in_repo(self, *argv):
        return subprocess.run(argv, cwd=self.repo, check=True, capture_output=True, encoding="utf-8").stdout

    def git(self, *args):
        return self.run_in_repo("git", *args).strip()

    def commit(self, name):
        (self.repo / name).touch()
        self.git("add", name)
        self.git("commit", "-qm", name)

    def script(self, path, *args):
        return self.run_in_repo(BASH, path.as_posix(), *args)

    def ledger(self):
        workspace = self.script(SDD / "sdd-workspace", "plan.md").strip().splitlines()[-1]
        # Bash may print a POSIX form of a Windows path, so let Bash read the file.
        return self.run_in_repo(BASH, "-c", 'cat -- "$1"', "_", f"{workspace}/progress.md")

    def test_interrupted_task_resumes_with_its_partial_commit_in_range(self):
        start = self.script(SKILL / "scripts/task-start", "plan.md", "1")
        base = re.search(r"^base: (\w+)$", start, re.M).group(1)
        self.commit("one.txt")
        self.script(SKILL / "scripts/task-done", "plan.md", "1", base, "--", "git", "--version")
        self.script(SKILL / "scripts/task-start", "plan.md", "2")
        self.commit("two-partial.txt")  # the session stops here

        ledger = self.ledger()
        self.assertTrue(ledger.startswith("# SDD ledger — plan: plan.md"), ledger)
        done = {number: head for number, head in
                re.findall(r"^Task (\d+): complete \(commits \w+\.\.(\w+),", ledger, re.M)}
        self.assertEqual(list(done), ["1"])

        self.commit("two-rest.txt")
        self.script(SKILL / "scripts/task-done", "plan.md", "2", done["1"], "--", "git", "--version")
        self.assertIn(f"Task 2: complete (commits {done['1']}..", self.ledger())
        changed = self.git("diff", "--name-only", f"{done['1']}..HEAD").splitlines()
        self.assertEqual(changed, ["two-partial.txt", "two-rest.txt"])


if __name__ == "__main__":
    unittest.main()
