# Sources and Upstream Acknowledgements

See the [current integration record](docs/integration-record.md) for revised pins, retained adaptations and exclusions. Earlier migration entries describe their original revisions.


This document is the central source register for DevForge. It records upstream Git repositories, individual skills, and external reference material that DevForge imports, adapts, combines, or consults. For repository-linked frontend component discovery, see the single [UIForge upstream catalogue](.agent/skills/UIForge/references/componentforge.md); its providers are references, not imported packages.

For exact imported paths and migration coverage, see [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md). For license and copyright notices, see [docs/third-party-notices.md](docs/third-party-notices.md).

## Confirmed upstream repositories

| Upstream repository | DevForge skills / components | Relationship and evidence |
|---|---|---|
| [meodai/skill.color-expert](https://github.com/meodai/skill.color-expert) | `UIForge/color-expert` | Adapted UI colour guidance from pinned commit `5bf7c7704d56bccc6aeea38c36bcf449abe56a6c` under CC BY 4.0; local Python tools and tests are added. See the [source record](.agent/skills/UIForge/color-expert/references/sources.md) for exclusions and references. |
| [mankidev/antialgorithm](https://github.com/mankidev/antialgorithm) | `CreativeForge` | Adapted creative-direction guidance, seed vocabulary and moves tooling; opt-in project-local SQLite history and guarded SVG workers. Pinned to commit `8e00a8ef02820454e02553e4af3f2ab597122455`, plugin 1.1.0; MIT notice retained. |
| [obra/superpowers](https://github.com/obra/superpowers) | `AgentForge/references/orchestration-patterns.md` (formerly `AgentForge/dispatching-parallel-agents`, alias kept), `AgentForge/subagent-driven-development`, `AutoForge/finishing-a-development-branch`, `AutoForge/test-driven-development`, `AutoForge/using-git-worktrees`, and `QualityForge/code-review-workflow` | Current integration tracks v7.1.0 (`522986da`; see [integration record](docs/integration-record.md)). Earlier migration baseline: `22f0b463e7a5e579904dd6211a520321035526f7` (`brainstorming`, `writing-plans`, and `verification-before-completion` were consolidated into `AutoForge/SKILL.md`; `diagnosing-superpowers` and `using-superpowers` were removed in `aa2c402`). |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `ask-sonner`, `write-swift`, `UIForge/break-ui`, `UIForge/apple-design`, `UIForge/prototype`, `UIForge/mobile-native`, `UIForge/pick-ui-library`, `UIForge/ui-craft` (component craft), `AnimForge/animation-performance`, `AnimForge/animation-vocabulary`, `AnimForge/improve-animations` (includes former `find-animation-opportunities` as `find` mode), `AnimForge/remove-animations`, `AnimForge/review-animations`, and `AnimForge/animation-engineering` (combines `animate` and `animate-expo`) | Current integration uses selected updates from `82d613b2` plus `f5ea3bc` for `apple-design` and `mobile-native` (see [integration record](docs/integration-record.md)). Earlier comparison pins: `a81dbca07f2217b7103e510c0f13f8d5b017afc9` (with standalone skills previously updated from `64eb3deb9a`). DevForge versions are adapted or combined, not byte-identical. |
| [Yu-369/VibeCurb](https://github.com/Yu-369/VibeCurb) | `brandkit-gen`, `imagegen-frontend`, `.agent/skills/UIForge/pixel-perfect`, `.agent/skills/UIForge/visual-redesign`, `.agent/skills/AnimForge/awwwards-motion`, and `.agent/skills/UIForge/landing-page-design` | The landing-page skill combines the upstream `awwwards-hero` and `awwwards-sections` materials. DevForge's copies are edited/adapted, not byte-identical. Source commit: `c324ba7695a3f23229cfe9068e4cbab98a3c38f3`. |
| Token Optimizer | Historical | The restricted Resume Checkpoint import was replaced by a local handoff workflow. |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | The RankForge SEO skill family: `rankforge` router and 18 specialists (`seo-agentic`, `seo-audit`, `seo-backlinks`, `seo-cluster`, `seo-content`, `seo-content-brief`, `seo-dataforseo`, `seo-drift`, `seo-geo`, `seo-google`, `seo-images`, `seo-page`, `seo-plan`, `seo-programmatic`, `seo-schema`, `seo-sitemap`, `seo-sxo`, and `seo-technical`). | Source family confirmed across the DevForge SEO directory. Specialist metadata identifies AgriciDaniel as author for the adapted 2.5.x skills; `seo-content-brief` credits Puneetindersingh. DevForge's `/rankforge` lifecycle router is substantially customized. `seo-page`, `seo-schema` and `seo-technical` descend from claude-seo base `3013278` (v2.5.0) and were compared with `f599db7` (3.0.0), but remain a partial 2.5.0 adaptation. Former specialists `seo-competitor-pages`, `seo-image-gen`, and `seo-flow` are retired into `seo-content-brief`, `seo-images`, and the RankForge lifecycle (aliases retained); FLOW attribution remains for [AgriciDaniel/flow](https://github.com/AgriciDaniel/flow). Current integration incorporates selected `f599db7b` changes (see [integration record](docs/integration-record.md)); previously recorded source commit: `468ed5b0d9e3249394783710e54abb02837e326b`. |
| [blader/humanizer](https://github.com/blader/humanizer) | `VoiceForge/blader-rewrite` (former `VoiceForge/legacy-humanizer` retired; `humanizer` aliases to `voiceforge`) | Current integration tracks Blader v5.0.2 (see [integration record](docs/integration-record.md)). Historically, `VoiceForge/blader-rewrite` matched upstream by Git blob SHA and the retired `VoiceForge/legacy-humanizer` held DevForge's derivative package (`4.1.0` local version label, not an upstream release); its unique rules are migrated into `VoiceForge/blader-rewrite/SKILL.md`. |
| [shir-danishyar/humanize](https://github.com/shir-danishyar/humanize) | `VoiceForge/shir-validation` | The retained upstream skill file is byte-for-byte identical by Git blob SHA. |
| [seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim) | `VoiceForge/sloptrim-validation` | Current integration tracks Sloptrim v0.9.10 (`c336e6f`; see [integration record](docs/integration-record.md)). Historically, the retained upstream skill file matched by Git blob SHA. |
| [latent-spaces/brag](https://github.com/latent-spaces/brag) | DemoForge composite adaptation and SFX source snapshot | The workflow is an adaptation, not byte-identical. The SFX inventory is pinned to commit `06379432a9243c951dfcc051153be18d2d261044` and records 260 Kenney CC0 clips with source Git blob SHA-1 and byte size; nine casino recordings are tracked here and 251 are restored into isolated workspaces when required. The local composite routes to embedded HyperFrames implementation references and optional Earshot/Openverse audio modules. |
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) | DemoForge's optional real-audio workflow | Vendored agent guidance, real-sound references, templates and scripts from pinned release `v1.0.0` (commit `7a7f7c5c70d4a763a1eca4b3666af7c77e313f97`), under MIT; see `.agent/skills/DemoForge/references/earshot/LICENSE`. Runtime is installed separately and only for explicit real-audio requests. |
| [udaysharmadev/Gravitas](https://github.com/udaysharmadev/Gravitas) | `gravitas` | Upstream skill adapted from commit `65143747d0e68109faab43b81214d5b695d944bf` (see `.agent/skills/gravitas/PROVENANCE.md`; previously compared at `e0d22cd4f7639b1af3899bc3e70d314b2ae6339a`). The DevForge file is an adapted version, not a byte-for-byte match. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | DemoForge's embedded HyperFrames references (animation, audio, CLI, core, creative, keyframes, registry, and root) and standalone `media-use` | DemoForge follows the HyperFrames `0.10.63` contract with selected modules (see [integration record](docs/integration-record.md)); earlier reference comparison baseline: [`9d148d288aa1ea1ad4ea687fc21d92f8b5008286`](https://github.com/heygen-com/hyperframes/tree/9d148d288aa1ea1ad4ea687fc21d92f8b5008286). Standalone `media-use` uses base `3704863d` with selected privacy changes from `2d96e28f` and local opt-in controls (see `.agent/skills/media-use/PROVENANCE.md`). |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | DemoForge's optional FFmpeg media module | The upstream `SKILL.md`, scripts, references, and MIT licence are vendored verbatim from commit `6e452fe4f3f1d15787a02c061e4a7736bf1fa2b6`. The local wrapper routes source-media preparation and read-only exported-MP4 QA; HyperFrames remains the sole composition and final-render system. Runtime requirements: Python 3.10+, FFmpeg/ffprobe 6.1+. |
| b-open-io/prompts | Historical | The adapted `bug-hunt` entrypoint and its three stage prompts were removed because the upstream repository supplies no license file. DevForge wrote a replacement from a functional description. |
| [RusticStack/skills](https://github.com/RusticStack/skills) | `QualityForge/prune-dead-code`, `QualityForge/prune-dependencies`, `QualityForge/prune-docs-and-comments`, and `QualityForge/prune-tests` | Imported all four skills and their complete supporting references from pinned commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`; proof-first workflows retained; MIT licensed. |
| [rewrite-rs/skills](https://github.com/rewrite-rs/skills) | RustForge composite and pinned Rust specialist map | DevForge's router/map are integration materials based on commit `3401e9684565e101c8da6c196f66c01160f77c9a`; upstream specialist files are linked as references, not vendored. BSD-3-Clause; see `docs/third-party-notices.md` and `.agent/skills/RustForge/LICENSE`. |
| [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) | RustForge optional selective acceleration workflow | Adapted agent workflow and runtime references pinned at release v3.5.0, commit `14d771da5b56ac737a2d9a798f3069d9a1c118f2` (previously 3.2.0 and 1.6.0); runtime, skills and plugins are not vendored or automatically installed. MIT OR Apache-2.0; DevForge elects MIT for the adapted material, see `.agent/skills/RustForge/references/fast-anything/LICENSE-MIT`. |
| Trailhead Technology | Historical | The copied review (`trailheadtechnology/over-engineering`) was replaced with original DevForge guidance. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `.agent/skills/UIForge/ui-ux-pro-max` | Imported the Antigravity-compatible skill, searchable datasets, Python search/design-system engine, references, fixtures and tests at commit `d18aea91eae076fc7259ac546a4774b6c2f25752`; adapted skill/test paths to DevForge's `.agent/skills/` layout. MIT licensed. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `.agent/skills/UIForge/ui-craft` | Imported the Antigravity skill, playbooks, CLI launcher, scripts, detector resources and references at commit `d2467a4db581015a38ace64c73ed188ce4e1fd00`. Production motion remains delegated to AnimForge. Apache-2.0 licensed. |
| [heydamir/unslop](https://github.com/heydamir/unslop) | `UIForge/ui-craft` | Adapted review and verification material within the Impeccable composite, pinned to `7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd`, CC BY 4.0; see `.agent/skills/UIForge/ui-craft/NOTICE.txt`. |
| [curiositech/some_claude_skills](https://github.com/curiositech/some_claude_skills) | `.agent/skills/UIForge/dark-mode-engineering` | Historical source: `dark-mode-design-expert/SKILL.md` (blob `31fd48fd276036467bccc2e8906cb7f79b7d9fce`). `references/design.md` has since been rewritten and is no longer substantially derived from `curiositech`; the MIT licence file is retained alongside it. |
| [ItsRealAJ/Never-Get-Hacked-Skill](https://github.com/ItsRealAJ/Never-Get-Hacked-Skill) | `security-audit` | One source for the adapted audit-first governing rule and security posture workflow. Compared at commit `1d933416ff5817b77f5bd8da82bfc568019b6762`. |
| [Cloudflare](https://github.com/cloudflare/security-audit-skill) | security-audit | Safe file access and validation from ff8913ca. Tracecat is a historical reference. |
| [derHaken/SuperAntigravity](https://github.com/derHaken/SuperAntigravity) | `writing-skills` | Corresponding `skills/writing-skills/SKILL.md` found. DevForge keeps a condensed adaptation of the skill-authoring workflow; it is not byte-identical. |

## Package notice supplements

- [WondelAI web-typography 1.5.0](https://github.com/wondelai/skills/blob/0dea03f507c913801c94516e352e6859116a02d5/web-typography/SKILL.md) is adapted in [UIForge typography](.agent/skills/UIForge/visual-redesign/references/02-type.md). The pin identifies a matching release, not a proven original import commit.
- [Sascha Ende](https://ende.app/en) supplies Happy Beats / Business Moves volumes 1, 9, 10, 11 and 12, licensed CC BY 4.0. See [DemoForge's credit register](.agent/skills/DemoForge/assets/music/README.md). Include track and edit credits on delivery.
- [Current integration pins](docs/integration-record.md) supersede historical migration notes. The removed token-optimizer, token-coach, token-dashboard and fleet-auditor entries were historical imports from alexgreensh/token-optimizer.

## Skill-level source relationships

| DevForge skill / area | Upstream relationship |
|---|---|
| `.agent/skills/UIForge/visual-redesign` | Adapted from the corresponding `Yu-369/VibeCurb` skill. |
| `.agent/skills/UIForge/landing-page-design` | Composite adaptation of VibeCurb's `awwwards-hero` and `awwwards-sections` materials. |
| `.agent/skills/UIForge/mobile-native`, `.agent/skills/UIForge/pick-ui-library`, `.agent/skills/UIForge/prototype`, `.agent/skills/AnimForge/improve-animations` (including `references/find-opportunities.md`, formerly `find-animation-opportunities`), `.agent/skills/AnimForge/remove-animations`, `.agent/skills/AnimForge/review-animations` | Adapted from corresponding `emilkowalski/skills` entries. |
| `UIForge/ui-craft` | Impeccable composite with selected Unslop review guidance by Damir Sokolovsky. |
| `.agent/skills/UIForge/dark-mode-engineering` | Historical adaptation from `curiositech/some_claude_skills`' `dark-mode-design-expert`; `references/design.md` has since been rewritten and is no longer substantially derived from `curiositech`. The MIT licence file is retained. |
| `.agent/skills/AnimForge/animation-engineering` | Composite adaptation drawing on Emil Kowalski's `animate` and `animate-expo` skills. |
| `.agent/skills/AnimForge/awwwards-motion` | Adapted from `Yu-369/VibeCurb`'s Awwwards motion skill. |
| `AnimForge` | DevForge composite router; the underlying animation implementation and review skills have separate upstream mappings. |
| `rankforge` (formerly `seo`) | The complete router-and-specialist family originates from `AgriciDaniel/claude-seo`. DevForge's `/rankforge` lifecycle router is substantially rewritten; specialist skills are adapted. The retired `seo-flow` stage mapping lives in `RankForge/references/routing-matrix.md#flow-requests` with CC BY 4.0 attribution to `AgriciDaniel/flow`. |
| `DemoForge` | DevForge composite router adapted from `latent-spaces/brag`; it owns the launch-video lifecycle and selectively routes to embedded HyperFrames implementation specialists plus optional Earshot/Openverse real-audio modules. |
| `demoforge` audio integration | Optional Earshot `v1.0.0` reference/runtime integration and Openverse discovery adapter; not a default DemoForge dependency. |
| `DemoForge/references/ffmpeg` | Local optional wrapper over the pinned FFmpeg source snapshot. It prepares user-supplied media when needed and performs read-only technical QA of the final MP4; it does not compose, mix, render, or re-encode the final DemoForge deliverable. |
| `VoiceForge` | DevForge composite router combining Blader rewriting, Shir validation, and Sloptrim diagnostics. |
| `AutoForge/finishing-a-development-branch`, `AutoForge/test-driven-development`, and `AutoForge/using-git-worktrees` | Adapted from corresponding `obra/superpowers` skills; canonical paths are nested under `.agent/skills/AutoForge/`. Earlier `brainstorming`, `writing-plans`, and `verification-before-completion` specialists were consolidated into `AutoForge/SKILL.md`; `diagnosing-superpowers` and `using-superpowers` were removed in `aa2c402`. |
| `code-review-workflow` | Composite adaptation of `obra/superpowers` requesting-code-review and receiving-code-review workflows. |
| `bug-hunt` | DevForge-authored entrypoint. Its debugging references and helper files remain adapted from `obra/superpowers` (MIT). |
| `QualityForge/prune-dead-code` | Imported from `RusticStack/skills` at pinned commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`; entrypoint and hidden-use reference are retained. |
| `over-engineering-review` | Original DevForge guidance; the former copy of `trailheadtechnology/over-engineering` is historical (see table above and [integration record](docs/integration-record.md)). |
| security-audit | Adapted Never-Get-Hacked guidance, local scanner controls and Cloudflare validators. |
| `media-use` | Standalone `heygen-com/hyperframes` `media-use` base `3704863d` with selected privacy changes from `2d96e28f` and local opt-in controls; see `.agent/skills/media-use/PROVENANCE.md`. An earlier comparison matched `coco-research/coco`'s copy; HeyGen is the current source. |
| `writing-skills` | Condensed adaptation corresponding to `derHaken/SuperAntigravity`'s writing-skills guide. |
| Superpowers development workflow | Earlier baseline (`22f0b463`) confirmed exact skill-file matches. Three lifecycle policy skills (`test-driven-development`, `using-git-worktrees`, `finishing-a-development-branch`) plus `visual-companion` now live under `.agent/skills/AutoForge/`; `.agent/skills/AutoForge/test-driven-development/writing-good-tests.md` is retained from the pinned upstream tree. |
| `VoiceForge/legacy-humanizer` (retired) | Historical DevForge derivative of `blader/humanizer` (`4.1.0` local version label, not an upstream release). Unique rules moved to `VoiceForge/blader-rewrite/SKILL.md`; folder retired and `humanizer` aliased to `voiceforge`. |
| [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | AutoForge's inline ADHD-aware interaction mode | Adapted from `skills/i-have-adhd/SKILL.md`, pinned to commit `bc3cc3caab7f4c296ac1fc8ad6b36797bee03825`, under MIT. The mode is always active by default in AutoForge, without an activation command; its presentation rules are adapted to preserve DevForge's approval, safety, specialist-ownership, and agent-harness constraints. |

## DevForge composite routers

- `.agent/skills/AutoForge/SKILL.md` — universal intake and routing orchestrator authored for DevForge; its six development specialists retain their individual upstream relationships. The owner-authored project-precontext procedure is integrated directly into the software-development lane and does not run for non-development routes. The separately owned `doc-audit-sync` skill is a conditional fallback only when required project documentation is missing or inaccessible.

These are local routing/orchestration entrypoints assembled around specialist skills in the repository. Their component skill origins are recorded separately above; no single external upstream is asserted for the router file itself.

- `.agent/skills/VoiceForge/SKILL.md`
- `.agent/skills/AnimForge/SKILL.md`
- `.agent/skills/DemoForge/SKILL.md`

- `.agent/skills/RobloxForge/SKILL.md` — original router and eight specialists. [Research and source links](docs/robloxforge-research.md). [Pinned upstream adaptations, templates and licenses](.agent/skills/RobloxForge/PROVENANCE.md). UI and Studio adapt [BetterDesigns Game UI Design checks](.agent/skills/RobloxForge/PROVENANCE.md#panels) under MIT.
- `.agent/skills/RustForge/SKILL.md` — Rust-specific composite router and reference map based on `rewrite-rs/skills`; upstream specialists are external pinned references, not local entrypoints.
- `.agent/skills/QualityForge/SKILL.md` — DevForge-authored quality router. Its eight nested specialists retain their individual source relationships documented above; the router does not claim a single external upstream.
- Supporting files absent from DevForge's prior tree were recovered from the matching paths in [Affan0786isOP/PULSE-2.1](https://github.com/Affan0786isOP/PULSE-2.1). PULSE-2.1 is recorded as a recovery mirror only, not as the original author or upstream source for these materials. Original upstream attribution and pinned source evidence for Code Review Workflow, Prune Dead Code, Over-Engineering Review, and Security Audit remain as recorded in the tables above.

## Authored in DevForge

The following skills were identified by the project owner as original work and are not treated as imports:

- AutoForge's inline project-precontext procedure in `.agent/skills/AutoForge/SKILL.md` (formerly maintained as a separate nested skill).
- `.agent/skills/doc-audit-sync/SKILL.md`
- `.agent/skills/screenshot-driven-ui/SKILL.md`
- `.agent/skills/DemoForge/references/production-craft-standard.md` — locally authored editor-grade production and release standard; `scripts/sync-claude-skills.py` includes it in the generated Claude package.
- DemoForge's `.agent/skills/DemoForge/scripts/sync_sfx_assets.py`, `.agent/skills/DemoForge/scripts/run_hyperframes_render_tests.py`, and `.agent/skills/DemoForge/scripts/test_validator_integration.py` are locally authored. The existing `validate_run.py` and `test_validate_run.py` were extended. Their canonical/Claude counterparts are verified by blob SHA and CI byte comparisons.

## Skills with no confirmed upstream source yet

The following current, non-router skill definition still has no confirmed upstream source after this pass. **Not found does not mean original**; it means no reliable upstream match has been established yet.

- `.agent/skills/project-intelligence/SKILL.md` (references carry AGPL-3.0-only terms; see [PROVENANCE.md](.agent/skills/project-intelligence/PROVENANCE.md))

(The original pre-Scrolltide text of `.agent/skills/AnimForge/scroll-animations/SKILL.md` had no confirmed upstream source; the skill now incorporates the confirmed MIT-licensed Scrolltide AI Studio adaptation recorded below.)

### Candidate checked but not confirmed

- [oakoss/agent-skills — scroll-animations.md](https://github.com/oakoss/agent-skills/blob/main/skills/motion/references/scroll-animations.md) was compared with `.agent/skills/AnimForge/scroll-animations/SKILL.md`. Both discuss scroll-triggered and scroll-linked motion, but the DevForge skill has no long exact matching lines, only 42% unique-token containment of the candidate source, and a different implementation focus (CSS scroll timelines, Intersection Observer, accessibility, and motion-policy integration). This is insufficient evidence to attribute DevForge's skill to this file. It may be a related technical reference, not a confirmed origin.

The supporting reference `.agent/skills/AutoForge/references/change-review.md` is DevForge-authored local guidance, not an upstream import. (The historical `AutoForge/brainstorming/references/process-flow.md` was removed during AutoForge consolidation.)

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

Historical: at the 3JSForge migration, the canonical tree contained 114 DevForge entrypoints plus one retained FFmpeg source snapshot, and the then-tracked Claude mirror (now generated by `scripts/sync-claude-skills.py` and ignored by Git) held the corresponding entrypoints. See IMPORT_MANIFEST.md for the current inventory. Previously recorded byte-identity statistics are historical; CI verifies changed mirror packages.

### DemoForge support provenance counts

- One locally authored `production-craft-standard.md` supporting reference is included in the generated Claude package; it adds no skill entrypoint. The current tree has 114 canonical `SKILL.md` files: 113 DevForge entrypoints plus the upstream FFmpeg snapshot.
- The SFX manifest inventories 260 source assets: 9 audio files are version-controlled and 251 are restored on demand. Every manifest entry records its source path, Git blob SHA-1 and expected byte size.
- Three new local scripts were added (`sync_sfx_assets.py`, `run_hyperframes_render_tests.py`, `test_validator_integration.py`); two existing validator files (`validate_run.py`, `test_validate_run.py`) were extended. All five are included in the generated Claude package, which `scripts/check_package.py` compares with the canonical files in CI.
- CI renders four actual HyperFrames audio modes and publishes output media/evidence as a temporary artifact rather than committing generated MP4/JPEG binaries.


## AgentForge provenance

- `.agent/skills/AgentForge/SKILL.md` and the four shared orchestration references are DevForge-authored, informed by the following reference-only sources. No source code or substantial text from these repositories was vendored:
  - [vmitsaras/Agent-Skills — Subagent Delegation Router](https://github.com/vmitsaras/Agent-Skills/tree/main/skills/project-planning/subagent-delegation-router): delegation fit, decomposition, dependency mapping, and ownership.
  - [SkillMedev/skills — Agent Orchestration](https://github.com/SkillMedev/skills/tree/main/skills/agent-orchestration): topology, execution budgets, and failure handling.
  - [aws-solutions/konductor — Delegation Protocol](https://github.com/aws-solutions/konductor/tree/main/skills/delegation-protocol): structured delegation contracts; runtime registry assumptions excluded.
  - [Chrike/coding-agent-skills — Agent Workflow](https://github.com/Chrike/coding-agent-skills/tree/main/skills/agent-workflow): evidence handoffs, ownership, coordination, and verification.
  - [provencher/codex-skills — Orchestrate](https://github.com/provencher/codex-skills/tree/main/orchestrate): coordinator decomposition and synthesis patterns.
  - [Moeblack/subagent-orchestration-skill](https://github.com/Moeblack/subagent-orchestration-skill): runtime-independent serial fallback patterns.
- `.agent/skills/AgentForge/subagent-driven-development/` is adapted from [obra/superpowers](https://github.com/obra/superpowers), historically pinned to commit `22f0b463e7a5e579904dd6211a520321035526f7`; current integration tracks v7.1.0 (`522986dabe61efd8bee711a6ffe30df679cf6195`). Its task loop, prompts, and missing references are adapted for DevForge; the four Bash helpers in `subagent-driven-development/scripts/` (`review-package`, `sdd-repo`, `sdd-workspace` and `task-brief`) are verbatim upstream copies (see [AgentForge provenance](.agent/skills/AgentForge/PROVENANCE.md)). License notice is in `docs/third-party-notices.md`.
- Parallel dispatch guidance (formerly `.agent/skills/AgentForge/dispatching-parallel-agents/SKILL.md`, now folded into `AgentForge/references/orchestration-patterns.md` with the `dispatching-parallel-agents` alias retained) is adapted for host-verified concurrent dispatch from the Superpowers-derived skill: capability-aware sequential fallback, explicit ownership, and risk-scaled verification replace runtime-specific assumptions.


## REAForge — REA (MIT)

- DevForge's `.agent/skills/REAForge/SKILL.md` is a local, capability-first composite router. It retains six adapted REA entrypoints while preserving each upstream specialist's responsibility and evidence rules, and includes the separately sourced Reanimate specialist (below).
- Source: [morluto/rea](https://github.com/morluto/rea), pinned to commit `9258370c14e8dd5ea11b4c9aa57843e65bd72dd9` (2026-12-01), skill snapshot version `63`.
- Adapted entrypoints: `.agents/skills/reverse-engineer-anything/SKILL.md`, `.agents/skills/rea-analysis-optimization/SKILL.md`, `.agents/skills/rea-bug-fix/SKILL.md`, `.agents/skills/rea-changelog-update/SKILL.md`, `.agents/skills/rea-ci-tests-audit/SKILL.md`, and `.agents/skills/rea-tool-design/SKILL.md`. DevForge integration notes were added, and source-relative links to REA root documentation were converted to pinned upstream links.
- Supporting references preserve the eight `reverse-engineer-anything` reference files, the `rea-analysis-optimization` Kuna case study, and the `rea-ci-tests-audit` measurement/CI guide. The upstream disclaimer is retained at `.agent/skills/REAForge/references/responsible-use.md`. Internal reference links remain local; REA documentation/source links are pinned to the same commit.
- Host-specific `agents/openai.yaml` files, runtime source, npm packages, provider binaries, vendor executables, and the broader upstream dependency/license inventory were inspected but not imported. REA setup and tool registration are not performed by this skill.
- The upstream MIT license and copyright notice are retained at `.agent/skills/REAForge/LICENSE`; complete license terms are also recorded in `docs/third-party-notices.md`.


## Reanimate — REAForge motion evidence (MIT)

- Source: [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate/tree/3f7a55a2986a84ca2173e86ee9127eefe31d046d), commit `3f7a55a2986a84ca2173e86ee9127eefe31d046d` (2026-10-31).
- Destination: `.agent/skills/REAForge/reanimate/`; one adapted entrypoint, progressive references, and scoped optional tooling for reference-motion measurement, media analysis and comparisons. DevForge retains native-first routing, reference authorization and local evidence handling.
- Excluded: upstream showcase pages and their media/assets, arbitrary page-script injection, automatic asset collection and dependency installation. See [provenance](.agent/skills/REAForge/reanimate/PROVENANCE.md) for exact files, adaptations and limitations. The original [MIT notice](.agent/skills/REAForge/reanimate/LICENSE) is retained and recorded in [third-party notices](docs/third-party-notices.md#reanimate--reaforge-motion-evidence-mit).

## Historical 3DForge — selected game, web 3D, DCC, and shader guidance (superseded)

- The former DevForge `.agent/skills/3DForge/SKILL.md` was a local composite router with 11 focused nested entrypoints. The content is selectively adapted and condensed for DevForge's native-capability-first design, progressive loading, runtime-neutral routing, and target-specific verification; it is not a byte-for-byte import of any upstream skill.
- Game-development source: [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills/tree/111c923e6f2dd4ce293265af55662f1c36deb823), pinned to commit `111c923e6f2dd4ce293265af55662f1c36deb823`. Used as foundational game-engine coverage; absolute performance targets were converted to target-dependent guidance.
- Web 3D source: [emalorenzo/three-agent-skills](https://github.com/emalorenzo/three-agent-skills/tree/f950f95ae3b13581546e6d6d8b2f88a08eb3e577). Three.js and R3F are separate entrypoints. This integration retains concise routing and lifecycle/performance rules rather than duplicating large compiled guides.
- Modeling source: [omer-metin/skills-for-antigravity](https://github.com/omer-metin/skills-for-antigravity/tree/e8dcf4e8737921a10088bd5c9eb65e81f74c051f). Topology, UV, retopology, and export ideas were adapted; fixed topology rules were downgraded to review heuristics.
- Asset pipeline source: [MonumentalSystems/Atlas-Agent-Teams](https://github.com/MonumentalSystems/Atlas-Agent-Teams/tree/826a409e23fde79a322d8e7680d0a23ff5cad9d5). Only relevant asset workflow/role boundaries were synthesized; generic overlapping skills, hard-coded Claude tool names, telemetry, and inactive MCP configuration were not imported.
- Blender Python (historical): former `.agent/skills/3DForge/blender-python/` and its procedural reference were locally authored guidance. The official [Python API quickstart](https://docs.blender.org/api/current/info_quickstart.html), [BMesh API](https://docs.blender.org/api/current/bmesh.html), and [Blender 4.0 Python API release notes](https://developer.blender.org/docs/release_notes/4.0/python_api/) are technical references only; no third-party Blender skill or runtime was imported.
- Shader source: [TheMystic07/OpenWalc](https://github.com/TheMystic07/OpenWalc/tree/40398699ec16c1cd66c35bc1232fe8a0448472de). GLSL/HLSL/ShaderLab and optimization concepts were adapted; compiler/GPU-dependent rules are diagnostic prompts, not automatic defect tests.
- Excluded from v1: [phuetz/code-buddy](https://github.com/phuetz/code-buddy) BlenderProc synthetic-data automation (specialized pipeline and BSL-1.1), and [clawd-maf/cad-agent](https://github.com/clawd-maf/cad-agent) / CAD-agent runtime (separate CAD service and restrictive Perimeter license). CAD/printing remains outside 3DForge scope.
- The imported guidance is selectively adapted, not copied verbatim. The central third-party notice records identified licenses and attribution; no upstream runtime, executable, or proprietary service was vendored.

## 3JSForge — native Three.js

- [CloudAI-X/threejs-skills](https://github.com/cloudai-x/threejs-skills/tree/208aaaf983468db1eb9d110ad3cb53afbd0039eb), MIT, pinned at `208aaaf983468db1eb9d110ad3cb53afbd0039eb` (three@0.188.0, plus selective `9dd1234` additions; previously imported at `0e181866f095b5f06d005133876e926515390d95`). Twelve native specialists adapted into progressive reference files and DevForge wrappers. React Three Fiber and its related examples are excluded. Source blob hashes, specific exclusions and adaptation details appear in [.agent/skills/3JSForge/PROVENANCE.md](.agent/skills/3JSForge/PROVENANCE.md). Retain the [MIT license](.agent/skills/3JSForge/LICENSE). Actual downstream installed versions govern. No runtime is vendored.
- Preserve applicable Three.js lifecycle, rendering, asset and shader rules from the former 3DForge, with its historical attribution retained above.

## Scrolltide AI Studio

- [scrolltide/ai-studio-skill](https://github.com/scrolltide/ai-studio-skill), pinned at [c8f31ea93ee21ffc1531f7acdcc9a76d9775f062](https://github.com/scrolltide/ai-studio-skill/commit/c8f31ea93ee21ffc1531f7acdcc9a76d9775f062): MIT-licensed pattern and QA adaptation in AnimForge's existing scroll-animations specialist; adapted scrollshot runner with original fixtures. Restricted template builds, media, full-source prompts and marketplace metadata excluded. See [.agent/skills/AnimForge/scroll-animations/PROVENANCE.md](.agent/skills/AnimForge/scroll-animations/PROVENANCE.md).

## Historical license evidence

The [December 22 audit](docs/licensing-audit.md) records the earlier [Tracecat comparison](.agent/skills/QualityForge/security-audit/PROVENANCE-LICENSE.md) and [UI Craft license evidence](.agent/skills/UIForge/ui-craft/PROVENANCE-LICENSE.md). Use the [integration record](docs/integration-record.md) for the reconstructed sources.

## AnimForge web motion references

[Reviewed revisions and exclusions](.agent/skills/AnimForge/PROVENANCE.md) cover additional Emil Kowalski and GreenSock adaptations, original Motion AI Kit and Vercel View Transitions guides, and external Transitions.dev lookup.
