# Diagnose a missing or incorrect View Transition

| Symptom | Check |
| --- | --- |
| Import or build fails | Verify installed client exports, renderer versions and framework channel before checking browser support. |
| Route updates without animation | Check reduced motion and browser support first. Confirm the boundary participated in an eligible update and a persistent parent did not absorb the change. |
| Wrong item morphs or capture fails | Inspect both snapshots for duplicate names, including responsive copies and hidden-but-rendered elements. Verify keys survive reorder and the two representations participate in one transition. |
| Double movement | Inspect the root snapshot, nested page boundaries and library layout effects. Assign one owner to each moving surface. |
| Back navigation or delayed content falls back | Check for missing direction metadata and separate Suspense commits. Use an untyped fallback that keeps content accessible. |
| Rapid navigation leaves stale content | Cancel obsolete async work. Track state independently of animation completion and test multiple reversals under throttling. |

Record the final URL, focused element and visible state with animation enabled, disabled and interrupted. Distinguish skipped effects from failed updates. Follow the host-specific guidance for [DOM](native-web.md), [React](react.md) or [Next.js](nextjs.md).
