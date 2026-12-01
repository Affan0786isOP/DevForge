---
name: 3dforge-3d-modeling
description: Use when creating or preparing 3D meshes, topology, UVs, retopology, cleanup, or export for a game, render, simulation, or fabrication target.
---
# 3D Modeling

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Choose workflow by intended use: film/hero, real-time game, product visualization, simulation, or fabrication. Establish scale/units, silhouette, deformation, and destination first. Block proportions before detail. Choose topology for shading, deformation, subdivision, and downstream tools; plan UVs and texel density around resolution/asset priority. Retopologize only when needed. Validate normals, non-manifold/duplicate geometry, transforms, material slots, UVs, names, and destination export. Quad-only, edge-flow, fixed polygon, and texel-density rules are context-dependent heuristics, never automatic pass/fail.


Load [modeling-validation.md](references/modeling-validation.md) when reviewing topology, UVs, cleanup, or export readiness.
