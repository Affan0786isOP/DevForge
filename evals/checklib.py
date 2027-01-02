"""Helpers for hidden checkers: `python check.py WORKSPACE [FINAL_MESSAGE_FILE]`.

A checker prints one JSON line, {"checks": {name: bool}}. A check that raises is False.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def workspace() -> Path:
    return Path(sys.argv[1]).resolve()


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError):
        return ""


def clean_env() -> dict[str, str]:
    """Environment for code from the workspace: no tokens or keys from the caller."""
    keep = ("PATH", "SYSTEMROOT", "SystemRoot", "TEMP", "TMP", "TMPDIR", "PATHEXT", "COMSPEC", "LANG")
    env = {key: os.environ[key] for key in keep if key in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    return env


def run(argv: list[str], cwd: Path, timeout: int = 30) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=cwd, env=clean_env(), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=timeout)


def probe(root: Path, code: str, timeout: int = 30):
    """Run `code` against the workspace in a fresh interpreter; return what it passed to out()."""
    prelude = (
        "import sys, json\n"
        f"sys.path.insert(0, {str(root)!r})\n"
        "def out(value):\n"
        "    print('\\n@@OUT@@' + json.dumps(value))\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "probe_script.py"
        script.write_text(prelude + code, encoding="utf-8")
        done = run([sys.executable, "-I", "-B", str(script)], root, timeout)
    for line in reversed(done.stdout.splitlines()):
        if line.startswith("@@OUT@@"):
            return json.loads(line[len("@@OUT@@"):])
    raise RuntimeError(done.stderr[-800:] or "probe produced no result")


def report(checks: dict) -> None:
    """Evaluate {name: zero-argument callable} and print the result line."""
    result = {}
    for name, test in checks.items():
        try:
            result[name] = bool(test())
        except Exception as error:  # a broken workspace fails the check, never the checker
            print(f"{name}: {type(error).__name__}: {error}"[:400], file=sys.stderr)
            result[name] = False
    print(json.dumps({"checks": result}))
