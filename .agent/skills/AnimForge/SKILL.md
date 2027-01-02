---
name: animforge
description: Route animation and motion tasks to the smallest relevant specialist skill for implementation, discovery, review, performance, motion reduction, or scroll choreography. Load only the selected skill and its task-relevant references.
---

# AnimForge

A router for the nine motion specialists nested in this folder. Shared timing, accessibility, property and performance rules live in [motion-policy.md](references/motion-policy.md); consult it when a task needs one of those decisions.

Classify the job and the platform, pick the smallest specialist set, then read only those `SKILL.md` files and the references they require. Start with the one that owns the outcome and add a second only when the task crosses a real boundary; two is the normal upper bound unless the user asks for a multi-stage audit or production workflow.

| Specialist | Invoke when | Mode and boundary |
|---|---|---|
| [`animation-engineering`](animation-engineering/SKILL.md) | Building or fixing component animations, transitions, gestures, springs, micro-interactions, or native/web motion | Implementation; routes by platform and stack. Also owns React Native/Expo jank (thread and frame diagnosis) |
| [`animation-performance`](animation-performance/SKILL.md) | Web motion is janky, drops frames, stutters, or needs rendering-pipeline diagnosis | Web only; diagnosis and recommendations, not whether motion should exist |
| [`animation-vocabulary`](animation-vocabulary/SKILL.md) | The user describes an effect but wants its motion term | Naming and explanation only |
| [`improve-animations`](improve-animations/SKILL.md) | Auditing existing motion and planning prioritized fixes | Read-only on application source; an explicit `execute <plan>` is a separate implementation workflow. A specific fix wanted now goes to `animation-engineering` |
| [`improve-animations`](improve-animations/SKILL.md), [`find` mode](improve-animations/references/find-opportunities.md) | Finding places where motion is missing and would help ("what could be animated here?") | Read-only; proposes and rejects, never implements |
| [`remove-animations`](remove-animations/SKILL.md) | Reducing over-animation or deleting motion with no user benefit | Subtractive edits only; never adds or retunes motion |
| [`review-animations`](review-animations/SKILL.md) | Reviewing a motion diff or implementation against explicit craft standards | Review only, never fixes. Explicit request only, including nested calls: otherwise offer it ("ask me to run the animation review") and load nothing |
| [`scroll-animations`](scroll-animations/SKILL.md) | Scroll-triggered or scroll-linked motion on the web, including cinematic films, layered stages, drawn paths and reels | Scroll-specific implementation; add `animation-engineering` only for general component or platform guidance |
| [`awwwards-motion`](awwwards-motion/SKILL.md) | The user explicitly asks for award-caliber, editorial, immersive or highly choreographed motion | Optional creative extension, never a default; no override of architecture, accessibility, performance or intent |

## Rules

- Do not load platform references for a stack the project does not use.
- Keep authority boundaries: an advisor does not implement, a reviewer does not fix, a subtractive pass does not add. `remove-animations` is the only subtractive implementation route; do not substitute one specialist for another.
- Product UI stays restrained unless the user asks for a more expressive direction.
- If two specialist rules conflict, preserve accessibility and user intent first, then project constraints and the narrowest task-specific guidance, and explain material trade-offs.
- Verify motion in context: real interaction, reduced motion, responsiveness, performance and the target browsers or devices.
- To measure an authorized animation reference or compare it frame by frame, delegate the investigation to `REAForge/reanimate`; implementation and motion policy stay here. Not for routine motion work.
- For a web technique choice use the [engine decision table](animation-engineering/references/web.md#3-pick-the-tool--cheapest-that-works); ScrollTrigger stays with `scroll-animations`.
- For named providers see [external lookup](references/external-providers.md). Reuse the owning workflow's runtime or preset selection, or consult [UIForge's upstream catalogue](../UIForge/references/componentforge.md) if relevant.
- Use CreativeForge only when motion concepts are open, not for fixes or prescribed references.

Expected routes are in [routing-smoke-tests.md](references/routing-smoke-tests.md); sources are in [PROVENANCE.md](PROVENANCE.md).

**Direct invocation**: route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.
