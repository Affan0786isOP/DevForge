# Provenance

Gravitas materials are adapted from [udaysharmadev/Gravitas](https://github.com/udaysharmadev/Gravitas/tree/65143747d0e68109faab43b81214d5b695d944bf), previously `6a89ec76`. The validator scripts include the audited Kotlin, Swift, Dart and Flutter updates. Recovery guidance is adapted to the local workflow. The verification scripts are consolidated locally into `scripts/verify.py`. `references/plan-execution.md` and the two task adapters derive from [obra/superpowers v7.1.0](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195), with DevForge paths and review gates. See [LICENSE](LICENSE) for both MIT notices.

## Retired files

The unlinked `agents/`, `resources/`, `PROMPT-TEMPLATE.md` and `SESSION_FAILURES.md` files and `references/model-routing.md` (a dated model list) were removed. Their security and edge-case checks are now in [references/verification.md](references/verification.md):

| Check | Came from | Now under |
|---|---|---|
| Injection, cross-site scripting, hard-coded secrets | `agents/verify.md`, `resources/verification-engine.md` | Security checks |
| Authentication bypass switches | `resources/verification-engine.md` | Security checks |
| Unauthenticated endpoint, bypassed permission check, changed session behaviour, unvalidated input, sensitive logging, middleware order | `resources/adversarial-critique.md` | Security checks |
| Out-of-scope security problem: report and wait | `agents/general.md` | Security checks |
| Evidence needed to claim "secure" | `resources/verification-engine.md` | Evidence Requirements |
| Empty, null, undefined, zero, negative, extreme, long, special-character and malformed inputs | `resources/verification-engine.md`, `agents/verify.md` | Boundary cases |
| Error-path, permission and concurrency tests; tests that cannot fail | `agents/verify.md`, `resources/adversarial-critique.md`, `resources/anti-rationalization.md` | Boundary cases |
| Shared state, races, transactions, duplicate retries | `resources/adversarial-critique.md` | Change-risk checks |
| Rollback, reversible migrations, backup, feature flag, rehearsal | `resources/adversarial-critique.md`, `agents/plan.md` | Change-risk checks |
| CI runtime, strict settings, unset environment variables | `resources/adversarial-critique.md` | Change-risk checks |
| Read the target before a destructive action | `resources/tool-orchestration.md` | Change-risk checks |

