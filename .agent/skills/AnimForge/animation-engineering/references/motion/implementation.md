# Motion implementation by host

Use Motion when the requested behavior benefits from its layout, presence or gesture controls. Check the lockfile, package exports and nearby imports first. Keep a working Framer Motion integration in its current package family. A migration or new dependency requires separate scope. Use the [shared policy](../../../references/motion-policy.md) for timing and reduced motion.

| Host | Implementation and lifetime |
| --- | --- |
| [React](https://motion.dev/docs/react-animate-presence) | With `motion/react`, place `AnimatePresence` outside the condition that removes its child. Key direct children by durable item identity. Use `layout` for geometry changes or a scoped `layoutId` for continuity across components. Keep only one animation owner per shared element. |
| [Vue](https://motion.dev/docs/vue) | Check for `motion-v` or Nuxt auto-imports. Keep the presence wrapper mounted while a keyed child leaves through `v-if`. Dispose manually registered listeners on unmount. |
| [JavaScript](https://motion.dev/docs/animate) | Scope targets to the current root. Retain playback controls for active sequences, stop superseded work and dispose subscriptions on teardown. Confirm the installed entry point supports the chosen feature. |

For continuous feedback, derive presentation from a motion value instead of re-rendering a component on every sample. When subscribing via `.on("change", handler)`, retain and invoke the unsubscribe function. Keep semantic state in the host application. A departing overlay must release interaction according to its dismissal contract even when playback is interrupted.

Verify by reordering items while one exits, reversing a drag and remounting the component. Check keyboard focus and the final state with reduced motion enabled. Disable spatial movement explicitly for custom drivers outside the library's reduced-motion handling.

For optional documentation tools see [AI Kit](optional-ai-kit.md). Upstream reference for comparison only: [Motion platform guidance](https://github.com/motiondivision/ai-kit/tree/293de53a125d2f1626a5a315fe33d99b0b5349a6/skills/animate).
