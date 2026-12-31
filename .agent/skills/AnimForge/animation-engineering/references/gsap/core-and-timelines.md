# GSAP sequences and playback

For projects already using GSAP, explicit requests or complex sequences that justify it, inspect the installed version and [motion policy](../../../references/motion-policy.md). Keep ordinary transitions in the existing stack. The [MIT notice](LICENSE-MIT) covers guidance from [GreenSock's skills](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills). Check runtime terms separately.

## Build a reversible sequence

- Scope targets to one mounted root. Use `to` when starting at the displayed state. Reserve `from` for an entrance toward existing styles and `fromTo` for known endpoints. Later overlapping start-state tweens can write prematurely during construction. Set `immediateRender: false` on those later tweens when their initial write should wait.
- Put shared easing and duration on timeline `defaults`. Convert millisecond tokens to seconds once. Label meaningful events, use `<` for the previous child's start and `>` for its end. A relative offset like `-=0.1` overlaps the current timeline end by a tenth of a second. Nest short timelines only where the group has a coherent purpose. For [scroll-driven playback](../../../scroll-animations/references/gsap-scrolltrigger.md), the scroll position controls the parent.
- Create a paused timeline once per interaction. On state changes use `play()` and `reverse()` from the current playhead. Reconcile focus and semantic state immediately. Guard stale completion handlers against rapid changes. Verify open → close → reopen before either direction finishes.

## Performance checks

For frequent updates, reuse `quickTo` for eased retargeting or `quickSetter` for direct position writes. Cache setters outside input handlers and batch geometry reads before writes. Profile concurrent tweens and layer count before promoting layers. Verify [cleanup on remount](framework-integration.md) before tuning. For persistent drops use [browser diagnostics](../../../animation-performance/SKILL.md).

See [plugins and utilities](plugins-and-utilities.md) only for specialized effects or value mapping.
