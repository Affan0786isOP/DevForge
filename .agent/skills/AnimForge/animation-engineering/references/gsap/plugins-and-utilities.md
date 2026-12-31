# GSAP plugin and utility selection

Check installed exports and register only selected plugins once in client code. Keep development helpers such as GSDevTools and MotionPathHelper out of production. Review [plugin documentation](https://gsap.com/docs/v3/Plugins/) for version-specific options.

| Goal | Approach and check |
|---|---|
| Reflow or reorder | Capture `Flip.getState` before the mutation, commit final layout, then run `Flip.from` using stable item identities. Verify focus and interrupted reorders. |
| Drag or release | Draggable handles tracking. Use InertiaPlugin only for intentional momentum. Keep native scroll access and provide a keyboard alternative. |
| Text choreography | SplitText needs a readable accessible name and cleanup via its revert API. Recheck line wrapping after fonts load. Reserve ScrambleText for nonessential text. |
| SVG | Choose DrawSVG for strokes, MorphSVG for shape changes or MotionPath for travel. Check viewBox scaling and provide a static result. |
| Custom dynamics | Prefer existing tokens. Use CustomEase for a justified curve or Physics2D for an explicit trajectory. |
| Scrolling | Use [ScrollTrigger](../../../scroll-animations/references/gsap-scrolltrigger.md) for linked playback. Use ScrollToPlugin only for intentional navigation that preserves user interruption. |

For continuous input, create reusable mapping functions once. Compose `gsap.utils.normalize(min, max)`, `clamp(0, 1)` and `interpolate(start, end)` with `pipe` after checking for a nonzero input range. Use `mapRange` for direct numeric conversion, then add units at the output. Use `snap` for discrete steps or `wrap` for cyclic indices. Scope `toArray` to the component and keep random values stable across reversals.
