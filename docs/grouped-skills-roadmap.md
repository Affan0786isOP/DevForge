# DevForge Grouped Skills Roadmap

**Status:** In progress — Autonomous Development router and nested Superpowers skill-family migration are underway; remaining roadmap groups are still planned  
**Repository:** `Affan0786isOP/DevForge`  
**Planning baseline:** Current `.agent/skills/` tree on `main`  
**Implementation order:** Autonomous Development → Engineering Quality → Agent Efficiency → HyperFrames → Search Visibility

## Objective

Extend the composite-router architecture already used by Frontend Craft and Motion Engineering to other coherent skill families.

A group is an entry-point router, not a reason to merge specialist instructions. Preserve specialist scope, supporting references, scripts, assets, metadata, and useful direct invocation. The router should load only the minimum specialists needed for a task.

## Proposed groups

### 1. Autonomous Development — P0

**Target:** `.agent/skills/autonomous-development/`

Specialists routed by `.agent/skills/autonomous-development/SKILL.md` (seven):
- `using-superpowers/brainstorming` (owns nested `test-driven-development`)
- `using-superpowers/brainstorming/test-driven-development` (nested under brainstorming)
- `using-superpowers/subagent-driven-development`
- `dispatching-parallel-agents`
- `using-git-worktrees`
- `using-superpowers` (family router for brainstorming, systematic debugging, subagent-driven development, and code review)
- `diagnosing-superpowers`

Companion skills retained standalone:
- `verification-before-completion` — cross-cutting quality gate
- `finishing-a-development-branch` — Git integration and cleanup workflow

