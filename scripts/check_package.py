"""Validate the installed package against its canonical source, including link semantics."""
import os
import posixpath
import re
from urllib.parse import quote, unquote

from skill_metadata import SKILLS, read_frontmatter

ROOT = SKILLS.parents[1]
DEST = ROOT / "claude/skills"
SKILLS_PREFIX = ".agent/skills/"
NOTICES_SOURCE = "docs/third-party-notices.md"
NOTICES_PATH = "THIRD-PARTY-NOTICES.txt"
POLICY_SOURCE = ".agent/rules/frontend-design-defaults.md"
POLICY_PATH = "references/frontend-design-defaults.md"
REPOSITORY = "https://github.com/Affan0786isOP/DevForge"
LINK = re.compile(rb"\]\(([^\s)]+)(?=\s|\))")
NON_RELATIVE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|/|#|\?)")


def remap_links(data, origin, installed, mapping, root):
    """Resolve links from their canonical origin before moving the document."""
    notices = origin == NOTICES_SOURCE
    installed_dir = posixpath.dirname(installed) or "."

    def rewrite(match):
        url = match[1].decode()
        if NON_RELATIVE.match(url) or (not notices and not url.startswith("../")):
            return match[0]
        path, suffix = re.fullmatch(r"([^?#]*)(.*)", url).groups()
        canonical = posixpath.normpath(posixpath.join(posixpath.dirname(origin), unquote(path)))
        folder, _, tail = canonical.removeprefix(SKILLS_PREFIX).partition("/")
        if canonical.startswith(SKILLS_PREFIX):
            if folder not in mapping:
                raise ValueError(f"{origin}: unknown skill in link {url}")
            target = posixpath.join(mapping[folder], tail) if tail else mapping[folder]
            if posixpath.normpath(posixpath.join(installed_dir, unquote(path))) == target:
                return match[0]
            url = quote(posixpath.relpath(target, installed_dir))
            if path.endswith("/"):
                url += "/"
        else:
            if canonical == ".." or canonical.startswith("../"):
                raise ValueError(f"{origin}: link outside repository: {url}")
            target = root / canonical
            if not target.exists():
                raise ValueError(f"{origin}: missing project link {url}")
            kind = "tree" if target.is_dir() else "blob"
            url = f"{REPOSITORY}/{kind}/main/{quote(canonical)}"
        return b"](" + (url + suffix).encode()

    data = LINK.sub(rewrite, data)
    if origin.startswith(SKILLS_PREFIX + "UIForge/"):
        policy = posixpath.relpath(f"{mapping['UIForge']}/{POLICY_PATH}", installed_dir)
        data = data.replace(f"`{POLICY_SOURCE}`".encode(), f"[frontend-design-defaults.md]({policy})".encode())
    return data


def verify_relative_links(dest):
    paths = {p.relative_to(dest).as_posix() for p in dest.rglob("*")}
    for page in [*dest.rglob("*.md"), dest / NOTICES_PATH]:
        rel = page.relative_to(dest).as_posix()
        for match in LINK.finditer(page.read_bytes()):
            url = match[1].decode()
            if NON_RELATIVE.match(url) or (rel != NOTICES_PATH and not url.startswith("../")):
                continue
            path = unquote(re.split("[?#]", url, maxsplit=1)[0])
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path))
            if resolved not in paths:
                raise ValueError(f"Missing relative target in {rel}: {url}")


def verify_mode(source, installed):
    if os.name == "posix" and (source.stat().st_mode ^ installed.stat().st_mode) & 0o111:
        raise ValueError(f"Executable permissions differ: {installed}")


def check(source=SKILLS, dest=DEST, rename=True, *, root=ROOT):
    mapping = {f.parent.name: read_frontmatter(f)["name"] if rename else f.parent.name
               for f in source.glob("*/SKILL.md")}
    targets = {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}
    expected = set()

    def verify_file(key, data):
        expected.add(key)
        if key not in targets or (dest / key).read_bytes() != data:
            raise ValueError(f"Package mismatch: {key}")

    notices = remap_links((root / NOTICES_SOURCE).read_bytes(), NOTICES_SOURCE, NOTICES_PATH, mapping, root)
    verify_file(NOTICES_PATH, notices)
    verify_file("LICENSE", (root / "LICENSE").read_bytes())
    if "UIForge" in mapping:
        verify_file(f"{mapping['UIForge']}/{POLICY_PATH}", (root / POLICY_SOURCE).read_bytes())
    for folder, name in mapping.items():
        for src in (source / folder).rglob("*"):
            if not src.is_file() or set(src.parts) & {"__pycache__", ".pytest_cache", "node_modules"} or src.suffix == ".pyc":
                continue
            rel = src.relative_to(source / folder).as_posix()
            key = name + "/" + rel
            data = src.read_bytes()
            if src.suffix == ".md":
                data = remap_links(data, f"{SKILLS_PREFIX}{folder}/{rel}", key, mapping, root)
            verify_file(key, data)
            verify_mode(src, dest / key)
    extras = targets - expected
    if extras:
        raise ValueError(f"Extra packaged files: {sorted(extras)}")
    verify_relative_links(dest)
    print(f"Verified {len(expected)} files across {len(mapping)} packages")


if __name__ == "__main__":
    check()
