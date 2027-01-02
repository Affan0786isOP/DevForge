"""What validate.py promises: a Node-free --core, a size warning, and failures that are not lost."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

import validate


class Validate(unittest.TestCase):
    def test_core_runs_python_only(self):
        serial, suites = validate.build_checks(core=True)
        self.assertEqual({cmd[0] for _, cmd in serial + suites}, {sys.executable})
        self.assertIn("node", {cmd[0] for _, cmd in validate.build_checks(core=False)[1]})

    def test_size_is_measured_with_lf_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in (("at-limit", b"a\r\n" * 10_000), ("over", b"a" * 20_001)):
                (Path(tmp) / name).mkdir()
                (Path(tmp) / name / "SKILL.md").write_bytes(text)
            self.assertEqual([(path.parent.name, size) for path, size in validate.oversized_skills(Path(tmp))],
                             [("over", 20_001)])

    def test_parallel_output_stays_separate_and_failures_are_returned(self):
        script = ("import sys,time; print(sys.argv[1], flush=True); time.sleep(float(sys.argv[2])); "
                  "print(sys.argv[1]); sys.exit(int(sys.argv[3]))")
        checks = [(validate.ROOT, [sys.executable, "-c", script, name, delay, code])
                  for name, delay, code in (("first", "0.5", "0"), ("second", "0", "3"))]
        output = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with contextlib.redirect_stdout(output):
            failures = validate.run_checks(checks, jobs=2)
            output.flush()
        lines = [line for line in output.buffer.getvalue().decode().splitlines() if not line.startswith("+")]
        self.assertEqual(lines, ["first", "first", "second", "second"])
        self.assertEqual(len(failures), 1)
        self.assertIn("exit status 3", failures[0])


if __name__ == "__main__":
    unittest.main()
