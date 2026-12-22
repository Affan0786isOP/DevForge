# Sources and Upstream Acknowledgements

This document is the central source register for DevForge. It records upstream Git repositories, individual skills, and external reference material that DevForge imports, adapts, combines, or consults.

For exact imported paths and migration coverage, see [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md). For license and copyright notices, see [docs/third-party-notices.md](docs/third-party-notices.md).

## Confirmed upstream repositories

| Upstream repository | DevForge skills / components | Relationship and evidence |
|---|---|---|
| [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert) | `UIForge/color-expert` | Adapted UI colour guidance from pinned commit `5bf7c7704d56bccc6aeea38c36bcf449abe56a6c` under CC BY 4.0; local Python tools and tests are added. See the [source record](.agent/skills/UIForge/color-expert/references/sources.md) for exclusions and references. |
| [mankidev/antialgorithm](https://github.com/mankidev/antialgorithm) | `CreativeForge` | Adapted creative-direction guidance, seed vocabulary and moves tooling; opt-in project-local SQLite history and guarded SVG workers. Pinned to commit `8e00a8ef02820454e02553e4af3f2ab597122455`, plugin 1.1.0; MIT notice retained. |
| [obra/superpowers](https://github.com/obra/superpowers) | `dispatching-parallel-agents`, `finishing-a-development-branch`, `test-driven-development`, `using-git-worktrees`, `using-superpowers`, `brainstorming`, `diagnosing-superpowers`, `subagent-driven-development`, `verification-before-completion`, `writing-plans`, and `code-review-workflow` | Five files remain byte-for-byte identical by Git blob SHA. The additional listed skills are adaptations; `code-review-workflow` combines the requesting- and receiving-review workflows. Compared against upstream commit `22f0b463e7a5e579904dd6211a520321035526f7`. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `ask-sonner`, `break-ui`, `animation-performance`, `animation-vocabulary`, `apple-design`, `emil-design-eng`, `write-swift`, `prototype`, `mobile-native`, `pick-ui-library`, `find-animation-opportunities`, `improve-animations`, `remove-animations`, and `review-animations`; `animation-engineering` combines `animate` and `animate-expo` | Corresponding source files are present at commit `a81dbca07f2217b7103e510c0f13f8d5b017afc9` (with standalone skills updated from `64eb3deb9a`). DevForge versions are adapted or combined, not byte-identical. |
| [Yu-369/VibeCurb](https://github.com/Yu-369/VibeCurb) | `brandkit-gen`, `imagegen-frontend`, `pixel-perfect`, `.agent/skills/visual-redesign`, `awwwards-motion`, and `.agent/skills/landing-page-design` | The landing-page skill combines the upstream `awwwards-hero` and `awwwards-sections` materials. DevForge's copies are edited/adapted, not byte-identical. Source commit: `c324ba7695a3f23229cfe9068e4cbab98a3c38f3`. |
| [alexgreensh/token-optimizer](https://github.com/alexgreensh/token-optimizer) | `token-optimizer`, `token-coach`, `token-dashboard`, `fleet-auditor`, `resume-checkpoint` | Corresponding upstream skills identified. Content has been edited or expanded; Resume Checkpoint's script exactly matches upstream blob `d56ab00b0c264376921b0124b8ce0e9a4acc797c`. Current upstream PolyForm Noncommercial grant is not MIT; historical import permission remains unresolved. |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | The complete SEO skill family: `seo` router and specialists `seo-agentic`, `seo-audit`, `seo-backlinks`, `seo-cluster`, `seo-competitor-pages`, `seo-content`, `seo-content-brief`, `seo-dataforseo`, `seo-drift`, `seo-flow`, `seo-geo`, `seo-google`, `seo-image-gen`, `seo-images`, `seo-page`, `seo-plan`, `seo-programmatic`, `seo-schema`, `seo-sitemap`, `seo-sxo`, and `seo-technical`. | Source family confirmed across the DevForge SEO directory. Specialist metadata identifies AgriciDaniel as author for the adapted 2.5.x skills; `seo-content-brief` credits Puneetindersingh. DevForge's `/seo` lifecycle router is substantially customized. `seo-flow` retains separate attribution to the FLOW framework at [AgriciDaniel/flow](https://github.com/AgriciDaniel/flow). Previously recorded source commit: `468ed5b0d9e3249394783710e54abb02837e326b`. |
| [blader/humanizer](https://github.com/blader/humanizer) | `VoiceForge/blader-rewrite` and legacy `.agent/skills/VoiceForge/legacy-humanizer` package snapshot | `VoiceForge/blader-rewrite` remains an exact byte-for-byte match by Git blob SHA. The legacy `.agent/skills/VoiceForge/legacy-humanizer` package explicitly records `blader` as author, links the canonical repository in its plugin manifest and retained upstream README, and contains a 4.1.0 package snapshot. The current public `main` entrypoint is 4.0.0, so do not call the retained 4.1.0 snapshot byte-identical to current upstream. |
| [shir-danishyar/humanize](https://github.com/shir-danishyar/humanize) | `VoiceForge/shir-validation` | The retained upstream skill file is byte-for-byte identical by Git blob SHA. |
| [seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim) | `VoiceForge/sloptrim-validation` | The retained upstream skill file is byte-for-byte identical by Git blob SHA. |
| [latent-spaces/brag](https://github.com/latent-spaces/brag) | DemoForge composite adaptation and SFX source snapshot | The workflow is an adaptation (approximately 88% normalized word overlap), not byte-identical. The SFX inventory is pinned to commit `06379432a9243c951dfcc051153be18d2d261044` and records 260 Kenney CC0 clips with source Git blob SHA-1 and byte size; nine casino recordings are tracked here and 251 are restored into isolated workspaces when required. The local composite routes to embedded HyperFrames implementation references and optional Earshot/Openverse audio modules. |
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) | DemoForge's optional real-audio workflow | Vendored agent guidance, real-sound references, templates and scripts from pinned release `v0.4.1` (commit `4ac3d2ac2b151e1c23376f9ce7f3047a17050013`), under MIT; see `.agent/skills/DemoForge/references/earshot/LICENSE`. Runtime is installed separately and only for explicit real-audio requests. |
| [udaysharmadev/Gravitas](https://github.com/udaysharmadev/Gravitas) | `gravitas` | Upstream skill identified at `skills/gravitas/SKILL.md`, compared at commit `e0d22cd4f7639b1af3899bc3e70d314b2ae6339a`. The DevForge file is an adapted version, not a byte-for-byte match. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | DemoForge's embedded HyperFrames references: animation, audio, CLI, core, creative, keyframes, registry, and root reference areas | Compared against upstream commit [`9d148d288aa1ea1ad4ea687fc21d92f8b5008286`](https://github.com/heygen-com/hyperframes/tree/9d148d288aa1ea1ad4ea687fc21d92f8b5008286): 121 of 270 files in the embedded reference tree are byte-for-byte identical. The `hyperframes-animation/SKILL.md` entrypoint is an exact match. |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | DemoForge's optional FFmpeg media module | The upstream `SKILL.md`, scripts, references, and MIT licence are vendored verbatim from commit `e710a9a822c13cba25374fc2529f2322eeab501b`. The local wrapper routes source-media preparation and read-only exported-MP4 QA; HyperFrames remains the sole composition and final-render system. Runtime requirements: Python 3.10+, FFmpeg/ffprobe 6.1+. |
| [b-open-io/prompts](https://github.com/b-open-io/prompts) | `bug-hunt` | Adapted from the `/bug-hunt` command and `hunter-skeptic-referee` three-agent workflow. DevForge adds its own root-cause debugging and triage rules. Compared at commit `beb6b1da4ee6e4bf877e9bcf2f21371ab374d01a`. |
| [RusticStack/skills](https://github.com/RusticStack/skills) | `QualityForge/prune-dead-code` | Imported `skills/prune-dead-code/SKILL.md` and `references/hidden-uses.md` at commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`. The skill is retained with its proof-first workflow and MIT notice. |
| [RusticStack/skills](https://github.com/RusticStack/skills) | `QualityForge/prune-dependencies`, `prune-docs-and-comments`, `prune-tests` | Imported each skill and its complete supporting references from the same pinned commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`; MIT licensed. |
| [rewrite-rs/skills](https://github.com/rewrite-rs/skills) | RustForge composite and pinned Rust specialist map | DevForge's router/map are integration materials based on commit `3401e9684565e101c8da6c196f66c01160f77c9a`; upstream specialist files are linked as references, not vendored. BSD-3-Clause; see `docs/third-party-notices.md` and `.agent/skills/RustForge/LICENSE`. |
| [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) | RustForge optional selective acceleration workflow | Adapted agent workflow and runtime references pinned at commit `029942b822119bdbcb8a7762c59d257aec026a51`; runtime and plugins are not vendored or automatically installed. MIT OR Apache-2.0; DevForge elects MIT for the adapted material, see `.agent/skills/RustForge/references/fast-anything/LICENSE-MIT`. |
| [trailheadtechnology/over-engineering](https://github.com/trailheadtechnology/over-engineering) | `over-engineering-review` | Historical exact blob match reported; current local entrypoint differs from upstream. No license grant located in the original skill-addition tree. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `.agent/skills/ui-ux-pro-max` | Imported the Antigravity-compatible skill, searchable datasets, Python search/design-system engine, references, fixtures and tests at commit `a0d04109f4193a04ec6959549cd735d95ecaa90a`; adapted skill/test paths to DevForge's `.agent/skills/` layout. MIT licensed. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `.agent/skills/UIForge/ui-craft` (Impeccable portion) | Imported the Antigravity skill, playbooks, CLI launcher, scripts, detector resources and references at commit `2fc5e1459efbbf06d92c7306517c286bf12490cf`. Production motion remains delegated to AnimForge. Apache-2.0 licensed. |
| [heydamir/unslop](https://github.com/heydamir/unslop) | `.agent/skills/UIForge/ui-craft` (Unslop portion) | DevForge's adapted workflow is incorporated into UI Craft, with references and scripts retained. The source declares CC BY 4.0; retain attribution and comply with that licence. |
| [curiositech/some_claude_skills](https://github.com/curiositech/some_claude_skills) | `.agent/skills/dark-mode-engineering` | Confirmed adapted source: `dark-mode-design-expert/SKILL.md`. DevForge's `references/design.md` has 90% unique-token Jaccard similarity to the upstream skill (425 of 427 upstream unique tokens are present); DevForge adds a separate implementation guide and a routing/engineering wrapper. Upstream file blob: `31fd48fd276036467bccc2e8906cb7f79b7d9fce`. |
| [coco-research/coco](https://github.com/coco-research/coco) | `media-use` | Exact byte-for-byte match by Git blob SHA at `systems/hyperframes/skills/media-use/SKILL.md`. |
| [ItsRealAJ/Never-Get-Hacked-Skill](https://github.com/ItsRealAJ/Never-Get-Hacked-Skill) | `security-audit` | One source for the adapted audit-first governing rule and security posture workflow. Compared at commit `1d933416ff5817b77f5bd8da82bfc568019b6762`. |
| [TracecatHQ/tracecat](https://github.com/TracecatHQ/tracecat) | `security-audit` | Additional source for the trust-boundary, source-evidence, safe-reproduction, and smallest-effective-fix framing. The entrypoint is a composite adaptation; 17 supporting files match upstream blobs at `d10d919d93c5ecb80929512e3181e02104bfae8c`. The upstream skill has its own MIT license (Cloudflare, Inc.), retained with a file inventory. |
| [derHaken/SuperAntigravity](https://github.com/derHaken/SuperAntigravity) | `writing-skills` | Corresponding `skills/writing-skills/SKILL.md` found. DevForge keeps a condensed adaptation of the skill-authoring workflow; it is not byte-identical. |

## Skill-level source relationships

| DevForge skill / area | Upstream relationship |
|---|---|
| `.agent/skills/visual-redesign` | Adapted from the corresponding `Yu-369/VibeCurb` skill. |
| `.agent/skills/landing-page-design` | Composite adaptation of VibeCurb's `awwwards-hero` and `awwwards-sections` materials. |
| `.agent/skills/mobile-native`, `.agent/skills/pick-ui-library`, `prototype`, `find-animation-opportunities`, `improve-animations`, `remove-animations`, `review-animations` | Adapted from corresponding `emilkowalski/skills` entries. |
| `.agent/skills/UIForge/ui-craft` (Unslop portion) | Condensed adaptation of `heydamir/unslop` by Damir Sokolovsky. |
| `.agent/skills/dark-mode-engineering` | Composite adaptation: its `references/design.md` is substantially derived from `curiositech/some_claude_skills`' `dark-mode-design-expert`; the implementation guide and wrapper extend it. |
| `animation-engineering` | Composite adaptation drawing on Emil Kowalski's `animate` and `animate-expo` skills. |
| `awwwards-motion` | Adapted from `Yu-369/VibeCurb`'s Awwwards motion skill. |
| `AnimForge` | DevForge composite router; the underlying animation implementation and review skills have separate upstream mappings. |
| `seo` | The complete router-and-specialist family originates from `AgriciDaniel/claude-seo`. DevForge's `/seo` lifecycle router is substantially rewritten; specialist skills are adapted. `seo-flow` also credits the separate FLOW framework source. |
| `DemoForge` | DevForge composite router adapted from `latent-spaces/brag`; it owns the launch-video lifecycle and selectively routes to embedded HyperFrames implementation specialists plus optional Earshot/Openverse real-audio modules. |
| `demoforge` audio integration | Optional Earshot `v0.4.1` reference/runtime integration and Openverse discovery adapter; not a default DemoForge dependency. |
| `DemoForge/references/ffmpeg` | Local optional wrapper over the pinned FFmpeg source snapshot. It prepares user-supplied media when needed and performs read-only technical QA of the final MP4; it does not compose, mix, render, or re-encode the final DemoForge deliverable. |
| `VoiceForge` | DevForge composite router combining Blader rewriting, Shir validation, and Sloptrim diagnostics. |
| `token-optimizer` family | Five corresponding upstream skills identified in `alexgreensh/token-optimizer`; top-level and nested copies should be reconciled during a later deduplication/provenance pass. |
| `AutoForge/brainstorming`, `AutoForge/finishing-a-development-branch`, `AutoForge/test-driven-development`, `AutoForge/using-git-worktrees`, `AutoForge/verification-before-completion`, and `AutoForge/writing-plans` | Adapted from corresponding `obra/superpowers` skills; canonical paths are nested under `.agent/skills/AutoForge/`. `diagnosing-superpowers` and the subagent skills remain separately owned. |
| `code-review-workflow` | Composite adaptation of `obra/superpowers` requesting-code-review and receiving-code-review workflows. |
| `bug-hunt` | Adapted from `b-open-io/prompts`' Hunter / Skeptic / Referee skill and `/bug-hunt` command. |
| `QualityForge/prune-dead-code` | Imported from `RusticStack/skills` at pinned commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`; entrypoint and hidden-use reference are retained. |
| `over-engineering-review` | Historical exact match with `trailheadtechnology/over-engineering`; current file differs, and redistribution permission remains unverified. |
| `security-audit` | Composite adaptation drawing on `ItsRealAJ/Never-Get-Hacked-Skill` and `TracecatHQ/tracecat`. |
| `media-use` | Exact file match with `coco-research/coco`'s HyperFrames `media-use` skill. |
| `writing-skills` | Condensed adaptation corresponding to `derHaken/SuperAntigravity`'s writing-skills guide. |
| Superpowers development workflow | Five exact skill-file matches confirmed. Other similarly named workflow skills are recorded individually above as adaptations where matched. Six lifecycle specialists now live under `.agent/skills/AutoForge/`; `writing-good-tests.md` is restored from the pinned upstream tree. |
| `VoiceForge/legacy-humanizer` (legacy package) | Retained `blader/humanizer` v4.1.0 package snapshot, with explicit upstream metadata. Current `SKILL.md` is a legacy entrypoint; use the VoiceForge composite for current rewriting. |
| [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | AutoForge's inline ADHD-aware interaction mode | Adapted from `skills/i-have-adhd/SKILL.md`, pinned to commit `bc3cc3caab7f4c296ac1fc8ad6b36797bee03825`, under MIT. The mode is always active by default in AutoForge, without an activation command; its presentation rules are adapted to preserve DevForge's approval, safety, specialist-ownership, and agent-harness constraints. |

## DevForge composite routers

- `.agent/skills/AutoForge/SKILL.md` — universal intake and routing orchestrator authored for DevForge; its six development specialists retain their individual upstream relationships. The owner-authored project-precontext procedure is integrated directly into the software-development lane and does not run for non-development routes. The separately owned `doc-audit-sync` skill is a conditional fallback only when required project documentation is missing or inaccessible.

These are local routing/orchestration entrypoints assembled around specialist skills in the repository. Their component skill origins are recorded separately above; no single external upstream is asserted for the router file itself.

- `.agent/skills/VoiceForge/SKILL.md`
- `.agent/skills/AnimForge/SKILL.md`
- `.agent/skills/DemoForge/SKILL.md`

- `.agent/skills/RustForge/SKILL.md` — Rust-specific composite router and reference map based on `rewrite-rs/skills`; upstream specialists are external pinned references, not local entrypoints.
- `.agent/skills/QualityForge/SKILL.md` — DevForge-authored quality router. Its eight nested specialists retain their individual source relationships documented above; the router does not claim a single external upstream.
- Supporting files absent from DevForge's prior tree were recovered from the matching paths in [Affan0786isOP/PULSE-2.1](https://github.com/Affan0786isOP/PULSE-2.1). PULSE-2.1 is recorded as a recovery mirror only, not as the original author or upstream source for these materials. Original upstream attribution and pinned source evidence for Bug Hunt, Code Review Workflow, Prune Dead Code, Over-Engineering Review, and Security Audit remain as recorded in the tables above.

## Authored in DevForge

The following skills were identified by the project owner as original work and are not treated as imports:

- AutoForge's inline project-precontext procedure in `.agent/skills/AutoForge/SKILL.md` (formerly maintained as a separate nested skill).
- `.agent/skills/doc-audit-sync/SKILL.md`
- `.agent/skills/screenshot-driven-ui/SKILL.md`
- `.agent/skills/3DForge/blender-python/SKILL.md` and `.agent/skills/3DForge/blender-python/references/procedural-patterns.md`
- `.agent/skills/DemoForge/references/production-craft-standard.md` — locally authored editor-grade production and release standard; its Claude mirror is byte-identical.
- DemoForge's `scripts/sync_sfx_assets.py`, `scripts/run_hyperframes_render_tests.py`, and `scripts/test_validator_integration.py` are locally authored. The existing `validate_run.py` and `test_validate_run.py` were extended. Their canonical/Claude counterparts are verified by blob SHA and CI byte comparisons.

## Skills with no confirmed upstream source yet

The following two current, non-router skill definitions still have no confirmed upstream source after this pass. **Not found does not mean original**; it means no reliable upstream match has been established yet.

- `.agent/skills/AnimForge/scroll-animations/SKILL.md`
- `.agent/skills/project-intelligence/SKILL.md`

### Candidate checked but not confirmed

- [oakoss/agent-skills — scroll-animations.md](https://github.com/oakoss/agent-skills/blob/main/skills/motion/references/scroll-animations.md) was compared with `.agent/skills/AnimForge/scroll-animations/SKILL.md`. Both discuss scroll-triggered and scroll-linked motion, but the DevForge skill has no long exact matching lines, only 42% unique-token containment of the candidate source, and a different implementation focus (CSS scroll timelines, Intersection Observer, accessibility, and motion-policy integration). This is insufficient evidence to attribute DevForge's skill to this file. It may be a related technical reference, not a confirmed origin.

The two supporting references `AutoForge/brainstorming/references/process-flow.md` and `AutoForge/verification-before-completion/references/change-review.md` are DevForge-authored local guidance, not upstream imports.

## What counts as a source

- **Exact match**: file content is byte-for-byte identical to an upstream file, verified by Git blob SHA.
- **Adapted / strong match**: a corresponding upstream skill is identified, but DevForge's content differs.
- **Composite**: multiple upstream skills or projects form one DevForge workflow.
- **Reference**: consulted for guidance, without necessarily copying its files.
- **Unverified**: no reliable upstream origin has yet been established.
- **Local**: authored for DevForge; no external upstream is asserted.

## Provenance and maintenance policy

1. Add an entry whenever an external repository, skill, reference, script, template, or asset is introduced.
2. Record the canonical repository URL, exact skill/file path, pinned commit or release where practical, license, relationship (imported/adapted/combined/reference), and DevForge destination path.
3. Keep copyright and license text in [docs/third-party-notices.md](docs/third-party-notices.md); this register is an index, not a substitute for license notices.
4. When a source is removed or replaced, update this register and the import manifest in the same change.
5. Do not describe this register as exhaustive until every current skill entrypoint and supporting file has been checked for upstream provenance.

## Audit status

At the 3JSForge migration, the canonical tree contains 114 DevForge entrypoints plus one retained FFmpeg source snapshot; the Claude mirror contains the corresponding entrypoints. See IMPORT_MANIFEST.md for the current inventory. Previously recorded byte-identity statistics are historical; CI verifies changed mirror packages.

### DemoForge support provenance counts

- One locally authored `production-craft-standard.md` supporting reference is mirrored byte-for-byte; it does not change the 113-skill-entrypoint count.
- The SFX manifest inventories 260 source assets: 9 audio files are version-controlled and 251 are restored on demand. Every manifest entry records its source path, Git blob SHA-1 and expected byte size.
- Three new local scripts were added (`sync_sfx_assets.py`, `run_hyperframes_render_tests.py`, `test_validator_integration.py`); two existing validator files (`validate_run.py`, `test_validate_run.py`) were extended. All five have canonical/Claude mirror pairs and are covered by byte-comparison CI.
- CI renders four actual HyperFrames audio modes and publishes output media/evidence as a temporary artifact rather than committing generated MP4/JPEG binaries.


## AgentForge provenance

- `.agent/skills/AgentForge/SKILL.md` and the four shared orchestration references are DevForge-authored, informed by the following reference-only sources. No source code or substantial text from these repositories was vendored:
  - [vmitsaras/Agent-Skills — Subagent Delegation Router](https://github.com/vmitsaras/Agent-Skills/tree/main/skills/project-planning/subagent-delegation-router): delegation fit, decomposition, dependency mapping, and ownership.
  - [SkillMedev/skills — Agent Orchestration](https://github.com/SkillMedev/skills/tree/main/skills/agent-orchestration): topology, execution budgets, and failure handling.
  - [aws-solutions/konductor — Delegation Protocol](https://github.com/aws-solutions/konductor/tree/main/skills/delegation-protocol): structured delegation contracts; runtime registry assumptions excluded.
  - [Chrike/coding-agent-skills — Agent Workflow](https://github.com/Chrike/coding-agent-skills/tree/main/skills/agent-workflow): evidence handoffs, ownership, coordination, and verification.
  - [provencher/codex-skills — Orchestrate](https://github.com/provencher/codex-skills/tree/main/orchestrate): coordinator decomposition and synthesis patterns.
  - [Moeblack/subagent-orchestration-skill](https://github.com/Moeblack/subagent-orchestration-skill): runtime-independent serial fallback patterns.
- `.agent/skills/AgentForge/subagent-driven-development/` is adapted from [obra/superpowers](https://github.com/obra/superpowers), pinned to commit `22f0b463e7a5e579904dd6211a520321035526f7`. Its task loop, prompts, and missing references are adapted for DevForge; upstream scripts were inspected but not copied. License notice is in `docs/third-party-notices.md`.
- `.agent/skills/AgentForge/dispatching-parallel-agents/SKILL.md` is adapted for host-verified concurrent dispatch from the Superpowers-derived skill: capability-aware sequential fallback, explicit ownership, and risk-scaled verification replace runtime-specific assumptions.


## REAForge — REA (MIT)

- DevForge's `.agent/skills/REAForge/SKILL.md` is a local, capability-first composite router. It routes to six adapted REA entrypoints while preserving each upstream specialist's responsibility and evidence rules.
- Source: [morluto/rea](https://github.com/morluto/rea), pinned to commit `9258370c14e8dd5ea11b4c9aa57843e65bd72dd9` (2026-12-01), skill snapshot version `63`.
- Adapted entrypoints: `.agents/skills/reverse-engineer-anything/SKILL.md`, `.agents/skills/rea-analysis-optimization/SKILL.md`, `.agents/skills/rea-bug-fix/SKILL.md`, `.agents/skills/rea-changelog-update/SKILL.md`, `.agents/skills/rea-ci-tests-audit/SKILL.md`, and `.agents/skills/rea-tool-design/SKILL.md`. DevForge integration notes were added, and source-relative links to REA root documentation were converted to pinned upstream links.
- Supporting references preserve the eight `reverse-engineer-anything` reference files, the `rea-analysis-optimization` Kuna case study, and the `rea-ci-tests-audit` measurement/CI guide. The upstream disclaimer is retained at `.agent/skills/REAForge/references/responsible-use.md`. Internal reference links remain local; REA documentation/source links are pinned to the same commit.
- Host-specific `agents/openai.yaml` files, runtime source, npm packages, provider binaries, vendor executables, and the broader upstream dependency/license inventory were inspected but not imported. REA setup and tool registration are not performed by this skill.
- The upstream MIT license and copyright notice are retained at `.agent/skills/REAForge/LICENSE`; complete license terms are also recorded in `docs/third-party-notices.md`.


## Historical 3DForge — selected game, web 3D, DCC, and shader guidance (superseded)

- The former DevForge `.agent/skills/3DForge/SKILL.md` was a local composite router with 11 focused nested entrypoints. The content is selectively adapted and condensed for DevForge's native-capability-first design, progressive loading, runtime-neutral routing, and target-specific verification; it is not a byte-for-byte import of any upstream skill.
- Game-development source: [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills/tree/111c923e6f2dd4ce293265af55662f1c36deb823), pinned to commit `111c923e6f2dd4ce293265af55662f1c36deb823`. Used as foundational game-engine coverage; absolute performance targets were converted to target-dependent guidance.
- Web 3D source: [emalorenzo/three-agent-skills](https://github.com/emalorenzo/three-agent-skills/tree/f950f95ae3b13581546e6d6d8b2f88a08eb3e577). Three.js and R3F are separate entrypoints. This integration retains concise routing and lifecycle/performance rules rather than duplicating large compiled guides.
- Modeling source: [omer-metin/skills-for-antigravity](https://github.com/omer-metin/skills-for-antigravity/tree/e8dcf4e8737921a10088bd5c9eb65e81f74c051f). Topology, UV, retopology, and export ideas were adapted; fixed topology rules were downgraded to review heuristics.
- Asset pipeline source: [MonumentalSystems/Atlas-Agent-Teams](https://github.com/MonumentalSystems/Atlas-Agent-Teams/tree/826a409e23fde79a322d8e7680d0a23ff5cad9d5). Only relevant asset workflow/role boundaries were synthesized; generic overlapping skills, hard-coded Claude tool names, telemetry, and inactive MCP configuration were not imported.
- Blender Python: `.agent/skills/3DForge/blender-python/` and its procedural reference are locally authored guidance. The official [Python API quickstart](https://docs.blender.org/api/current/info_quickstart.html), [BMesh API](https://docs.blender.org/api/current/bmesh.html), and [Blender 4.0 Python API release notes](https://developer.blender.org/docs/release_notes/4.0/python_api/) are technical references only; no third-party Blender skill or runtime was imported.
- Shader source: [TheMystic07/OpenWalc](https://github.com/TheMystic07/OpenWalc/tree/40398699ec16c1cd66c35bc1232fe8a0448472de). GLSL/HLSL/ShaderLab and optimization concepts were adapted; compiler/GPU-dependent rules are diagnostic prompts, not automatic defect tests.
- Excluded from v1: [phuetz/code-buddy](https://github.com/phuetz/code-buddy) BlenderProc synthetic-data automation (specialized pipeline and BSL-1.1), and [clawd-maf/cad-agent](https://github.com/clawd-maf/cad-agent) / CAD-agent runtime (separate CAD service and restrictive Perimeter license). CAD/printing remains outside 3DForge scope.
- The imported guidance is selectively adapted, not copied verbatim. The central third-party notice records identified licenses and attribution; no upstream runtime, executable, or proprietary service was vendored.

## 3JSForge — native Three.js

- [CloudAI-X/threejs-skills](https://github.com/cloudai-x/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95), MIT, pinned at `0e181866f095b5f06d005133876e926515390d95`. Twelve native specialists adapted into progressive reference files and DevForge wrappers. React Three Fiber and its related examples are excluded. Source blob hashes, specific exclusions and adaptation details appear in [.agent/skills/3JSForge/PROVENANCE.md](.agent/skills/3JSForge/PROVENANCE.md). Retain the [MIT license](.agent/skills/3JSForge/LICENSE). The upstream r186 baseline is version-specific; actual downstream installed versions govern. No runtime is vendored.
- Preserve applicable Three.js lifecycle, rendering, asset and shader rules from the former 3DForge, with its historical attribution retained above.

## Scrolltide AI Studio

- [scrolltide/ai-studio-skill](https://github.com/scrolltide/ai-studio-skill), pinned at [c8f31ea93ee21ffc1531f7acdcc9a76d9775f062](https://github.com/scrolltide/ai-studio-skill/commit/c8f31ea93ee21ffc1531f7acdcc9a76d9775f062): MIT-licensed pattern and QA adaptation in AnimForge's existing scroll-animations specialist; adapted scrollshot runner with original fixtures. Restricted template builds, media, full-source prompts and marketplace metadata excluded. See [.agent/skills/AnimForge/scroll-animations/PROVENANCE.md](.agent/skills/AnimForge/scroll-animations/PROVENANCE.md).
