# Phase 1 — Product inventory and distribution-readiness audit

Internal planning record; not public website copy. Base: `28aad218c2654ce63573a2b68607405c6ce8a9a3` (main). Read-only inspection of the Git tree, top-level skill entrypoints, source register, notices, import manifest, product README, plugin manifest, relevant design/orchestration rules and selected UIForge references. No runtime or blanket per-file license certification.

## Inventory

The canonical tree has 25 top-level skill folders: 11 named Forge families and 14 standalone folders. There are 115 SKILL.md files including one retained FFmpeg upstream snapshot. Using the repository inventory convention (exclude that snapshot), 114 canonical entrypoints remain. The Claude tree has 115 SKILL.md paths; do not add it to the canonical count. These are structural counts, not a claim that all entrypoints are independent products or runtime-tested.

| Forge family | Nested SKILL.md files | Product interpretation |
| --- | ---: | --- |
| 3JSForge | 12 | Native Three.js specialists |
| AgentForge | 2 | Delegation specialists; host-dependent |
| AnimForge | 9 | Motion specialists |
| AutoForge | 4 | Lifecycle specialists and optional visual companion |
| DemoForge | 12 | Embedded video/media workflows, including one upstream FFmpeg source snapshot |
| QualityForge | 8 | Focused review and maintenance specialists |
| REAForge | 6 | REA reference/analysis workflows; external runtime |
| RankForge | 21 | Search-visibility specialists |
| RustForge | 0 | Pinned external Rust references, not missing nested skills |
| UIForge | 12 | Frontend specialists |
| VoiceForge | 4 | Rewrite, validation, diagnostics and legacy source material |

Standalone inventory and public treatment:

| Entrypoint | Scope | Public treatment |
| --- | --- | --- |
| ask-sonner | Sonner toast guidance | Optional frontend detail, not headline |
| brandkit-gen | Image-led identity direction | Creative capability; optional |
| diagnosing-superpowers | Evidence-based session diagnostics | Supporting workflow |
| doc-audit-sync | Documentation audit and synchronization | Engineering support |
| fleet-auditor | Agent token/cost analysis | Conditional on runtime/data; no savings claim |
| gravitas | Engineering reliability guidance | Supporting workflow |
| imagegen-frontend | Website image/mockup direction | Creative capability; requires image tooling |
| media-use | HyperFrames media workflows | Optional runtime/provider-dependent |
| project-intelligence | Architecture and change-impact analysis | Supporting workflow; graph availability varies |
| resume-checkpoint | Prior session recovery | Host-dependent supporting workflow |
| screenshot-driven-ui | Real-browser visual iteration | UI quality practice |
| using-superpowers | Skill discovery guidance | Internal workflow, not separately marketed |
| write-swift | Swift design, concurrency and testing | Language support |
| writing-skills | Skill creation and maintenance standards | Supporting workflow |

No skill contents, nested asset inventory or internal paths need to be publicly exposed. Review all 11 family summaries for public suitability; REAForge must always be described as authorized analysis. Runtime claims require a reproducible host-specific check.

## Source and license review

**2026-12-12 positioning update:** the owner changed the planned product to a free, non-commercial skillset. The source/rights findings below remain applicable to any distribution; this does not imply open-source licensing or authorize publishing the private skillset.

The existing [source register](../../SOURCES.md) and [third-party notices](../../docs/third-party-notices.md) are the starting point, not an exhaustive legal determination. VoiceForge carries [component notices](../../.agent/skills/VoiceForge/THIRD_PARTY_NOTICES.md) and local MIT / Apache-2.0 license files. Recorded licenses include MIT (e.g. Superpowers adaptations, UI UX Pro Max, RustickStack pruning, REA, native Three.js), Apache-2.0 (Impeccable, Sloptrim), BSD-3-Clause (Rust reference integration), CC BY 4.0 (Unslop), and CC0 (documented Kenney SFX). Verify exact material and applicable rights rather than treating every family as uniformly licensed.

Commercial sale is not inherently prohibited by the listed permissive licenses, but distributing the collection does not eliminate recipients' upstream rights. Preserve MIT/BSD notices, Apache license/required notices and modification markings, CC BY attribution/source/license/change information and its no-additional-restrictions requirements, as applicable. Do not imply upstream endorsement or proprietary ownership of third-party material. Use license-compliant packaging, and review external runtime/provider/media terms separately. This is a technical screening, not legal clearance.

| Finding | Severity / next action |
| --- | --- |
| Source register explicitly lists scroll-animations and project-intelligence as unconfirmed origins | Distribution blocker for affected material until authorship or permission is established, or material is excluded/replaced |
| Central Impeccable and Unslop notices point to former standalone paths; no license/notice-named files appeared under current UIForge/ui-craft tree | Restore/verify original texts and attribution against pinned upstream revisions and current canonical/mirror packages before distributing |
| Source register and notices contain historical paths and counts; plugin manifest says eight composites despite current eleven | Reconcile in a separate core maintenance change, not as website scope creep |
| No repository-root LICENSE file at audited tree | Owner must establish terms for local work and packaging, preserving upstream grants; no blanket all-rights-reserved assertion over imports |
| Confirmed source relationships are not complete per-file rights clearance | Verify exact pinned license coverage for each distributed entrypoint, reference, script, asset and mirror; investigate unverified or unlisted components (including external runtime and media prerequisites) |
| Historical runtime test statements are not fresh test evidence | Do not market benchmark, compatibility, security, or quality guarantees; run targeted tests before specific public claims |

Public pre-launch website may proceed with original capability summaries and independently licensed assets, but all skillset distribution (including free releases) remains gated. Public build must not include skill source or internal planning notes. An allowlisted acknowledgement can identify sources accurately without exposing private repository data. Never publish a third-party source file merely because it was imported into the private repository.

## Website execution scope

- Phase 1: product truth captured in [PRODUCT.md](../PRODUCT.md); audience and stack remain marked as open/inferred. No existing root PRODUCT.md or DESIGN.md was found.
- Phase 2: UIForge/UI Craft new-work direction selection and owner approval. Pinned engine 0.1.31 must run its context and concept-seed workflow; do not claim a manual proposal is a seeded result.
- Phase 3: UIForge/landing-page-design hero then below-fold narrative. Content architecture can be prepared in parallel; final composition must follow approved direction.
- No edits to existing skills, license texts, mirrors, CI, settings or main branch. The website docs are internal design inputs, not public assets.
- Environment: codebase-memory graph tools not exposed; used focused GitHub reads. Local Impeccable binary absent and release download inaccessible in this environment. No tool run, visual comp, or browser rendering claimed.
