"""Checks that DemoForge and media-use instructions stay runnable as written."""
import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
DEMOFORGE = SKILLS / "DemoForge"
MEDIA_USE = SKILLS / "media-use"

# A bare `npx hyperframes` fetches whatever release npm serves today.
UNPINNED = re.compile(r"npx hyperframes(?![@\w-])")
# No DevForge or user project has a root `skills/<name>/scripts` folder.
ROOT_RELATIVE = re.compile(r"(?<![\w>./-])skills/[\w-]+/(?:audio/)?scripts/")


def matches(pattern, roots, suffixes):
    return [
        f"{path.relative_to(SKILLS).as_posix()}:{number}"
        for root in roots
        for path in sorted(root.rglob("*"))
        if path.suffix in suffixes and path != Path(__file__).resolve()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if pattern.search(line)
    ]


class DocumentationTests(unittest.TestCase):
    def test_demoforge_hyperframes_commands_are_pinned(self):
        self.assertEqual(matches(UNPINNED, [DEMOFORGE], {".md", ".py"}), [])

    def test_media_use_commands_never_fetch_an_unpinned_release(self):
        self.assertEqual(matches(UNPINNED, [MEDIA_USE], {".md"}), [])

    def test_translation_requests_reach_a_recipe(self):
        entry = (DEMOFORGE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("(../media-use/references/operations.md#translate)", entry)
        recipe = (MEDIA_USE / "references" / "operations.md").read_text(encoding="utf-8")
        self.assertRegex(recipe, r"(?m)^## Translate$")

    def test_speed_ramps_are_not_called_unsupported(self):
        # hyperframes 0.10.63 renders a `rate` automation lane.
        stale = re.compile(r"speed ramps[^|.]*(?:\|\s*)?[Nn]ot supported")
        self.assertEqual(matches(stale, [DEMOFORGE], {".md"}), [])

    def test_missing_upstream_files_appear_only_in_historical_references(self):
        missing = re.compile(
            r"(?:locate|bake-basemap|frame-packets)\.mjs|frame-worker\.md|cut-catalog\.md|analyze-beatgrid\.py")
        active = [
            hit for hit in matches(missing, [DEMOFORGE], {".md"})
            if "> Historical HyperFrames" not in (SKILLS / hit.rsplit(":", 1)[0]).read_text(encoding="utf-8")
        ]
        self.assertEqual(active, [])

    def test_frame_presets_exist_once_and_links_resolve(self):
        self.assertEqual(
            [p.relative_to(DEMOFORGE).as_posix() for p in DEMOFORGE.rglob("frame-presets")],
            ["references/hyperframes/hyperframes/assets/frame-presets"],
        )
        creative = DEMOFORGE / "references" / "hyperframes" / "hyperframes-creative"
        for doc in (creative / "SKILL.md", creative / "references" / "design-spec.md"):
            for link in re.findall(r"\]\(([^)#]*frame-presets[^)#]*)\)", doc.read_text(encoding="utf-8")):
                self.assertTrue((doc.parent / link).exists(), f"{doc.name}: {link}")

    def test_script_paths_use_a_placeholder(self):
        self.assertEqual(matches(ROOT_RELATIVE, [DEMOFORGE, MEDIA_USE], {".md"}), [])


if __name__ == "__main__":
    unittest.main()
