"""Check the Codex metadata in agents/openai.yaml against the skill it describes."""

import unittest

import yaml

from skill_metadata import SKILLS, StrictLoader, inventory


class OpenAIMetadataTests(unittest.TestCase):
    def test_owners_and_explicit_only_skills(self):
        found = 0
        for name, (path, data) in inventory().items():
            target = path.parent / "agents/openai.yaml"
            explicit_only = data.get("disable-model-invocation", False)
            owner = path.parent.parent == SKILLS
            if not (owner or explicit_only or target.exists()):
                continue
            with self.subTest(skill=name):
                meta = yaml.load(target.read_text(encoding="utf-8"), Loader=StrictLoader)
                ui = meta["interface"]
                self.assertTrue(ui["display_name"].strip())
                # Length range and $name rule: OpenAI skill-creator, references/openai_yaml.md.
                self.assertTrue(25 <= len(ui["short_description"]) <= 64, ui["short_description"])
                self.assertRegex(ui["default_prompt"], rf"\${name}(?![a-z0-9-])")
                if explicit_only:
                    self.assertIs(meta["policy"]["allow_implicit_invocation"], False)
            found += 1
        self.assertTrue(found)


if __name__ == "__main__":
    unittest.main()
