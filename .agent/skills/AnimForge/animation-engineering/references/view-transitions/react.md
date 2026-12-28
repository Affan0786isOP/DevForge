# React View Transitions

Check matching React and React DOM exports before importing `ViewTransition` or `addTransitionType`. Stable React 19.3 exposes these APIs. Earlier releases and framework channels vary. Check the [Next.js route](nextjs.md) separately. If the exports are absent, keep the current transition strategy or a static update. Browser feature detection cannot repair a missing build-time import.

- Wrap the changing content with a boundary that mounts or leaves with it. Trigger eligible updates through `startTransition`, deferred rendering or Suspense. Keep urgent typing and focus updates immediate.
- Use `enter` and `exit` for insertion and removal, `update` for persistent content and `share` for continuity. Match a stable `name` between outgoing and incoming boundaries in the same commit. For reordered rows keep stable React keys and one boundary per moving row.
- For meaningful navigation direction, call `addTransitionType` inside the transition action. Map the type to a CSS class and define a quiet default for untyped updates. Set `default="none"` where incidental animation competes with an intentional one.
- A late Suspense reveal can occur separately. Keep its fallback usable and give the reveal an independent treatment. For custom Web Animations API work, use React's transition event targets and respect [reduced motion](../../../references/motion-policy.md) in JavaScript and CSS.

Verify rapid reversal, unique names, resolved and suspended content, and unsupported browser behavior. See [React API](https://react.dev/reference/react/ViewTransition), [Vercel's reviewed skill](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-view-transitions) and [diagnosis](troubleshooting.md).
