---
name: 3dforge-shader-programming
description: Use when authoring, debugging, compiling, or profiling real-time GLSL, HLSL, ShaderLab shaders, or GPU compute work.
---
# Shader Programming

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Identify target API, language, engine/version, compiler, GPU tiers, render pipeline, precision, and visual goal. Follow project pipeline. Understand stages, coordinate spaces, normals/tangents, depth, blending, and color management. Keep variants/features intentional to avoid combinatorial growth. Validate sampling/filtering/mips. Use target-appropriate precision and test lower-tier hardware. Optimize using compiler output and GPU profiling; branching, sampling, and arithmetic costs vary by hardware. Compile and test target backends; regex checks are prompts to investigate, not proof of defects.


Load [shader-validation.md](references/shader-validation.md) for compile, target-backend, and optimization validation.
