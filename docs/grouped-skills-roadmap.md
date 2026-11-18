# DevForge Roadmap

**Status:** Active roadmap — updated 2026-11-18  
**Repository:** `Affan0786isOP/DevForge`  
**Baseline:** `main` at `f9e964c685a441d92fbc2f34684d2fbfec0d70e2`  
**Branch state:** `main` only; Engineering Quality merged as PR #15.  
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
| Autonomous Development | Complete | Lifecycle coordinator with six nested lifecycle specialists. Precontext is mandatory on every activation; Doc Audit Sync is conditional when required documentation is unavailable or missing. Integrated by PR #13. |
| Subagent Systems | Complete | Delegation and orchestration router. Subagent-Driven Development and Parallel Dispatch are nested; shared delegation, topology, handoff, and coordination references plus prompt templates are included. Integrated by PR #14. |

Recent merged milestones: PR #8 (Brag composite/CI), PR #9 (Brag token optimization and QA), PR #10 (self-contained live-URL capture routing), PR #11 (Humanizer nesting), PR #12 (Frontend Craft expansion), PR #13 (Autonomous Development), and PR #14 (Subagent Systems), and PR #15 (Engineering Quality).

## Prioritized remaining work

### 1. Engineering Quality composite — Complete

**Intent:** Provide a focused router for debugging, review, maintenance, complexity assessment, and security auditing while preserving specialist ownership and permission boundaries.

**Delivered:**
- Added `.agent/skills/engineering-quality/SKILL.md` as the concise quality router.
- Nested Bug Hunt, Code Review Workflow, Dead Code Cleanup, Over-Engineering Review, and Security Audit beneath the composite while preserving specialist names and frontmatter.
- Restored 29 missing support files from matching paths in `Affan0786isOP/PULSE-2.1` as a recovery mirror; original upstream attribution remains unchanged.
- Preserved Bug Hunt's explicit invocation and Hunter → Skeptic → Referee workflow.
- Preserved read-only review boundaries, Repowise deletion confirmation gates, and Security Audit's independent six-phase defensive workflow and sandboxing rules.
- Repaired Security Audit's malformed relative reference paths.
- Updated README, import manifest, source register, and this roadmap.

**Validation:** All five specialist entrypoints match their normalized recovery-source counterparts (except the documented Security Audit path repair); all 29 support files are present; local Markdown links in the router and specialist routing documents resolve; former top-level paths are removed; stale repository references were checked.

**Merged:** PR #15 at `f9e964c685a441d92fbc2f34684d2fbfec0d70e2`.


### 2. Agent Efficiency composite — P2

**Candidate capabilities confirmed in or associated with the current tree:** token optimization/coaching/dashboarding (`token-optimizer`, `token-coach`, `token-dashboard`), fleet auditing (`fleet-auditor`), context/project intelligence (`project-intelligence`), and resume/checkpoint workflows (`resume-checkpoint`).

Audit ownership and existing nested relationships first. In particular, do not absorb Precontext or Doc Audit Sync from Autonomous Development, and do not duplicate lifecycle behavior already owned by Autonomous Development or delegation behavior owned by Subagent Systems. Proceed only if a router materially improves discovery.

### 3. Repository-wide dependency completeness audit — final phase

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

Begin the **Agent Efficiency** audit. Inspect current ownership, nested relationships, and dependency overlap before proposing any migration.
