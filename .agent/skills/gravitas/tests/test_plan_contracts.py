"""Rules that both plan executors, Gravitas and Subagent-Driven Development, must share."""

import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
EXECUTORS = (
    SKILLS / "gravitas/references/plan-execution.md",
    SKILLS / "AgentForge/subagent-driven-development/SKILL.md",
)


def four_stops(path):
    text = path.read_text(encoding="utf-8")
    match = re.search(r"Four things stop you, and only these:.*?stop and ask\.", text, re.S)
    return " ".join(match.group(0).split()) if match else None


class UnattendedRunTest(unittest.TestCase):
    def test_both_executors_rule_instead_of_stalling_and_name_the_same_stops(self):
        for path in EXECUTORS:
            with self.subTest(path=path.parent.name):
                self.assertIn("**Rulings, not stalls.**", path.read_text(encoding="utf-8"))
                self.assertIsNotNone(four_stops(path))
        self.assertEqual(*map(four_stops, EXECUTORS))


class MergedDispatchRuleTest(unittest.TestCase):
    def test_router_itself_holds_the_exclusive_git_resources_rule(self):
        router = (SKILLS / "AgentForge/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Treat the Git index, HEAD, and current branch ref as exclusive resources.", router)


if __name__ == "__main__":
    unittest.main()
