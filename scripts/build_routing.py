"""Only this build step walks the canonical tree or imports YAML."""

import hashlib, json, re, sys
from check_inventory import check
from skill_metadata import ROOT


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def encode(value):
    return (
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )


def sections(text):
    lines = text.splitlines(keepends=True)
    starts = {"entry": 0}
    fence = None
    for n, line in enumerate(lines):
        match = re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)", line)
        if match:
            tag = match[1]
            if not fence:
                fence = tag
            elif tag.startswith(fence) and not match[2].strip():
                fence = None
            continue
        if fence or not line.startswith("## "):
            continue
        key = re.sub("[^a-z0-9]+", "-", line[3:].lower()).strip("-")
        if not key:
            continue
        base = key
        i = 1
        while key in starts:
            i += 1
            key = f"{base}-{i}"
        starts[key] = n
    ends = list(starts.values())[1:] + [len(lines)]
    return {
        k: [start, end, digest("".join(lines[start:end]))]
        for (k, start), end in zip(starts.items(), ends)
    }


def build(write=False):
    items, policy = check()
    aliases = {}
    families = {}
    outputs = {}
    rows = []
    paths = []
    section_maps = {}
    for name, (file, data) in sorted(items.items()):
        rule = policy[name]
        owner = rule["owner"]
        path = file.relative_to(ROOT).as_posix()
        paths.append(path)
        text = file.read_text(encoding="utf-8")
        parts = sections(text)
        section_maps[name] = parts
        if rule.get("handoff") and not (ROOT / rule["handoff"]).is_file():
            raise ValueError("missing handoff " + name)
        for alias, key in rule.get("sections", {}).items():
            if key not in parts:
                raise ValueError(f"{name}: missing section {key}")
            parts[alias] = parts[key]
        for key in rule.get("required", []):
            if key not in parts:
                raise ValueError(f"{name}: missing mandatory {key}")
        for alias in [name, path, rule["path"], *rule.get("aliases", [])]:
            key = alias.casefold()
            if key in aliases and aliases[key] != name:
                raise ValueError("ambiguous alias " + key)
            aliases[key] = name
        families.setdefault(owner, {})[name] = {
            "summary": " ".join(data["description"].split())[:190],
            "mode": rule["mode"],
            **({"opt_in": rule["opt_in"]} if "opt_in" in rule else {}),
        }
        outputs["routing/index/sections/" + name + ".json"] = encode(
            dict(path=path, sha=digest(text), sections=parts)
        )
        rows.append(f"| [{name}](../{rule['path']}) | {owner} | {rule['mode']} |")
    for name, rule in policy.items():
        for skill in rule.get("specialist_opt_ins", []):
            if skill not in policy or policy[skill]["owner"] != name or not policy[skill].get("opt_in"):
                raise ValueError(f"{name}: invalid specialist opt-in {skill}")
        for skill, keys in rule.get("focused", {}).items():
            if skill not in {name, rule["owner"]} or not keys:
                raise ValueError(f"{name}: invalid focused skill {skill}")
            for key in keys:
                if key not in section_maps[skill]:
                    raise ValueError(f"{name}: missing focused section {skill}:{key}")
    rules = json.loads((ROOT / "routing/rules.json").read_text())
    for name, pattern in rules.items():
        if name not in items or policy[name]["mode"] not in ("owner", "specialist"):
            raise ValueError("invalid rule " + name)
        re.compile(pattern)
    for owner, family in families.items():
        outputs[f"routing/index/families/{owner}.json"] = encode(family)
    from vocabulary import vocabulary

    outputs["routing/index/terms.json"] = encode(vocabulary(items, policy))
    lifecycle = digest((ROOT / ".agent/skills/AutoForge/references/software-lifecycle.md").read_text(encoding="utf8"))
    revision = digest(
        encode(
            [
                outputs,
                lifecycle,
                policy,
                rules,
                (ROOT / "scripts/devforge.py").read_text(encoding="utf8"),
                (ROOT / "scripts/vocabulary.py").read_text(encoding="utf-8-sig"),
            ]
        )
    )
    outputs["routing/index/catalog.json"] = encode(
        dict(
            revision=revision,
            lifecycle=lifecycle,
            aliases=aliases,
            maps={
                n: digest(outputs["routing/index/sections/" + n + ".json"])
                for n in items
            },
            skills={
                k: {a: b for a, b in v.items() if a != "path"}
                for k, v in policy.items()
            },
            rules=rules,
        )
    )
    outputs["routing/index/owners.json"] = encode(
        {o: f[o]["summary"] for o, f in families.items()}
    )
    outputs[".agent/skills/AutoForge/ROUTING.md"] = (
        "# AutoForge routing\n\n"
        "Apply [intake and safeguards](SKILL.md) once. Use the matrix there to choose an owner, then follow only the relevant link here. "
        "Explicit-only entries require a named request. References and embedded modules stay with their parent. "
        "Transcript diagnosis is unavailable. Routing grants no permission.\n\n"
        "## Reusable UI\n\n"
        "For frontend implementation or redesign, motion assets, dashboard components or accessible primitives, "
        "use the [ComponentForge handoff](references/componentforge.md) once when reuse is relevant. "
        "Share the selection across specialists. Skip backend work, SEO-only tasks, writing, humanization and non-UI debugging.\n\n"
        "## Skills\n\n"
        "| Skill | Owner | Invocation |\n| --- | --- | --- |\n"
        + "\n".join(rows)
        + "\n"
    )
    old = (ROOT / "IMPORT_MANIFEST.md").read_text(encoding="utf-8")
    outputs["IMPORT_MANIFEST.md"] = (
        old.split("## Skill entrypoints")[0]
        + f"## Skill entrypoints\n\n{len(items)} canonical skill files.\n\n"
        + "".join("- \x60" + p + "\x60\n" for p in sorted(paths))
        + "\n## Removal history"
        + old.split("## Removal history", 1)[1]
    )
    for path, text in outputs.items():
        file = ROOT / path
        if write:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text, encoding="utf-8", newline="\n")
        elif not file.exists() or file.read_text(encoding="utf-8") != text:
            raise ValueError("stale " + path)
    for path in (ROOT / "routing/index").rglob("*.json"):
        if path.relative_to(ROOT).as_posix() not in outputs:
            raise ValueError("obsolete " + str(path))
    return revision


if __name__ == "__main__":
    print(build("--write" in sys.argv))
