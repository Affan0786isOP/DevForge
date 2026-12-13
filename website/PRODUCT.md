# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Implemented as a dependency-free static HTML/CSS/JavaScript site with a Node.js 22 build and Chromium smoke tests. Selected as the simplest viable stack under the owner's authorization to execute all phases; Vercel Hobby is the owner-approved target for the non-commercial website; a custom domain is not committed. The public site lives in `website/` within the existing private DevForge repository; its deployment must be independent of the skill distribution.

## Users

Proposed primary audience (inferred, not yet independently confirmed): developers and technical teams already using AI coding agents who want repeatable, domain-specific software development workflows rather than assembling disconnected skills themselves. Do not claim validated market segments, adoption, or support for particular hosts without evidence.

## Product Purpose

DevForge is a curated, coordinated skill library for development and autonomous coding agents. The owner confirmed on 2026-12-12 that DevForge is to be a free, non-commercial skillset, superseding the earlier paid proposal. The first website introduces the product, its capability families, and its operating model before any skillset release. Availability is **Coming Soon**. Success at this stage is accurate understanding of what DevForge is and why its architecture is useful, not sales or sign-ups.

## Positioning

Proposed: A free skillset for AI-powered software development.

The distinguishing mechanism documented in the repository is a universal intake and orchestration layer (AutoForge) paired with focused domain workflows. The selected workflow loads relevant specialists progressively and preserves domain ownership, project context, approval boundaries, and evidence-backed verification. This is a library of agent instructions and associated resources, not a standalone AI model, hosted IDE, or autonomous runtime. It uses the capabilities of the active agent environment; no universal host or runtime support is implied.

DevForge includes upstream material. Describe the value of curation, adaptation, coordination, and engineering standards; do not imply exclusive ownership of every incorporated skill.

## Operating Context

- An agent receives a development or specialist task. AutoForge routes it once to the owning workflow; project work follows the software lifecycle. Specialists retain their own boundaries.
- Native agent capabilities are preferred where available. External runtimes and optional integrations have their own prerequisites and may require authorization.
- The canonical skill tree is `.agent/skills/`; a Claude-compatible skill mirror and plugin manifest are present under `claude/skills/` and `.claude-plugin/`. Their presence is not proof of successful installation on every platform.
- The website is separate from product packaging and must not become an interface that executes agent tasks.

## Capabilities and Constraints

| Family | Verified scope |
| --- | --- |
| AutoForge | Intake, domain routing, project precontext, lifecycle, approvals, verification |
| UIForge | UI/UX, landing pages, interface craft, redesign, mobile web, opt-in prototyping/recreation |
| AnimForge | Animation implementation, motion review, scroll motion and performance |
| AgentForge | Selected subagent decomposition, coordination, handoffs and independent review; only when the host supports actual dispatch |
| QualityForge | Code review, bug investigation, proof-first maintenance, complexity and authorized security audits |
| DemoForge | Product launch and demo video workflows using HyperFrames; optional media modules |
| RankForge | Evidence-led search visibility, technical/content SEO and measurement |
| VoiceForge | Fact-preserving rewriting and writing validation |
| 3JSForge | Native Three.js browser scenes, rendering, shaders, asset handling and performance; not R3F or standalone engines |
| RustForge | Rust-specific design, implementation, review and measured porting/acceleration; pinned external references, not bundled runtime |
| REAForge | Authorized shipped-artifact/runtime analysis and REA engineering guidance; REA itself is not installed by this library |

Standalone skills augment brand/media direction, visual QA, documentation, project intelligence, reliability, language-specific guidance, agent/session support, and skill maintenance. See the private [product audit](docs/product-audit.md).

Confirmed website constraints: same private repository, `website/`, public-facing non-commercial showcase, free skillset positioning, Coming Soon, no public skill downloads or checkout. No authentication, account/dashboard, announced price, release date, or waiting-list collection in the initial scope. A working in-page navigation action is appropriate; Coming Soon is a status, not a misleading purchase control.

Public content is a deliberately curated allowlist of capability summaries, approved visuals and sanitized examples. Never copy or glob the private skill tree into a build; do not serve raw prompts, instructions, references, scripts, source maps containing private code, secrets, private Git metadata, or unauthorized source links. Deployment credentials are server/CI-only. Preserve applicable notices for any distributed third-party material. Any skillset distribution, even free, is subject to the license/provenance gate in the audit. No monetization, paid-product advertising or checkout on the non-commercial host; reassess hosting terms before any change in business model.

## Brand Commitments

Name: DevForge. Forge family names as documented in the current repository. Free, non-commercial skillset, Coming Soon. The working visual direction is Engineering Atlas (see DESIGN.md), selected from the recommended candidate under the owner's broad implementation authorization. The owner authorized implementation and public deployment of the free Coming Soon site; the formal seeded design review remains unavailable. The owner supplied original SVG brand artwork and requested its navy, slate and ember-orange palette on 2026-12-13. Preserve those assets and use the contrast-safe semantic palette in DESIGN.md. The site-wide typography is restricted to Space Grotesk and DM Sans, as documented in DESIGN.md. The public product voice should be precise and developer-readable; this is a proposed direction, not an established brand guideline.

## Evidence on Hand

Inventory and source review anchored at commit `28aad218c2654ce63573a2b68607405c6ce8a9a3`. See [README](../README.md), [import manifest](../IMPORT_MANIFEST.md), [source register](../SOURCES.md), [third-party notices](../docs/third-party-notices.md), and [product audit](docs/product-audit.md). The repository describes validation workflows and historical DemoForge render tests. Those are evidence of documented engineering practices, not measured customer outcomes or fresh runtime tests from this audit. No verified customer logos, testimonials, conversion metrics, pricing, launch date, or public-ready demonstration assets were established. Do not fabricate them.

## Product Principles

- Explain the actual workflow mechanism, not a raw skill count or unsupported superiority claims.
- Show useful domain capabilities in language developers recognize; preserve conditional boundaries.
- Keep private implementation private and honor upstream attribution and rights.
- Use native capabilities and minimal software architecture, with real verification instead of speculative complexity.
- Keep the coming-soon experience truthful, navigable and useful without requiring an account.

## Accessibility & Inclusion

Follow the repository frontend defaults: readable contrast, semantic structure, keyboard access, visible focus, usable touch targets, responsive layout, and reduced-motion support. Aim for WCAG 2.2 AA where applicable; verify before claiming conformance. No product-specific audience accessibility needs have been established.
