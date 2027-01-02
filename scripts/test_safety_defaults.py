"""Skill defaults must not bypass a sandbox, spend money or record request bodies."""
import json
import pathlib
import re
import unittest

SKILLS = pathlib.Path(__file__).resolve().parents[1] / ".agent" / "skills"
REA = "REAForge/reverse-engineer-anything/references/"


def read(path):
    return (SKILLS / path).read_text(encoding="utf-8")


class SafetyDefaultsTest(unittest.TestCase):
    def test_no_sandbox_bypass_advice(self):
        self.assertNotRegex(read("screenshot-driven-ui/SKILL.md"), r"(?i)bypass\W+(the\W+)?sandbox")

    def test_default_capture_records_no_request_bodies_or_header_values(self):
        blocks = [json.loads(b) for b in re.findall(r"(?ms)^```json\n(.*?)^```", read(REA + "environments.md"))]
        selections = [b["capture"]["network"] for b in blocks if isinstance(b, dict) and "capture" in b]
        self.assertTrue(selections)
        for network in selections:
            self.assertFalse(network.get("request_body"))
            self.assertFalse(network.get("header_values"))

    def test_headless_desktop_build_does_not_measure(self):
        text = " ".join(read(REA + "desktop-build.md").split())
        self.assertIn("skip the review, and do not measure", text)
        self.assertNotIn("measure each task within", text)
        self.assertNotIn("headless default above", text)

    def test_earshot_is_fetched_by_commit(self):
        text = read("DemoForge/references/earshot/README.md")
        self.assertNotRegex(text, r"git clone[^\n]*earshot")
        self.assertIn('fetch -q --depth 1 https://github.com/Leonxlnx/earshot.git "$SHA"', text)
        self.assertRegex(text, r"(?m)^SHA=[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
