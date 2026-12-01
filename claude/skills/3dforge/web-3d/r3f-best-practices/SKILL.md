---
name: 3dforge-r3f-best-practices
description: Use when creating or reviewing React Three Fiber scenes, hooks, frame loops, Canvas setup, Drei integration, or React and Three.js resource lifecycles.
---
# React Three Fiber

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Confirm React, R3F, Three.js, and Drei versions. Keep high-frequency transforms in frame callbacks or refs; avoid React state updates every frame. Use state for declarative scene changes, not transient simulation. Keep expensive resource identities stable and respect R3F disposal/ownership. Demand rendering suits static or interaction-driven scenes only when imperative changes invalidate correctly. Provide loading/error boundaries; measure React render cost separately from GPU cost. Keep accessible DOM controls outside canvas where practical. Verify current version behavior.


## Progressive rules

Load only the rule areas needed for the task:
- [React and frame loop](rules/react-and-frame-loop.md)
- [Resources and components](rules/resources-and-components.md)
- [Canvas and rendering](rules/canvas-and-rendering.md)
