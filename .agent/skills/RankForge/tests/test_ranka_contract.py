import re
import unittest
from pathlib import Path

SEO = Path(__file__).resolve().parents[1]
FOLDERS = (
    "references", "seo-agentic", "seo-audit", "seo-backlinks", "seo-cluster",
    "seo-competitor-pages", "seo-content", "seo-content-brief",
    "seo-dataforseo", "seo-drift", "seo-flow", "seo-geo",
)
# Runtime features DevForge does not ship, repo-only paths, and an unsupported ratio.
BANNED = re.compile(
    r"--head-only|--limit\b|freshness\.stale|CLAUDE_SEO|plugin root|"
    r"registerTool_call_sites|Tool check id|CHECKED_ON|\.agent/skills|3×|3x more"
)


class RankForgeTextContractTest(unittest.TestCase):
    def test_no_unshipped_runtime_references(self):
        files = [SEO / "SKILL.md"]
        for folder in FOLDERS:
            files += [p for p in (SEO / folder).rglob("*") if p.suffix in {".md", ".py"}]
        hits = [
            f"{path.relative_to(SEO).as_posix()}:{number}: {match.group(0)}"
            for path in files
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
            if (match := BANNED.search(line))
        ]
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
