---
name: 3dforge-3d-animation
description: Use when authoring or integrating animation for 3D assets, including keyframes, skeletal clips, root motion, transitions, or runtime motion.
---
# 3D Animation

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Owns animation authored for 3D assets and game pipelines; interface/product motion belongs to AnimForge. Determine keyframe, skeletal, procedural, physics-driven, or runtime approach. Match frame rate, units, root-motion, and clip conventions. Review readability, arcs, timing, spacing, interpolation, curve tangents, loop seams, foot sliding, and joint limits as relevant. For runtime systems test blending, transitions, additive layers, events, and interruption. Preview and verify exported clips in destination.
