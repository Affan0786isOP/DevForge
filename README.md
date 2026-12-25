# DevForge

A curated skill library for development and autonomous coding agents.

**For AI agents** — Start with [AutoForge](.agent/skills/AutoForge/SKILL.md) once. Follow its routing directory to the relevant owner and read the applicable safeguards before acting. GitHub read access is sufficient.

## Skill loading model

DevForge uses progressive loading and a universal AutoForge intake/dispatch layer. Every directly invoked skill routes through AutoForge once; AutoForge then hands control to the smallest owning domain workflow. Only software-project work enters the full development lifecycle and its inline project-precontext procedure. Specialists retain their own procedures, safety limits, and verification standards.

## Composite skills

- [RobloxForge](.agent/skills/RobloxForge/SKILL.md) — eight specialists cover game design, world building, cinematics, UI, Studio implementation, discovery, retention and monetization. See [research and sample requests](docs/robloxforge-research.md).
- [3JSForge](.agent/skills/3JSForge/SKILL.md) — native Three.js-only router for WebGL/WebGPU, scene engineering, shaders/TSL, interaction, animation, asset loading and measured optimization; 12 pinned-source specialists with progressive references.
- [QualityForge](.agent/skills/QualityForge/SKILL.md) — routes bug hunting, code review, dead-code analysis, over-engineering assessment, and security auditing to eight independently invocable specialists; security audit retains its dedicated safety workflow.
- [REAForge](.agent/skills/REAForge/SKILL.md) — routes authorized reverse-engineering work through REA's shipped-artifact and runtime-evidence workflow, with focused specialists for REA tool design, defects, performance, CI/tests, and release notes. Includes pinned references and the MIT notice; it does not install REA or its analysis engines.
- [RustForge](.agent/skills/RustForge/SKILL.md) — Rust-specific decision router for idioms, ownership, API/type/error design, async/concurrency, unsafe, testing/review, performance, docs, supply chain, and porting. Loads only the relevant pinned upstream reference; optional fast-anything tooling supports profiling, parity replay and reversible selective Rust acceleration of supported non-Rust workloads. AutoForge retains the software lifecycle; no runtime is installed automatically.
- [AgentForge](.agent/skills/AgentForge/SKILL.md) — coordinates delegation, task decomposition, agent topology, handoffs, failure recovery, and independent verification. It routes to nested Subagent-Driven Development and Parallel Dispatch specialists.

- [AutoForge](.agent/skills/AutoForge/SKILL.md) — universal intake, dispatch, and software-development lifecycle. Prefers active-agent native capabilities for design, planning, testing, review, Git, and isolation while preserving DevForge-specific approvals, test-first expectations, verification evidence, and integration authorization. Contains mandatory project precontext for software work and always-active interaction defaults.
- [Visual Companion](.agent/skills/AutoForge/visual-companion/SKILL.md) — optional browser-based interactive mockups and visual comparisons when native visual tooling is insufficient.

- [AnimForge](.agent/skills/AnimForge/SKILL.md) — contains nine nested specialist skills, including cinematic scroll patterns and optional desktop/mobile checkpoint verification adapted from Scrolltide AI Studio; Awwwards Motion remains an optional creative extension.
- [VoiceForge](.agent/skills/VoiceForge/SKILL.md) — Blader rewrites, Shir independently validates, Sloptrim provides local diagnostics, and the legacy Humanizer package is retained as a nested compatibility reference.
- [RankForge](.agent/skills/RankForge/SKILL.md) — the /rankforge master guides a website through discovery, baseline audit, strategy, phased implementation, and ongoing measurement.
- [DemoForge](.agent/skills/DemoForge/SKILL.md) — the launch-video production composite, governed by an [editor-grade craft and reliability standard](.agent/skills/DemoForge/references/production-craft-standard.md), with a hash-verified 260-clip CC0 SFX catalogue, real HyperFrames render tests across four audio modes, optional Earshot/Openverse modules, and FFmpeg/ffprobe read-only export QA. HyperFrames remains the sole composition, audio-mix, and final-render system.
- [UIForge](.agent/skills/UIForge/SKILL.md) — routes frontend design, UI craft (`ui-craft`, combining Impeccable, Unslop, and Emil Design Engineering), landing pages, redesigns, prototyping, pixel-perfect recreation, dark mode, mobile web, stress testing, library selection, colour palettes and measured contrast (`color-expert`), and interface audits to 13 nested specialists.
## Creative direction

- [CreativeForge](.agent/skills/CreativeForge/SKILL.md) — selective, context-driven originality for open naming, ideas, visual direction, motion concepts and new creative copy; adapted from AntiAlgorithm. Existing domain skills retain production and verification ownership. Optional local seeds, project-isolated history and guarded SVG tools; stateless by default.

## Engineering and skill-authoring guidelines

- [Native-Capability-First Skill Design](docs/skill-design-guidelines.md) — canonical policy for auditing, creating, and optimizing skills around verified native AI capabilities while preserving DevForge-specific standards and unique functionality.
- [Minimal & Robust Engineering](.agent/rules/minimal-robust-engineering.md) — repository-wide KISS, DRY, YAGNI, preservation, and scope invariants.

## Sources, imports, and licenses

- [Sources and upstream acknowledgements](SOURCES.md) — central register of upstream Git repositories, external skills, references, and how DevForge uses them.
- [Import manifest](IMPORT_MANIFEST.md) — exact imported skill entrypoint paths and documented migration coverage.
- [Third-party notices](docs/third-party-notices.md) — license and copyright notices for identified third-party materials.

## Migration coverage

The import manifest records migrated skill entrypoints, composite skill structures, supporting references, assets, and known migration limitations. See [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md) for exact paths and coverage details.

## Component reuse

[ComponentForge](https://github.com/Affan0786isOP/ComponentForge) supplies copyable web components. AutoForge and UIForge share [one selective lookup](.agent/skills/AutoForge/references/componentforge.md) for relevant frontend tasks.

## Native routing preview

Use the [offline commands and manual fallback](docs/native-routing.md) to accelerate lookup. Automatic classification remains advisory. See the [independent AI evaluation and open human-validation gate](evaluation/README.md).
