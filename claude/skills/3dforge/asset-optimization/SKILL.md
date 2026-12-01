---
name: 3dforge-asset-optimization
description: Use when profiling or reducing 3D asset or scene cost in geometry, draw calls, materials, texture memory, loading, streaming, or rendering.
---
# Asset Optimization

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Profile representative scene and target device first. Record frame time, memory, load time, and quality constraints; inspect draw calls, overdraw, materials, triangles, shader variants, texture memory, animation, and streaming as applicable. Consider LOD, instancing, atlases, compression, culling, simplified collision, or streaming only when they fit the scene. Preserve material/animation/lighting behavior. Compare builds and test worst cases. Polygon, draw-call, and texture limits are project budgets, not universal standards.
