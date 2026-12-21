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
