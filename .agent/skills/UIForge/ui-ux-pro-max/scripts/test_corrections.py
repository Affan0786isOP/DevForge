"""Regression checks for audit corrections: app intent, category line, hex and data rows."""
import csv
import pathlib
import unittest

from core import search
from design_system import generate_design_system


def generate(query, output_format="markdown"):
    return generate_design_system(query, output_format=output_format)["text"]

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"


def row(name, key, value):
    with open(DATA / name, encoding="utf-8-sig", newline="") as handle:
        return next(r for r in csv.DictReader(handle) if r[key] == value)


class Corrections(unittest.TestCase):
    def test_app_queries_get_no_marketing_page(self):
        for query in ("b2b invoice approval dashboard", "consent notes app", "support ticket queue",
                      "warehouse inventory tool", "tax filing wizard"):
            with self.subTest(query):
                output = generate(query)
                self.assertRegex(output, r"\*\*Name:\*\* App (Shell|Flow)")
        self.assertNotRegex(generate("fitness app landing page"),
                            r"\*\*Name:\*\* App (Shell|Flow)")

    def test_category_is_printed(self):
        for output_format in ("ascii", "markdown"):
            self.assertIn("Matched category:", generate("electric bike store", output_format))
        self.assertNotIn("Pharmacy", generate("electric bike store"))

    def test_shorthand_hex_matches_like_full_hex(self):
        self.assertTrue(search("#fff", "color")["results"])
        self.assertEqual(search("#fff", "color")["results"], search("#ffffff", "color")["results"])

    def test_guideline_rows(self):
        ux = lambda number: row("ux-guidelines.csv", "No", number)
        self.assertIn("prefers-reduced-motion", ux("1")["Code Example Good"])
        self.assertNotIn("fastclick", ux("25")["Do"])
        self.assertIn('alt=""', ux("38")["Do"])
        self.assertNotIn("tabIndex for custom order", ux("41")["Code Example Good"])
        self.assertNotIn("overflow-x-hidden", ux("69")["Code Example Good"])
        self.assertEqual(row("stacks/html-tailwind.csv", "No", "29")["Code Good"], "placeholder:text-gray-500")
        self.assertNotIn("distinct color", row("charts.csv", "Data Type", "Compare Categories")["Color Guidance"])
        self.assertNotIn("Accessibility Grade", str(search("compare categories", "chart")["results"]))


if __name__ == "__main__":
    unittest.main()
