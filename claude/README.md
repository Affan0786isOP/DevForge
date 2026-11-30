# Claude Code skill mirror

This directory is generated from the canonical `.agent/skills/` library.

Do not edit files in `claude/skills/` directly. Edit the canonical source, then
run:

```bash
python scripts/sync-claude-skills.py
```

The mirror preserves each composite's nested specialists, references, assets,
and scripts. It only adapts entrypoint directory names for Agent Skills
compatibility; the original DevForge library and its paths remain unchanged.
