"""Build-time validation of canonical skill metadata."""

import re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agent/skills"


class StrictLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        seen = set()
        for key, _ in node.value:
            name = self.construct_object(key)
            if not isinstance(name, str) or name in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, "invalid or duplicate key", key.start_mark
                )
            seen.add(name)
        return super().construct_mapping(node, deep)


def read_frontmatter(path):
    text = path.read_text(encoding="utf-8-sig")
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", text, re.S)
    if not match:
        raise ValueError(f"{path}:1: missing front matter")
    try:
        data = yaml.load(match[1], Loader=StrictLoader)
    except yaml.YAMLError as exc:
        raise ValueError(
            f"{path}:{getattr(exc.problem_mark, 'line', 0) + 2}: {exc}"
        ) from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}:2: expected mapping")
    for key, kind in (
        ("name", str),
        ("description", str),
        ("disable-model-invocation", bool),
    ):
        if key == "disable-model-invocation" and key not in data:
            continue
        if type(data.get(key)) is not kind or (kind is str and not data[key].strip()):
            line = next(
                (
                    n
                    for n, s in enumerate(text.splitlines(), 1)
                    if s.startswith(key + ":")
                ),
                2,
            )
            raise ValueError(f"{path}:{line}: invalid {key}")
    if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", data["name"]):
        raise ValueError(f"{path}:2: invalid name")
    return data


def inventory():
    result = {}
    for path in sorted(SKILLS.rglob("*")):
        if path.is_symlink() or not path.resolve().is_relative_to(SKILLS.resolve()):
            raise ValueError(f"unsafe path {path}")
        if path.name != "SKILL.md" or not path.is_file():
            continue
        data = read_frontmatter(path)
        if data["name"] in result:
            raise ValueError(f"{path}:2: duplicate name")
        result[data["name"]] = (path, data)
    return result
