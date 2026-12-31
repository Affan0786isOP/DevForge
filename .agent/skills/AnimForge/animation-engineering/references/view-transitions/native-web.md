# Native browser View Transitions

Use snapshots for an occasional change of context, such as opening a selected image. Keep direct manipulation on a live element. If React owns the transition, use [React boundaries](react.md) instead of wrapping the same update twice.

1. Start with the [same-document example](../platform-motion.md). Preserve focus and scroll restoration on its ordinary update path. Prepare data before capture.
2. For a same-document update, pass one function that commits the DOM and resolves after the new view is ready. Observe `updateCallbackDone` for application failures. A rejected `ready` can mean the animation was skipped even though the update ran. Never repeat a mutation to recover a skipped effect.
3. Assign a unique CSS `view-transition-name` to each participating element, reused across its old and new representations. Scope styles to the named `::view-transition-group()`, `::view-transition-old()` and `::view-transition-new()` snapshots. Avoid an incidental whole-page crossfade. Apply the [shared motion policy](../../../references/motion-policy.md).
4. For same-origin cross-document navigation, opt both pages in with `@view-transition { navigation: auto; }` only where appropriate. Keep ordinary navigation functional if either page opts out. Guard motion styles and opt-in for reduced motion.

Test unsupported browsers, repeated navigation, focus and history restoration. See [browser API](https://developer.mozilla.org/en-US/docs/Web/API/Document/startViewTransition) and [troubleshooting](troubleshooting.md).
