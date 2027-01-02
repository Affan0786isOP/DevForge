"""Build a host-specific copy without changing the Markdown source tree."""
import argparse
import shutil
import tempfile
import time
from pathlib import Path

from check_package import (BUNDLED, NOTICES_PATH, NOTICES_SOURCE, SKILLS_PREFIX,
                           remap_links, verify_relative_links)
from skill_metadata import SKILLS, inventory, read_frontmatter

ROOT = SKILLS.parents[1]
HOSTS = {"claude": ".claude", "codex": ".agents", "gemini": ".agents",
         "antigravity": ".agent"}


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
            origin = f"{SKILLS_PREFIX}{old}/{page.relative_to(target).as_posix()}"
            installed = page.relative_to(dest).as_posix()
            before = page.read_bytes()
            after = remap_links(before, origin, installed, packages, ROOT)
            if before != after:
                page.write_bytes(after)
    for origin, (owner, bundled) in BUNDLED.items():
        if owner in packages:
            target = dest / packages[owner] / bundled
            target.parent.mkdir(exist_ok=True)
            with target.open("xb") as output:
                output.write((ROOT / origin).read_bytes())
    notices = remap_links((ROOT / NOTICES_SOURCE).read_bytes(), NOTICES_SOURCE, NOTICES_PATH, packages, ROOT)
    (dest / NOTICES_PATH).write_bytes(notices)
    shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")
    verify_relative_links(dest)
    return len(packages)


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
