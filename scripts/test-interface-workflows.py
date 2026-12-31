"""Smoke-test the optional interface workflows and their packaged references."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PIN = "672ae44ace6aaed65b86cbb1e2fd6fbea0e79578"
POLICY = b"`.agent/rules/frontend-design-defaults.md`"
WORKFLOWS = (
    ("UIForge", "prototype", "state-workbench.md", "explicit request",
     ("real component", "excluded from deployed builds", "not verified")),
    ("QualityForge", "code-review-workflow", "interface-diff-review.md",
     "change-scoped interface review",
     ("Unverified attribution", "Not verified", "read-only")),
    ("AnimForge", "review-animations", "frame-review.md", "suspected one-frame jump",
     ("both directions", "Web Animations API", "JavaScript-driven", "Never disable reduced motion")),
)


class InterfaceWorkflowsTest(unittest.TestCase):
    def test_composites_expose_the_new_specialist_modes(self):
        routes = (
            ("UIForge", "inspecting reachable states of an existing component",
             "prototype/SKILL.md"),
            ("QualityForge", "review interface changes introduced by a PR or diff",
             "code-review-workflow"),
        )
        for composite, request, specialist in routes:
            with self.subTest(composite=composite):
                source = ROOT / ".agent" / "skills" / composite / "SKILL.md"
                mirror = ROOT / "claude" / "skills" / composite.lower() / "SKILL.md"
                rows = source.read_text(encoding="utf-8").splitlines()
                self.assertTrue(any(request in row and specialist in row for row in rows))
                expected = (source.read_bytes().replace(b"](../AutoForge/", b"](../autoforge/")
                            .replace(b"](../UIForge/", b"](../uiforge/"))
                if composite == "UIForge":
                    expected = expected.replace(POLICY, b"[frontend-design-defaults.md](references/frontend-design-defaults.md)")
                self.assertEqual(expected, mirror.read_bytes())

    def test_packaged_workflow_references(self):
        for composite, specialist, filename, gate, invariants in WORKFLOWS:
            src = ROOT / ".agent" / "skills" / composite / specialist
            mirror = ROOT / "claude" / "skills" / composite.lower() / specialist
            reference = "references/" + filename
            license_path = "references/jakub-krehel-MIT.txt"
            with self.subTest(specialist=specialist):
                routing = (src / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(gate, routing)
                self.assertIn(f"]({reference})", routing)
                guide = (src / reference).read_text(encoding="utf-8")
                for invariant in invariants:
                    self.assertIn(invariant, guide)
                self.assertIn(PIN, guide)
                for local_link in re.findall(r"\]\(([^):/#]+\.txt)\)", guide):
                    self.assertTrue((src / "references" / local_link).is_file())
                self.assertIn("](jakub-krehel-MIT.txt)", guide)
                notice = (src / license_path).read_text(encoding="utf-8")
                self.assertIn("Copyright (c) 2026 Jakub Krehel", notice)
                self.assertIn("OUT OF OR IN CONNECTION WITH", notice)
                for path in ("SKILL.md", reference, license_path):
                    expected = (src / path).read_bytes()
                    if composite == "UIForge" and path == "SKILL.md":
                        expected = expected.replace(POLICY, b"[frontend-design-defaults.md](../references/frontend-design-defaults.md)")
                    self.assertEqual(expected, (mirror / path).read_bytes(), path)


if __name__ == "__main__":
    unittest.main()
