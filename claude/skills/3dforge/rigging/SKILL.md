---
name: 3dforge-rigging
description: Use when building or debugging character or asset skeletons, skin weights, control rigs, constraints, deformation, or retargeting.
---
# Rigging

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Establish animation style, DCC/engine, deformation, skeleton convention, and export format. Place joints and hierarchy for intended deformation/retargeting. Test extreme poses before final weights; inspect normalization, influences, joint orientation, scale, and bind pose. Separate animator controls from export skeleton where useful. Validate root motion, naming, bone limits, and retarget compatibility in destination engine. Bone/influence counts are target-specific.
