---
name: motion-engineering
description: Route animation and motion tasks to the smallest relevant specialist skill for implementation, discovery, review, performance, motion reduction, scroll choreography, or interaction design. Load only the selected skill and its task-relevant references.
---

# Motion Engineering

A lightweight index for the DevForge motion skill family. This is a router, not a bundle of all motion instructions.

**Do not preload the component skills.** Identify the user's goal and target platform, select the smallest useful skill set, then read only those component `SKILL.md` files and the references they explicitly require.

## Specialist skill index

| Specialist | Invoke when | Mode and boundary |
|---|---|---|
| `animation-engineering` | Building or implementing component animations, transitions, gestures, springs, micro-interactions, or native/web motion | Implementation; routes by platform and stack |
| `animation-performance` | Motion is janky, drops frames, stutters, or needs rendering-pipeline diagnosis | Performance diagnosis and recommendations |
| `animation-vocabulary` | The user describes an effect but wants its correct motion term | Naming and explanation only |
| `apple-design` | Building or reviewing Apple-like physical interactions: drag, swipe, sheets, momentum, rubber-banding, velocity handoff, spring-driven UI | Interaction principles and tactile behavior |
| `emil-design-eng` | Applying design-engineering craft to micro-interactions, popovers, buttons, CSS transforms, clip-path, and component polish | Design/implementation guidance and focused references |
| `find-animation-opportunities` | Finding places in an existing interface where motion would genuinely help | Read-only discovery; proposes, does not implement |
| `improve-animations` | Auditing a codebase's existing motion and producing a prioritized improvement plan | Read-only audit and planning; does not edit application source |
| `remove-animations` | Reducing over-animation or deleting motion that has no user benefit | Subtractive implementation only; never adds or retunes motion |
| `review-animations` | Reviewing a motion diff or implementation against explicit craft standards | Review only; does not implement fixes |
| `scroll-animations` | Designing or implementing scroll-triggered or scroll-linked motion on the web | Scroll-specific implementation; use its platform and accessibility checks |
| `awwwards-motion` | The user explicitly asks for an award-caliber, editorial, immersive, or highly choreographed motion direction | Optional creative extension; not a default engineering requirement |

## Routing procedure

1. **Classify the job.** Distinguish creation, implementation, naming, discovery, audit/planning, review, performance diagnosis, subtraction, and scroll-specific behavior.
2. **Identify the platform.** Web, React Native/Expo, or another native stack changes the implementation route. Do not load platform references for a different stack.
3. **Choose one primary specialist.** Start with the skill that owns the requested outcome. Add a second only when the task crosses a real boundary.
4. **Load references progressively.** Read the selected skill's `SKILL.md`; follow only the reference links needed for the actual platform, technique, or finding.
5. **Keep execution boundaries intact.** A read-only advisor must not implement. A reviewer must not silently fix code. A subtractive skill must not add or retune animations.
6. **Verify motion in context.** Check real interaction, reduced-motion behavior, responsiveness, performance, and the project's target browsers/devices where applicable.

## Fast routing rules

- **Build a new animation or interaction:** `animation-engineering`.
- **Scroll effects:** `scroll-animations`; add `animation-engineering` only when its platform-specific implementation guidance is needed.
- **Find where motion could help:** `find-animation-opportunities` (read-only).
- **Improve existing motion across a codebase:** `improve-animations` (audit and implementation plans, read-only).
- **Remove unnecessary motion:** `remove-animations` (edits only to delete/reduce and clean up).
- **Review a change or diff:** `review-animations` (review only).
- **Diagnose dropped frames:** `animation-performance`.
- **Name an effect:** `animation-vocabulary`.
- **Gesture-driven physical behavior:** `apple-design`; use `animation-engineering` as well only if implementation details for the target stack are needed.
- **Micro-interaction and component craft:** `emil-design-eng`.
- **High-concept marketing/editorial choreography:** optionally add `awwwards-motion`, but only when the user wants that aesthetic.

## Conflict and overlap handling

- Do not run `improve-animations` and `remove-animations` as if they have the same authority. The former audits and plans broadly; the latter may implement only deletion/reduction.
- Do not ask `find-animation-opportunities` to modify code. It is read-only.
- Do not ask `review-animations` to fix the findings it reports. Hand implementation to `animation-engineering` or a suitable specialist after the review.
- `animation-performance` diagnoses frame delivery; it is not the authority for whether an animation should exist or what its intended feel should be.
- Treat `apple-design`, `emil-design-eng`, and `awwwards-motion` as design lenses, not permission to override project architecture, accessibility, performance, or user intent.
- Never apply Awwwards-style choreography by default. Product UI should remain restrained unless the user asks for a more expressive direction.
- If two specialist rules appear to conflict, preserve accessibility and user intent first, then project constraints and the narrowest task-specific guidance. Explain material trade-offs rather than silently combining incompatible rules.

## Awwwards decision: retained as optional

`awwwards-motion` stays in DevForge because its choreography, implementation, and anti-pattern references provide useful specialist material for expressive landing pages and narrative sequences. It is deliberately excluded from the default path: load it only when the requested visual direction justifies the additional complexity. The ordinary motion workflow remains grounded in purpose, restraint, performance, interruptibility, and reduced-motion support.

## Context budget

The index should remain the first and usually only file read for routing. Do not load the entire motion family. In most tasks, one specialist skill is sufficient; two is the normal upper bound unless the user explicitly requests a multi-stage audit or production workflow.
