#!/usr/bin/env python3
"""Exercise the pinned runtime on isolated, synthetic upstream fixtures.

This checks tool integration, not agent behavior or a release speedup.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def run(command, cwd, *, success=True, env=None):
    result = subprocess.run(
        [str(part) for part in command],
        cwd=cwd,
        env=env,
        capture_output=True,
        timeout=600,
    )
    if (result.returncode == 0) != success:
        raise AssertionError(
            f"Unexpected exit {result.returncode}: {command!r}\n"
            + result.stderr.decode("utf-8", errors="replace")
        )
    return result.stdout


def exercise(binary, source, command, original_file):
    with tempfile.TemporaryDirectory(prefix="rustforge-fast-") as folder:
        project = Path(folder) / "fixture"
        shutil.copytree(source, project, ignore=shutil.ignore_patterns(".fast", "__pycache__"))
        original = project / original_file
        before = original.read_bytes()
        env = dict(os.environ, PYTHONUTF8="1")
        env.pop("FAST_ANYTHING_DISABLE", None)

        def cli(*args, success=True):
            return run([binary, *args], project, success=success, env=env)

        def app(disabled=False):
            app_env = dict(env)
            if disabled:
                app_env["FAST_ANYTHING_DISABLE"] = "1"
            return run(command, project, env=app_env)

        def native_binding(disabled=False):
            probe_env = dict(env)
            if disabled:
                probe_env["FAST_ANYTHING_DISABLE"] = "1"
            if original_file.endswith(".py"):
                probe = ["python", "-c", "import inspect, fuzzy; print(int(inspect.isbuiltin(fuzzy.find_duplicates)))"]
            else:
                probe = ["node", "--input-type=module", "-e",
                         "import { findDuplicates } from './fuzzy.ts'; "
                         "console.log(Number(Function.prototype.toString.call(findDuplicates).includes('[native code]')))"]
            return run(probe, project, env=probe_env).strip() == b"1"

        baseline = app()
        assert not native_binding(), "Expected original function before enable"
        cli("scan", "--explain", "--", *command)
        scan = json.loads(cli("--json", "scan", "--", *command))
        candidates = [h for h in scan["hotspots"] if h["worth_porting"]]
        assert candidates, "No eligible hotspot in synthetic fixture"
        candidate = candidates[0]
        expected_function = "find_duplicates" if original_file.endswith(".py") else "findDuplicates"
        assert candidate["id"].endswith("." + expected_function), candidate["id"]
        port_id = candidate["id"]
        port = json.loads(cli("--json", "port", port_id))
        editable = Path(port["lib_rs"])
        if not editable.is_absolute():
            editable = project / editable
        assert editable.resolve().is_relative_to(project.resolve())
        assert editable.is_file()
        cli("enable", port_id, success=False)
        assert original.read_bytes() == before

        reference = (project / "reference" / "lib.rs").read_text(encoding="utf-8")
        # Make a compiling but incorrect port from the pinned reference.
        wrong, replacements = re.subn(
            r"(?m)^    Ok\(found\.into_iter\(\).*\)$",
            "    Ok(Vec::new())",
            reference,
        )
        assert replacements == 1, "Reference port changed; re-audit the fixture"
        editable.write_text(wrong, encoding="utf-8")
        failed = json.loads(cli("--json", "verify", port_id, success=False))
        assert failed["built"] and not failed["ok"], "Expected a replay mismatch, not a build failure"
        cli("enable", port_id, success=False)
        assert original.read_bytes() == before

        editable.write_text(reference, encoding="utf-8")
        verified = json.loads(cli("--json", "verify", port_id))
        assert verified["ok"] and verified["total"] > 0

        # An original-source change must invalidate enable.
        # Change a recorded function body without changing its actual behavior.
        # A marker appended outside the function might not invalidate its source hash.
        if original_file.endswith(".py"):
            stale = before.replace(b"max_distance", b"max_distance_stale")
        else:
            stale = before.replace(b"maxDistance", b"maxDistanceStale")
        assert stale != before, "Fixture's function parameters changed; re-audit"
        original.write_bytes(stale)
        try:
            cli("enable", port_id, success=False)
        finally:
            original.write_bytes(before)

        # Explicitly refresh verification after restoring the original.
        assert json.loads(cli("--json", "verify", port_id))["ok"]
        cli("enable", port_id)
        try:
            assert native_binding(), "Enabled function silently fell back to original"
            assert not native_binding(disabled=True), "Per-run fallback did not restore original function"
            assert app() == baseline
            assert app(disabled=True) == baseline
            checked = json.loads(cli("--json", "check", "--runs", "3", "--max-slowdown", "3"))
            assert checked["ok"] and checked["verdict"] in {"pass", "inconclusive"}
            assert len(checked["bench"]["wall_samples"]) == 3
            assert not checked["bench"].get("output_diff"), "Deterministic fixture output changed"
            cli("report")
            assert (project / ".fast" / "report.md").is_file()
            print(f"{source.name}: replay and rollback fixture, check={checked['verdict']}")
        finally:
            cli("disable", port_id)
        assert original.read_bytes() == before
        assert not native_binding(), "Disable did not restore original function"
        assert app() == baseline


def main():
    upstream = Path(sys.argv[1]).resolve()
    binary = upstream / "target" / "release" / ("fast-anything.exe" if os.name == "nt" else "fast-anything")
    assert binary.is_file()
    exercise(binary, upstream / "examples" / "fuzzy-dedupe", ["python", "app.py"], "fuzzy.py")
    exercise(binary, upstream / "examples" / "fuzzy-dedupe-ts", ["node", "app.ts"], "fuzzy.ts")


if __name__ == "__main__":
    main()
