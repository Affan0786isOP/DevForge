---
name: visual-redesign
description: A non-destructive visual improvement process for existing interfaces. Preserves application behavior while deriving design choices from the product, brief and existing constraints.
---

# Visual Redesign

Improve the visual quality of an existing interface without changing what the product does. Diagnose before styling; derive the visual direction from the product and user brief rather than applying a preset aesthetic.

## When to use

Use this skill when an existing interface needs a visual overhaul and its purpose, flows and behavior should remain intact. For a primarily new interface, use `frontend-design`. Add `unslop` only when generic or templated treatment is a specific part of the problem. For a marketing landing page, use `landing-page-design` as the primary skill.

## Authority

1. The user's brief, existing brand, product requirements, technical constraints and approved scope win.
2. When Visual Redesign is primary, complete the decision sheet in [`00-decision-sheet.md`](references/00-decision-sheet.md) before choosing new visual tokens. When supporting another primary skill, reuse its approved direction and omit a second decision sheet; contribute only preservation, consistency and task-relevant checks.
3. Use [`anti-slop-foundation.md`](references/anti-slop-foundation.md) for the decision process when Visual Redesign is primary; when supporting another skill, read only references needed for behavior preservation, visual consistency or the named issue.
4. Treat [`prescriptions.md`](references/prescriptions.md) as optional example material only. Its sample values and treatments are not defaults or acceptance criteria.
5. Use [`surgical-rules.md`](references/surgical-rules.md) for the non-destructive implementation and verification procedure.

## Scope and sacred invariant

**Preserve application behavior.** Do not change state handling, validation, event handlers, API contracts, data semantics, authentication, routing or business logic as part of a visual redesign.

Prefer CSS and design-token changes. Class-name changes are allowed only after checking selector usage and runtime references. Make DOM or semantic-markup changes only when required for presentation, responsive behavior or accessibility and when they do not alter product behavior. Do not add new product features or interaction patterns under the label of visual polish.

Preserve factual copy, approved assets and content order by default. Meaningless placeholder material may be replaced with clearly truthful or clearly labelled sample content. Do not invent testimonials, customer identities, metrics, capabilities or other factual claims. Content or asset changes beyond placeholder cleanup require user authorization.

## Working sequence

1. Inspect the rendered interface and source. Map high-risk components and behavior before touching styles.
2. Record the visual and functional baseline. Use screenshots when the environment supports them.
3. If Visual Redesign is primary, complete the decision sheet and critique it against the actual product; otherwise reuse the primary skill's approved direction.
4. Apply changes in small, reversible layers. Do not add atmosphere or motion merely to fill a layer.
5. Verify existing flows, states, accessibility and responsive behavior after implementation.
6. Report what changed, what was deliberately preserved and anything that still needs real-device or visual verification.

A page can be distinctive without grain, blur, gradients, scroll reveals, hover lift, rounded cards or motion. Add any treatment only when it has a specific job in this product.
