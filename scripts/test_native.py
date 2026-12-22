import unittest
import tempfile
from pathlib import Path
import devforge as d
from skill_metadata import read_frontmatter
from build_routing import build, sections


class Native(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_inventory(self):
        self.assertEqual(build(), build())
        for name, row in d.C["skills"].items():
            r = d.route("$" + name)
            self.assertEqual(r.get("owner"), row["owner"], name)
            if row["mode"] in ("explicit_only", "reference", "embedded"):
                self.assertNotEqual(r["status"], "match", name)

    def test_restrictions(self):
        for q in [
            "“$bug-hunt”",
            "\x60$review-animations\x60",
            "> $color-expert",
            "\x60\x60\x60\n$uiforge\n\x60\x60\x60",
        ]:
            self.assertNotIn("specialist", d.route(q))
        self.assertEqual(d.route("$unknown")["status"], "unavailable")
        self.assertEqual(d.route("shaders")["specialist"], "3jsforge-shaders")
        self.assertEqual(d.route("$animforge $rankforge")["status"], "ambiguous")
        self.assertEqual(d.route("What is 4 plus 6?")["status"], "direct_answer")
        self.assertEqual(d.search("contrast", 3)["results"][0]["id"], "color-expert")

    def test_parser(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "SKILL.md"
            for text in [
                "name: one\nname: two",
                "name: false",
                'name: one\ndisable-model-invocation: "true"',
            ]:
                p.write_text("---\n" + text + "\ndescription: ok\n---\n")
                with self.assertRaisesRegex(ValueError, "SKILL.md:"):
                    read_frontmatter(p)
        self.assertNotIn("bad", sections("~~~\n## Bad\n~~~\n## Good\n"))
