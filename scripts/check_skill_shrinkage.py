"""Flag SKILL.md files whose body lost more than half its characters since a base Git revision."""

from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

FRONTMATTER_RE = re.compile(r"^---\n(?:.*?\n)?---(?:\n|$)", re.S)


def run_git(*args):
    return subprocess.run(
        ["git", *args],
        capture_output=True,
        check=False,
    )


def strip_frontmatter(raw_bytes):
    text = raw_bytes.decode("utf-8-sig").replace("\r\n", "\n")
    match = FRONTMATTER_RE.match(text)
    return text[match.end():] if match else text


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or not args[0].strip() or args[0].startswith("-"):
        print("usage: check_skill_shrinkage.py <base-revision>", file=sys.stderr)
        return 2

    base = args[0]
    rev = run_git("rev-parse", "--verify", f"{base}^{{commit}}")
    if rev.returncode != 0:
        detail = rev.stderr.decode("utf-8", errors="replace").strip()
        print(f"invalid base revision {base!r}: {detail or 'not a commit'}", file=sys.stderr)
        return 2
    commit = rev.stdout.decode("utf-8").strip()

    top = run_git("rev-parse", "--show-toplevel")
    if top.returncode != 0:
        detail = top.stderr.decode("utf-8", errors="replace").strip()
        print(f"not inside a Git repository: {detail}", file=sys.stderr)
        return 2
    root = Path(top.stdout.decode("utf-8").strip())

    listing = run_git("ls-tree", "-r", "--name-only", "-z", commit, "--", ".agent/skills")
    if listing.returncode != 0:
        detail = listing.stderr.decode("utf-8", errors="replace").strip()
        print(f"failed to list files at {commit}: {detail}", file=sys.stderr)
        return 2

    paths = [
        entry
        for entry in listing.stdout.decode("utf-8").split("\0")
        if entry and PurePosixPath(entry).name == "SKILL.md"
    ]

    diff = run_git("diff", "-M", "--name-status", "-z", commit, "--", ".agent/skills")
    if diff.returncode != 0:
        detail = diff.stderr.decode("utf-8", errors="replace").strip()
        print(f"failed to diff files since {commit}: {detail}", file=sys.stderr)
        return 2
    renames = {}
    tokens = diff.stdout.decode("utf-8").split("\0")
    i = 0
    while i < len(tokens) and tokens[i]:
        status = tokens[i]
        if status.startswith("R") and i + 2 < len(tokens):
            renames[tokens[i + 1]] = tokens[i + 2]
            i += 3
        elif status.startswith("C") and i + 2 < len(tokens):
            i += 3
        else:
            i += 2

    for rel_path in sorted(paths):
        shown = run_git("show", f"{commit}:{rel_path}")
        if shown.returncode != 0:
            detail = shown.stderr.decode("utf-8", errors="replace").strip()
            print(f"failed to read {rel_path} at {commit}: {detail}", file=sys.stderr)
            return 2
        before = len(strip_frontmatter(shown.stdout))
        target = root / rel_path
        renamed_to = None
        if not target.is_file():
            candidate = renames.get(rel_path)
            if (
                candidate
                and PurePosixPath(candidate).name == "SKILL.md"
                and (root / candidate).is_file()
            ):
                renamed_to = candidate
                target = root / candidate
            else:
                print(
                    f"::warning file={rel_path}::SKILL.md removed or moved since {base} "
                    f"(was {before} characters); review before merging"
                )
                continue
        after = len(strip_frontmatter(target.read_bytes()))
        if after * 2 < before:
            loss_pct = (before - after) * 100 / before
            if renamed_to:
                print(
                    f"::warning file={renamed_to}::SKILL.md (renamed from {rel_path}) body shrank "
                    f"from {before} to {after} characters ({loss_pct:.1f}% loss); review before merging"
                )
            else:
                print(
                    f"::warning file={rel_path}::SKILL.md body shrank from {before} to {after} "
                    f"characters ({loss_pct:.1f}% loss); review before merging"
                )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
