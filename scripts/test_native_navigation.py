import re
import unittest

from skill_metadata import ROOT, SKILLS


class Navigation(unittest.TestCase):
    def test_readme_to_owner(self):
        auto = SKILLS / "AutoForge"
        self.assertIn("](.agent/skills/AutoForge/SKILL.md)", (ROOT / "README.md").read_text(encoding="utf8"))
        self.assertIn("](ROUTING.md)", (auto / "SKILL.md").read_text(encoding="utf8"))
        self.assertFalse((ROOT / "ROUTING.md").exists())
        self.assertFalse((ROOT / ("AGENTS" + ".md")).exists())
        directory = (auto / "ROUTING.md").read_text(encoding="utf8")
        paths = re.findall(r"^\| \[[^]]+\]\(([^)]+)\)", directory, re.M)
        self.assertGreater(len(paths), 1)
        for path in paths:
            target = (auto / path).resolve()
            self.assertTrue(target.is_relative_to(SKILLS) and target.is_file(), path)

    def test_shared_handoff(self):
        directory = (SKILLS / "AutoForge/ROUTING.md").read_text(encoding="utf8")
        self.assertEqual(directory.count("](references/componentforge.md)"), 1)
        for task in ("frontend", "redesign", "motion", "dashboard", "accessible", "backend", "SEO-only", "writing", "humanization", "non-UI debugging"):
            self.assertIn(task, directory)
        for name in ("UIForge", "AnimForge", "CreativeForge", "DemoForge", "QualityForge"):
            skill = (SKILLS / name / "SKILL.md").read_text(encoding="utf8")
            self.assertIn("](../AutoForge/references/componentforge.md)", skill)
        contract = (SKILLS / "AutoForge/references/componentforge.md").read_text(encoding="utf8")
        self.assertEqual(contract.count("ComponentForge/blob/main/ROUTING.md"), 1)
        self.assertIn("](../../../../scripts/componentforge-plan.mjs)", contract)
