"""Build a host-specific copy without changing the Markdown source tree."""
import argparse
import posixpath
import re
import shutil
import tempfile
import time
from pathlib import Path
from urllib.parse import unquote

from skill_metadata import SKILLS, inventory, read_frontmatter

ROOT = SKILLS.parents[1]
HOSTS = {"claude": ".claude", "codex": ".agents", "gemini": ".agents",
         "antigravity": ".agent"}
LINK = re.compile(rb"(\]\()((?:\.\./)+)([^/#?)\s]+)(?=[/#?)])")


def package(source, dest, rename=True):
    packages = {}
    for entry in sorted(source.glob("*/SKILL.md")):
        meta = read_frontmatter(entry)
        name = meta["name"] if rename else entry.parent.name
        if name.casefold() in {n.casefold() for n in packages.values()}:
            raise ValueError(f"Duplicate destination {name}")
        if len(meta["description"]) > 1024:
            raise ValueError(f"Description too long in {entry}")
        packages[entry.parent.name] = name
    if not packages:
        raise ValueError("No skill packages")
    for old, new in packages.items():
        target = dest / new
        shutil.copytree(source / old, target, ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", ".pytest_cache", "node_modules"))
        for page in target.rglob("*.md"):
            depth = len(page.relative_to(dest).parts) - 1

            def remap(match):
                key = match[3].decode()
                levels = match[2].count(b"/")
                if levels > depth:
                    prefix = {1: ".agent/", 2: ""}.get(levels - depth)
                    if prefix is None:
                        raise ValueError(f"Link outside repository in {page}")
                    return match[1] + b"https://github.com/Affan0786isOP/DevForge/blob/main/" + prefix.encode() + match[3]
                if levels == depth and key in packages:
                    return match[1] + match[2] + packages[key].encode()
                return match[0]

            before = page.read_bytes()
            after = LINK.sub(remap, before)
            if before != after:
                page.write_bytes(after)
    shutil.copyfile(ROOT / "docs/third-party-notices.md", dest / "THIRD-PARTY-NOTICES.txt")
    shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")
    verify(dest)
    return len(packages)


def verify(dest):
    paths = {p.relative_to(dest).as_posix() for p in dest.rglob("*")}
    for page in dest.rglob("*.md"):
        rel = page.relative_to(dest).as_posix()
        for url in re.findall(r"\]\(((?:\.\./)+[^\s)]+)", page.read_text(encoding="utf-8")):
            path = unquote(re.split("[?#]", url)[0])
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path))
            if resolved not in paths:
                raise ValueError(f"Missing relative target in {rel}: {url}")


def move_directory(src, dest):
    # An antivirus scan can briefly deny a directory rename on Windows.
    for attempt in range(8):
        try:
            src.rename(dest)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(0.05 * 2**attempt)


def publish(dest, rename, install):
    if dest.is_symlink() or dest.resolve() != dest.absolute():
        raise ValueError(f"Refusing redirected destination {dest}")
    if install and dest.exists():
        raise FileExistsError(f"Keep existing skills intact. Choose a fresh project: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "skills"
        count = package(SKILLS, stage, rename)
        backup = Path(tmp).with_name(Path(tmp).name + ".previous")
        if backup.exists() or backup.is_symlink():
            raise FileExistsError(backup)
        if not install and dest.exists():
            move_directory(dest, backup)
        try:
            move_directory(stage, dest)
        except OSError:
            if backup.exists():
                move_directory(backup, dest)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    print(f"Verified {count} packages in {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=HOSTS)
    parser.add_argument("--project", type=Path)
    args = parser.parse_args()
    if bool(args.host) != bool(args.project):
        parser.error("Specify --host and --project together")
    inventory()
    if args.host:
        publish(args.project.resolve() / HOSTS[args.host] / "skills", args.host == "claude", True)
    else:
        publish(ROOT / "claude/skills", True, False)


if __name__ == "__main__":
    main()
