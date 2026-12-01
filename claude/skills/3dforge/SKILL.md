---
name: 3dforge
description: Use when a task involves real-time 3D, game-engine development, browser-based 3D, or a 3D asset pipeline and a focused specialist must be selected.
---
# 3DForge

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.


Domain router for real-time 3D and DCC workflows. Direct invocation hands off to AutoForge once; within an active AutoForge workflow do not recurse. AgentForge is used only after actual subagent dispatch is selected and available.

| Task | Specialist |
|---|---|
| Unity/Unreal gameplay, ECS, physics, networking | [game-development](game-development/SKILL.md) |
| Three.js / WebGL / WebGPU browser scene | [web-3d](web-3d/SKILL.md) → Three.js |
| React Three Fiber / Drei / React scene integration | [web-3d](web-3d/SKILL.md) → R3F |
| Modeling, topology, UV, retopology, export | [3d-modeling](3d-modeling/SKILL.md) |
| Blender, bpy/bmesh, procedural geometry, headless automation | [blender-python](blender-python/SKILL.md) |
| Character/asset skeletons and deformation | [rigging](rigging/SKILL.md) |
| Animation clips and game/asset motion | [3d-animation](3d-animation/SKILL.md) |
| PBR materials, texture painting/baking | [texturing](texturing/SKILL.md) |
| Mesh/material/texture/scene optimization | [asset-optimization](asset-optimization/SKILL.md) |
| GLSL/HLSL/ShaderLab and GPU shader work | [shader-programming](shader-programming/SKILL.md) |

General UI/UX and game menus remain UIForge. General web/mobile product motion remains AnimForge; 3D asset animation belongs here. AutoForge owns software lifecycle, project context, approvals, and integration. CAD, parametric manufacturing, 3D printing, robotics synthetic-data pipelines, and CAD runtimes are out of scope for v1.

Load only the relevant specialist and linked references. FPS, polygon, draw-call, topology, precision, and texture limits are target-specific—not universal pass/fail thresholds. Verify against actual versions, target hardware, renderer, asset purpose, and measured bottlenecks.

Routing tests: Unity ECS→game-development; Unreal multiplayer→game-development; Three.js scene→web-3d/Three.js; R3F scene→web-3d/R3F; Blender procedural asset→Blender + modeling; character deformation→rigging; game asset bake→texturing; measured scene optimization→asset-optimization; shader compile/performance→shader-programming. UI animation routes to AnimForge/UIForge.
