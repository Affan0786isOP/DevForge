"""Offline repository checks. Optional host integrations have separate jobs."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agent/skills"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", action="store_true", help="Run only distribution and routing checks")
    parser.add_argument("--componentforge", type=Path, help="Trusted ComponentForge checkout")
    args = parser.parse_args()
    checks = []
    py = sys.executable
    for script in ("check_inventory", "build_routing", "sync-claude-skills", "check_package", "test-interface-workflows"):
        checks.append((ROOT, [py, f"scripts/{script}.py"]))
    checks.append((ROOT, [py, "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py"]))
    checks.append((ROOT, ["node", "--test", str(SKILLS / "REAForge/reanimate/scripts/runtime.test.mjs")]))
    if not args.core:
        for folder in ("AutoForge/tests", "CreativeForge/tests", "RankForge/tests", "VoiceForge/tests",
                       "UIForge/color-expert/tests", "RobloxForge/scripts"):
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
    if args.componentforge:
        checks.append((ROOT, ["node", "scripts/test-componentforge-routing.mjs", str(args.componentforge.resolve())]))
    failures = []
    for cwd, cmd in checks:
        print("+", cwd.relative_to(ROOT), *cmd, flush=True)
        try:
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", DO_NOT_TRACK="1")
            with tempfile.TemporaryDirectory() as home:
                if cwd == SKILLS / "media-use":
                    # Provider tests must not share the developer's real cache or credentials.
                    env.update(HOME=home, USERPROFILE=home, XDG_CONFIG_HOME=home)
                    for name in ("HEYGEN_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
                        env.pop(name, None)
                subprocess.run(cmd, cwd=cwd, check=True, timeout=600, env=env)
        except (OSError, subprocess.SubprocessError) as exc:
            failures.append(str(exc))
            if "scripts/sync-claude-skills.py" in cmd:
                break
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Passed {len(checks)} commands")


if __name__ == "__main__":
    main()
