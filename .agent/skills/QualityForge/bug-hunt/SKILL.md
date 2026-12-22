---
name: bug-hunt
description: Explicitly invoke /bug-hunt to investigate defects and root causes. Uses isolated Hunter, Skeptic and Referee stages where supported and reports limitations when independent review is unavailable.
argument-hint: "[path | -b <branch> [--base <base-branch>]]"
disable-model-invocation: true
---

# Bug Hunt - Adversarial Bug Finding

Run only on explicit user invocation, including inside another workflow. Keep the investigation read-only unless the user separately authorizes writes.

## Check capabilities before starting

- Verify access to the target, the prompt files and, for branch comparisons, Git. Report missing access and the affected scope. Never widen a failed branch comparison to a full scan.
- Check whether the host supports isolated subagents and AutoForge authorizes delegation. Only then use the three-agent procedure below, with a fresh context for each stage. Use the host's equivalent file and search tools.
- If isolation or delegation is unavailable, disclose that independent review is unavailable. For a standard investigation, use the prompts as sequential checklists in one context, recheck claims against source and label the result a single-agent review. Never present it as independent verification. If the user requires independent review, report the blocker and stop. If isolation fails mid-run, identify the incomplete stages and apply the same rule.

## Usage

```
/bug-hunt              # Scan entire project
/bug-hunt src/         # Scan specific directory
/bug-hunt lib/auth.ts  # Scan specific file
/bug-hunt -b feature-xyz              # Scan files changed in feature-xyz vs main
/bug-hunt -b feature-xyz --base dev   # Scan files changed in feature-xyz vs dev
```

## Target

The raw arguments are: $ARGUMENTS

**Parse the arguments as follows:**

1. If arguments contain `-b <branch>`: this is a **branch diff mode**.
   - Extract the branch name after `-b`.
   - If `--base <base-branch>` is also present, use that as the base branch. Otherwise default to `main`.
   - Run `git diff --name-only <base>...<branch>` with the available Git interface to get the list of changed files.
   - If the command fails (e.g. branch not found), report the error to the user and stop.
   - If no files changed, tell the user there are no changes to scan and stop.
   - The scan target is the list of changed files (scan their full contents, not just the diff).
2. If arguments do NOT contain `-b`: treat the entire argument string as a **path target** (file or directory). If empty, scan the current working directory.

## Bug Triage & Prioritization Rule

To avoid noisy reports and unnecessary over-engineering:
- **Rate Frequency & Severity (1 to 10):** Every bug is evaluated on:
  1. **Frequency (1-10):** How often it would actually occur in realistic production usage.
  2. **Impact/Severity (1-10):** How bad the failure is when it occurs.
- **The `< 5` Threshold (Leave it alone):** If `Frequency × Impact < 5`, **just leave it alone**. Do not report it as an actionable defect or propose fixes for it.
- **No Speculative or Future Design:** **Do NOT design for rare or future cases nobody asked about.** If a scenario requires improbable preconditions, theoretical edge cases, or unused future paths, discard it.

## Execution Steps

### Step 1: Resolve the target and execution mode

Resolve the target as above. Default to one pass. Enter continuous mode only on explicit request. When clarification is necessary, use an available question tool or ask in chat.

For continuous mode, repeat until the user stops, the agreed limit is reached or the target is exhausted. Keep a ledger of audited files and give each Hunter the remaining scope. Finish each cycle before starting the next.

Return reports in chat by default. With permission to write local reports, save each cycle under `audit/bug-hunt/cycle-{N}/`. Continuous mode and local report permission do not authorize branch creation, commits or publication. Require separate explicit authorization before committing or pushing, and confirm the intended remote and branch before any push.

### Step 2: Read the prompt files

Resolve [Hunter](prompts/hunter.md), [Skeptic](prompts/skeptic.md) and [Referee](prompts/referee.md) relative to this skill. The launch and isolation instructions below apply only to the authorized three-agent mode.

### Step 3: Run the Hunter Agent

Launch a general-purpose subagent with the hunter prompt. Include the scan target in the agent's task. If in branch diff mode, pass the explicit file list so the Hunter only scans those files (full contents). The Hunter must use tools (Read, Glob, Grep) to examine the actual code. Remind the Hunter to ignore rare/speculative cases where `Frequency × Impact < 5`.

Wait for the Hunter to complete and capture its full output.

### Step 3b: Check for findings

If the Hunter reported TOTAL FINDINGS: 0, skip Steps 4-5 and go to Step 6. Report the scope checked, any limitations and that no independent challenge ran.

### Step 4: Run the Skeptic Agent

Launch a NEW general-purpose subagent with the skeptic prompt. Inject the Hunter's structured bug list (BUG-IDs, files, lines, claims, evidence, severity, points, estimated frequency/impact). Do NOT include any narrative or methodology text outside the structured findings.

The Skeptic must independently read the code to verify each claim, challenging false positives and highlighting if an issue is an unasked speculative/future edge case.

Wait for the Skeptic to complete and capture its full output.

### Step 5: Run the Referee Agent

Launch a NEW general-purpose subagent with the referee prompt. Inject BOTH:
- The Hunter's full bug report
- The Skeptic's full challenge report

The Referee must independently read the code to make final judgments, assign definitive Frequency (1-10) and Impact (1-10) scores, calculate Risk Score (`Frequency × Impact`), and dismiss any findings with a score `< 5`.

Wait for the Referee to complete and capture its full output.

### Step 6: Present the Final Report

State the review mode, stages completed and any gaps in coverage. Include the following when applicable.
1. The summary stats (reported, dismissed false positives, dismissed below threshold `< 5`, confirmed actionable bugs).
2. The confirmed actionable bugs table (sorted by Risk Score descending, then severity).
3. Low-confidence items flagged for manual review.
4. A collapsed section with dismissed bugs (both false positives and items `< 5` left alone per YAGNI) for transparency.

If zero bugs were confirmed, say so clearly — a clean report is a good result.

---

## Systematic Debugging Discipline (Root Cause Before Fixes)
When debugging confirmed anomalies or unexpected behavior:
- **Reference File:** Read [systematic-debugging.md](references/systematic-debugging.md).


## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.
