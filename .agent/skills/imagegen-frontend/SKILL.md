---
name: imagegen-frontend-web
description: "Generate website design reference images or prompt blueprints, one horizontal image per section. Use for landing page concepts, section references, or UI comps with varied layouts and one shared palette. If no image tool is available, output prompts only. Does not write code."
---

# Elite Frontend Image Art Direction

Directs section-by-section frontend image prompts for web references. When no image-generation tool is available in the active environment, deliver the structured prompt blueprints only and state that no image was generated.

## When to Use & Phase Routing

For a new brief, read [Brief and doctrine](references/brief-and-doctrine.md) before choosing a visual direction. Preserve consent and privacy limits throughout.

Identify the art direction phase and load specialized references on demand:

1. **Combinatorial Art Direction Engine (Phase 2)**
   - Theme paradigms, hero architectures (Split Editorial, Massive Type, Minimal Monolith), composition anchors, signature components, and narrative spines.
   - **Reference File:** Read [art-direction-engine.md](references/art-direction-engine.md).

2. **Section Prompt Blueprints & Anti-Patterns (Phases 3 & 4)**
   - Prompt templates for heroes, feature grids, social proof, process flows, pricing cards, and footers. Banned defaults and CTA variations.
   - **Reference File:** Read [prompt-blueprints.md](references/prompt-blueprints.md).

3. **Visual Diff & Quality Auditing (Phase 5)**
   - Side-by-side consistency check across typography, palette harmony, section sequencing, and implementation readiness.
   - **Reference File:** Read [visual-diff-and-baseline.md](references/visual-diff-and-baseline.md).

## Core Universal Invariants
1. **One Horizontal Image Per Section:** Never generate generic full-page mockups that cram entire websites into a single prompt.
2. **Composition Variety:** Strictly ban identical repetitive 50/50 left-text/right-image layouts across consecutive sections.
3. **Shared Palette Spine:** All section prompts in a project must reuse the exact same color hexes and atmosphere rules.


## Optional creative direction

CreativeForge may contribute art direction for open visual decisions; this specialist retains image-generation constraints, approved references, rights and verification. Do not use it to change an explicitly requested reference or design.

**Direct invocation** — route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.