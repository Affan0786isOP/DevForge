---
name: frontend-craft
description: Route frontend design and implementation tasks to the smallest relevant set of specialist skills. Load only selected skills and their required references.
---

# Frontend Craft — Composite Skill Index

Use this file as a lightweight router. Do not preload the seven component skills. Classify the task, select the minimum relevant skill set, then read only those `SKILL.md` files and any references they explicitly require.

## Skill catalogue

| Skill | Use when | Primary responsibility |
|---|---|---|
| `frontend-design` | Designing or implementing a substantial interface; establishing visual direction, layout, typography, hierarchy, interaction and accessibility | Broad frontend design and product experience |
| `landing-page-design` | Creating or restructuring a marketing, product, launch or conversion-focused landing page | Landing-page narrative, sections and conversion flow |
| `visual-redesign` | An existing interface needs a visual overhaul while retaining its underlying purpose or functionality | Diagnose and redesign an existing UI |
| `unslop` | An interface looks generic, templated, repetitive or AI-generated and needs stronger visual character | Remove generic visual patterns and improve originality |
| `dark-mode-engineering` | Implementing, debugging or auditing dark mode, theme tokens, contrast and theme consistency | Dark-theme design and implementation |
| `mobile-native` | Building or refining mobile-first interfaces, touch interactions, responsive layouts or native-feeling mobile experiences | Mobile-specific UX and implementation |
| `pick-ui-library` | Selecting a component library or UI framework for a project | Evaluate and choose a UI library against project constraints |

## Routing rules

1. Identify the user's actual deliverable and the current state of the interface before selecting skills.
2. Load the one skill that most directly owns the task. Add another only when the task genuinely crosses responsibilities.
3. For a new general-purpose interface, start with `frontend-design`; add `pick-ui-library` only if library selection is unresolved.
4. For a landing page, use `landing-page-design`; add `frontend-design` only when broader product/interface decisions are also needed.
5. For an existing UI overhaul, use `visual-redesign`; add `unslop` only if generic or templated visual treatment is a specific problem.
6. For dark-theme work, use `dark-mode-engineering`. Add `frontend-design` only if the work also requires broader visual-system decisions.
7. For mobile-specific work, use `mobile-native`. Add `frontend-design` only if the task also requires a new overall design direction.
8. Use `pick-ui-library` as a decision skill, not as a mandatory step in every frontend task. Prefer the project's existing stack unless there is a concrete reason to change it.
9. Avoid loading all seven skills by default. Do not read unrelated references, examples or assets.
10. If two selected skills give conflicting guidance, follow the narrower task-specific skill for its domain and preserve existing project constraints. Do not silently introduce a new framework or redesign scope.

## Minimal loading procedure

- Read this index.
- Select the smallest applicable skill set using the catalogue and routing rules.
- Read the selected component `SKILL.md` files from `.agent/skills/frontend-craft/<skill-name>/SKILL.md`.
- Follow only the references required by those selected skills and the current task.
- Report the selected skills briefly when useful; do not expose the full catalogue in routine task output.

## Scope boundary

This composite contains only these seven skills: `frontend-design`, `landing-page-design`, `visual-redesign`, `unslop`, `dark-mode-engineering`, `mobile-native`, and `pick-ui-library`. Other frontend-adjacent skills in the imported collection remain independent and are not implicitly part of this composite.
