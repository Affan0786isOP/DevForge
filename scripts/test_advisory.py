import unittest
import devforge as d


class Advisory(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_constraints_are_not_work(self):
        plan = d.plan("Design a dashboard; do not animate icons", suggest=True)
        first, = plan["units"]
        self.assertEqual(first["status"], "candidates")
        self.assertNotIn("owner", first)
        self.assertEqual(plan["constraints"], ["do not animate icons"])
        negative = d.plan("Never use $agentforge; avoid changing docs", suggest=True)
        self.assertEqual(negative["status"], "constraint")
        self.assertFalse(negative.get("units"))
        self.assertEqual(negative["constraints"], ["never use $agentforge", "avoid changing docs"])
        self.assertIn("constraint", d.advisory("Create icons without motion"))

    def test_approval_and_explicit_only(self):
        self.assertEqual(d.advisory("$agentforge")["status"], "blocked")
        self.assertEqual(d.advisory("$review-animations")["status"], "explicit_only")
        self.assertEqual(d.advisory("never use $agentforge")["status"], "constraint")

    def test_review_only_and_exclusion_scope(self):
        for query in ("Only validate this rewrite against the original, do not change anything",
                      "Review my prose for AI tells without rewriting"):
            response = d.advisory(query)
            self.assertEqual(response["candidates"][0]["id"], "shir-validation")
            self.assertIn("constraint", response)
            self.assertNotIn("owner", response)

    def test_focused_retrieval_keeps_safety_and_skips_other_topics(self):
        target = "reverse-engineer-anything"
        answer = d.retrieve(target, "finish-the-task", 32768, {})
        self.assertEqual(answer["status"], "match")
        keys = {row["key"] for row in answer["content"]}
        self.assertIn("autoforge:universal-authority-and-safety-boundaries", keys)
        self.assertEqual({key.split(":")[1] for key in keys if key.startswith(target + ":")},
                         {"entry", "authorized-defensive-use", "connect-only-when-needed", "finish-the-task"})
        self.assertEqual({key.split(":")[1] for key in keys if key.startswith("reaforge:")},
                         {"entry", "scope", "native-capability-and-installation-boundary"})
        self.assertLess(answer["bytes"], d.retrieve(target, None, 32768, {})["bytes"])

    def test_exclusions_filter_exact_and_planned_work(self):
        self.assertEqual(d.advisory("Use AutoForge, but do not use AutoForge")["status"], "blocked")
        plan = d.plan("Fix the login bug; do not use AutoForge", suggest=True)
        self.assertNotIn("autoforge", [hit["id"] for hit in plan["units"][0].get("candidates", [])])
        mixed = d.plan("Do not touch the tests, fix the login bug", suggest=True)
        self.assertEqual(mixed["units"][0]["constraint"], "do not touch the tests")
        self.assertEqual(mixed["units"][0]["status"], "candidates")
        self.assertEqual(len(d.plan("Fix the login bug; no changes to tests and review the design",
                                    suggest=True)["units"]), 2)

    def test_blocked_units_cannot_satisfy_later_prerequisites(self):
        units = d.plan("Use rustforge; do not use rustforge; use 3jsforge", suggest=True)["units"]
        self.assertEqual([u["status"] for u in units], ["blocked", "match"])
        self.assertNotEqual(units[1].get("intake"), "reuse")
        self.assertEqual(units[1]["orientation"], "required")
        self.assertEqual(d.advisory("Use bug-hunt, but do not use bug-hunt")["status"], "blocked")
