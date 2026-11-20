---
name: frontend-craft
description: Route frontend design and implementation tasks to the smallest relevant set of specialist skills. Load only selected skills and their required references.
---

# Frontend Craft — Composite Skill Index

Use this file as a lightweight router. Do not preload the thirteen specialists. Classify the task, select the minimum relevant skill set, then read only those `SKILL.md` files and the references they explicitly require.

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
| `pixel-perfect` | The user explicitly requests pixel-perfect replication or exact reference matching, or invokes Pixel Perfect by name | Reproduce a supplied reference with a structured extraction/build/visual-diff pipeline; strict opt-in |
| `emil-design-eng` | A component needs design-engineering critique, micro-interaction craft, or detailed UI polish | Component craft and interaction-detail guidance; Motion Engineering owns production motion implementation |
| `break-ui` | The user explicitly asks to stress-test a component or try realistic worst-case data | Adversarial data/layout testing; report failures and proposed fixes before changing code |
| `apple-design` | An interaction needs direct-manipulation, gesture, spatial-consistency, or Apple-style design principles | Interaction-design lens; Motion Engineering owns production motion implementation |
| `prototype` | The user explicitly asks for distinct interactive alternatives and a live picker, or invokes Prototype by name | Isolated interactive variants; never silently starts during ordinary design work  |
| `web-design-guidelines` | The user explicitly asks to review/audit UI, accessibility, UX or site best-practice compliance | Read-only, line-specific audit against freshly fetched Vercel Web Interface Guidelines |

## Routing rules

1. Identify the requested deliverable, current interface state, existing stack and constraints before selecting skills.
2. Load the one skill that most directly owns the task. Add another only when the work genuinely crosses its domain.
3. For a new general-purpose interface, start with `frontend-design`. Add `pick-ui-library` only when the user asks for a library decision or explicitly authorizes one.
4. For a landing page, use `landing-page-design`; add `frontend-design` only for broader product/interface decisions beyond the page.
5. For an existing non-landing application interface overhaul, use `visual-redesign`; add `unslop` when removing generic or templated treatment is an explicit part of the task. **Landing-page exception:** for a marketing, product, launch or conversion-focused landing page (including a redesign), `landing-page-design` is primary for narrative and section architecture. Add `unslop` when anti-generic cleanup is a distinct goal, and add `visual-redesign` only when preserving an existing implementation's behavior or structure is a material constraint.
6. When dark mode itself is the deliverable (theme initialization, persistence, tokens, contrast or debugging), use `dark-mode-engineering` as primary. When dark mode is one part of a broader new-interface, landing-page or existing-interface redesign, keep that deliverable's skill primary and add `dark-mode-engineering` for theme-system work. Add `mobile-native` only when phone-browser behavior, safe areas or touch-specific theme behavior is in scope.
7. `mobile-native` owns mobile web-platform behavior, not the whole visual design of a mobile interface. For a new mobile-first interface, use `frontend-design` as primary and add `mobile-native` for touch, viewport and browser behavior. For an existing interface redesign, use `visual-redesign` as primary and add `mobile-native` for those platform concerns. For a landing page, keep `landing-page-design` primary and add `mobile-native` only when the brief includes mobile-browser behavior beyond responsive composition.
8. Prefer the project's existing stack. Do not invoke `pick-ui-library` or introduce a dependency merely because a specialist mentions a preferred library.
9. Use `web-design-guidelines.md` for explicit UI, accessibility, UX or best-practice audit requests. It is a read-only reviewer: fetch the live Vercel rules before every audit, inspect only the requested scope, and do not apply fixes unless explicitly authorized. Do not invoke it automatically for ordinary design or implementation tasks. Avoid loading all thirteen specialists by default. Do not read unrelated references, examples or assets.
10. When multiple skills are selected, each owns only its stated domain. The primary task skill leads; supporting skills contribute only within their scope.

## Strict opt-in specialists

