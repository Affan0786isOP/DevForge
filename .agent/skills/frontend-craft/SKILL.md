---
name: frontend-craft
description: Route frontend design and implementation tasks to the smallest relevant set of specialist skills. Load only selected skills and their required references.
---

# Frontend Craft — Composite Skill Index

Use this file as a lightweight router. Do not preload the seven component skills. Classify the task, select the minimum relevant skill set, then read only those `SKILL.md` files and the references they explicitly require.

## Skill catalogue

| Skill | Use when | Primary responsibility |
|---|---|---|
| `frontend-design` | Designing or implementing a substantial interface or establishing its overall visual direction | Product-level visual system, hierarchy, interaction and accessibility |
| `landing-page-design` | Creating or restructuring a marketing, product, launch or conversion-focused landing page | Landing-page narrative, sections and conversion flow |
| `visual-redesign` | An existing interface needs a visual overhaul while retaining its purpose and behavior | Diagnose and improve an existing UI without damaging its behavior |
| `unslop` | An interface looks generic, templated, repetitive or AI-generated | Remove generic patterns and strengthen product-specific character |
| `dark-mode-engineering` | Implementing, debugging or auditing dark mode, theme tokens, contrast and consistency | Dark-theme design and implementation |
| `mobile-native` | Fixing or auditing mobile web-platform behavior such as touch, viewport, safe areas, scrolling or browser chrome | Phone-browser behavior and real-device verification |
| `pick-ui-library` | The user asks for a UI-library recommendation or explicitly authorizes choosing/changing one | Evaluate and choose a UI library against project constraints |

## Routing rules

1. Identify the requested deliverable, current interface state, existing stack and constraints before selecting skills.
2. Load the one skill that most directly owns the task. Add another only when the work genuinely crosses its domain.
3. For a new general-purpose interface, start with `frontend-design`. Add `pick-ui-library` only when the user asks for a library decision or explicitly authorizes one.
4. For a landing page, use `landing-page-design`; add `frontend-design` only for broader product/interface decisions beyond the page.
5. For an existing non-landing application interface overhaul, use `visual-redesign`; add `unslop` when removing generic or templated treatment is an explicit part of the task. **Landing-page exception:** for a marketing, product, launch or conversion-focused landing page (including a redesign), `landing-page-design` is primary for narrative and section architecture. Add `unslop` when anti-generic cleanup is a distinct goal, and add `visual-redesign` only when preserving an existing implementation's behavior or structure is a material constraint.
6. When dark mode itself is the deliverable (theme initialization, persistence, tokens, contrast or debugging), use `dark-mode-engineering` as primary. When dark mode is one part of a broader new-interface, landing-page or existing-interface redesign, keep that deliverable's skill primary and add `dark-mode-engineering` for theme-system work. Add `mobile-native` only when phone-browser behavior, safe areas or touch-specific theme behavior is in scope.
7. `mobile-native` owns mobile web-platform behavior, not the whole visual design of a mobile interface. For a new mobile-first interface, use `frontend-design` as primary and add `mobile-native` for touch, viewport and browser behavior. For an existing interface redesign, use `visual-redesign` as primary and add `mobile-native` for those platform concerns. For a landing page, keep `landing-page-design` primary and add `mobile-native` only when the brief includes mobile-browser behavior beyond responsive composition.
8. Prefer the project's existing stack. Do not invoke `pick-ui-library` or introduce a dependency merely because a specialist mentions a preferred library.
9. Avoid loading all seven skills by default. Do not read unrelated references, examples or assets.
10. When multiple skills are selected, each owns only its stated domain. The primary task skill leads; supporting skills contribute only within their scope.

## Routing examples

Use these scenarios to resolve common overlaps; load only the listed specialists and their required references.

| Realistic request | Primary skill | Add only when |
|---|---|---|
| Build a new desktop dashboard | `frontend-design` | `pick-ui-library` for an explicitly requested chart/component library decision; `dark-mode-engineering` if theme implementation is also requested |
| Build a new mobile-first web app | `frontend-design` | `mobile-native` for touch, viewport, safe-area or browser behavior |
| Redesign an existing mobile dashboard without changing behavior | `visual-redesign` | `mobile-native` for platform-specific mobile fixes; `unslop` when anti-generic cleanup is an explicit goal |
| Create or redesign a marketing landing page | `landing-page-design` | `mobile-native` for browser-platform issues; `unslop` for a distinct anti-generic cleanup pass; `visual-redesign` only when preserving existing implementation behavior/structure is material |
| Fix dark-mode initialization or theme-token parity in an existing app | `dark-mode-engineering` | `mobile-native` for device/browser-specific behavior; `visual-redesign` only if a wider visual overhaul is authorized |
| Build a new dark-themed mobile web app | `frontend-design` | `dark-mode-engineering` for theme tokens and initialization; `mobile-native` for touch, viewport and browser behavior |
| Build a dark-themed marketing landing page | `landing-page-design` | `dark-mode-engineering` for theme implementation; `mobile-native` only for browser-platform behavior |
| Clean up an existing generic-looking settings page | `visual-redesign` | `unslop` for systematic anti-generic diagnosis |
| Unslope an existing marketing landing page | `landing-page-design` | `unslop` for the explicit anti-generic pass; `visual-redesign` only when preserving implementation behavior/structure is material |
| Recommend a chart, dialog, toast or state library | `pick-ui-library` | Check the installed stack first; do not replace an existing dependency without approval |
| Build a dashboard and explicitly ask you to choose its chart or UI library | `frontend-design` | `pick-ui-library` for the opt-in library decision; keep the existing stack unless a change is approved |
| Design or implement a web animation system | Outside Frontend Craft: Motion Engineering | Add the relevant Frontend Craft skill only for a separate design or platform concern |
| Fix a phone-only tap, viewport, safe-area or browser-chrome bug | `mobile-native` | Motion Engineering only if the requested fix is actually animation design/implementation |
| Fix an API, data, business-logic or state bug with no visual/platform scope | Outside Frontend Craft | Use the relevant engineering/debugging skill; do not load a design specialist just because the bug appears in a UI |

