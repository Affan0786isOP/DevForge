"""Exit codes of the security shell scripts, and execute bits recorded in Git."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SECURITY = ROOT / ".agent/skills/QualityForge/security-audit/scripts"
EXECUTABLE = (
    ".agent/skills/AgentForge/subagent-driven-development/scripts/review-package",
    ".agent/skills/AgentForge/subagent-driven-development/scripts/sdd-repo",
    ".agent/skills/AgentForge/subagent-driven-development/scripts/sdd-workspace",
    ".agent/skills/AgentForge/subagent-driven-development/scripts/task-brief",
    ".agent/skills/AutoForge/visual-companion/scripts/start-server.sh",
    ".agent/skills/AutoForge/visual-companion/scripts/stop-server.sh",
    ".agent/skills/UIForge/ui-craft/scripts/impeccable",
)
# Documented commands whose behaviour tests run only on POSIX or not at all.
REFERENCED = (
    *EXECUTABLE,
    ".agent/skills/QualityForge/security-audit/scripts/audit-repo.sh",
    ".agent/skills/QualityForge/bug-hunt/find-polluter.sh",
    ".agent/skills/gravitas/scripts/run-checks.sh",
    ".agent/skills/gravitas/scripts/verify.sh",
)
def bash_works(bash):
    # Windows may resolve "bash" to a WSL launcher with no distribution behind it, or to a
    # WindowsApps alias that cannot be started at all.
    try:
        return subprocess.run([bash, "-c", "true"], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def find_bash():
    candidates = []
    git = shutil.which("git")
    if os.name == "nt" and git:
        # Git for Windows ships bash; git.exe sits in <root>/cmd or <root>/mingw64/bin.
        candidates = [str(parent / "bin/bash.exe") for parent in Path(git).resolve().parents[1:3]]
    candidates.append(shutil.which("bash"))
    return next((path for path in candidates if path and bash_works(path)), None)


BASH = find_bash()


class BashProbeTest(unittest.TestCase):
    def test_launcher_that_cannot_start_means_skip_not_error(self):
        for failure in (OSError(1920, "cannot be accessed"), subprocess.TimeoutExpired("bash", 60)):
            with self.subTest(failure=type(failure).__name__), patch.object(subprocess, "run", side_effect=failure):
                self.assertIsNone(find_bash())


class GitModeTest(unittest.TestCase):
    def test_referenced_scripts_exist(self):
        self.assertEqual([path for path in REFERENCED if not (ROOT / path).is_file()], [])

    @unittest.skipUnless((ROOT / ".git").exists(), "not a Git checkout")
    def test_executables_keep_their_git_mode(self):
        listing = subprocess.run(["git", "ls-files", "-s", "--", *EXECUTABLE], cwd=ROOT,
                                 check=True, capture_output=True, text=True).stdout.splitlines()
        modes = {line.split("\t", 1)[1]: line.split()[0] for line in listing}
        self.assertEqual(modes, {path: "100755" for path in EXECUTABLE})

    @unittest.skipUnless((ROOT / ".git").exists(), "not a Git checkout")
    def test_shell_scripts_check_out_with_lf(self):
        def git(*args):
            return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, encoding="utf-8").stdout
        shebang = re.compile(rb"#!.*\b(ba|z)?sh\b")
        scripts = [path for path in git("ls-files", "-z").split("\0")
                   if path and (ROOT / path).is_file() and shebang.match((ROOT / path).read_bytes()[:80])]
        self.assertIn(".agent/skills/gravitas/scripts/task-done", scripts)
        attributes = git("check-attr", "eol", "--", *scripts).splitlines()
        self.assertEqual([line for line in attributes if not line.endswith("eol: lf")], [])


@unittest.skipUnless(BASH, "bash unavailable")
class SecurityScriptTest(unittest.TestCase):
    def run_script(self, name, *args):
        return subprocess.run([BASH, (SECURITY / name).as_posix(), *args], capture_output=True,
                              timeout=300).returncode

    def test_bundle_audit_exit_codes(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary)
            (bundle / "app.js").write_text("console.log(1)\n", encoding="utf-8")
            self.assertEqual(self.run_script("audit-bundle.sh", "--quiet", bundle.as_posix()), 0)
            # Assembled at run time so secret scanners do not flag this file.
            planted = "sk_" + "live_" + "51H8xyzAbCdEfGhIjKlMnOpQrStUv"
            (bundle / "app.js").write_text(f'const key="{planted}";\n', encoding="utf-8")
            self.assertEqual(self.run_script("audit-bundle.sh", "--quiet", bundle.as_posix()), 2)
            self.assertEqual(self.run_script("audit-bundle.sh", (bundle / "missing").as_posix()), 3)

    def test_live_probe_refuses_bad_arguments_before_any_request(self):
        self.assertEqual(self.run_script("probe-live.sh"), 2)
        self.assertEqual(self.run_script("probe-live.sh", "--no-such-flag"), 2)


if __name__ == "__main__":
    unittest.main()
