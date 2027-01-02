#!/usr/bin/env python3
"""Classify locked react-server-dom-* and next versions against the React Flight advisories.

usage: flight-versions.py DIR
prints: TIER<TAB>./path:line   TIER is rce, dos or unknown

Ranges were copied from the GitHub advisory database on 2027-01-02:
GHSA-xqc2-xf4c-x3h3 (CVE-2026-126187), GHSA-fv66-9v8q-g76r (CVE-2025-55182),
GHSA-9qr9-h5gf-34mp (Next.js), and the later denial-of-service and source-exposure
advisories up to GHSA-8h8q-6873-q5fj. Re-check them before relying on a clean result.
"""
import re
import sys
from pathlib import Path

RSC = ("react-server-dom-webpack", "react-server-dom-parcel", "react-server-dom-turbopack")
NAMES = "(next|" + "|".join(RSC) + ")"
VERSION = r"(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)"
# First release of each line with every published React Flight fix.
RSC_FIXED = {(19, 0): 9, (19, 1): 10, (19, 2): 9, (19, 3): 1}
# First next release of each line with the remote code execution fix.
NEXT_RCE_FIXED = {(15, 0): 5, (15, 1): 9, (15, 2): 6, (15, 3): 6, (15, 4): 8, (15, 5): 7, (16, 0): 7}
LOCKS = {
    "package-lock.json": rf'"(?:[^"\n]*node_modules/)?{NAMES}"\s*:\s*\{{\s*"version"\s*:\s*"{VERSION}',
    "npm-shrinkwrap.json": rf'"(?:[^"\n]*node_modules/)?{NAMES}"\s*:\s*\{{\s*"version"\s*:\s*"{VERSION}',
    "pnpm-lock.yaml": rf"^[ \t]*['\"]?/?{NAMES}[@/]{VERSION}",
    "yarn.lock": rf'^"?{NAMES}@[^\n]*:\r?\n[ \t]+version:?[ \t]+"?{VERSION}',
    "bun.lock": rf'\[\s*"{NAMES}@{VERSION}"',
}


def classify(name, version):
    """Return "rce", "dos", "unknown" or None (no known React Flight flaw)."""
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:-(.+))?", version)
    if not match:
        return "unknown"
    major, minor, patch = int(match[1]), int(match[2]), int(match[3])
    pre, line = match[4], (major, minor)
    if name in RSC:
        if major == 0:
            return "unknown"  # experimental and canary builds: compare by hand
        if line in RSC_FIXED and patch < RSC_FIXED[line]:
            return "rce"
        return "unknown" if pre else None
    canary = re.fullmatch(r"canary\.(\d+)", pre or "")
    if (major, minor, patch) == (14, 3, 0) and canary:
        return "rce" if int(canary[1]) >= 77 else "unknown"
    if line in NEXT_RCE_FIXED and patch < NEXT_RCE_FIXED[line]:
        return "rce"
    if pre:
        return "unknown"
    if (13, 0, 0) <= (major, minor, patch) < (15, 5, 16) or (16, 0, 0) <= (major, minor, patch) < (16, 2, 5):
        return "dos"
    return None


def scan(root):
    root = Path(root)
    found, locked = [], set()
    for path in sorted(root.rglob("*")):
        if path.name not in LOCKS and path.name != "bun.lockb":
            continue
        locked.add(path.parent)
        if path.name == "bun.lockb":
            found.append(("unknown", path, 1))
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(LOCKS[path.name], text, re.M):
            tier = classify(match[1], match[2])
            if tier:
                found.append((tier, path, text.count("\n", 0, match.start(2)) + 1))
    # A manifest decides only where no lockfile covers it: an exact pin, or nothing known.
    for path in sorted(root.rglob("package.json")):
        if locked.intersection([path.parent, *path.parent.parents]):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(rf'"{NAMES}"\s*:\s*"([^"]*)"', text):
            exact = re.fullmatch(rf"=?v?{VERSION}", match[2])
            tier = classify(match[1], exact[1]) if exact else "unknown"
            if tier:
                found.append((tier, path, text.count("\n", 0, match.start()) + 1))
    return [(tier, "./" + path.relative_to(root).as_posix(), line) for tier, path, line in found]


if __name__ == "__main__":
    sys.stdout.reconfigure(newline="\n")
    for tier, path, line in scan(sys.argv[1]):
        print(f"{tier}\t{path}:{line}")
