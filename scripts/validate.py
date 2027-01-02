"""Offline repository checks. Optional host integrations have separate jobs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agent/skills"
# Claude Code keeps only the start of a large skill after compaction. A warning, not a failure, for now.
SKILL_SIZE_LIMIT = 20_000


def oversized_skills(skills=SKILLS):
    for path in sorted(skills.rglob("SKILL.md")):
        size = len(path.read_bytes().replace(b"\r\n", b"\n"))
        if size > SKILL_SIZE_LIMIT and "node_modules" not in path.parts:
            yield path, size


def build_checks(core):
    """Return (checks that must run in order, independent suites)."""
    py = sys.executable
    serial = [(ROOT, [py, f"scripts/{script}.py"]) for script in
              ("check_inventory", "build_routing", "sync-claude-skills", "check_package", "test-interface-workflows")]
    checks = [(ROOT, [py, "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py"])]
    if not core:
        checks.append((ROOT, ["node", "--test", str(SKILLS / "REAForge/reanimate/scripts/runtime.test.mjs")]))
        for folder in ("AutoForge/tests", "CreativeForge/tests", "RankForge/tests", "VoiceForge/tests",
                       "UIForge/color-expert/tests", "RobloxForge/scripts", "gravitas/tests"):
            checks.append((ROOT, [py, "-m", "unittest", "discover", "-s", str(SKILLS / folder)]))
        for script in ("test_search_performance.py", "validate_data.py"):
            checks.append((SKILLS / "UIForge/ui-ux-pro-max/scripts", [py, script]))
        checks.append((SKILLS / "DemoForge/scripts", [py, "-m", "unittest", "test_validate_run", "test_render_helpers"]))
        security = SKILLS / "QualityForge/security-audit"
        checks.append((security, ["node", "--test", *sorted(p.name for p in security.glob("*.test.cjs"))]))
        # Pass explicit paths so discovery is identical under PowerShell and POSIX.
        for package in ("media-use", "DemoForge/references/hyperframes", "UIForge/visual-redesign"):
            folder = SKILLS / package
            suites = sorted(str(path.relative_to(folder)) for path in folder.rglob("*.test.mjs")
                            if "node_modules" not in path.parts)
            if not suites:
                raise SystemExit(f"No Node suites found under {package}")
            checks.append((folder, ["node", "--test", "--test-concurrency=2", *suites]))
    return serial, checks


def run_check(check):
    cwd, cmd = check
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", DO_NOT_TRACK="1")
    # A file, not a pipe: a grandchild left behind by a timeout cannot hold it open and hang the run.
    with tempfile.TemporaryDirectory() as home, tempfile.TemporaryFile() as output:
        if cwd == SKILLS / "media-use":
            # Provider tests must not share the developer's real cache or credentials.
            env.update(HOME=home, USERPROFILE=home, XDG_CONFIG_HOME=home)
            for name in ("HEYGEN_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
                env.pop(name, None)
        failure = None
        try:
            subprocess.run(cmd, cwd=cwd, check=True, timeout=600, env=env, stdout=output, stderr=subprocess.STDOUT)
        except (OSError, subprocess.SubprocessError) as exc:
            failure = str(exc)
        output.seek(0)
        return check, output.read(), failure


def run_checks(checks, jobs=1):
    """Run the checks, print each one's output as one block in list order, and return the failures."""
    failures = []
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for (cwd, cmd), output, failure in pool.map(run_check, checks):
            print("+", cwd.relative_to(ROOT), *cmd, flush=True)
            sys.stdout.buffer.write(output)
            sys.stdout.flush()
            if failure:
                failures.append(failure)
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", action="store_true",
                        help="Run only the Python checks in scripts/ (inventory, routing, packaging, repository "
                             "tests); no Node or vendored skill suites")
    args = parser.parse_args()
    for path, size in oversized_skills():
        print(f"::warning file={path.relative_to(ROOT).as_posix()}::SKILL.md is {size} bytes, "
              f"over {SKILL_SIZE_LIMIT}. Move detail into references/.", flush=True)
    serial, suites = build_checks(args.core)
    failures = []
    for check in serial:
        failures += run_checks([check])
        # Everything later reads the package this step writes.
        if failures and "scripts/sync-claude-skills.py" in check[1]:
            raise SystemExit("\n".join(failures))
    failures += run_checks(suites, jobs=min(4, os.cpu_count() or 1))
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Passed {len(serial) + len(suites)} commands")


if __name__ == "__main__":
    main()
