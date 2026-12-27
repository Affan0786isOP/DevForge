"""Focused routing and packaging regression for site-wide finishing."""
import unittest
from pathlib import Path
import re
import devforge as d


class WebsitePolish(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_site_wide_intent_and_alias(self):
        for query in ("Run a website polish pass", "Audit the website finishing checklist"):
            self.assertEqual(d.advisory(query)["candidates"][0]["id"], "website-polish")
        for query in ("Use $website-polish", "Use $website-finishing"):
            answer = d.route(query)
            self.assertEqual((answer["owner"], answer["specialist"]), ("uiforge", "website-polish"))

    def test_neighboring_owners_and_explicit_exclusion(self):
        for query, expected in (("Fix mobile overscroll", "mobile-native"),
                                ("Check dark mode", "dark-mode-engineering"),
                                ("Audit technical SEO", "seo-technical")):
            self.assertNotIn("website-polish", d.matches(d.clean(query)))
            self.assertEqual(d.advisory(query)["candidates"][0]["id"], expected)
        result = d.advisory("Use $website-polish, but do not use website-polish")
        self.assertEqual(result["status"], "blocked")

    def test_progressive_references_exist(self):
        skill = d.ROOT / ".agent/skills/UIForge/website-polish/SKILL.md"
        refs = set(re.findall(r"\]\(references/([^\)]+)\)", skill.read_text(encoding="utf8")))
        self.assertEqual(refs, {p.name for p in (skill.parent / "references").glob("*.md")})
        for path in skill.parent.rglob("*.md"):
            for target in re.findall(r"\]\(([^\)]+)\)", path.read_text(encoding="utf8")):
                self.assertTrue((path.parent / target).is_file(), (path, target))


if __name__ == "__main__":
    unittest.main()
