# DevForge

A curated skill library for development and autonomous coding agents.

## Skill loading model

DevForge uses progressive loading. Composite skills are lightweight indexes and routers; they select individual specialist skills rather than embedding all their instructions. Agents should load only the selected SKILL.md files and the references required by the current task.

## Composite skills

- [Frontend Craft](.agent/skills/frontend-craft/SKILL.md) — contains seven nested specialist skills and routes frontend work to the smallest relevant set.
- [Motion Engineering](.agent/skills/motion-engineering/SKILL.md) — routes motion work to ten specialist skills, with Awwwards Motion retained as an optional creative extension.
- [Humanization](.agent/skills/humanization/SKILL.md) — Blader rewrites, Shir independently validates, and Sloptrim provides local diagnostics.
- [Search Visibility](.agent/skills/seo/SKILL.md) — the /seo master guides a website through discovery, baseline audit, strategy, phased implementation, and ongoing measurement.

## Sources, imports, and licenses

- [Sources and upstream acknowledgements](SOURCES.md) — central register of upstream Git repositories, external skills, references, and how DevForge uses them.
- [Import manifest](IMPORT_MANIFEST.md) — exact imported skill entrypoint paths and documented migration coverage.
- [Third-party notices](docs/third-party-notices.md) — license and copyright notices for identified third-party materials.

## Imported from PULSE-2.1

The initial migration includes all 89 skill entrypoint files from PULSE-2.1/main (84 unique definitions, preserving duplicate paths), and the complete supporting files for the seven Frontend Craft component skills and ten Motion Engineering component skills, plus the optional Awwwards Motion extension. See [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md) for exact paths and migration coverage.

Other skills outside these composites may still have supporting references, scripts, and assets that are not fully migrated. This is an explicit migration limitation, not a claim that every upstream package runtime has been copied.