- **Pixel Perfect is strictly opt-in.** Load `pixel-perfect` only when the user explicitly asks for pixel-perfect replication, exact reference matching, or invokes Pixel Perfect by name. A supplied screenshot, mockup, Figma frame, or website URL alone is not an invocation. General inspiration, redesign, critique, or improvement requests stay on their ordinary Frontend Craft route. Never silently switch to strict replication.
- **Prototype is strictly opt-in.** Load `prototype` only when explicitly invoked by name or when the user clearly asks for multiple genuinely distinct interactive variants with a picker. Do not infer a request to prototype from ordinary design or implementation work.
- **Break UI is task-opt-in.** Load `break-ui` only for an explicit request to stress-test, break, or probe realistic worst-case UI data. It reports findings before fixing.
- `emil-design-eng` supplies component-craft and micro-interaction guidance; it does not own production motion implementation.
- `apple-design` supplies Apple-inspired interaction-design principles; use Motion Engineering for production motion implementation.

## Routing examples

Use these scenarios to resolve common overlaps; load only the listed specialists and their required references.

| Realistic request | Primary skill | Add only when |
|---|---|---|
| “Replicate this screenshot pixel-for-pixel” | `pixel-perfect` | Only because exact replication is explicitly requested |
| “Here is a screenshot; redesign this page in our brand” | `visual-redesign` or `frontend-design` | Do **not** invoke `pixel-perfect` |
| “Try realistic worst-case data against this component” | `break-ui` | Report breaks before making fixes |
| “Build three genuinely different interactive variants with a picker” | `prototype` | Only on this explicit request  |
| “Audit this page against web interface guidelines” | `web-design-guidelines.md` | Fetch the live Vercel rules first; report findings only, without edits  |
| “Review this form for accessibility and UX issues” | `web-design-guidelines.md` | Add the primary design skill only if a separate design deliverable is requested |
| “Polish this dropdown and its interaction details” | `emil-design-eng` | Motion implementation remains with Motion Engineering |
| “Apply direct-manipulation interaction principles to this drag surface” | `apple-design` | Add a Motion Engineering implementer only if code changes are requested |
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
- `pixel-perfect` is strict opt-in and never activates merely because a reference image or URL is present.
- `prototype` is strict opt-in; do not silently create a variant picker.
- `break-ui` is selected only for an explicit adversarial data/stress-test request.
- `emil-design-eng` and `apple-design` are specialist lenses, not permission to override the user's brief or Motion Engineering's implementation ownership.
- `pick-ui-library` is opt-in. Do not run it or change dependencies unless the user asks for a library decision or explicitly authorizes one.
- Motion design, animation implementation and animation-library selection are outside this composite. Route web motion work to Motion Engineering and React Native animation implementation to Animation Engineering. Do not use `pick-ui-library` to choose an animation stack, and do not use a nonexistent `animate` skill name.

When two selected skills overlap, the primary task skill owns the deliverable and supporting skills contribute only the relevant constraints above. Preserve the product and existing architecture over stylistic preferences. Treat examples, token values, component recipes and trend references as optional; derive choices from the current brief.

## Clarification and approval

Ask a question only when a missing decision materially blocks a sound result. Ask one concise, highest-impact question at a time; do not combine unrelated discovery questions from multiple skills. When a reasonable, reversible assumption is available, state it and proceed. Do not pause for another approval when the user has already authorized execution or explicitly said to proceed. For work that requires direction approval, present one coherent proposed direction and wait before making the visual changes.

## Minimal loading procedure

- Read this index.
- Select the smallest applicable skill set using the catalogue and routing rules.
- Read the selected component `SKILL.md` files from `.agent/skills/frontend-craft/<skill-name>/SKILL.md`.
- For the `web-design-guidelines` reviewer, read `.agent/skills/frontend-craft/web-design-guidelines.md` directly.
- Follow only the references required by those selected skills and the current task.
- Report the selected skills briefly when useful; do not expose the full catalogue in routine task output.

## Scope boundary

This composite contains thirteen specialists: `frontend-design`, `landing-page-design`, `visual-redesign`, `unslop`, `dark-mode-engineering`, `mobile-native`, `pick-ui-library`, `pixel-perfect`, `emil-design-eng`, `break-ui`, `apple-design`, `prototype`, and `web-design-guidelines`. The web-design-guidelines reviewer lives directly in this folder as `web-design-guidelines.md`; the other specialists retain their existing directories. Keep responsibilities separate and load only the selected specialists. Web and React Native motion specialists live outside this composite; route to them only when motion work is actually requested.
