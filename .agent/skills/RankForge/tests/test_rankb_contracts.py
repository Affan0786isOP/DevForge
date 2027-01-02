"""Contract tests for the RANKB specialists and EVAL-08 schema guidance."""
import re
import unittest
from pathlib import Path

SEO = Path(__file__).resolve().parents[1]
RANKB_FOLDERS = (
    "seo-google",
    "seo-image-gen",
    "seo-images",
    "seo-page",
    "seo-plan",
    "seo-programmatic",
    "seo-schema",
    "seo-sitemap",
    "seo-sxo",
    "seo-technical",
)
BANNED_LEFTOVERS = re.compile(
    r"--limit\b|totals_complete|lighthouse_version|CLAUDE_SEO|"
    r"seo-performance|lazy_method|Agent-UX 0-100|`found` list|"
    r"CVE-2026-109618|CVE-2026-109619|stack-cve-exposure|"
    r"0\.737|\$5-10/day|\"openingHours\"\s*:|\"ratingValue\":\s*\"4\.5\""
)


class RankBContractTest(unittest.TestCase):
    def test_no_unshipped_cli_or_stale_literals_in_rankb_skills(self):
        hits = []
        for folder in RANKB_FOLDERS:
            for path in (SEO / folder).rglob("*.md"):
                for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if match := BANNED_LEFTOVERS.search(line):
                        hits.append(f"{path.relative_to(SEO).as_posix()}:{line_no}: {match.group(0)}")
        self.assertEqual(hits, [])

    def test_seo_google_has_current_facts_and_no_claude_seo_paths(self):
        google = (SEO / "seo-google" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("claude-seo", google.lower())
        self.assertIn("clicks and CTR", google)
        self.assertIn("40", google)
        self.assertIn("100 calls/day", google)
        self.assertIn("analytics_storage", google)

        auth = (SEO / "seo-google" / "references" / "auth-setup.md").read_text(encoding="utf-8")
        self.assertNotIn("claude-seo", auth.lower())
        self.assertIn("Restricted", auth)
        self.assertIn("chmod 600", auth)

        ga4 = (SEO / "seo-google" / "references" / "ga4-data-api.md").read_text(encoding="utf-8")
        self.assertIn("200,000", ga4)
        self.assertIn("40,000", ga4)
        self.assertIn("14,000", ga4)

        dma = (SEO / "seo-google" / "references" / "dma-consent-mode-v2.md").read_text(encoding="utf-8")
        self.assertIn("analytics_storage", dma)

    def test_seo_schema_lists_gallery_types_and_drop_vs_keep_rules(self):
        schema = (SEO / "seo-schema" / "SKILL.md").read_text(encoding="utf-8")
        shared = (SEO / "references" / "schema-types.md").read_text(encoding="utf-8")
        for label in ("Recipe", "MathSolver", "Movie", "VacationRental", "EmployerAggregateRating", "Paywalled"):
            with self.subTest(label=label):
                self.assertIn(label.lower(), schema.lower())
                self.assertIn(label.lower(), shared.lower())
        self.assertIn("openingHoursSpecification", schema)
        self.assertIn("Drop it", schema)
        self.assertIn("ClaimReview", schema)
        self.assertIn("Dataset", schema)

    def test_seo_sxo_plan_sitemap_programmatic_and_technical_rules(self):
        sxo = (SEO / "seo-sxo" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("not observed", sxo)
        self.assertNotIn("SXO Gap Score", sxo)

        plan = (SEO / "seo-plan" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("IMPLEMENTATION-ROADMAP.md", plan)
        self.assertNotIn("Estimate their domain authority", plan)

        sitemap = (SEO / "seo-sitemap" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("UTF-8", sitemap)
        self.assertIn("nested sitemap index", sitemap.lower())

        prog = (SEO / "seo-programmatic" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("robots.txt", prog)
        self.assertNotIn("Programmatic SEO Score", prog)

        tech = (SEO / "seo-technical" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("8.5.12", tech)
        self.assertIn("not scored", tech)
        self.assertFalse((SEO / "seo-technical" / "references" / "stack-cve-exposure.md").exists())


if __name__ == "__main__":
    unittest.main()
