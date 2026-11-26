# DevForge

A curated skill library for development and autonomous coding agents.

## Skill loading model

DevForge uses progressive loading. Composite skills are lightweight indexes and routers; they select individual specialist skills rather than embedding all their instructions. Agents should load only the selected SKILL.md files and the references required by the current task.

## Composite skills

- [QualityForge](.agent/skills/QualityForge/SKILL.md) — routes bug hunting, code review, dead-code analysis, over-engineering assessment, and security auditing to eight independently invocable specialists; security audit retains its dedicated safety workflow.
- [AgentForge](.agent/skills/AgentForge/SKILL.md) — coordinates delegation, task decomposition, agent topology, handoffs, failure recovery, and independent verification. It routes to nested Subagent-Driven Development and Parallel Dispatch specialists.

- [AutoForge](.agent/skills/AutoForge/SKILL.md) — coordinates the software-development lifecycle through focused specialists for design, planning, TDD, verification, and branch completion. Runs Precontext on every activation; uses Doc Audit Sync only when required project documentation is unavailable.

- [AnimForge](.agent/skills/AnimForge/SKILL.md) — contains nine nested specialist skills, with Awwwards Motion retained as an optional creative extension.
- [VoiceForge](.agent/skills/VoiceForge/SKILL.md) — Blader rewrites, Shir independently validates, Sloptrim provides local diagnostics, and the legacy Humanizer package is retained as a nested compatibility reference.
- [RankForge](.agent/skills/RankForge/SKILL.md) — the /rankforge master guides a website through discovery, baseline audit, strategy, phased implementation, and ongoing measurement.
- [DemoForge](.agent/skills/DemoForge/SKILL.md) — the single launch-video composite owns planning and delivery, routing selectively to embedded HyperFrames specialists and optional Earshot/Openverse audio modules.

## Standalone frontend skills

- [UI UX Pro Max](.agent/skills/ui-ux-pro-max/SKILL.md) — searchable design-system intelligence, palettes, typography, UX guidance and stack-specific references.
- [Impeccable](.agent/skills/impeccable/SKILL.md) — focused design commands, critique, technical audits, polish, hardening and deterministic design detection.
- [Unslop](.agent/skills/unslop/SKILL.md) — product-specific anti-generic design diagnosis and refinement.
- [Landing Page Design](.agent/skills/landing-page-design/SKILL.md) — high-impact landing-page and hero composition.
- [Visual Redesign](.agent/skills/visual-redesign/SKILL.md) — behavior-preserving redesign of existing interfaces.
- [Prototype](.agent/skills/prototype/SKILL.md) — isolated, interactive exploration of genuinely different UI variants.
- [Pixel Perfect](.agent/skills/pixel-perfect/SKILL.md) — high-fidelity UI recreation from visual references.
- [Apple Design](.agent/skills/apple-design/SKILL.md) — direct manipulation and Apple-inspired interaction principles.
- [Emil Design Engineering](.agent/skills/emil-design-eng/SKILL.md) — component craft and micro-interaction design.
- [Break UI](.agent/skills/break-ui/SKILL.md) — request-driven adversarial layout and data stress testing.
- [Dark Mode Engineering](.agent/skills/dark-mode-engineering/SKILL.md) — dark-theme implementation and auditing.
- [Mobile Native](.agent/skills/mobile-native/SKILL.md) — phone-browser behavior and real-device verification.
- [Pick UI Library](.agent/skills/pick-ui-library/SKILL.md) — opt-in UI-library evaluation.
- [Web Design Guidelines](.agent/skills/web-design-guidelines/SKILL.md) — read-only audits against current Vercel interface guidelines.
## Sources, imports, and licenses

- [Sources and upstream acknowledgements](SOURCES.md) — central register of upstream Git repositories, external skills, references, and how DevForge uses them.
- [Import manifest](IMPORT_MANIFEST.md) — exact imported skill entrypoint paths and documented migration coverage.
- [Third-party notices](docs/third-party-notices.md) — license and copyright notices for identified third-party materials.

## Migration coverage

The import manifest records migrated skill entrypoints, composite skill structures, supporting references, assets, and known migration limitations. See [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md) for exact paths and coverage details.
