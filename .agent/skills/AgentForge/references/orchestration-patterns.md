# Orchestration Patterns

Choose a topology based on dependency structure and host capabilities, not habit.

## Direct execution
One agent completes the task. Prefer this for small, coupled, exploratory, or low-risk work where delegation overhead exceeds benefit.

## Sequential delegation
Run one worker at a time when each task consumes prior output or a shared resource must have one writer. Pass accepted artifacts and decisions forward explicitly.

## Parallel fan-out / fan-in
Dispatch independent tasks concurrently only when each has bounded scope, separate ownership, and independently checkable output. Give concurrent writers separate worktrees and branches, then integrate serially. Read-only tasks may launch together even when the host's concurrency is unconfirmed. Do not infer concurrency merely because multiple calls can be written in one response. The coordinator waits for required results, verifies them, resolves conflicts, and integrates.

Do not use parallel dispatch when tasks depend on each other's outputs, compete for shared mutable files/state/accounts, the root cause or task boundaries are not yet understood, the work writes and host concurrency or isolation is unknown, or coordination and verification cost outweigh the expected benefit. Run focused checks for each changed area; run the full suite only when the affected scope, project risk, or AutoForge completion criteria justify it.

## Staged pipeline
Use discovery, design, implementation, and verification stages when later work depends on earlier findings. Each stage has a gate; do not launch downstream work on unverified assumptions.

## Coordinator / specialist
The coordinator owns decomposition, context assembly, approvals, conflict resolution, synthesis, and acceptance. Specialists own assigned tasks. A specialist does not expand scope or recursively delegate unless explicitly authorized.

## Runtime capability check
Establish what the environment supports: independent agent contexts, concurrent dispatch, file/worktree isolation, tool access, model selection, and cancellation. Never assume an agent name or dispatch interface.

If independent subagents are unavailable, use a transparent serial process. Preserve task briefs and evidence requirements, but disclose that isolation/concurrency was unavailable and do not claim independent review.

## Model and effort selection

If the host exposes model or effort controls, use lower effort for fully specified mechanical work, standard effort for routine implementation and task review, and the highest warranted effort for cross-cutting or final review. The cheapest tier can need two to three times as many turns on multi-step work and so cost more overall (reported by the upstream Superpowers project from its own runs; not verified here), so keep it for fully specified work. Match any user-specified settings. If the host exposes no such controls, omit them.

## Budgets and failure handling
Set reasonable task, context, retry, and concurrency limits. Retry only after a meaningful correction or new information. Stop on repeated identical failure, missing permissions, unclear requirements, or unsafe side effects; escalate.
