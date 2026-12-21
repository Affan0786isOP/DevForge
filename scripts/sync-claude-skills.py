#!/usr/bin/env python3
"""Generate DevForge's Claude Code skill mirror from canonical .agent/skills.

Run from any working directory:
    python scripts/sync-claude-skills.py

The source skills remain in .agent/skills. This script preserves every nested
specialist, reference, asset, and script while adapting skill directory names.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".agent" / "skills"
DESTINATION = ROOT / "claude" / "skills"

RENAMES = {
    "AgentForge": "agentforge",
    "AnimForge": "animforge",
    "AutoForge": "autoforge",
    "CreativeForge": "creativeforge",
    "DemoForge": "demoforge",
    "3JSForge": "3jsforge",
    "QualityForge": "qualityforge",
    "REAForge": "reaforge",
    "RustForge": "rustforge",
    "RankForge": "rankforge",
    "UIForge": "uiforge",
    "VoiceForge": "voiceforge",
    "imagegen-frontend": "imagegen-frontend-web",
}

NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


from skill_metadata import inventory, read_frontmatter

def main() -> None:
    inventory()
    if not SOURCE.is_dir():
        raise SystemExit(f"Canonical skills directory not found: {SOURCE}")

    if DESTINATION.exists():
        shutil.rmtree(DESTINATION)
    DESTINATION.mkdir(parents=True)

    copied = 0
    for source_dir in sorted(SOURCE.iterdir()):
        if not source_dir.is_dir() or not (source_dir / "SKILL.md").is_file():
            continue

        destination_name = RENAMES.get(source_dir.name, source_dir.name)
        target_dir = DESTINATION / destination_name
        shutil.copytree(source_dir, target_dir, symlinks=True)

        metadata = read_frontmatter(target_dir / "SKILL.md")
        name = metadata.get("name", "")
        description = metadata.get("description", "")
        if not NAME_PATTERN.fullmatch(name):
            raise SystemExit(f"{target_dir}: invalid skill name {name!r}")
        if name != destination_name:
            raise SystemExit(
                f"{target_dir}: frontmatter name {name!r} must match "
                f"directory {destination_name!r}"
            )
        if not description or len(description) > 1024:
            raise SystemExit(
                f"{target_dir}: description must be 1-1024 characters "
                f"(found {len(description)})"
            )
        copied += 1

    if copied == 0:
        raise SystemExit("No canonical skill packages were found")
    print(f"Synced {copied} Claude-compatible skill packages to {DESTINATION}")


if __name__ == "__main__":
    main()
