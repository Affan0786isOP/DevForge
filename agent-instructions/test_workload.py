import unittest
from unittest.mock import patch

import benchmark
import workload


class WorkloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.encoding = workload.tokenizer()

    def test_matched_attempts_and_verified_tasks(self):
        full = workload.replay(self.encoding, focused=False)
        focused = workload.replay(self.encoding, focused=True)
        self.assertEqual(full, workload.replay(self.encoding, focused=False))
        self.assertEqual(focused, workload.replay(self.encoding, focused=True))
        result = benchmark.compare(full, focused)
        self.assertEqual(result["matched_tasks"], 4)
        for arm in ("baseline", "candidate"):
            self.assertEqual(result[arm]["attempts_by_role"], {"parent": 8, "worker": 5})
            self.assertEqual(result[arm]["failed_attempts"], 1)
            self.assertEqual(result[arm]["verified_successful_tasks"], 4)
        self.assertGreater(result["token_savings_percent_per_verified_successful_task"], 0)
        for task in full:
            for old, new in zip(full[task], focused[task], strict=True):
                self.assertEqual(
                    {key: value for key, value in old.items() if key != "input_tokens"},
                    {key: value for key, value in new.items() if key != "input_tokens"},
                )
                self.assertLess(new["input_tokens"], old["input_tokens"])

    def test_selector_regression_fails_verified_comparison(self):
        task = "Long test output"
        parent, worker, final = workload.STEPS[task]
        regressed = (worker[0], worker[1], "failure", worker[3])
        with patch.dict(workload.STEPS, {task: (parent, regressed, final)}):
            full = workload.replay(self.encoding, focused=False)
            focused = workload.replay(self.encoding, focused=True)
            result = benchmark.compare(full, focused)
            self.assertTrue(full[task][-1]["verified"])
            self.assertFalse(focused[task][-1]["verified"])
            self.assertIsNone(result["token_savings_percent_per_verified_successful_task"])
            with self.assertRaisesRegex(ValueError, "focused evidence preservation failed"):
                workload.report(self.encoding, 1)

    def test_evidence_requires_exact_ordered_records(self):
        self.assertTrue(workload.preserves("Request\nfirst\nextra\nsecond", ("first", "second")))
        self.assertFalse(workload.preserves("first\nsecond", ("first", "second")))
        self.assertFalse(workload.preserves("Request\nsecond\nfirst", ("first", "second")))
        self.assertFalse(workload.preserves("Request\nfirst\nsecond altered", ("first", "second")))


if __name__ == "__main__":
    unittest.main()
