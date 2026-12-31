"""Routing and selective loading checks for AnimForge."""
import re
import unittest

import devforge as d


class MotionRoutes(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_technical_intent(self):
        for prompt, expected in [
            ("Build a GSAP timeline", "animforge"),
            ("Pin with ScrollTrigger", "scroll-animations"),
            ("Use React ViewTransition", "animforge"),
            ("Use MotionScore", "animforge"),
            ("Implement a swipe-to-dismiss sheet in Expo", "animforge"),
            ("Use Transitions.dev", "animforge"),
            ("GSAP timeline for a product video", "demoforge"),
            ("Build a Three.js scene with GSAP", "3jsforge"),
        ]:
            with self.subTest(prompt=prompt):
                self.assertEqual(d.advisory(prompt)["candidates"][0]["id"], expected)

    def test_review_requires_invocation(self):
        self.assertNotIn("review-animations", [c["id"] for c in
                         d.advisory("Review this animation PR")["candidates"]])
        self.assertEqual(d.route("Use $review-animations")["specialist"], "review-animations")

    def test_reachable_references(self):
        root = d.ROOT / ".agent/skills/AnimForge"
        self.assertEqual(len(list(root.glob("*/SKILL.md"))), 9)
        pending = [root / "SKILL.md"]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            for link in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", path.read_text(encoding="utf8")):
                target = (path.parent / link).resolve()
                if "://" not in link and target.is_relative_to(root):
                    self.assertTrue(target.is_file(), (path, link))
                    pending.append(target)
        for folder in ("gsap", "motion", "view-transitions"):
            files = list((root / "animation-engineering/references" / folder).glob("*.md"))
            self.assertTrue(files)
            self.assertFalse(set(files) - seen)
        for name in ("choreography", "gestures", "gsap-scrolltrigger", "interruption-testing", "external-providers"):
            self.assertIn(name + ".md", {p.name for p in seen})
