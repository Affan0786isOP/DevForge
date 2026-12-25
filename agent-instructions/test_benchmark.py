import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("benchmark.py")


def attempt(task, attempt_id, **overrides):
    return {
        "task_id": task,
        "attempt_id": attempt_id,
        "role": "parent",
        "provider": "first",
        "status": "success",
        "input_tokens": 100,
        "output_tokens": 50,
        **overrides,
    }


def final(task="t1", **overrides):
    return attempt(
        task,
        task,
        **{
            "task_attempt_ids": [task],
            "verified": True,
            "quality": 0.9,
            **overrides,
        },
    )


class BenchmarkTests(unittest.TestCase):
    def run_benchmark(self, baseline, candidate):
        with tempfile.TemporaryDirectory() as folder:
            paths = [
                Path(folder) / name for name in ("baseline.jsonl", "candidate.jsonl")
            ]
            for path, rows in zip(paths, (baseline, candidate)):
                path.write_text(
                    "\n".join(json.dumps(row) for row in rows), encoding="utf-8"
                )
            return subprocess.run(
                [sys.executable, str(SCRIPT), *map(str, paths)],
                capture_output=True,
                text=True,
                check=False,
            )

    def report(self, baseline, candidate):
        result = self.run_benchmark(baseline, candidate)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_usage_includes_retry_worker_and_unverified_task(self):
        baseline = [
            final(
                task_attempt_ids=["t1", "retry", "worker"],
                cached_input_tokens=40,
                reasoning_tokens=30,
                duration_ms=10,
                tool_calls=1,
            ),
            attempt("t1", "retry", status="failure", duration_ms=20, tool_calls=0),
            attempt(
                "t1",
                "worker",
                provider="second",
                role="worker",
                duration_ms=30,
                tool_calls=2,
            ),
            final(
                "t2",
                status="failure",
                verified=False,
                quality=None,
                duration_ms=40,
                tool_calls=0,
            ),
        ]
        report = self.report(
            baseline,
            [final(), final("t2", status="failure", verified=False, quality=None)],
        )
        arm = report["baseline"]
        self.assertEqual(arm["attempts_by_role"], {"parent": 3, "worker": 1})
        self.assertEqual(arm["failed_attempts"], 2)
        self.assertEqual(arm["verified_successful_tasks"], 1)
        self.assertEqual(arm["total_tokens"], 600)
        self.assertEqual(arm["tokens_per_verified_successful_task"], 600)
        self.assertEqual(arm["providers"]["first"]["total_tokens"], 450)
        self.assertEqual(arm["providers"]["second"]["total_tokens"], 150)
        self.assertEqual(arm["duration_ms"], 100)
        self.assertEqual(arm["tool_calls"], 3)
        self.assertIsNone(arm["cached_input_tokens"])
        self.assertEqual(
            report["token_savings_percent_per_verified_successful_task"], 50
        )

    def test_normalized_subsets_are_reported_without_double_counting(self):
        row = final(cached_input_tokens=35, reasoning_tokens=28)
        report = self.report([row], [row])
        arm = report["baseline"]
        self.assertEqual(arm["cached_input_tokens"], 35)
        self.assertEqual(arm["reasoning_tokens"], 28)
        self.assertEqual(arm["total_tokens"], 150)
        self.assertIsNone(arm["tool_calls"])
        self.assertEqual(
            report["token_savings_percent_per_verified_successful_task"], 0
        )

    def test_missing_token_measurement_on_worker_failure_blocks_savings(self):
        candidate = [
            final(task_attempt_ids=["t1", "worker"], input_tokens=1, output_tokens=0),
            attempt(
                "t1",
                "worker",
                role="worker",
                provider="second",
                status="failure",
                input_tokens=None,
            ),
        ]
        report = self.report([final()], candidate)
        self.assertIsNone(report["token_savings_percent_per_verified_successful_task"])
        self.assertIsNone(report["candidate"]["providers"]["second"]["total_tokens"])
        self.assertEqual(report["candidate"]["missing_measurements"]["input_tokens"], 1)
        self.assertIn(
            "candidate has missing inclusive token counts",
            report["savings_blocked_reasons"],
        )

    def test_missing_attempt_blocks_savings(self):
        report = self.report([final()], [final(task_attempt_ids=["t1", "missing"])])
        self.assertIsNone(report["token_savings_percent_per_verified_successful_task"])
        self.assertIsNone(report["candidate"]["verified_successful_tasks"])
        self.assertIn("t1", report["candidate"]["task_issues"])

    def test_mismatched_tasks_block_savings(self):
        report = self.report(
            [final(), final("baseline-only")], [final(), final("candidate-only")]
        )
        self.assertIsNone(report["token_savings_percent_per_verified_successful_task"])
        self.assertEqual(report["matched_tasks"], 1)
        self.assertEqual(report["baseline_only_tasks"], ["baseline-only"])
        self.assertEqual(report["candidate_only_tasks"], ["candidate-only"])

    def test_verification_regression_blocks_savings_at_equal_success_rate(self):
        before = [final(), final("t2", verified=False)]
        after = [final(verified=False), final("t2")]
        report = self.report(before, after)
        self.assertIsNone(report["token_savings_percent_per_verified_successful_task"])
        self.assertIn("t1: verification regressed", report["savings_blocked_reasons"])

    def test_quality_regression_blocks_savings_even_when_other_task_improves(self):
        before = [final(), final("t2", quality=0.5)]
        after = [final(quality=0.8), final("t2", quality=1)]
        report = self.report(before, after)
        self.assertIsNone(report["token_savings_percent_per_verified_successful_task"])
        self.assertIn("t1: quality regressed", report["savings_blocked_reasons"])

    def test_missing_verification_or_quality_blocks_savings(self):
        for row in (final(verified=None), final(quality=None)):
            with self.subTest(row=row):
                report = self.report([final()], [row])
                self.assertIsNone(
                    report["token_savings_percent_per_verified_successful_task"]
                )
                self.assertTrue(report["savings_blocked_reasons"])

    def test_rejects_duplicate_attempt_ids_across_tasks_and_invalid_counts(self):
        for rows, message in (
            ([final(), attempt("t2", "t1")], "duplicate attempt_id"),
            ([final(reasoning_tokens=51)], "reasoning_tokens exceeds output_tokens"),
            ([final(input_tokens=True)], "input_tokens must be a nonnegative integer"),
        ):
            with self.subTest(message=message):
                result = self.run_benchmark(rows, [final()])
                self.assertEqual(result.returncode, 2)
                self.assertIn("baseline.jsonl:", result.stderr)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
