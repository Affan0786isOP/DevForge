#!/usr/bin/env python3
"""Gravitas verification runner.

Runs the project's own checks: declared package scripts, configured linters
and type checkers, and the test runner of each detected ecosystem.
Exit codes: 0 PASS, 1 FAIL, 2 UNVERIFIED (a required check did not run).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ALIASES = {"ts": "typescript", "js": "typescript", "javascript": "typescript",
           "py": "python", "rs": "rust", "kt": "kotlin"}
EXCLUDE_DIRS = {".git", ".gradle", "build", "node_modules", "target", ".venv", "venv"}

# Compiles in memory, so checking syntax leaves no bytecode in the project.
SYNTAX_CHECK = """
import os, sys, tokenize
bad = 0
for folder, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if d not in {".git", ".venv", "venv", "node_modules", "build", "dist"}]
    for name in files:
        if name.endswith(".py"):
            path = os.path.join(folder, name)
            try:
                with tokenize.open(path) as source:
                    compile(source.read(), path, "exec")
            except (SyntaxError, UnicodeError, ValueError) as error:
                print(f"{path}: {error}")
                bad = 1
sys.exit(bad)
"""


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _package_scripts(root: Path) -> dict:
    try:
        package = json.loads(_read_text(root / "package.json"))
    except json.JSONDecodeError:
        return {}
    scripts = package.get("scripts") if isinstance(package, dict) else None
    return {k: v for k, v in scripts.items() if isinstance(v, str)} if isinstance(scripts, dict) else {}


def _uses_flutter(root: Path) -> bool:
    """True when pubspec.yaml declares the Flutter SDK."""
    text = _read_text(root / "pubspec.yaml")
    return bool(re.search(r"sdk:\s*flutter\b", text) or re.search(r"(?m)^\s*flutter:\s*$", text))


def _has_kotlin_sources(root: Path) -> bool:
    return any(not EXCLUDE_DIRS & set(path.relative_to(root).parts)
               for pattern in ("*.kt", "*.kts") for path in root.rglob(pattern))


def _is_android_project(root: Path) -> bool:
    if (root / "AndroidManifest.xml").exists() or (root / "src/main/AndroidManifest.xml").exists():
        return True
    return any("com.android" in _read_text(root / name) for name in ("build.gradle", "build.gradle.kts"))


def detect_languages(root: Path) -> list[str]:
    """Every ecosystem present at the project root."""
    def has(*names):
        return any((root / name).exists() for name in names)

    def glob(*patterns):
        return any(any(root.glob(pattern)) for pattern in patterns)

    found = []
    if has("package.json", "tsconfig.json"):
        found.append("typescript")
    if (has("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt", "pytest.ini", "tox.ini")
            or glob("test_*.py", "tests/test_*.py")):
        found.append("python")
    if has("Cargo.toml"):
        found.append("rust")
    if has("go.mod"):
        found.append("go")
    # Gradle Kotlin DSL, or Gradle/Maven with Kotlin sources, is Kotlin.
    if has("build.gradle.kts", "settings.gradle.kts"):
        found.append("kotlin")
    elif has("pom.xml", "build.gradle"):
        found.append("kotlin" if _has_kotlin_sources(root) else "java")
    if has("Package.swift") or glob("*.xcodeproj", "*.xcworkspace"):
        found.append("swift")
    if has("pubspec.yaml"):
        found.append("flutter" if _uses_flutter(root) else "dart")
    if glob("*.sln", "*.csproj"):
        found.append("csharp")
    if has("Gemfile"):
        found.append("ruby")
    if has("composer.json"):
        found.append("php")
    return found


def _discover_xcode_scheme(root: Path) -> str | None:
    """A test-sounding scheme from `xcodebuild -list -json`; names are never guessed."""
    if not shutil.which("xcodebuild"):
        return None
    try:
        result = subprocess.run(["xcodebuild", "-list", "-json"], cwd=root,
                                capture_output=True, text=True, timeout=60)
        data = json.loads(result.stdout) if result.returncode == 0 else {}
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return None
    schemes = [s for section in ("project", "workspace") for s in data.get(section, {}).get("schemes", []) or []]
    return next((s for s in schemes if "test" in s.lower()), schemes[0] if schemes else None)


def _node_checks(root: Path) -> list:
    scripts = _package_scripts(root)
    local = root / "node_modules" / ".bin"

    def tool(name):
        return shutil.which(name, path=str(local)) or name

    checks = []
    if (root / "tsconfig.json").exists():
        checks.append(("typecheck", [tool("tsc"), "--noEmit"]))
    if "lint" in scripts:
        checks.append(("lint", ["npm", "run", "lint"]))
    elif any(root.glob(".eslintrc*")) or any(root.glob("eslint.config.*")):
        checks.append(("lint", [tool("eslint"), ".", "--max-warnings", "0"]))
    if "test" in scripts:
        checks.append(("test", ["npm", "test"]))
    elif shutil.which("vitest", path=str(local)):
        checks.append(("test", [tool("vitest"), "run"]))
    elif shutil.which("jest", path=str(local)):
        checks.append(("test", [tool("jest")]))
    if "build" in scripts:
        checks.append(("build", ["npm", "run", "build"]))
    return checks


def _python_checks(root: Path) -> list:
    python = next((str(path) for name in (".venv", "venv")
                   for path in (root / name / "bin/python", root / name / "Scripts/python.exe")
                   if path.is_file()), sys.executable)

    def importable(module):
        return subprocess.run([python, "-c", f"import {module}"], capture_output=True).returncode == 0

    def module_or_tool(module):
        return [python, "-m", module] if importable(module) else [module]

    config = _read_text(root / "pyproject.toml") + _read_text(root / "setup.cfg") + _read_text(root / "tox.ini")
    checks = [("syntax", [python, "-c", SYNTAX_CHECK])]
    # Linters and type checkers run only when the project configures them.
    if (root / "mypy.ini").exists() or re.search(r"(?m)^\[(tool\.)?mypy\b", config):
        checks.append(("typecheck", module_or_tool("mypy") + ["."]))
    if any((root / name).exists() for name in ("ruff.toml", ".ruff.toml")) or "[tool.ruff" in config:
        checks.append(("lint", module_or_tool("ruff") + ["check", "."]))
    elif (root / ".flake8").exists() or "[flake8]" in config:
        checks.append(("lint", module_or_tool("flake8") + ["."]))
    if importable("pytest"):
        checks.append(("test", [python, "-m", "pytest", "-q"]))
    elif shutil.which("pytest"):
        checks.append(("test", ["pytest", "-q"]))
    else:
        start = ["-s", "tests"] if (root / "tests").is_dir() else []
        checks.append(("test", [python, "-m", "unittest", "discover", *start, "-v"]))
    return checks


def _kotlin_checks(root: Path) -> list:
    windows = os.name == "nt"
    wrapper = root / ("gradlew.bat" if windows else "gradlew")
    gradle = str(wrapper.resolve()) if wrapper.exists() else "gradle" if shutil.which("gradle") else None
    build = _read_text(root / "build.gradle") + _read_text(root / "build.gradle.kts")
    checks = []
    if gradle and "detekt" in build:
        checks.append(("lint", [gradle, "detekt"]))
    elif gradle and "ktlint" in build:
        checks.append(("lint", [gradle, "ktlintCheck"]))
    elif shutil.which("ktlint"):
        checks.append(("lint", ["ktlint"]))
    if (root / "pom.xml").exists() and not wrapper.exists():
        maven = root / ("mvnw.cmd" if windows else "mvnw")
        checks.append(("test", [str(maven.resolve()) if maven.exists() else "mvn", "test"]))
    elif gradle:
        checks.append(("test", [gradle, "testDebugUnitTest" if _is_android_project(root) else "test"]))
    return checks


def plan_checks(root: Path, language: str) -> list[tuple[str, list[str]]]:
    """(kind, argv) for one ecosystem. No "test" entry means tests cannot run."""
    if language == "typescript":
        return _node_checks(root)
    if language == "python":
        return _python_checks(root)
    if language == "rust":
        clippy = shutil.which("cargo") and subprocess.run(
            ["cargo", "clippy", "--version"], cwd=root, capture_output=True).returncode == 0
        lint = [("lint", ["cargo", "clippy", "--", "-D", "warnings"])] if clippy else []
        return [("typecheck", ["cargo", "check"]), *lint, ("test", ["cargo", "test"])]
    if language == "go":
        lint = [("lint", ["staticcheck", "./..."])] if shutil.which("staticcheck") else []
        return [("typecheck", ["go", "vet", "./..."]), *lint, ("test", ["go", "test", "./...", "-v"])]
    if language == "kotlin":
        return _kotlin_checks(root)
    if language == "swift":
        if (root / "Package.swift").exists():
            lint = ([("lint", ["swiftlint", "lint", "--strict"])]
                    if (root / ".swiftlint.yml").exists() and shutil.which("swiftlint") else [])
            return [*lint, ("build", ["swift", "build"]), ("test", ["swift", "test"])]
        scheme = _discover_xcode_scheme(root)
        return [("test", ["xcodebuild", "test", "-scheme", scheme])] if scheme else []
    if language in ("dart", "flutter"):
        tests = any((root / "test").rglob("*_test.dart"))
        return [("lint", [language, "analyze"])] + ([("test", [language, "test"])] if tests else [])
    return []


def run_check(argv: list[str], root: Path) -> tuple[str, str]:
    """Run one command and return (PASS | FAIL | UNVERIFIED, output)."""
    # shutil.which also resolves Windows launchers such as npm.cmd.
    executable = shutil.which(argv[0])
    if not executable:
        return "UNVERIFIED", f"ERROR: {argv[0]} not found; nothing was run"
    try:
        # No stdin: watch-mode runners must run once instead of waiting for a key.
        # shortcut: on Windows a timeout stops only the launcher (npm.cmd), not its children.
        result = subprocess.run([executable, *argv[1:]], cwd=root, stdin=subprocess.DEVNULL,
                                capture_output=True, encoding="utf-8", errors="replace", timeout=300)
    except subprocess.TimeoutExpired:
        return "FAIL", "ERROR: verification timed out after 300 seconds"
    except OSError as error:
        return "UNVERIFIED", f"ERROR: {error}"
    output = result.stdout + result.stderr
    words = set(argv)
    # pytest and unittest (3.12+) exit 5 when nothing was collected.
    if words & {"pytest", "unittest"} and (result.returncode == 5 or re.search(r"(?m)^Ran 0 tests", output)):
        return "UNVERIFIED", output + "\nNo tests were collected."
    if result.returncode != 0:
        return "FAIL", output
    if argv[:2] == ["go", "test"] and not re.search(r"(?m)^\s*--- (PASS|FAIL)", output):
        return "UNVERIFIED", output + "\nNo tests were run."
    return "PASS", output


def verify(root: Path, languages: list[str], command: str | None = None) -> dict:
    results, notes = [], []
    if command:
        parts = [shlex.split(part) for part in command.split("&&") if part.strip()]
        plan = [("test", argv) for argv in parts]
    else:
        plan = []
        for language in languages:
            checks = plan_checks(root, language)
            if not any(kind == "test" for kind, _ in checks):
                notes.append(f"No test command was found for {language}.")
            plan += checks
        if not languages:
            notes.append("No supported project was detected.")
    for kind, argv in plan:
        shown = "python -c <syntax check>" if SYNTAX_CHECK in argv else shlex.join(
            [Path(argv[0]).name, *argv[1:]])
        status, output = run_check(argv, root)
        results.append({"kind": kind, "command": shown, "status": status, "output": output})
        if status == "FAIL" and command:
            break
    statuses = {check["status"] for check in results}
    verdict = ("FAIL" if "FAIL" in statuses
               else "UNVERIFIED" if notes or not results or "UNVERIFIED" in statuses
               else "PASS")
    return {"language": ", ".join(languages) or "unknown",
            "command": " && ".join(check["command"] for check in results),
            "success": verdict == "PASS", "verdict": verdict, "notes": notes, "checks": results,
            "output": "".join(check["output"] for check in results)}


def main():
    parser = argparse.ArgumentParser(description="Gravitas verification runner")
    parser.add_argument("--root", default=".", help="Project directory")
    parser.add_argument("--lang", help="Override language detection")
    parser.add_argument("--cmd", help="Override verification command")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    languages = [ALIASES.get(args.lang, args.lang)] if args.lang else detect_languages(root)
    report = verify(root, languages, args.cmd)
    # A console that cannot encode a test runner's symbols must not crash the report.
    sys.stdout.reconfigure(errors="replace")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Language: {report['language']}")
        print("Source:   " + ("explicit --cmd" if args.cmd else "project checks"))
        for check in report["checks"]:
            print("-" * 60)
            print(f"Command:  {check['command']}")
            print(check["output"].rstrip())
            print(f"{check['kind']}: {check['status']}")
        print("-" * 60)
        for note in report["notes"]:
            print(note)
        print(f"VERDICT: {report['verdict']}")

    sys.exit({"PASS": 0, "FAIL": 1, "UNVERIFIED": 2}[report["verdict"]])


if __name__ == "__main__":
    main()
