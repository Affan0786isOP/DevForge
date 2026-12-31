"""Removing a safety or approval section from an entrypoint must fail a test."""
import pathlib
import re
import unittest
import devforge as d

SKILLS = pathlib.Path(__file__).resolve().parents[1] / ".agent" / "skills"
SECTIONS = {
    "AgentForge/SKILL.md": "Capability and safety rules",
    "AutoForge/SKILL.md": "Universal authority and safety boundaries",
    "AutoForge/finishing-a-development-branch/SKILL.md": "4. Execute only the authorized action",
    "AnimForge/remove-animations/SKILL.md": "The Gate",
    "QualityForge/SKILL.md": "Authority and safety boundaries",
    "QualityForge/security-audit/SKILL.md": "Universal execution safety",
    "REAForge/reverse-engineer-anything/SKILL.md": "Authorized defensive use",
    "REAForge/reanimate/SKILL.md": "Authorized reference motion",
    "UIForge/visual-redesign/SKILL.md": "Authority",
}


class SafetySectionTest(unittest.TestCase):
    def test_safety_sections_are_present_and_not_empty(self):
        for path, heading in SECTIONS.items():
            with self.subTest(path=path):
                text = (SKILLS / path).read_text(encoding="utf-8")
                found = re.search(rf"(?ms)^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", text)
                self.assertIsNotNone(found, heading)
                self.assertTrue(found[1].strip(), heading)

    def test_policy_sections_are_operative_and_in_source_order(self):
        d.C = d.read(d.INDEX / "catalog.json")
        answer = d.retrieve("uiforge", None, 32768, {"lane": "software"})
        keys = [item["key"] for item in answer["content"]]
        self.assertIn("uiforge:optional-creative-direction", keys)
        self.assertNotIn("uiforge:specialist-skill-index", keys)
        self.assertNotIn("autoforge:universal-routing-matrix", keys)
        for name in ("prototype", "pixel-perfect", "pick-ui-library"):
            self.assertTrue(any(warning.startswith(name) for warning in answer["warnings"]))
            selected = d.retrieve(name, None, 32768, {})
            self.assertEqual(len(selected["warnings"]), 1)
            self.assertIn(d.C["skills"][name]["opt_in"], selected["warnings"][0])
            self.assertEqual(d.search(name, 1)["results"][0]["opt_in"], d.C["skills"][name]["opt_in"])
        gate = keys.index("autoforge:software-development-lifecycle")
        self.assertEqual(keys[gate + 1], "autoforge:software-lifecycle-reference")
        for skill in ("autoforge", "uiforge"):
            meta, _ = d.source(skill)
            offsets = [meta["sections"][key][0] for name, key in map(lambda k: k.split(":"), keys)
                       if name == skill and key in meta["sections"]]
            self.assertEqual(offsets, sorted(offsets))


if __name__ == "__main__":
    unittest.main()
