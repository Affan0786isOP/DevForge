---
name: hyperframes
description: DemoForge composition contract and HyperFrames v0.10.63 reference lookup for authoring editable HTML video.
---

# HyperFrames

Use `npx hyperframes@0.10.63 <command>` in a shell with `DO_NOT_TRACK=1`. Pass `--skip-skills` when scaffolding. Load the [composition format](references/format.md) with this contract. Follow [DemoForge Step 4](../../step-4-deliver.md) for preview review and render authorization.

## Contract

`npx hyperframes@0.10.63 check --json` reports most violations with a `Fix:` line.

1. Every timed element has `class="clip"`, `data-start` and `data-duration` in seconds, and shows over `[start, start + duration)`: land an end state just before its end. `data-track-index` is only a Studio lane (clips that never overlap share one: `references/format.md`); paint order is `z-index`.
2. The video's length is the root's `data-duration`: overrun is cut, an early end holds the last frame.
3. Each composition builds one paused timeline and registers it after its tweens: `window.__timelines["<data-composition-id>"] = tl`.
4. No `Date.now()`, unseeded `Math.random()`, network fetches, timers or `repeat: -1`. Everything visible is a function of timeline time.
5. Never tween `display`, `visibility` or `autoAlpha` on a `.clip`; animate a child. Nested layers hide by `autoAlpha`, not `visibility`.
6. No CSS `transform` on an element GSAP transforms; animate transforms, not `left`/`top`/`width`/`height`.
7. Never `play()`, `pause()` or seek media. A `<video>` keeps its sound with `data-has-audio="true"`, else it is `muted`; music, voice, replacement sound and J/L cuts are a separate `<audio>`.
8. Every `<audio>` has an `id` or it is left out of the mix. No `crossorigin` on media. Time the `<video>`, never its wrapper.
9. Package the local font files for the families, scripts and weights used in the edit, with matching `@font-face` rules. Bundled fonts and compiler fallback availability are documented in the format.
10. Asset paths: `assets/...` (no leading `/`), in sub-compositions too.
11. Prepare grades, grain, blur and vignettes on supplied footage as local source assets using DemoForge’s authorized media-preparation routes.
12. A scene file puts its styles, markup and scripts inside `<template>` and styles its root as `#root`. Match each mounted host ID, scene root ID and timeline registration key. Intended overflow or overlap: `data-layout-allow-overflow`, `data-layout-allow-overlap`.

## References

- [Composition format](references/format.md) for markup, timing, media, and fonts.
- [CLI](../hyperframes-cli/SKILL.md) for checking, previewing, rendering, and delivery behavior.
- [Core recipes](../hyperframes-core/SKILL.md) for optional composition and editing patterns.
- [Captions](references/captions.md) for speech accessibility.

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.
