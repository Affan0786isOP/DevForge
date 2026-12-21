---
name: requesting-code-review
description: Use when completing tasks, implementing major features, or before merging to verify work meets requirements
---

# Requesting Code Review

Dispatch a code reviewer subagent to catch issues before they cascade. The reviewer gets precisely crafted context for evaluation — never your session's history.

**Core principle:** Review early, review often.

## When to Request Review

**Mandatory:**
- After each task in subagent-driven development
- After completing major feature
- Before merge to main

**Optional but valuable:**
- When stuck (fresh perspective)
- Before refactoring (baseline check)
- After fixing complex bug

## How to Request

**1. Get git SHAs:**
```bash
BASE_SHA=$(git rev-parse HEAD~1)  # or: git merge-base origin/main HEAD
HEAD_SHA=$(git rev-parse HEAD)
```

**Verify checks and deployments when they are part of the review.** Pin each required result to the reviewed SHA and its intended target (push, PR merge candidate, preview, or production). An older commit's green run is historical evidence, not a pass here. If the PR workflow tests a generated merge commit, record both SHAs and verify exactly which base/head pair it covers.

| What the evidence shows | What to tell the reviewer |
|---|---|
| A named step ran and an assertion or build command failed | Report the failing step and its log. Attribute a code regression only with evidence; don't infer one from the run's red badge. |
| No matching run, no started steps, a skipped job, or unavailable logs | Coverage is **not verified**. Record what actually ran, if known. Call it a quota, billing, runner or policy block only if the provider identifies that reason. |
| A commit status is green but the deployment record is skipped or canceled | **No ready deployment from that attempt.** Link the deployment record and any reported reason. Check for a distinct READY deployment of the exact SHA before offering a preview. |
| A build is READY but the intended production domain still points elsewhere | Report the build as ready and promotion as unverified or incomplete. A preview URL, alias or successful build alone doesn't prove the requested public domain serves it. |

Report **passed / required** for this exact candidate (e.g. 4/6 passed, 1 failed, 1 not verified). Link the run, job or deployment behind each exception. Keep local test results and hosted checks distinct. A read-only review must not trigger a paid retry, change billing or ignore rules, redeploy, promote, or weaken a gate merely to turn the report green.

**2. Dispatch code reviewer subagent:**

Dispatch a `general-purpose` subagent, filling the template at [code-reviewer.md](code-reviewer.md)

**Placeholders:**
- `{DESCRIPTION}` - Brief summary of what you built
- `{PLAN_OR_REQUIREMENTS}` - What it should do
- `{BASE_SHA}` - Starting commit
- `{HEAD_SHA}` - Ending commit

**3. Act on feedback:**
- Fix Critical issues immediately
- Fix Important issues before proceeding
- Note Minor issues for later
- Push back if reviewer is wrong (with reasoning)

## Example

```
[Just completed Task 2: Add verification function]

You: Let me request code review before proceeding.

BASE_SHA=$(git log --oneline | grep "Task 1" | head -1 | awk '{print $1}')
HEAD_SHA=$(git rev-parse HEAD)

[Dispatch code reviewer subagent]
  DESCRIPTION: Added verifyIndex() and repairIndex() with 4 issue types
  PLAN_OR_REQUIREMENTS: Task 2 from docs/superpowers/plans/deployment-plan.md
  BASE_SHA: a7981ec
  HEAD_SHA: 3df7661

[Subagent returns]:
  Strengths: Clean architecture, real tests
  Issues:
    Important: Missing progress indicators
    Minor: Magic number (100) for reporting interval
  Assessment: Ready to proceed

You: [Fix progress indicators]
[Continue to Task 3]
```

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I'll just review the diff myself instead of dispatching a reviewer" | You're the coordinator — reviewing the diff inline burns the context window you need to keep driving the work. Dispatch a reviewer subagent: the diff and the evaluation live in its context, and only the findings come back to you. |
| "The reviewer needs my whole session history to understand the change" | Hand it precisely crafted context, never your session's history. That keeps the reviewer on the work product, not your thought process. |

## Red Flags

**Never:**
- Skip review because "it's simple"
- Ignore Critical issues
- Proceed with unfixed Important issues
- Argue with valid technical feedback

**If reviewer wrong:**
- Push back with technical reasoning
- Show code/tests that prove it works
- Request clarification

See template at: [code-reviewer.md](code-reviewer.md)
