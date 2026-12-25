> Archived planning record. Status statements below apply to the original review. See [current integrations](integration-record.md) and [contribution guidance](../CONTRIBUTING.md).

# Search Visibility Skills — Baseline Audit

**Audit date:** 2026-11-17  
**Repository:** Affan0786isOP/DevForge  
**Baseline:** main at 12b4e9d080605298f16543fa92b8c75327e26625

## Inventory

The original SEO set contained 22 directories under .agent/skills: the seo master plus 21 specialist skills. Each directory initially contained only its SKILL.md. No SEO reference folders, templates, scripts, or test suite were present in DevForge.

## Findings

### Critical — the master skill did not own the requested workflow

The original seo skill primarily routed clear tasks to individual specialists. It did not define a persistent, user-guided lifecycle with discovery, evidence-based prioritisation, phase gates, progress tracking, or measured iteration. Its behaviour did not match the requested /seo experience.

**Resolution:** replace the master instructions while retaining .agent/skills/RankForge/SKILL.md as the /seo command entry point.

### High — Claude-specific runtime assumptions

The original master, audit, and specialist skills referenced CLAUDE_PLUGIN_ROOT, scripts/claude-seo, Python helpers, and plugin subagents. Those files and runtime were not present in DevForge. Calling these commands would be an unsupported assumption.

**Resolution:** add one canonical dependency gate. The /seo orchestrator uses available workspace/browser/API tools only, checks integrations before use, and reports missing capabilities. Do not import the upstream launcher or Python suite as part of this migration.

### High — referenced support files were absent

The original skill set referenced support material for quality gates, E-E-A-T, schema, Core Web Vitals, industry planning templates, GEO, agentic readiness, SXO, clustering, content briefs, backlinks, DataForSEO, and drift. None of those supporting files existed locally.

**Resolution:** restore 53 selected references and templates from the upstream MIT-licensed source at the pinned revision recorded in docs/third-party-notices.md. Optional Flow prompts, Google API manuals, image-generation references, and external runtime scripts remain unbundled and are explicitly guarded.

### High — specialist routes did not match installed skills

The original master/audit described agents or skill names such as seo-performance, seo-visual, seo-local, seo-maps, seo-matomo, seo-ecommerce, and seo-hreflang. They were not installed in DevForge.

**Resolution:** the routing matrix names only existing specialist entry points. The orchestrator must not invent missing specialists or imply that a local/business/e-commerce/international specialist is available.

### High — multiple roadmap owners

The master skill, seo-audit, seo-plan, and seo-flow each contained competing planning or orchestration behaviour. Their scopes were not cleanly separated.

**Resolution:** /seo owns the overall lifecycle and project state; seo-audit produces baseline findings; seo-plan converts evidence into the roadmap; seo-flow remains an optional auxiliary framework.

### Medium — overlapping discovery dimensions

GEO and agentic readiness, Google APIs and DataForSEO, image optimisation and image generation, site-wide audit and single-page review, and cluster strategy and page briefs had overlapping descriptions.

**Resolution:** define explicit boundaries in references/routing-matrix.md. A specialist may contribute evidence to more than one phase, but it does not own programme sequencing.

## Architecture decision

Keep the existing paths. The command remains .agent/skills/RankForge/SKILL.md. The master reads shared lifecycle references from its own references folder. The 21 specialists remain independently invocable and are loaded only when relevant. No new search-visibility directory or duplicate /search-visibility command is introduced.

## Known limitations retained

- The Claude SEO runtime and its scripts are not ported.
- Some specialist references and optional extension packages remain absent; see references/dependency-catalog.md.
- Google APIs, DataForSEO, Firecrawl, Banana/Gemini, Matomo, Moz, and Bing require actual tools/credentials and any applicable approval.
- Structural validation can prove file and route consistency; it cannot prove that live search APIs, external credentials, crawls, or ranking outcomes work.

## Acceptance target

A user can invoke /seo to be guided from discovery through a prioritized, approved, validated, measurable programme. Narrow tasks remain direct. No specialist route, external integration, state write, or completed outcome may be claimed without verification.
