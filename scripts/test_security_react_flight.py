"""React Flight advisory floors: the classifier table, the repository scanner and the React rule."""
import csv
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agent/skills/QualityForge/security-audit/scripts"
BASH = shutil.which("bash")

spec = importlib.util.spec_from_file_location("flight_versions", SCRIPTS / "flight-versions.py")
flight = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flight)

RSC = "react-server-dom-webpack"
TABLE = (
    (RSC, "19.0.8", "rce"), (RSC, "19.0.9", None),
    (RSC, "19.1.9", "rce"), (RSC, "19.1.10", None),
    (RSC, "19.2.8", "rce"), (RSC, "19.2.9", None),
    (RSC, "19.3.0", "rce"), (RSC, "19.3.1", None),
    (RSC, "19.2.0", "rce"), (RSC, "0.0.0-experimental-abc", "unknown"),
    ("next", "15.0.4", "rce"), ("next", "15.0.5", "dos"),
    ("next", "15.1.8", "rce"), ("next", "15.1.9", "dos"),
    ("next", "15.2.5", "rce"), ("next", "15.2.6", "dos"),
    ("next", "15.3.5", "rce"), ("next", "15.3.6", "dos"),
    ("next", "15.4.7", "rce"), ("next", "15.4.8", "dos"),
    ("next", "15.5.6", "rce"), ("next", "15.5.15", "dos"), ("next", "15.5.16", None),
    ("next", "16.0.6", "rce"), ("next", "16.0.7", "dos"),
    ("next", "16.2.4", "dos"), ("next", "16.2.5", None), ("next", "16.5.2", None),
    ("next", "14.2.35", "dos"), ("next", "12.3.7", None),
    ("next", "14.3.0-canary.76", "unknown"), ("next", "14.3.0-canary.77", "rce"),
)


def bash_works():
    return bool(BASH) and subprocess.run([BASH, "-c", "true"], capture_output=True).returncode == 0


class ReactFlightTest(unittest.TestCase):
    def test_affected_and_fixed_version_of_each_line(self):
        for name, version, expected in TABLE:
            self.assertEqual(flight.classify(name, version), expected, (name, version))

    def test_lockfile_formats(self):
        samples = {
            "package-lock.json": json.dumps({"packages": {"": {"dependencies": {"next": "^16.0.0"}},
                                                          "node_modules/next": {"version": "16.0.6"}}}, indent=2),
            "pnpm-lock.yaml": "packages:\n\n  next@16.0.6(react@19.2.0):\n    resolution: {}\n",
            "yarn.lock": '"next@npm:^16":\n  version: 16.0.6\n',
            "bun.lock": '{ "packages": { "next": ["next@16.0.6", "", {}] } }\n',
            "package.json": '{"dependencies": {"next": "16.0.6"}}\n',
        }
        for name, text in samples.items():
            with tempfile.TemporaryDirectory() as temp:
                Path(temp, name).write_text(text, encoding="utf-8")
                self.assertEqual([(tier, path) for tier, path, _ in flight.scan(temp)], [("rce", f"./{name}")], name)

    def test_a_range_without_a_lockfile_is_not_called_clean(self):
        with tempfile.TemporaryDirectory() as temp:
            Path(temp, "package.json").write_text('{"dependencies": {"next": "^16.0.0"}}', encoding="utf-8")
            self.assertEqual([tier for tier, _, _ in flight.scan(temp)], ["unknown"])

    @unittest.skipUnless(bash_works(), "bash unavailable")
    def test_audit_repo_flags_affected_and_not_fixed(self):
        for version, expected in (("19.2.8", True), ("19.2.9", False)):
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
                Path(temp, "package-lock.json").write_text(
                    json.dumps({"packages": {f"node_modules/{RSC}": {"version": version}}}, indent=2), encoding="utf-8")
                done = subprocess.run(
                    [BASH, "-c", 'bash "$SCRIPT" --brief "$TARGET"'], capture_output=True, encoding="utf-8",
                    errors="replace", timeout=600, env={**os.environ, "TARGET": Path(temp).as_posix(),
                                                        "SCRIPT": (SCRIPTS / "audit-repo.sh").as_posix()})
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(bool(re.search(r"CRIT.*SUPPLY-09.*package-lock\.json:\d", done.stdout)), expected,
                                 (version, done.stdout))

    def test_react_rule_names_the_current_floors(self):
        path = ROOT / ".agent/skills/UIForge/ui-ux-pro-max/data/stacks/react.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            row = next(r for r in csv.DictReader(handle) if r["No"] == "60")
        text = " ".join(row.values())
        for floor in ("19.0.9", "19.1.10", "19.2.9", "19.3.1"):
            self.assertIn(floor, text)
        self.assertNotIn("19.2.1", text)
        for version in re.findall(r"@(\d+\.\d+\.\d+)", row["Code Good"]):
            self.assertIsNone(flight.classify(RSC, version), version)


if __name__ == "__main__":
    unittest.main()
