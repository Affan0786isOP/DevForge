"""Check the live inventory and routing contracts with parsed YAML metadata."""
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from skill_metadata import ROOT, inventory, read_frontmatter


class SkillInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = inventory()
        cls.router = cls.items["autoforge"][0].read_text(encoding="utf-8")

    def test_manifest_lists_each_path_once(self):
        manifest = (ROOT / "IMPORT_MANIFEST.md").read_text(encoding="utf-8")
        section = manifest.split("## Skill entrypoints\n", 1)[1].split("\n## ", 1)[0]
        listed = re.findall(r"^- `(\.agent/skills/.+/SKILL\.md)`$", section, re.M)
        self.assertCountEqual(listed, [p.relative_to(ROOT).as_posix() for p, _ in self.items.values()])
        self.assertIn(f"Lists `{len(listed)}` `SKILL.md` paths", section)

    def test_explicit_only_specialists_are_gated_in_parent_routes(self):
        restricted = {name for name, (_, meta) in self.items.items()
                      if meta.get("disable-model-invocation")}
        self.assertEqual(restricted, {"bug-hunt", "review-animations"})
        self.assertIn("disable-model-invocation: true", self.router)
        for name in restricted:
            with self.subTest(name=name):
                specialist = self.items[name][0]
                self.assertIn("explicit user invocation", specialist.read_text(encoding="utf-8"))
                parent = specialist.parents[1] / "SKILL.md"
                route = next(line for line in parent.read_text(encoding="utf-8").splitlines()
                             if line.startswith("|") and f"/{name}`" in line)
                self.assertIn("explicit user invocation", route)
                self.assertIn("nested", route)

    def test_section_retrieval_keeps_shared_rules(self):
        before, lifecycle = self.router.split("## Software-development lifecycle\n")
        development, after = lifecycle.split("## Task-size policy\n")
        self.assertIn("only for software-project work", before)
        self.assertIn("mandatory orientation before development", development)
        self.assertIn("Verify with evidence", development)
        for term in ("Universal entry contract", "Universal routing matrix", "Close the loop",
                     "Delegation boundary", "ADHD-aware interaction defaults",
                     "Universal authority and safety boundaries"):
            self.assertIn(term, before + after)

    def test_unavailable_transcript_route(self):
        row = next(line for line in self.router.splitlines() if "session or transcript" in line)
        for term in ("Unavailable", "read-only", "Do not run project orientation"):
            self.assertIn(term, row)

    def test_bug_hunt_capability_and_publication_boundaries(self):
        text = self.items["bug-hunt"][0].read_text(encoding="utf-8")
        for term in ("independent review is unavailable", "single-agent review", "ask in chat",
                     "permission to write local reports", "explicit authorization before committing or pushing"):
            self.assertIn(term, text)
        self.assertNotIn("and push to dedicated branch", text)

    def test_reject_invalid_frontmatter(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "SKILL.md"
            for field in ("name: duplicate", "disable-model-invocation: 'false'",
                          "description: invalid: mapping"):
                with self.subTest(field=field):
                    path.write_text(f"---\nname: example\ndescription: valid\n{field}\n---\n", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, r"SKILL\.md:\d+"):
                        read_frontmatter(path)


if __name__ == "__main__":
    unittest.main()
