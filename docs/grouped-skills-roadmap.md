# DevForge Roadmap

**Status:** Active roadmap — updated 2026-11-18  
**Repository:** `Affan0786isOP/DevForge`  
**Baseline:** `main` at `7c21856b1757d5cabd5cc538e8954cd11bc0c3b2`  
**Branch state:** `main` plus active feature branch `feat/autonomous-development-composite`.  
**Planning rule:** Completed work is recorded as complete only when it is present on `main`. Closed, unmerged work is not treated as delivered.

## Current architecture

DevForge uses progressive-loading composite skills: a concise entrypoint routes a task to the smallest relevant set of specialist skills. Specialists retain their own instructions, support files, and useful direct invocation unless there is a deliberate compatibility reason to change that.

### Completed composites

| Composite | Current state | Notes |
|---|---|---|
| Frontend Craft | Complete | Expanded with Apple Design, Emil Design Engineering, Break UI, Pixel Perfect, and Prototype. Pixel Perfect and Prototype remain explicit opt-in; Break UI is request-driven. Integrated by PR #12. |
| Motion Engineering | Complete | Specialist skills and their supporting material are nested in the composite. Includes the scroll-animations integration and canonical-path corrections. |
| Humanization | Complete | Blader is the rewrite engine; Shir independently validates; Sloptrim provides diagnostics; the full legacy Humanizer package is nested as a compatibility reference. Integrated by PR #11. |
| Brag | Complete | Single video-workflow entrypoint; HyperFrames specialists are embedded as progressive reference modules. Earshot remains optional. Capture routing, token optimization, and final video QA are incorporated. |
| Search Visibility (/seo) | Complete | Lifecycle coordinator and 21 nested specialist entrypoints, with supporting references and validation. |

Recent merged milestones: PR #8 (Brag composite/CI), PR #9 (Brag token optimization and QA), PR #10 (self-contained live-URL capture routing), PR #11 (Humanizer nesting), and PR #12 (Frontend Craft expansion).

## Prioritized remaining work

### 1. Autonomous Development composite — P0 / implementation in progress

**Intent:** Establish the lifecycle coordinator for request understanding, design, planning, implementation, verification, and safe branch completion. It owns lifecycle routing, not subagent orchestration.

**Implementation branch:** `feat/autonomous-development-composite`

**Migration decisions:**
- Six lifecycle specialists are nested beneath `.agent/skills/autonomous-development/`: brainstorming, writing-plans, test-driven-development, verification-before-completion, using-git-worktrees, and finishing-a-development-branch. Precontext is also nested and mandatory on every activation; Doc Audit Sync is invoked only when required documentation is missing or inaccessible.
- Their original content and metadata are preserved; specialist entrypoints remain independently invocable.
- The upstream TDD reference is restored from the pinned Superpowers source. Two missing DevForge-specific references are supplied locally and attributed as local guidance.
- `subagent-driven-development` and `dispatching-parallel-agents` remain outside this composite for Subagent Systems.
- README, import manifest, and source register are updated with the migration.

**Remaining before completion:** Validate the full diff and reference paths, run applicable repository checks, inspect CI, and open a reviewable PR. Do not mark complete until merged into `main`.

### 2. Subagent Systems composite — P0 / next after Autonomous Development

**Intent:** Create a focused composite for subagent design, orchestration, delegation, and coordination. This is distinct from the general autonomous-development lifecycle.

**Next actions:**
1. Audit the current repository for subagent-related skills, nested references, prompts, templates, scripts, and agent definitions.
2. Identify which capabilities genuinely belong together and which should remain independent.
3. Map overlaps with existing composites—especially Motion Engineering, Frontend Craft, Brag, Humanization, and Superpowers-derived workflows—without duplicating specialist instructions.
4. Propose the target tree, router responsibilities, and routing matrix before moving anything.
5. Implement on a dedicated branch, preserving file content, metadata, provenance, direct invocation where useful, and all support paths.
6. Validate routing, negative cases, authorization boundaries, links, and before/after inventories; update README and import manifest.

**Guardrail:** Do not make this a generic router that intercepts every task involving an agent. Route only explicit subagent architecture/orchestration work and clear delegation needs.

### 3. Engineering Quality composite — P1

**Candidate capabilities to audit:** bug hunting, code review, dead-code cleanup, over-engineering review, security auditing, and documentation synchronization.

First inspect the live tree and identify any already-nested or shared specialists. Keep review/audit-only permissions distinct from implementation authority. Proceed only if a router materially improves discovery and routing.

### 4. Agent Efficiency composite — P2

**Candidate capabilities to audit:** token optimization/coaching/dashboarding, fleet auditing, context preparation, project intelligence, and resume/checkpoint workflows.

This group has a high risk of overlapping with repository-wide context and continuity conventions. Audit current ownership and existing nested relationships first. Do not flatten, duplicate, or move a skill simply to make the family look uniform.

### 5. Repository-wide dependency completeness audit — final phase

Defer until the planned composites and migrations above are complete.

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

## Immediate next step

Complete review and validation of **Autonomous Development** on `feat/autonomous-development-composite`, then merge only after required checks and approval. Begin the **Subagent Systems** audit after Autonomous Development is integrated into `main`.
