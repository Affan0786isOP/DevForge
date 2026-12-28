"""Regression checks for Reanimate's published route, provenance and safety."""
import subprocess
import unittest
from pathlib import Path
import devforge as d
from skill_metadata import inventory

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agent/skills/REAForge/reanimate"
PIN = "3f7a55a2986a84ca2173e86ee9127eefe31d046d"


class ReanimateIntegration(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_explicit_specialist_and_authority(self):
        answer = d.advisory("$reanimate")
        self.assertEqual(answer["status"], "match")
        self.assertEqual(answer["owner"], "reaforge")
        answer = d.retrieve("reanimate", "evidence-workflow", 32768, {})
        self.assertEqual(answer["status"], "match")
        keys = {row["key"] for row in answer["content"]}
        for key in ("autoforge:universal-authority-and-safety-boundaries",
                    "reaforge:scope", "reanimate:authorized-reference-motion",
                    "reanimate:native-first-capability-and-installation",
                    "reanimate:evidence-workflow"):
            self.assertIn(key, keys)
        self.assertFalse(any(key.startswith("reverse-engineer-anything:") for key in keys))

    def test_qualified_measurement_remains_advisory(self):
        answer = d.advisory("reference motion measurement from my recording")
        self.assertEqual(answer["status"], "candidates")
        self.assertNotIn("owner", answer)
        self.assertIn("reanimate", [x["id"] for x in answer["candidates"]])
        self.assertEqual(d.advisory("reference motion measurement")["candidates"][0]["id"], "reanimate")
        self.assertEqual(d.advisory("Use $reanimate, not $reanimate")["status"], "blocked")

    def test_no_ordinary_motion_or_binary_takeover(self):
        for prompt in ("Animate the dropdown with CSS", "Add a fade to a tooltip",
                       "Fix the stuttering scroll animation", "Reverse engineer this firmware binary"):
            answer = d.advisory(prompt)
            self.assertNotEqual(answer.get("target"), "reanimate")
            self.assertNotIn("reanimate", [x["id"] for x in answer.get("candidates", [])])

    def test_existing_rea_entries_preserved(self):
        items = inventory()
        for name in ("reaforge", "reverse-engineer-anything",
                     "rea-analysis-optimization", "rea-bug-fix",
                     "rea-changelog-update", "rea-ci-tests-audit", "rea-tool-design"):
            self.assertIn(name, items)
        self.assertEqual(items["reanimate"][0], SKILL / "SKILL.md")

    def test_pinned_source_and_license(self):
        self.assertIn(PIN, (SKILL / "PROVENANCE.md").read_text(encoding="utf-8"))
        self.assertIn("Niaz Morshed", (SKILL / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn("Permission is hereby granted", (SKILL / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn(PIN, (ROOT / "SOURCES.md").read_text(encoding="utf-8"))

    def test_runtime_evidence_ignored(self):
        result = subprocess.run(["git", "check-ignore", ".reanimate/fixture/inspect.json"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
