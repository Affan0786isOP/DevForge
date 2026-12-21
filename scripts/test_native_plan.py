import unittest
import devforge as d
from unittest.mock import patch


class Plan(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_examples(self):
        for q, name in [
            ("Fix mobile overscroll in TALLY", "mobile-native"),
            ("Compare dark palette contrast", "color-expert"),
            ("Audit technical SEO", "seo-technical"),
            ("Review this pull request", "code-review-workflow"),
            ("Rewrite this introduction", "blader-rewrite"),
            ("Create a native Three.js shader", "3jsforge-shaders"),
        ]:
            r = d.route(q)
            self.assertEqual(r.get("specialist"), name, q)
        self.assertEqual(
            d.route("Diagnose this prior agent transcript")["status"], "unavailable"
        )
        self.assertEqual(d.route("Review a motion diff")["owner"], "animforge")
        self.assertNotIn("orientation", d.route("Audit technical SEO"))

    def test_handoff(self):
        r = d.plan("Add an animated analytics line chart and add a button")
        self.assertEqual(sum("handoffs" in u for u in r["units"]), 1)
        self.assertEqual(sum(u.get("orientation") == "required" for u in r["units"]), 1)
        self.assertNotIn("handoffs", d.route("Rewrite the button copy"))
        self.assertEqual(
            [
                u["owner"]
                for u in d.plan("Build a dashboard and audit the copy")["units"]
            ],
            ["uiforge", "voiceforge"],
        )

    def test_get(self):
        r = d.retrieve("color-expert", "contrast", 1, {})
        self.assertGreater(r["overrun"], 0)
        self.assertTrue(
            any("Contrast or colour audit" in x["text"] for x in r["content"])
        )
        self.assertFalse(
            d.retrieve("color-expert", "contrast", 1, r["state"])["content"]
        )
        self.assertEqual(
            d.retrieve("color-expert", "unknown", 10, {})["status"], "unavailable"
        )
        with self.assertRaises(ValueError):
            d.route("mobile", {"revision": "old"})
        with patch.object(d, "sha", return_value="changed"):
            with self.assertRaises(ValueError):
                d.route("mobile")
