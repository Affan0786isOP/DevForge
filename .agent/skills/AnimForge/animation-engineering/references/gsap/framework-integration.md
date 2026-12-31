# GSAP lifecycle by framework

Build a scoped animation context after the client commits the DOM. Keep server output readable. When an import touches browser globals, defer it to the client and guard late resolution after unmount. Register plugins once. Revert the old context before rebuilding against changed targets.

- **React and Next.js** — In a client component with `@gsap/react`, pass a root ref as `scope` to `useGSAP`. Use `dependencies` and `revertOnUpdate: true` when changes require rebuilding. Wrap handlers that create later tweens in `contextSafe`. Without the hook, create `gsap.context(setup, root.current)` in an effect and return a function calling `ctx.revert()`.
- **Vue and Nuxt** — Create the context in `onMounted` against the template ref. Wait for `nextTick` before measuring a changed list. Revert on unmount and handle cached route deactivation if applicable.
- **Svelte** — Bind the root with `bind:this`. Return a synchronous teardown function from `onMount`. If setup awaits imports, keep the outer mount callback synchronous so teardown remains registered.
- **Vanilla JS** — Return a disposer from each setup function and invoke it before route replacement.

Remove listeners, timers and observers separately. Revert only owned timelines and triggers. Mount two instances, interrupt one, unmount it, then remount. Its sibling should keep playing, styles should reset and listener and trigger counts should return to baseline after disposal.
