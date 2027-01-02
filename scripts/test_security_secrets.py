"""QualityForge never prints a secret and its key patterns find current OpenAI keys."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUALITY = ROOT / ".agent/skills/QualityForge"
SECURITY = QUALITY / "security-audit"
BASH = shutil.which("bash")

# Synthetic, never valid at any provider.
PROJECT_KEYS = ("sk-proj-" + "Dummy_Fixture-" * 3, "sk-svcacct-" + "Dummy_Fixture-" * 3)


def bash_works():
    return bool(BASH) and subprocess.run([BASH, "-c", "true"], capture_output=True).returncode == 0


def bash(script, **env):
    return subprocess.run([BASH, "-c", script], capture_output=True, encoding="utf-8", errors="replace",
                          env={**os.environ, **env}, timeout=600)


def text(path):
    return (QUALITY / path).read_text(encoding="utf-8")


@unittest.skipUnless(bash_works(), "bash unavailable")
class SecretTest(unittest.TestCase):
    def test_debugging_example_prints_no_part_of_a_secret(self):
        guide = text("bug-hunt/references/systematic-debugging.md")
        example = re.search(r"\*\*Example \(multi-layer system\):\*\*\s+```bash\n(.*?)```", guide, re.S)[1]
        example = "\n".join(line.strip() for line in example.splitlines())
        # codesign and security stand-ins; codesign echoes its arguments as the real one does on error.
        stubs = 'security(){ :; }; codesign(){ echo "$*: no identity found" >&2; return 1; }\n'
        secret = "Zq9-dummy*[secret]/42"
        done = bash(stubs + example, IDENTITY=secret, APP="app")
        output = done.stdout + done.stderr
        self.assertIn("SET", output)
        self.assertIn("no identity found", output)
        for part in (secret, "Zq9", "secret]/42"):
            self.assertNotIn(part, output)

    def test_documented_patterns_find_project_keys(self):
        bundle = re.search(r"^SECRET_PATTERNS='(.*)'$", text("security-audit/scripts/audit-bundle.sh"), re.M)[1]
        repo = text("security-audit/scripts/audit-repo.sh")
        probe = text("security-audit/scripts/probe-live.sh")
        patterns = {
            "audit-bundle": bundle,
            "audit-repo": re.search(r"^SECRET_PAT='(.*)'$", repo, re.M)[1],
            "audit-repo agent files": re.search(r"scan_under \"\$p\" '([^']*sk-[^']*)'", repo)[1],
            "probe-live": re.search(r"SECRET_HITS=\"\$\(grep -rhoE '([^']*)'", probe)[1],
            "top-killers": re.search(r"grep -rIaoE '([^']*)' \.next/static",
                                     text("security-audit/references/top-killers.md"))[1],
        }
        for name, pattern in patterns.items():
            for key in PROJECT_KEYS:
                done = subprocess.run([BASH, "-c", 'printf "k=\\"%s\\"\\n" "$KEY" | grep -cE -e "$PATTERN"'],
                                      capture_output=True, text=True, env={**os.environ, "KEY": key, "PATTERN": pattern})
                self.assertEqual(done.stdout.strip(), "1", (name, key[:11]))

    def test_audit_repo_reports_a_project_key_without_printing_it(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            app = Path(temp, "app")
            app.mkdir()
            (app / "llm.ts").write_text(f'const k = "{PROJECT_KEYS[0]}";\n', encoding="utf-8", newline="\n")
            done = bash('bash "$SCRIPT" --brief "$TARGET"', SCRIPT=(SECURITY / "scripts/audit-repo.sh").as_posix(),
                        TARGET=temp.replace("\\", "/"))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertRegex(done.stdout, r"SECRET-01.*llm\.ts:1")
            self.assertNotIn("Dummy_Fixture", done.stdout + done.stderr)

    def test_prune_report_withholds_replaced_values(self):
        skill = text("prune-docs-and-comments/SKILL.md")
        report = skill.split("**4. Report**", 1)[1].split("**What done looks like**", 1)[0]
        self.assertIn("<redacted>", report)


if __name__ == "__main__":
    unittest.main()
