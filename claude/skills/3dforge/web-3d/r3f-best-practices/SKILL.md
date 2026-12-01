---
name: 3dforge-r3f-best-practices
description: React Three Fiber scene composition, hooks, lifecycle, and render performance.
---
# React Three Fiber
Confirm React, R3F, Three.js, and Drei versions. Keep high-frequency transforms in frame callbacks or refs; avoid React state updates every frame. Use state for declarative scene changes, not transient simulation. Keep expensive resource identities stable and respect R3F disposal/ownership. Demand rendering suits static or interaction-driven scenes only when imperative changes invalidate correctly. Provide loading/error boundaries; measure React render cost separately from GPU cost. Keep accessible DOM controls outside canvas where practical. Verify current version behavior.
