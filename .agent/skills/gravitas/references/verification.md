# Gravitas -- Verification Reference

## The Hierarchy

Use the order in [SKILL.md](../SKILL.md#verification-hierarchy). Prefer external, deterministic evidence over model self-assessment.

Model self-critique is not verification. It is a weak signal to use when better evidence is unavailable.

## Evidence Requirements by Claim

| Claim | Minimum Required Evidence |
|-------|------------------------|
| Tests pass | Pass count + total + 0 failures from actual run |
| Lint clean | Linter output with 0 warnings |
| Type-safe | tsc/mypy/pyright output clean |
| Build succeeds | Build output last line |
| No regressions | Before count vs after count, both shown |
| Fixed | Before behavior observed, after behavior observed |
| Requirement covered | Evidence entry in ledger linking criterion to proof |
| Secure | Security tool output plus the manual checks below, no open high or critical finding |

## VERDICT Format

Every verification session ends with exactly one of:

- `VERDICT: PASS`
- `VERDICT: FAIL -- [specific reason]`, followed by the failing output
- `VERDICT: UNVERIFIED -- [what did not run and why]`

PASS with caveats or a partial pass is FAIL when a check failed, and UNVERIFIED when a required check did not run.

## Regression Baseline

Before any change:
1. Run full test suite, record exact count
2. Note existing lint warnings (do not introduce new ones)

After changes:
1. Run full test suite
2. After count >= before count -- not a regression
3. New lint warnings -- must fix before VERDICT: PASS

## Scope-Appropriate Verification

Never run every validator blindly. Use the commands the plan or project declares, then escalate. `<GRAVITAS_SCRIPTS>` is this skill's `scripts` directory.

```bash
python <GRAVITAS_SCRIPTS>/detect_project.py          # list the checks found in this project
python <GRAVITAS_SCRIPTS>/verify.py                  # run them all
python <GRAVITAS_SCRIPTS>/verify.py --cmd "<command>" # run one targeted command
```

`verify.py` runs declared package scripts, configured linters and type checkers, and each detected ecosystem's tests. It exits 0 for PASS, 1 for FAIL and 2 for UNVERIFIED. It does not choose tests by changed file: run targeted tests with the project's own runner.

| Scope | Verification |
|-------|-------------|
| Single function change | Targeted: run tests for that module |
| Multi-file feature | Impact: run all tests for changed modules + callers |
| Shared utility change | Suite: run full test suite |
| Auth/security/schema | Full: complete suite + static analysis |

## Requirement-Evidence States

Each criterion is PENDING, SUPPORTED, PASS, FAIL, BLOCKED, or
UNVERIFIABLE. Record the state against each criterion in the ledger. Only a fresh PASS from the validator assigned to that criterion gates completion. Rerun evidence predating the final relevant change. Mark indirect evidence SUPPORTED.

## Reproduction-First Debugging

```
symptom -> reproduce -> record failing evidence -> localize -> patch
       -> rerun the SAME reproduction -> regression verification
```

Run the reproduction command from the plan, capture its failing output, then rerun the same command after the fix. Record both results under the relevant acceptance criterion. If a prerequisite prevents reproduction, record why and mark the criterion UNVERIFIABLE.

## Boundary cases for strict verification

Expand seed inputs into deterministic boundary cases and run them using the project validator. Preserve unexpected cases as regressions. Keep development checks separate from acceptance evidence when they cover different criteria.

For each changed function, consider: empty string, `null` and `undefined`, zero, `-1`, minimum and maximum values (including the largest safe integer), a very long input, special characters (`<>&"'`), and malformed structured input such as broken JSON. Test the error paths, permission checks and concurrent access that apply. Add the missing tests, or say why a case does not apply.

A test that cannot fail, or that asserts the implementation instead of the behaviour, proves nothing.

## Security checks

Run these when authentication, input handling or data access changed. Search the changed code and its callers:

- Injection: queries or commands built by concatenating or interpolating request data.
- Cross-site scripting: `innerHTML`, `outerHTML`, `document.write`, `dangerouslySetInnerHTML`.
- Hard-coded secrets: passwords, API keys, tokens.
- Bypasses: `skipAuth`, `bypassAuth`, `noAuth` or similar switches.
- Access control: a new endpoint without authentication, a bypassed permission check, changed session or token behaviour, middleware registered in the wrong order.
- Data exposure: input accepted without validation, sensitive data written to logs.

Report a security problem outside the task's scope at once and wait for direction before changing it.

## Change-risk checks

- Concurrency: shared mutable state, races on a session or cache, database work that needs a transaction, retries that create duplicates.
- Migrations and rollback: a working `down()` or equivalent, `up()` inside a transaction, whether reverting code also reverts data, backup, feature flag, rollback rehearsed before production.
- Environment: the CI runtime version, strict compiler or linter settings, environment variables that may be unset.
- Destructive actions: read the target before deleting, overwriting or migrating it. If it differs from its description, stop and report.

## When Self-Review Is Acceptable

Only as supplementary evidence when no test runner is available, the change is purely cosmetic, or the validator cannot run in current environment. State the limitation explicitly:
Note: test runner unavailable in this environment. Diff review only.
VERDICT: UNVERIFIED -- test execution is still required.

## Completion Gating

Before reporting completion, confirm that:
- All acceptance criteria have evidence entries in the ledger
- Required validators have been observed to run
- No known failures are unresolved
- The agent's completion claim is consistent with the evidence trace
