> Archived planning record. Status statements below apply to the original review. See [current integrations](integration-record.md) and [contribution guidance](../CONTRIBUTING.md).

# DevForge Roadmap (historical)

**Status:** Archived. Historical record, last updated 2026-12-01; nothing below is a pending action.  
**Repository:** `Affan0786isOP/DevForge`  
**Baseline:** `main` at `9a0a9df6e418c618321efb5ae5021140dc06877a`  
**Branch state:** `main` is the delivery baseline. RustForge (PR #30), REAForge (PR #31), and the former 3DForge (PR #32) are merged historically. The approved 3JSForge migration replaces 3DForge on its feature branch pending merge.  
**Planning rule:** Completed work is recorded as complete only when it is present on `main`. Closed, unmerged work is not treated as delivered.

## Current architecture

DevForge uses progressive loading. Broad lifecycle/domain areas may retain concise composite routers; focused capabilities remain independently invocable top-level skills. Load only the relevant entrypoint and its required references.

### Composite history

| Composite | Current state | Notes |
|---|---|---|
| UIForge | Complete | Nested composite router at `.agent/skills/UIForge/SKILL.md` with 12 nested specialists, including `ui-craft` (merging Impeccable, Unslop, and Emil Design Engineering). |
| AnimForge | Complete | Specialist skills and their supporting material are nested in the composite. Includes the scroll-animations integration and canonical-path corrections. |
| VoiceForge | Complete | Blader is the rewrite engine; Shir independently validates; Sloptrim provides diagnostics; the full legacy Humanizer package is nested as a compatibility reference. Integrated by PR #11. |
| DemoForge | Complete | Single video-workflow entrypoint; HyperFrames specialists are embedded as progressive reference modules. Earshot remains optional. Capture routing, token optimization, and final video QA are incorporated. |
| RankForge (/rankforge) | Complete | Lifecycle coordinator and 21 nested specialist entrypoints, with supporting references and validation. |
| AutoForge | Complete | Lifecycle coordinator with six nested lifecycle specialists. Precontext is mandatory on every activation; Doc Audit Sync is conditional when required documentation is unavailable or missing. Integrated by PR #13. |
| AgentForge | Complete | Delegation and orchestration router. Subagent-Driven Development and Parallel Dispatch are nested; shared delegation, topology, handoff, and coordination references plus prompt templates are included. Integrated by PR #14. |
| QualityForge | Complete | Quality router with eight focused specialists for debugging, review, security, maintenance, and complexity work. Integrated by PR #15. |
| RustForge | Complete | Rust-specific decision router and pinned specialist map; upstream specialist files remain linked references rather than vendored skills. Integrated by PR #30. |
| REAForge | Complete | Authorized reverse-engineering router with six focused entrypoints and pinned source references. Integrated by PR #31. |
| 3JSForge | Implemented; CI blocked | Native Three.js-only router and 12 adapted specialists; supersedes 3DForge. |

Recent merged milestones: PR #8 (DemoForge composite/CI), PR #9 (DemoForge token optimization and QA), PR #10 (self-contained live-URL capture routing), PR #11 (Humanizer nesting), PR #12 (former UIForge expansion, later disbanded), PR #13 (AutoForge), PR #14 (AgentForge), PR #15 (QualityForge), PR #30 (RustForge), PR #31 (REAForge), and PR #32 (3DForge).

## Prioritized remaining work (as of 2026-12-01)

### 1. QualityForge composite — Complete

**Intent:** Provide a focused router for debugging, review, maintenance, complexity assessment, and security auditing while preserving specialist ownership and permission boundaries.

**Delivered:**
- Added `.agent/skills/QualityForge/SKILL.md` as the concise quality router.
- Nested Bug Hunt, Code Review Workflow, Dead Code Cleanup, Over-Engineering Review, and Security Audit beneath the composite while preserving specialist names and frontmatter.
- Restored 29 missing support files from matching paths in `Affan0786isOP/PULSE-2.1` as a recovery mirror; original upstream attribution remains unchanged.
- Preserved Bug Hunt's explicit invocation and Hunter → Skeptic → Referee workflow. (Later replaced with an original discovery, challenge and decision workflow.)
- Preserved read-only review boundaries, Repowise deletion confirmation gates, and Security Audit's independent six-phase defensive workflow and sandboxing rules.
- Repaired Security Audit's malformed relative reference paths.
- Updated README, import manifest, source register, and this roadmap.

**Validation:** All five specialist entrypoints match their normalized recovery-source counterparts (except the documented Security Audit path repair); all 29 support files are present; local Markdown links in the router and specialist routing documents resolve; former top-level paths are removed; stale repository references were checked.

**Merged:** PR #15 at `f9e964c685a441d92fbc2f34684d2fbfec0d70e2`.


### 2. Repository-wide dependency completeness audit — final phase

Now unblocked: the currently planned composite migrations are present on `main` through PR #32. Keep this audit open until its repository-wide inventory, unresolved-dependency register, and validation evidence are published.

1. Scan every skill entrypoint and recursively inspect its references, examples, patterns, scripts, agents, templates, assets, and documented companion resources.
2. Inventory explicit and implicit file dependencies, including relative links and commands that expect bundled files.
3. Verify each dependency against the actual repository tree. Distinguish missing in-repository files from external tools, packages, URLs, and intentionally external resources.
4. For confirmed missing in-repository dependencies, search the corresponding source in `Affan0786isOP/PULSE-2.1` and retrieve the exact required files and directory structure.
5. Preserve original content, paths, metadata, and provenance. Do not silently substitute or invent resources; record unresolved dependencies.
6. Re-scan and validate all internal references, then publish an inventory of restored and unresolved items.
7. Commit this audit separately.

## Keep independent unless evidence supports grouping

Do not create composites for symmetry. Keep narrow, unrelated, or intentionally opt-in capabilities independent. In particular, preserve the explicit opt-in behavior of Pixel Perfect and Prototype, and do not absorb Screenshot-Driven UI or other capture/reference workflows into unrelated composites without a demonstrated routing benefit.

## Standards for every future composite

1. One concise router with clear task classification and explicit exclusions.
2. Specialist instructions remain separate and progressively loaded.
3. Clear responsibility boundaries, conflict resolution, and canonical ownership of shared rules.
4. Preserve references, scripts, assets, metadata, provenance, and relative paths.
5. Preserve useful direct specialist invocation and document compatibility changes.
6. Include realistic positive, ambiguous, multi-skill, and negative routing examples.
7. Avoid unrelated rewrites and broad cleanup.
8. Verify links, frontmatter, scripts, references, and before/after file inventories.
9. Run the relevant structural, scenario, and runtime tests; report unavailable checks honestly.
10. Update README, import manifest, source register, third-party notices, and CI only where the migration actually requires it.

## Standard migration sequence

For each proposed composite, independently:
1. Inventory the current tree and all dependencies.
2. Read every candidate skill and its supporting material.
3. Map overlaps, contradictions, unique responsibilities, and shared-rule ownership.
4. Present the proposed target tree and routing matrix for approval.
5. Implement the smallest safe change on an isolated branch.
6. Validate paths, links, metadata, routing, negative cases, and content preservation.
7. Update repository documentation and manifests.
8. Commit with a focused message; merge only after checks pass.
9. Remove the feature branch only after successful merge and verification.

## Explicit non-goals

- Do not implement all proposed composites in one migration.
- Do not merge distinct specialist instructions into one oversized skill.
- Do not move skills solely to achieve a visually uniform directory tree.
- Do not treat closed/unmerged PRs as completed work.
- Do not start the repository-wide dependency audit before the final phase.
- Do not change completed composites unless a concrete dependency, correctness issue, or regression requires it.

### RustForge composite — Complete

- Added the RustForge composite and pinned specialist map based on `rewrite-rs/skills`.
- Applied the DevForge native-capability-first, progressive-loading, ownership-boundary, and proportionate-verification guidelines.
- Updated AutoForge routing, README, import manifest, source register, and third-party notices.
- Merged as PR #30; structural and reference checks passed. Independent behavior testing and repository CI were not run.

### REAForge composite — Complete

- Integrates REA — Reverse Engineer Anything — as a capability-first router for shipped-artifact and runtime-evidence investigations, plus REA's own engineering and maintenance specialists.
- Preserves the primary investigation workflow and five focused specialists as independently invocable entrypoints, with progressive references and responsible-use constraints.
- Pinned to `morluto/rea` commit `9258370c14e8dd5ea11b4c9aa57843e65bd72dd9`; runtime code and analysis engines are not vendored.
- Merged as PR #31 at `2b14b7647896426d368ab2e2ff3cd472d3e00c93`.

### Historical 3DForge composite — superseded by 3JSForge

- Added a focused router and 11 specialists for game development, web 3D, Three.js, React Three Fiber, modeling, Blender Python, rigging, 3D animation, texturing, asset optimization, and shader programming.
- Applied DevForge's native-capability-first, progressive-loading, source-provenance, and target-specific verification guidelines. Blender Python references are locally authored against official Blender API documentation; no Blender runtime is bundled.
- Kept CAD/3D printing and BlenderProc synthetic-data automation outside the composite.
- Updated AutoForge routing, tests, README, source register, import manifest, and third-party notices. Canonical/Claude mirror parity was verified for all 22 Markdown files in the 3DForge tree.
- CI passed on the final PR head, including AutoForge universal-routing, skill-graph, RankForge, VoiceForge, and GitGuardian checks. Live engine/browser execution and an AgentForge subagent pressure test were not performed.
- Merged as PR #32 at `9a0a9df6e418c618321efb5ae5021140dc06877a`; `feat/3dforge-composite` was deleted after merge.

## Next step recorded on 2026-12-01

The repository-wide dependency completeness audit was the next planned step.

### 3JSForge migration

**Today:** the migration is in the repository. Start at [3JSForge](../.agent/skills/3JSForge/SKILL.md); its browser check is [3jsforge-validation.yml](../.github/workflows/3jsforge-validation.yml). The paragraph below records the state on 2026-12-01.

See [migration plan](3jsforge-migration-plan.md). Native Three.js scope, pinned upstream source, canonical mirror and validation contract are implemented on feat/3jsforge. Static package and mirror validation succeeded; GitHub Actions did not start due to account billing/spending restrictions. Runtime verification and independent review remain outstanding. See PR #37 and [the archived journal](history/AI%20Chat.md).
