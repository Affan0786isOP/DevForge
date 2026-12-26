import re
import unittest
from pathlib import Path

from balance import quote

ROOT = Path(__file__).resolve().parents[1]


class BalanceTests(unittest.TestCase):
    def test_individual_rounding(self):
        for wallet, levels in [(36, 2), (37, 3), (38, 3)]:
            result = quote(10, "1.25", 0, wallet, 10)
            self.assertEqual(result["levels"], levels)
            self.assertEqual(result["spent"] + result["remaining"], wallet)
        self.assertEqual(quote(10, "1.25", 0, 37, 10)["next_price"], 19)

    def test_cap_and_starting_level(self):
        self.assertEqual(quote(10, "1.25", 2, 15, 3)["spent"], 15)
        self.assertEqual(quote(10, "1", 1, 100, 3)["levels"], 2)
        self.assertIsNone(quote(10, "1", 3, 0, 3)["next_price"])

    def test_invalid_inputs(self):
        for growth in ["NaN", "Infinity", "0.9", "x", "1e999999"]:
            with self.assertRaises(ValueError):
                quote(10, growth, 0, 100, 10)
        for args in [(0, "1", 0, 1, 1), (1, "1", 1, -1, 2), (1, "1", 3, 0, 1)]:
            with self.assertRaises(ValueError):
                quote(*args)


class IntegrationTests(unittest.TestCase):
    def test_reachable_material(self):
        reached = set()
        for path in [*ROOT.rglob("SKILL.md"), *ROOT.glob("references/*.md"), ROOT / "PROVENANCE.md"]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
                if link.startswith("https://"):
                    if path.name == "PROVENANCE.md":
                        self.assertRegex(link, r"/blob/[0-9a-f]{40}/")
                    continue
                relative, _, anchor = link.partition("#")
                target = (path.parent / relative).resolve()
                self.assertTrue(target.is_file(), link)
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf8"), re.M)
                    self.assertIn(anchor, {h.lower().replace(" ", "-") for h in headings}, link)
                # Attribution links alone must not make an orphaned workflow look reachable.
                if path.name != "PROVENANCE.md" or target.is_relative_to(ROOT / "licenses"):
                    reached.add(target)
        for path in [*ROOT.glob("references/*.md"), *ROOT.glob("*/SKILL.md"),
                     *ROOT.glob("licenses/*/LICENSE"), ROOT / "scripts/balance.py"]:
            self.assertIn(path, reached)


if __name__ == "__main__":
    unittest.main()
