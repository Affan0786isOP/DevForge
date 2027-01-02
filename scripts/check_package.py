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
# Repository documents a skill tells the agent to follow. Each is copied into its owning package.
BUNDLED = {
    POLICY_SOURCE: ("UIForge", POLICY_PATH),
    ".agent/rules/minimal-robust-engineering.md": ("RustForge", "references/minimal-robust-engineering.md"),
    "docs/skill-design-guidelines.md": ("writing-skills", "references/skill-design-guidelines.md"),
}
# Verbatim upstream snapshots that name files their upstream repository never shipped to us.
UPSTREAM_GAPS = {
    ("blader-rewrite/UPSTREAM-AGENTS.md", "tests/edits.md"),
    ("blader-rewrite/UPSTREAM-README.md", "assets/cfo-ai.svg"),
    ("blader-rewrite/UPSTREAM-README.md", "assets/undo-send.svg"),
}
REPOSITORY = "https://github.com/Affan0786isOP/DevForge"
LINK = re.compile(rb"\]\(([^\s)]+)(?=\s|\))")
ANY_LINK = re.compile(rb"\]\((<[^>\n]*>|[^\s)]+)(?=\s|\))")
# Fenced blocks and inline code hold examples, not links.
FENCE = re.compile(rb"^[ \t>]*(?:(`{3,})[^`\n]*$|(~{3,}).*$)(?s:.*?)(?:^[ \t>]*(?:\1`*|\2~*)[ \t\r]*$|\Z)", re.M)
CODE = re.compile(rb"(?<!`)(`+)(?!`)(?:(?!\n[ \t\r]*\n)(?s:.))+?(?<!`)\1(?!`)")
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
        owner, bundled = BUNDLED.get(canonical, ("", ""))
        if owner in mapping:
            url = quote(posixpath.relpath(f"{mapping[owner]}/{bundled}", installed_dir))
        elif canonical.startswith(SKILLS_PREFIX):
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
        data = page.read_bytes()
        # "../" links are checked wherever they appear; links at or below the page only outside code.
        links = [url for url in LINK.findall(data) if url.startswith(b"../") or rel == NOTICES_PATH]
        links += [url.strip(b"<>") for url in ANY_LINK.findall(CODE.sub(b"", FENCE.sub(b"", data)))
                  if not url.startswith(b"../") and rel != NOTICES_PATH]
        for url in (link.decode() for link in links):
            if NON_RELATIVE.match(url) or any(rel.endswith("/" + doc) and url == gap for doc, gap in UPSTREAM_GAPS):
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
    for origin, (owner, bundled) in BUNDLED.items():
        if owner in mapping:
            verify_file(f"{mapping[owner]}/{bundled}", (root / origin).read_bytes())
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