`writing-plans` was removed from the repository (see PR #6).

**Router responsibility:** Select the smallest suitable workflow for problem framing, implementation, testing, and handoff. Subagent-based workflows are strictly opt-in: use them only when the user explicitly requests subagents or the user-approved plan explicitly specifies them. Task size, parallelizable work, or efficiency are not authorization. The router applies this boundary to subagent-driven development, parallel-agent dispatch, and any embedded subagent workflow. Verification and branch completion remain owned by their standalone companion skills.

### 2. Engineering Quality — P0

**Target:** `.agent/skills/engineering-quality/`

Proposed specialists:
- `bug-hunt`
- `break-ui`
- `dead-code-cleanup`
- `over-engineering-review`
- `security-audit`
- `doc-audit-sync`

**Router responsibility:** Route diagnosis, security assessment, cleanup, and documentation synchronization to the correct specialist. Reuse the canonical Code Review Workflow nested under `using-superpowers/code-review-workflow` rather than creating a second owner or copy. Keep audit-only, review-only, and implementation permissions explicit.

### 3. Agent Efficiency — P1

**Target:** `.agent/skills/agent-efficiency/`

Proposed specialists:
- `token-optimizer`
- `token-coach`
- `token-dashboard`
- `fleet-auditor`
- `resume-checkpoint`
- `precontext`
- `project-intelligence`

**Router responsibility:** Select context preparation, token analysis/optimization, fleet auditing, project understanding, and continuity workflows. First audit overlaps and existing nested skill relationships; do not duplicate or flatten them blindly.

### 4. HyperFrames — consolidated under Brag

**Status:** Completed as a Brag-specific consolidation (see commit `ea7c874`).

**Target:** `.agent/skills/brag/` is the video workflow entry point. The eight HyperFrames skill documents are preserved as reference modules under `.agent/skills/brag/references/hyperframes/`; they are no longer standalone registered skills.

**Reference modules:**
- `hyperframes` — capability reference only; do not invoke its generic intent/workflow from Brag.
- `hyperframes-core` — composition contract.
- `hyperframes-animation` — motion rules and runtime adapters.
- `hyperframes-audio` — audio processing.
- `hyperframes-cli` — project commands, validation, and rendering.
- `hyperframes-creative` — creative direction and visual design.
- `hyperframes-keyframes` — seek-safe keyframe implementation and diagnostics.
- `hyperframes-registry` — reusable blocks and components.

**Router responsibility:** Brag owns project inspection, concept, storyboard, tone, and delivery. It loads only the relevant HyperFrames reference modules for implementation.

### 5. Search Visibility — P2

**Target:** `.agent/skills/search-visibility/`

Proposed specialists:
- `seo`
- `seo-agentic`
- `seo-audit`
- `seo-backlinks`
- `seo-cluster`
- `seo-competitor-pages`
- `seo-content-brief`
- `seo-content`
- `seo-dataforseo`
- `seo-drift`
- `seo-flow`
- `seo-geo`
- `seo-google`
- `seo-image-gen`
- `seo-images`
- `seo-page`
- `seo-plan`
- `seo-programmatic`
- `seo-schema`
- `seo-sitemap`
- `seo-sxo`
- `seo-technical`

**Router responsibility:** Classify SEO/search-visibility requests and select the smallest relevant specialist set. Audit specialist overlaps and define ownership for shared terminology, technical requirements, and deliverables.

## Keep standalone for now

Do not group every remaining skill merely for symmetry. Initially retain narrow or unrelated capabilities as standalone, including:
- `write-swift`
- `writing-skills`
- `humanizer`
- `pixel-perfect`
- `screenshot-driven-ui`
- `imagegen-frontend`
- `media-use`
- `prototype`
- `ask-sonner`

These may be referenced by routers where appropriate without being moved.

## Required architecture standards

Every new composite must:
1. Have one concise `SKILL.md` router with clear task classification.
2. Keep specialist instructions in separate specialist folders/files.
3. Load specialists progressively; never preload the whole family by default.
4. Define responsibility boundaries and conflict resolution.
5. Establish canonical ownership for shared rules; link to the owner instead of copying rules.
6. Preserve all supporting references, scripts, assets, metadata, and important relative paths.
7. Preserve useful direct specialist invocation and document the new entry point.
8. Include realistic routing examples, including ambiguous and multi-skill tasks.
9. Avoid broad rewrites or unrelated skill changes.

## Migration and verification sequence

For each group, work independently:
1. Inventory the existing skills, references, scripts, assets, metadata, links, and external references to their paths.
2. Read every specialist and supporting reference before designing the router.
3. Map overlap, contradictions, unique responsibilities, and shared-rule ownership.
4. Propose the target tree and migration map before moving files.
5. Implement the smallest safe change, preserving content and invocation compatibility.
6. Check links, paths, frontmatter/metadata, scripts, and references after migration.
7. Test routing against realistic prompts and negative cases that should not select the group.
8. Compare pre/post file inventories and confirm no content or capability was lost.
9. Commit each group separately with a focused commit message.

## Acceptance criteria

A group is complete only when:
- Every specialist has a clear, non-overlapping responsibility.
- The router selects the correct specialist(s) for realistic tasks.
- Unrelated tasks are not captured by the router.
- References and examples agree with their parent skill instructions.
- Shared rules have one canonical owner.
- No broken paths, missing files, or accidental content loss remain.
- Existing specialist capabilities and supported direct invocation remain usable.
- Verification results and known limitations are recorded.

## Explicit non-goals

- Do not implement all five groups in one migration.
- Do not rewrite specialist content just to make files look uniform.
- Do not merge distinct specialist skills into one large instruction file.
- Do not move standalone skills without a demonstrated routing benefit.
- Do not change Frontend Craft or Motion Engineering as part of these migrations unless a concrete dependency or regression requires it.

## First implementation target

**Autonomous Development router created** at `.agent/skills/autonomous-development/SKILL.md`. The Superpowers dependency migration nests brainstorming, its TDD dependency, systematic debugging, subagent-driven development, and code review beneath `.agent/skills/using-superpowers/`. Supporting references, prompts, scripts, and platform adapters move with their owning skill. `verification-before-completion` and `finishing-a-development-branch` remain standalone. Subagent-based workflows are opt-in at both router and specialist level. Final link, routing, and content-preservation audits remain required.

## Final phase — Repository-wide skill dependency completeness audit

**Timing:** Deferred until every other task and migration in this roadmap has been completed. Do not start this phase early or let it block the planned group work.

**Objective:** Ensure no skill in DevForge references supporting material or dependencies that are absent from this repository.

1. Scan every skill in the repository, not just the newly grouped skills. Read each `SKILL.md` and recursively inspect its linked or referenced files, including `references/`, `examples/`, `patterns/`, scripts, agents, templates, assets, and other supporting material.
2. Build a complete inventory of explicit and implicit file dependencies: relative links, referenced filenames/directories, commands that expect bundled files, and documented companion resources.
3. Verify each dependency against the actual DevForge repository tree. Distinguish genuinely missing repository files from external tools, packages, URLs, and intentionally external resources; do not copy external dependencies into the repo indiscriminately.
4. For every confirmed missing in-repository skill dependency, locate the corresponding source in the PULSE repository (`Affan0786isOP/PULSE-2.1`) and retrieve the exact required file or supporting directory structure.
5. Preserve original content, relative paths, metadata, and directory structure wherever possible. Do not silently substitute, rewrite, or invent missing resources. If a dependency cannot be found in PULSE, record it as unresolved for review.
6. Re-scan all skill references after retrieval, verify that every internal dependency resolves, and report any remaining broken links, unavailable sources, or ambiguous references.
7. Commit the completed dependency-completeness pass separately, with a focused commit message and an inventory of files added or still unresolved.

**Completion criteria:** Every skill and its supporting material has been checked; all confirmed missing dependencies available in PULSE have been restored to DevForge at the correct paths; internal references have been revalidated; and unresolved items are explicitly documented.
