---
name: 3dforge-web-3d
description: Use when building or reviewing an interactive 3D scene in the browser and the project uses Three.js or React Three Fiber.
---
# Web 3D

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Identify framework, Three.js/R3F versions, WebGL/WebGPU renderer, bundler, target browsers/devices, and whether React owns the scene. Use [Three.js guidance](three-best-practices/SKILL.md) for imperative Three.js; use [R3F guidance](r3f-best-practices/SKILL.md) for React Three Fiber. Do not load both by default or introduce React without reason.
Shared checks: scene/resource lifecycle and disposal, color management, resize/DPR, loading/error states, GPU memory, context loss, keyboard-accessible DOM controls, and a meaningful fallback for essential content.
