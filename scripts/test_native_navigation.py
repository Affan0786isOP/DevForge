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

    def test_single_ui_catalogue_reference(self):
        directory = (SKILLS / "AutoForge/ROUTING.md").read_text(encoding="utf8")
        self.assertIn("](../UIForge/SKILL.md)", directory)
        self.assertNotIn("componentforge.md", directory)
        catalogue = SKILLS / "UIForge/references/componentforge.md"
        ui = (SKILLS / "UIForge/SKILL.md").read_text(encoding="utf8")
        self.assertEqual(ui.count("](references/componentforge.md)"), 1)
        for name in ("AnimForge", "CreativeForge", "DemoForge", "QualityForge"):
            skill = (SKILLS / name / "SKILL.md").read_text(encoding="utf8")
            self.assertIn("](../UIForge/references/componentforge.md)", skill)
        self.assertEqual(list(SKILLS.rglob("componentforge.md")), [catalogue])
        self.assertFalse((ROOT / "scripts/componentforge-plan.mjs").exists())
        self.assertFalse((ROOT / "scripts/test-componentforge-routing.mjs").exists())
        self.assertFalse((SKILLS / "ComponentForge").exists())
        text = catalogue.read_text(encoding="utf8")
        # Each catalogue row starts with a distinct canonical GitHub repository.
        repositories = re.findall(r"^\| \[[^]]+\]\(https://github\.com/([^/\s)]+/[^/\s)]+)\) \|", text, re.M)
        self.assertEqual(len(repositories), 20)
        self.assertEqual(len(set(repo.casefold() for repo in repositories)), 20)
        self.assertNotIn("affan0786isop/componentforge", text.casefold())
