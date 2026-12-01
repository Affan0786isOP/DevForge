---
name: 3dforge-game-development
description: Use when implementing or debugging Unity or Unreal gameplay, ECS, physics, replication, multiplayer, or engine-level performance.
---
# Game Development

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.

Identify engine/version, target platform, render pipeline, packages, project conventions, and build target before choosing APIs.
- Unity: check Built-in/URP/HDRP, installed packages, scripting backend, and Entities version.
- Unreal: check gameplay framework, Blueprint/C++ boundaries, replication model, engine version, and build target.
- ECS: use the project's actual ECS implementation; do not assume Unity Entities or Unreal Mass.
- Multiplayer: define authority, ownership, replication, prediction/reconciliation, latency, and trust boundaries. Never trust client state for authoritative outcomes.
- Physics: respect fixed-step simulation and distinguish it from render rate.
- Profile representative builds before optimization; avoid per-frame allocations/scene searches only where justified by evidence.
- Use target-specific budgets. 60 FPS is 16.67 ms/frame, but total frame time includes CPU/GPU synchronization and variance.
Verify in editor and representative player/build; tests alone do not validate scenes, input, physics, or replication.


Load [performance-and-profiling.md](references/performance-and-profiling.md) for target budgets and profiling/optimization work.