## Authority and conflict resolution

Apply guidance in this order:

1. The user's explicit brief, existing product requirements, brand assets, technical constraints and approved scope.
2. The specialist skill that owns the immediate task, but only within that skill's domain.
3. Shared invariants: preserve product behavior and data integrity, do not fabricate factual claims or social proof, meet accessibility requirements, and respect responsive behavior and reduced-motion preferences.
4. Reference examples, presets, checklists and trend catalogs. These are optional starting points, never mandatory visual defaults.

A narrower specialist does not override the user's brief or shared invariants. Specific examples never override a project-specific decision. When two rules still conflict, preserve the existing product and choose the option that changes the least outside the authorized scope; document a material trade-off instead of silently choosing.

## Cross-skill sources of truth

Use one canonical owner for rules that recur across references:
- **Motion implementation, timing, easing, gesture physics and library choice:** Motion Engineering. Frontend Craft may describe intent, visual states and review risks, but its production examples must not implement a competing motion system.
- **Phone-browser behavior, hover capability, touch target sizing, tap feedback and real-device verification:** Mobile Native. Other skills should link to this guidance rather than restating numeric platform rules.
- **Unslop starting token values:** `unslop/references/tokens.md`. The redline steps refer to it instead of maintaining a second spacing or typography scale.
- **Existing-interface preservation and rollback:** Visual Redesign's `surgical-rules.md`.
- **Landing-page section choice and sequencing:** Landing Page Design's `sections.md`; its architectures are options, not required ingredients.
- **Theme initialization, persistence and token implementation:** Dark Mode Engineering. Reuse the app's existing provider and persistence source.

## Domain ownership when skills overlap

- `frontend-design` owns the overall visual direction and new-interface design.
- `landing-page-design` owns landing-page narrative, section selection and conversion flow; its architecture examples are options, not required page ingredients.
- `visual-redesign` owns non-destructive changes to an existing interface. Preserve application behavior, data semantics and approved content by default.
- `unslop` owns diagnosis and removal of generic visual patterns. It may refine copy or assets only within the user's authorization or to replace clearly meaningless placeholders; it does not authorize new features or factual claims.
- `mobile-native` owns browser/platform behavior on phones: viewport units, touch, safe areas, scrolling and real-device verification.
- `dark-mode-engineering` owns theme initialization, persistence, token parity and dark-mode accessibility. Reuse an existing provider or initializer rather than adding a second source of truth.
- `pick-ui-library` is opt-in. Do not run it or change dependencies unless the user asks for a library decision or explicitly authorizes one.
- Motion design, animation implementation and animation-library selection are outside this composite. Route web motion work to Motion Engineering and React Native animation implementation to Animation Engineering. Do not use `pick-ui-library` to choose an animation stack, and do not use a nonexistent `animate` skill name.

When two selected skills overlap, the primary task skill owns the deliverable and supporting skills contribute only the relevant constraints above. Preserve the product and existing architecture over stylistic preferences. Treat examples, token values, component recipes and trend references as optional; derive choices from the current brief.

## Clarification and approval

Ask a question only when a missing decision materially blocks a sound result. Ask one concise, highest-impact question at a time; do not combine unrelated discovery questions from multiple skills. When a reasonable, reversible assumption is available, state it and proceed. Do not pause for another approval when the user has already authorized execution or explicitly said to proceed. For work that requires direction approval, present one coherent proposed direction and wait before making the visual changes.

## Minimal loading procedure

- Read this index.
- Select the smallest applicable skill set using the catalogue and routing rules.
- Read the selected component `SKILL.md` files from `.agent/skills/frontend-craft/<skill-name>/SKILL.md`.
- Follow only the references required by those selected skills and the current task.
- Report the selected skills briefly when useful; do not expose the full catalogue in routine task output.

## Scope boundary

This composite contains only these seven skills: `frontend-design`, `landing-page-design`, `visual-redesign`, `unslop`, `dark-mode-engineering`, `mobile-native`, and `pick-ui-library`. Other frontend-adjacent skills in the imported collection remain independent and are not implicitly part of this composite. Web and React Native motion specialists live outside this composite; route to them only when motion work is actually requested.
