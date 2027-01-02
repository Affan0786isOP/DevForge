# Gravitas -- Interruption Recovery Reference

## The Problem

A session can be interrupted by context compaction, a model or host switch, or the user ending and resuming it. The new context must not redo finished work or retry failed approaches.

## The Record

Plan execution keeps one workspace per plan, shared with AgentForge/subagent-driven-development:

```bash
bash <SDD_SCRIPTS>/sdd-workspace PLAN_FILE   # prints <repo-root>/.superpowers/sdd/<plan-basename>/
```

`<SDD_SCRIPTS>` is the AgentForge subagent-driven-development `scripts` directory. The workspace holds the ledger `progress.md`, each `task-<N>-brief.md`, and each `task-<N>-tests.log`.

```text
# SDD ledger — plan: <plan file path>
Task <N>: complete (commits <base7>..<head7>, tests: <command> → exit 0 — <last line> (log: task-<N>-tests.log))
Task <N>: Ruling: <what you decided> — <why> — <what it costs if wrong>
Task <N>: tried <approach> — failed: <why>
```

`task-done` writes the completion lines. Append ruling and failed-approach lines yourself, when they happen.

## Recovery Protocol

1. From the working tree you were executing in, run `sdd-workspace PLAN_FILE` and read `progress.md`. Its first line must name your plan; another plan's ledger is not yours.
2. Compare the ledger with `git log` and `git status`. The commits in each completion line must exist.
3. Resume at the first task without a `complete` line. Never redo a completed one.
4. Read that task's brief, rulings and failed approaches. Do not retry a failed approach unless something material changed.
5. Inspect uncommitted changes and commits made after the last completion line: they are the interrupted task's partial work. Keep them until you have read them.
6. Set the task's BASE to the `<head7>` of the previous completion line, or to the branch's starting commit for the first task. Running `task-start` again prints the current HEAD, which would leave the partial commits out of the review range.
7. Re-read the files you are about to change, then continue with the task loop in [plan-execution.md](plan-execution.md#the-task-loop).

If the workspace is gone (`git clean -fdx` deletes it), recover finished tasks from `git log`; rulings and failed approaches are lost, so say so. Work without a plan has no ledger: rebuild the state from `git log`, `git status` and the task contract, and rerun the checks before claiming anything.

## Bounded Failure-Guided Recovery

Record a hypothesis, the acceptance criterion it affects, and the exact reproducer in the active plan ledger. Run the reproducer before a changed, scoped patch and again after it. Record each result and point to its evidence. Classify a failed attempt, such as incomplete requirements, the wrong context, environment failure, or a regression, before selecting another diagnosis or patch. A passing reproducer still requires fresh evidence from the criterion's relevant validators.

## Circuit Breaker

If recovery leads to the same failure repeatedly:
- Same failure x2: force diagnosis mode (why is this failing?)
- Same strategy x2: replan (this approach does not work)
- Verification cycles >3: report blocked, request user input
- System failure: stop cleanly, preserve state, report

Apply the circuit breaker during inline execution and record the stopping point in the ledger.
