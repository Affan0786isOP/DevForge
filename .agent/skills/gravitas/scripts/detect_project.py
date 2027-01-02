#!/usr/bin/env python3
"""Gravitas project detector.

Reports the project's ecosystem and the checks verify.py would run for it.
"""
import json
import sys
from pathlib import Path

from verify import _package_scripts, detect_languages, plan_checks


TEST_MARKERS = {
    "typescript": ["vitest.config", "jest.config", "*.test.ts", "*.spec.ts", "*.test.js", "*.spec.js"],
    "python": ["pytest.ini", "conftest.py", "tests/", "test_*.py"],
    "rust": ["tests/"],
    "go": ["*_test.go"],
    "java": ["src/test/"],
    "kotlin": ["src/test/", "src/commonTest/", "*Test.kt"],
    "swift": ["Tests/", "*Tests.swift"],
    "dart": ["test/", "*_test.dart", "integration_test/"],
    "flutter": ["test/", "*_test.dart", "integration_test/"],
}

# Directories never counted as source (build outputs, dependency caches).
EXCLUDE_DIRS = {
    "node_modules", ".git", "__pycache__", "target", "dist", "build",
    ".gradle", ".build", "DerivedData", ".swiftpm", ".dart_tool",
    ".symlinks", "Pods",
}


def _is_excluded(path: Path, root: Path) -> bool:
    """True when ``path`` sits under an excluded directory inside ``root``."""
    try:
        relative_parts = path.relative_to(root).parts
    except ValueError:
        return True
    return any(ex in relative_parts for ex in EXCLUDE_DIRS)


def _marker_matches(root: Path, marker: str) -> bool:
    """Glob markers match at any depth outside excluded directories."""
    if "*" in marker:
        return any(not _is_excluded(path, root) for path in root.rglob(marker))
    return (root / marker).exists()


def has_tests(root: Path, language: str) -> bool:
    """True when test markers for the language (or generic test dirs) exist."""
    for marker in TEST_MARKERS.get(language, []):
        if _marker_matches(root, marker):
            return True
    return (
        (root / "tests").exists()
        or (root / "test").exists()
        or (root / "spec").exists()
    )


def count_source_files(root: Path, language: str) -> int:
    extensions = {
        "typescript": [".ts", ".tsx"],
        "python": [".py"],
        "rust": [".rs"],
        "go": [".go"],
        "java": [".java"],
        "kotlin": [".kt", ".kts"],
        "csharp": [".cs"],
        "swift": [".swift"],
        "dart": [".dart"],
        "flutter": [".dart"],
        "ruby": [".rb"],
        "php": [".php"],
    }.get(language, [])

    count = 0
    for ext in extensions:
        for path in root.rglob(f"*{ext}"):
            if not _is_excluded(path, root):
                count += 1
    return count


def suggest_budget(source_count: int) -> str:
    if source_count < 10:
        return "eco"
    return "balanced" if source_count < 200 else "deep"


def main():
    root = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()).resolve()

    languages = detect_languages(root)
    language = languages[0] if languages else "unknown"
    source_count = count_source_files(root, language)
    validators = [{"id": f"{name}:{kind}", "kind": kind, "command": argv}
                  for name in languages for kind, argv in plan_checks(root, name) if kind != "syntax"]

    result = {
        "language": language,
        "languages": languages,
        "source_files": source_count,
        "has_tests": has_tests(root, language) or "test" in _package_scripts(root),
        "validators": validators,
        "ci": sorted(path.relative_to(root).as_posix() for path in root.glob(".github/workflows/*.y*ml")),
        "suggested_budget": suggest_budget(source_count),
        "root": str(root),
    }

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
