import unittest
import devforge as d


class Advisory(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_constraints_are_not_work(self):
        plan = d.plan("Design a dashboard; do not animate icons", suggest=True)
        first, second = plan["units"]
        self.assertEqual(first["status"], "candidates")
        self.assertNotIn("owner", first)
        self.assertEqual(second["status"], "constraint")
        self.assertNotIn("owner", second)
        self.assertIn("constraint", d.advisory("Create icons without motion"))

    def test_approval_and_explicit_only(self):
        self.assertEqual(d.advisory("$agentforge")["status"], "blocked")
        self.assertEqual(d.advisory("$review-animations")["status"], "explicit_only")
        self.assertEqual(d.advisory("never use $agentforge")["status"], "constraint")
