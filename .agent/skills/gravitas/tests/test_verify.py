"""The Gravitas verifier on sample npm and Python projects, passing and failing."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
BASH = shutil.which("bash")
EXIT = {"PASS": 0, "FAIL": 1, "UNVERIFIED": 2}


def bash_works():
    # Windows may resolve "bash" to a WSL launcher with no distribution behind it.
    return bool(BASH) and subprocess.run([BASH, "-c", "true"], capture_output=True).returncode == 0


def run(argv, cwd):
    return subprocess.run(argv, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", timeout=300)


class Project(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def npm_project(self, expected):
        self.write("package.json", json.dumps({"name": "sample", "version": "1.0.0",
                                               "scripts": {"test": "node --test"}}))
        self.write("sum.test.js", "const test = require('node:test');\n"
                                  "const assert = require('node:assert');\n"
                                  f"test('sum \\u2713', () => assert.strictEqual(1 + 1, {expected}));\n")

    def python_project(self, expected, marker="pyproject.toml"):
        if marker:
            self.write(marker, "[project]\nname = 'sample'\nversion = '1.0.0'\n")
        self.write("calc.py", "def add(a, b):\n    return a + b\n")
        self.write("tests/test_calc.py", "import unittest\n\nfrom calc import add\n\n\n"
                                         "class AddTest(unittest.TestCase):\n"
                                         "    def test_add(self):\n"
                                         f"        self.assertEqual(add(1, 1), {expected})\n")

    def verify(self, *args):
        return run([sys.executable, str(SCRIPTS / "verify.py"), *args], self.root)

    def assert_verdict(self, result, verdict):
        self.assertIn(f"VERDICT: {verdict}", result.stdout, result.stdout + result.stderr)
        self.assertEqual(result.returncode, EXIT[verdict], result.stdout + result.stderr)


@unittest.skipUnless(shutil.which("npm"), "npm unavailable")
class NpmProjectTest(Project):
    def test_passing_test_is_found_run_and_reported(self):
        self.npm_project(2)
        result = self.verify()
        self.assert_verdict(result, "PASS")
        self.assertIn("npm test", result.stdout)

    def test_failing_test_is_reported_as_failure(self):
        self.npm_project(3)
        result = self.verify()
        self.assert_verdict(result, "FAIL")
        self.assertIn("sum", result.stdout)

    def test_project_without_a_test_command_is_unverified(self):
        self.write("package.json", json.dumps({"name": "sample", "scripts": {}}))
        self.assert_verdict(self.verify(), "UNVERIFIED")

    def test_a_failing_declared_script_fails_even_when_tests_pass(self):
        self.npm_project(2)
        package = json.loads((self.root / "package.json").read_text(encoding="utf-8"))
        package["scripts"]["lint"] = "node -e \"process.exit(1)\""
        self.write("package.json", json.dumps(package))
        self.assert_verdict(self.verify(), "FAIL")

    def test_detect_project_lists_the_declared_tests(self):
        self.npm_project(2)
        report = json.loads(run([sys.executable, str(SCRIPTS / "detect_project.py")], self.root).stdout)
        self.assertTrue(report["has_tests"])
        self.assertIn("test", [validator["kind"] for validator in report["validators"]])


class PythonProjectTest(Project):
    def test_passing_test_is_found_run_and_reported(self):
        self.python_project(2)
        self.assert_verdict(self.verify(), "PASS")

    def test_failing_test_is_reported_as_failure(self):
        self.python_project(3)
        result = self.verify()
        self.assert_verdict(result, "FAIL")
        self.assertIn("test_add", result.stdout)

    def test_tests_are_found_without_a_packaging_file(self):
        self.python_project(2, marker=None)
        self.assert_verdict(self.verify(), "PASS")

    def test_no_collected_tests_is_unverified(self):
        self.write("pyproject.toml", "[project]\nname = 'sample'\nversion = '1.0.0'\n")
        self.write("calc.py", "X = 1\n")
        self.assert_verdict(self.verify(), "UNVERIFIED")

    def test_json_report_is_parseable_and_matches_the_exit_code(self):
        self.python_project(3)
        result = self.verify("--json")
        report = json.loads(result.stdout)
        self.assertEqual((report["verdict"], report["success"], result.returncode), ("FAIL", False, 1))

    def test_explicit_command_still_overrides_discovery(self):
        self.write("ok.py", "print('ran')\n")
        executable = Path(sys.executable).as_posix()
        self.assert_verdict(self.verify("--cmd", f"'{executable}' ok.py"), "PASS")

    @unittest.skipUnless(bash_works(), "bash unavailable")
    def test_shell_entry_points_give_the_same_verdicts(self):
        for expected, verdict in ((2, "PASS"), (3, "FAIL")):
            self.python_project(expected)
            for script, args in (("verify.sh", []), ("verify.sh", ["python"]),
                                 ("verify.sh", ["--lang", "python"]), ("run-checks.sh", ["."])):
                with self.subTest(script=script, args=args, verdict=verdict):
                    self.assert_verdict(run([BASH, (SCRIPTS / script).as_posix(), *args], self.root), verdict)


class ReferenceCommandsTest(unittest.TestCase):
    def test_verification_reference_only_names_commands_that_exist(self):
        text = (SKILL / "references/verification.md").read_text(encoding="utf-8")
        self.assertNotIn("gravitas validators", text)
        self.assertNotIn("gravitas_verify", text)
        named = re.findall(r"<GRAVITAS_SCRIPTS>/([\w.-]+)", text)
        self.assertTrue(named)
        for name in named:
            self.assertTrue((SCRIPTS / name).is_file(), name)

    def test_no_script_points_at_a_package_this_repository_does_not_ship(self):
        for path in SCRIPTS.iterdir():
            if path.is_file():
                with self.subTest(script=path.name):
                    text = path.read_text(encoding="utf-8")
                    self.assertNotIn("gravitas_verify", text)
                    self.assertNotIn("dist/gravitas-antigravity", text)


if __name__ == "__main__":
    unittest.main()
