
from collections import Counter
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agent" / "skills"
RUST = SKILLS / "RustForge"
REA = SKILLS / "REAForge"
RELEASE_GUIDE = "docs/development/releasing.md"
RELEASE_GUIDE_PIN = "b945c9c83362fc49e12082378d09f77b2a386544"
CODE = re.compile(r"\x60([a-z0-9-]+)\x60")
LINKS = re.compile(r"\[[^\]\n]+\]\((?:<([^>\n]+)>|([^\s)]+))")
REA_SOURCE_LINK = re.compile(r"^/(?:morluto)/rea/(?:blob|tree)/([^/]+)/(.+)$")


def rust_errors(skill, specialist_map):
    routes = skill.split("## Route by the Rust decision", 1)[1].split("\n## ", 1)[0]
    expected = {
        route for line in routes.splitlines() if chr(0x2192) in line
        for route in CODE.findall(line)
    }
    rows = re.findall(r"\x60([a-z0-9-]+)\x60[^\n]*?\x60skills/[^\n\x60]+/([a-z0-9-]+)/SKILL\.md\x60", specialist_map)
    available = {name for name, path_name in rows if name == path_name}
    errors = ["Missing Rust map row: " + name for name in sorted(expected - available)]
    declared = re.findall(r"Pinned source commit: \x60([0-9a-f]{40})\x60", specialist_map)
    used = re.findall(r"https://raw\.githubusercontent\.com/rewrite-rs/skills/([^/\s\x60]+)", specialist_map)
    if len(declared) != 1 or not used or set(used) != set(declared):
        errors.append("Rust raw URLs must use the commit declared in the specialist map")
    return errors


def headings(markdown):
    anchors = set()
    counts = Counter()
    in_fence = False
    for line in markdown.splitlines():
        if re.match(r"^\s*(?:\x60{3,}|~{3,})", line):
            in_fence = not in_fence
        elif not in_fence and (match := re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)):
            slug = re.sub(r"[^\w -]", "", match[1].lower()).replace(" ", "-")
            count = counts[slug]
            counts[slug] += 1
            anchors.add(f"{slug}-{count}" if count else slug)
    return anchors


def rea_errors(source, markdown, pin):
    errors = []
    for match in LINKS.finditer(markdown):
        target = match[1] or match[2]
        url = urlsplit(target)
        if url.hostname == "github.com" and (upstream := REA_SOURCE_LINK.fullmatch(url.path)):
            ref, upstream_path = upstream.groups()
            # Release-note instructions are explicitly sourced from the release tag.
            expected = (RELEASE_GUIDE_PIN if source.parent.name == "rea-changelog-update"
                        and upstream_path == RELEASE_GUIDE else pin)
            if ref != expected:
                errors.append(f"{source.name}: wrong upstream commit in {target}")
        if url.scheme or url.netloc:
            continue
        path = source.parent / unquote(url.path) if url.path else source
        if not path.exists():
            errors.append(f"{source.name}: missing link target {target}")
        elif url.fragment and path.suffix == ".md":
            document = markdown if path.resolve() == source.resolve() else path.read_text(encoding="utf-8")
            if unquote(url.fragment) not in headings(document):
                errors.append(f"{source.name}: missing anchor {target}")
    return errors


class SpecialistMaps(unittest.TestCase):
    def test_rust_routes_and_pin(self):
        skill = (RUST / "SKILL.md").read_text(encoding="utf-8")
        specialist_map = (RUST / "references/rust-skills-map.md").read_text(encoding="utf-8")
        self.assertEqual(rust_errors(skill, specialist_map), [])
        missing = "\n".join(line for line in specialist_map.splitlines()
                            if "\x60skills/rust/idiomatic-rust/SKILL.md\x60" not in line)
        self.assertIn("Missing Rust map row: idiomatic-rust", rust_errors(skill, missing))
        wrong_pin = re.sub(r"(/rewrite-rs/skills/)[0-9a-f]{40}", r"\g<1>" + "0" * 40, specialist_map)
        self.assertTrue(rust_errors(skill, wrong_pin))

    def test_rea_entry_fits_compaction_limit(self):
        from validate import SKILL_SIZE_LIMIT
        entry = REA / "reverse-engineer-anything" / "SKILL.md"
        self.assertLessEqual(len(entry.read_text(encoding="utf-8").encode()), SKILL_SIZE_LIMIT)

    def test_rea_pins_and_local_links(self):
        router = (REA / "SKILL.md").read_text(encoding="utf-8")
        pin = re.search(r"commit \x60([0-9a-f]{40})\x60", router)[1]
        errors = []
        for doc in sorted(REA.rglob("*.md")):
            errors.extend(rea_errors(doc, doc.read_text(encoding="utf-8"), pin))
        self.assertEqual(errors, [], "\n".join(errors))

        doc = REA / "SKILL.md"
        wrong_pin = "[reference](https://github.com/morluto/rea/blob/main/docs/testing.md)"
        self.assertIn("wrong upstream commit", rea_errors(doc, wrong_pin, pin)[0])
        wrong_anchor = router + "\n[missing](#this-heading-does-not-exist)\n"
        self.assertIn("missing anchor", rea_errors(doc, wrong_anchor, pin)[0])


if __name__ == "__main__":
    unittest.main()
