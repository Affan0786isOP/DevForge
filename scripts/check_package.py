"""Validate the installed package against its canonical source, including link semantics."""
from pathlib import Path
import os
import posixpath
import re
from skill_metadata import SKILLS, read_frontmatter

DEST = SKILLS.parents[1] / "claude/skills"
LINK = re.compile(rb"\]\(((?:\.\./)+[^\s)]+)\)")


def verify_mode(source, installed):
    if os.name == "posix" and (source.stat().st_mode ^ installed.stat().st_mode) & 0o111:
        raise ValueError(f"Executable permissions differ: {installed}")


def check():
    mapping = {f.parent.name: read_frontmatter(f)["name"] for f in SKILLS.glob("*/SKILL.md")}
    targets = {p.relative_to(DEST).as_posix() for p in DEST.rglob("*")}
    expected = {"THIRD-PARTY-NOTICES.txt", "LICENSE"}
    if (DEST / "THIRD-PARTY-NOTICES.txt").read_bytes() != (SKILLS.parents[1] / "docs/third-party-notices.md").read_bytes():
        raise ValueError("Package notices differ from canonical notices")
    if (DEST / "LICENSE").read_bytes() != (SKILLS.parents[1] / "LICENSE").read_bytes():
        raise ValueError("Package licence differs from canonical licence")
    for folder, name in mapping.items():
        for src in (SKILLS / folder).rglob("*"):
            if not src.is_file() or set(src.parts) & {"__pycache__", ".pytest_cache", "node_modules"} or src.suffix == ".pyc":
                continue
            rel = src.relative_to(SKILLS / folder).as_posix()
            key = name + "/" + rel
            expected.add(key)
            data = src.read_bytes()
            if src.suffix == ".md":
                def rewrite(m):
                    link = m[1].decode()
                    canonical = posixpath.normpath(posixpath.join(src.parent.relative_to(SKILLS.parents[1]).as_posix(), link))
                    if canonical.startswith(".agent/skills/"):
                        root, _, tail = canonical[len(".agent/skills/"):].partition("/")
                        if root == folder and not link.startswith("../" * len(Path(key).parent.parts) + folder + "/"):
                            return m[0]
                        url = "../" * len(Path(key).parent.parts) + mapping[root] + "/" + tail
                        if link.endswith("/"):
                            url += "/"
                    else:
                        if not (SKILLS.parents[1] / canonical.split("#")[0]).is_file():
                            raise ValueError(f"{src}: missing project link {link}")
                        url = "https://github.com/Affan0786isOP/DevForge/blob/main/" + canonical
                    return b"](" + url.encode() + b")"
                data = LINK.sub(rewrite, data)
            if key not in targets or (DEST / key).read_bytes() != data:
                raise ValueError(f"Package mismatch: {key}")
            verify_mode(src, DEST / key)
    extras = {p for p in targets - expected if (DEST / p).is_file()}
    if extras:
        raise ValueError(f"Extra packaged files: {sorted(extras)}")
    print(f"Verified {len(expected)} files across {len(mapping)} packages")


if __name__ == "__main__":
    check()
