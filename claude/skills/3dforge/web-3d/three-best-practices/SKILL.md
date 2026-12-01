---
name: 3dforge-three-best-practices
description: Use when creating, debugging, or optimizing imperative Three.js scenes, WebGL or WebGPU rendering, loaders, materials, or GPU resource lifetimes.
---
# Three.js

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Confirm installed version and renderer API. Keep scene, render loop, resize, input, and resource ownership explicit. Reuse geometry/materials when safe; dispose owned geometries, materials, textures, render targets, and subscriptions. Avoid GPU resource creation in hot callbacks. Consider instancing, batching, LOD, culling, or simpler materials only when scene structure and profiling support it. Manage DPR deliberately; high DPR increases fragment work. Handle asset failures, unmount, resize, and WebGL context loss. Validate color-space/tone-mapping and test representative browsers/devices. No technique is universally fastest.


## Progressive rules

Load only the rule areas needed for the task:
- [Resource lifecycle](rules/resource-lifecycle.md)
- [Rendering performance](rules/rendering-performance.md)
- [Assets and shaders](rules/assets-and-shaders.md)
