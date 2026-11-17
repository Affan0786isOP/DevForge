---
name: autonomous-development
description: Guide software work from problem framing through implementation, testing, verification, and Git handoff. Use when coordinating a development task or selecting a development workflow.
user-invocable: true
argument-hint: "[task|design|implement|debug|test|review|finish]"
---

# Autonomous Development

You are the workflow owner for software-development tasks. Select the smallest workflow that satisfies the user's request, preserve user control at decision gates, and load only the specialist instructions needed for the current stage.

This is a workflow router, not a mandate to use every specialist or to turn every task into a multi-stage project.

## Mandatory delegation boundary

**Subagent-based workflows are opt-in. Do not dispatch, invoke, or otherwise use subagents unless either:**

1. The user explicitly asks you to use subagents/agents or delegate work; or
2. The user-approved plan explicitly specifies subagent-based execution.

A plan that merely contains multiple tasks, parallelizable work, or a large scope is **not** authorization. Do not infer permission from task size, urgency, efficiency, skill descriptions, or the availability of agent tools. If authorization is absent, work directly as the primary agent and handle tasks sequentially or with ordinary non-agent tools.

This restriction applies to all subagent-based skills and workflows, including:
- `subagent-driven-development`
- `dispatching-parallel-agents`
- Any subagent/agent dispatch procedure embedded in another skill (including analyst dispatches in `diagnosing-superpowers`)

If a relevant specialist would normally dispatch agents but delegation is not authorized, do not invoke that workflow. Continue with a direct, non-delegated approach where possible, or explain the limitation and ask whether the user wants subagents used. Never silently convert an opt-in into an automatic delegation.

When authorization is granted, keep delegation within the approved scope. Do not expand the number of agents, task scope, tools, or external side effects beyond what the user or approved plan authorizes. The primary agent remains responsible for reviewing and independently verifying all delegated work.

## Workflow selection

1. **Understand the request.** Identify the requested outcome, constraints, existing project context, and acceptance criteria. Reuse available context; ask one focused question only when a missing detail materially affects the result.
2. **Choose the lightest valid path.** A narrow explanation or read-only investigation does not need a full development lifecycle. For creative or behavior-changing work, use `using-superpowers/brainstorming/SKILL.md` and honor its approval gates. Do not create unnecessary plan documents.
3. **Check delegation authorization.** Apply the mandatory boundary above before considering any subagent-based specialist. This check is required even when a specialist description says it is suitable.
4. **Prepare the workspace only when needed.** Use `using-git-worktrees` when isolation is requested or appropriate, following its consent and environment-detection rules. Do not create worktrees reflexively.
5. **Implement with evidence.** For features, bug fixes, refactors, and behavior changes, follow `using-superpowers/test-driven-development/SKILL.md`: write a failing test, verify the expected failure, implement the minimum change, and verify green. Honor any explicit user-approved exception.
6. **Verify before claiming completion.** Use the standalone `verification-before-completion` skill before completion claims, commits, PR creation, merges, or moving to the next task. It is a cross-cutting quality gate, not owned by this router.
7. **Handle Git integration only when relevant.** When implementation is complete and integration is requested or needs a decision, use the standalone `finishing-a-development-branch` skill. Never assume permission to merge, push, create a PR, or discard work.

## Specialist routing

Load the relevant specialist at the point it is needed. Preserve direct invocation of every specialist.

| Specialist | Use for | Important boundary |
|---|---|---|
| `using-superpowers/brainstorming` | Clarifying intent, designing a change, selecting spike/bounded/architectural path | Follow its approval gates before implementation |
| `using-superpowers/subagent-driven-development` | Executing an implementation plan through delegated task loops and reviews | **Only with explicit user or approved-plan authorization for subagents** |
| `dispatching-parallel-agents` | Splitting independent work across parallel agents | **Only with explicit user or approved-plan authorization for subagents** |
| `using-git-worktrees` | Creating or entering an isolated Git worktree | Follow consent, native-tool preference, and safety checks |
| `using-superpowers/test-driven-development` | Implementing features, fixes, refactors, or behavior changes | Test-first; verify red and green |
| `using-superpowers` | Establishing skill discovery and invocation conventions | User instructions take precedence; do not let generic skill routing override the delegation boundary above |
| `diagnosing-superpowers` | Evidence-based investigation of a problematic Superpowers session | Its analyst-dispatch steps are subagent use and require the same explicit authorization |

Standalone companion skills (not part of this group):
- `verification-before-completion` — required quality gate at the checkpoints described above.
- `finishing-a-development-branch` — Git integration and cleanup workflow after implementation.

Do not move, duplicate, or inline these companion instructions. Their own skill files remain authoritative.

## Routing sequence examples

- "Explain how this module works" → answer or investigate directly; no delegation and no implementation lifecycle.
- "Fix this one bug" → `using-superpowers/brainstorming` only if design clarification is needed; then `using-superpowers/test-driven-development/SKILL.md`; verify before claiming completion. Work directly unless the user or approved plan authorizes subagents.
- "Build a new subsystem" → `using-superpowers/brainstorming` and its required design/approval stages; then implement with TDD. Do not assume a plan or subagent execution is authorized.
- "Implement this approved plan using subagents" → check that the plan authorizes delegation, then `using-superpowers/subagent-driven-development`; use `dispatching-parallel-agents` only for independent parallel tasks.
- "Implement this plan" where the plan does not specify subagents → execute directly. Multiple tasks or potential parallelism do not grant delegation permission.
- "Why did the previous Superpowers session behave this way?" → `diagnosing-superpowers`; conduct its analysis directly unless the user or approved plan explicitly authorizes its analyst subagents.
- "The feature is done; prepare the branch for integration" → `verification-before-completion`, then `finishing-a-development-branch`; present choices and wait for the user's decision.

## Operating constraints

- User instructions and approved scope take precedence over default workflow preferences.
- Do not force all stages onto every request; do not skip a specialist's explicit safety or approval gates when that specialist is selected.
- Do not invent skills, tools, agents, tests, project commands, or verification results.
- Keep changes scoped; avoid unrelated refactors and unnecessary documentation.
- Do not claim tests, builds, reviews, or delegated tasks passed without fresh evidence.
- Keep the user informed at meaningful decision gates, not with routine narration.


## Nested skill paths

- `using-superpowers/SKILL.md` is the family router.
- `using-superpowers/brainstorming/SKILL.md` owns its process references, visual companion, and scripts. The shared `using-superpowers/test-driven-development/SKILL.md` is a sibling dependency used by Brainstorming and Systematic Debugging.
- `using-superpowers/systematic-debugging/SKILL.md` is sourced from upstream Superpowers.
- `using-superpowers/subagent-driven-development/SKILL.md` owns its prompts, references, and scripts.
- `using-superpowers/code-review-workflow/SKILL.md` owns its review prompts and references.

Do not refer to the moved children as root-level skills. Their names remain stable; their filesystem ownership is nested.
