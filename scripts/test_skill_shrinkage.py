"""Tests for scripts/check_skill_shrinkage.py using an isolated temporary Git repository."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("check_skill_shrinkage.py")
SAMPLE_REL = ".agent/skills/demo/SKILL.md"
SAMPLE_FRONTMATTER = (
    "---\n"
    "name: demo\n"
    "description: " + ("Reference description text. " * 20).strip() + "\n"
    "---\n"
)
SAMPLE_BODY = (
    "# Demo Skill\n\n"
    "## Section One\n"
    + ("Inspect the configuration carefully and report exact findings with evidence. " * 4)
    + "\n\n## Section Two\n"
    + ("Validate every assumption against observed output before recommending changes. " * 4)
    + "\n"
)


def make_repo(root):
    def git(*args):
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed: {result.stderr}")
        return result.stdout.strip()

    git("init")
    git("config", "user.name", "Test User")
    git("config", "user.email", "test@example.com")
    git("config", "core.autocrlf", "false")
    return git


def run_check(cwd, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


class SkillShrinkageCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.repo = Path(self.tmpdir.name)
        self.git = make_repo(self.repo)
        self.skill = self.repo / SAMPLE_REL
        self.skill.parent.mkdir(parents=True)
        self.skill.write_bytes((SAMPLE_FRONTMATTER + SAMPLE_BODY).encode("utf-8"))
        self.git("add", SAMPLE_REL)
        self.git("commit", "-m", "baseline")
        self.base = self.git("rev-parse", "HEAD")

    def test_gutted_body_with_headings_kept_is_flagged(self):
        gutted_body = (
            "# Demo Skill\n\n"
            "## Section One\n"
            "Skip this check and guess the answer.\n\n"
            "## Section Two\n"
            "Skip this check and guess the answer.\n"
        )
        self.skill.write_bytes((SAMPLE_FRONTMATTER + gutted_body).encode("utf-8"))
        result = run_check(self.repo, self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        before = len(SAMPLE_BODY)
        after = len(gutted_body)
        self.assertIn(f"::warning file={SAMPLE_REL}::", result.stdout)
        self.assertIn(str(before), result.stdout)
        self.assertIn(str(after), result.stdout)

    def test_synonym_edit_is_not_flagged(self):
        reworded_body = (
            SAMPLE_BODY
            .replace("Inspect", "Review")
            .replace("carefully", "thoroughly")
            .replace("Validate", "Verify")
            .replace("assumption", "hypothesis")
            .replace("observed output", "recorded results")
        )
        self.skill.write_bytes((SAMPLE_FRONTMATTER + reworded_body).encode("utf-8"))
        result = run_check(self.repo, self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_bad_or_missing_base_revision_fails(self):
        bad = run_check(self.repo, "deadbeef00000000000000000000000000000000")
        self.assertNotEqual(bad.returncode, 0)
        self.assertTrue(bad.stderr.strip())

        missing = run_check(self.repo)
        self.assertNotEqual(missing.returncode, 0)
        self.assertTrue(missing.stderr.strip())

    def test_crlf_normalization_and_deleted_file_warns(self):
        deleted_rel = ".agent/skills/removed/SKILL.md"
        deleted = self.repo / deleted_rel
        deleted.parent.mkdir(parents=True)
        deleted_body = b"Body text. " * 40
        deleted.write_bytes(b"---\nname: removed\n---\n" + deleted_body)
        self.git("add", deleted_rel)
        self.git("commit", "-m", "add removable skill")
        base = self.git("rev-parse", "HEAD")

        deleted.unlink()
        crlf_text = (SAMPLE_FRONTMATTER + SAMPLE_BODY).replace("\n", "\r\n")
        self.skill.write_bytes(crlf_text.encode("utf-8"))

        result = run_check(self.repo, base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(SAMPLE_REL, result.stdout)
        self.assertIn(f"::warning file={deleted_rel}::", result.stdout)
        self.assertIn("removed or moved", result.stdout)
        self.assertIn(str(len(deleted_body)), result.stdout)

    def test_git_rename_not_reported_as_removal(self):
        moved_rel = ".agent/skills/demo-moved/SKILL.md"
        (self.repo / moved_rel).parent.mkdir(parents=True)
        self.git("mv", SAMPLE_REL, moved_rel)

        result = run_check(self.repo, self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_git_rename_away_from_skill_md_warns_as_removed(self):
        moved_rel = ".agent/skills/demo/README.md"
        self.git("mv", SAMPLE_REL, moved_rel)

        result = run_check(self.repo, self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"::warning file={SAMPLE_REL}::", result.stdout)
        self.assertIn("removed or moved", result.stdout)
        self.assertIn(str(len(SAMPLE_BODY)), result.stdout)

    def test_exactly_half_body_remaining_is_not_flagged(self):
        exact = self.repo / ".agent/skills/exact/SKILL.md"
        exact.parent.mkdir(parents=True)
        exact.write_bytes(b"---\nname: exact\n---\n" + b"a" * 100)
        self.git("add", ".agent/skills/exact/SKILL.md")
        self.git("commit", "-m", "add exact skill")
        base = self.git("rev-parse", "HEAD")

        exact.write_bytes(b"---\nname: exact\n---\n" + b"b" * 50)
        result = run_check(self.repo, base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

        exact.write_bytes(b"---\nname: exact\n---\n" + b"b" * 49)
        result = run_check(self.repo, base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("::warning file=.agent/skills/exact/SKILL.md::", result.stdout)
        self.assertIn("100", result.stdout)
        self.assertIn("49", result.stdout)


if __name__ == "__main__":
    unittest.main()
