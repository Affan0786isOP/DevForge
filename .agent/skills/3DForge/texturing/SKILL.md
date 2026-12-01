---
name: 3dforge-texturing
description: Use when creating, baking, painting, or validating PBR materials, UV textures, texture maps, or material exports for a target renderer.
---
# Texturing

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Identify renderer/material model, texture channels, color spaces, resolution target, and authored/painted/baked workflow. Distinguish albedo/color maps from linear data maps (roughness, metallic, normal, masks). Validate tangent-space and channel conventions; pack channels only for the destination pipeline. Bake with explicit cage/ray distance/selection/output settings and inspect artifacts. Set resolution/texel density by visibility, platform memory, and mip behavior. Test materials under target lighting/renderer.
