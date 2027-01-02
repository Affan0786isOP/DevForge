# The exit gates: mechanically verifiable checks per stage

Load this file after the audit has placed the project on the stage map and you need to decide one thing: *may this project move to the next stage, or not.* Every gate below is a set of commands whose output decides the answer, not a judgement call — the point of a gate is that the builder cannot talk their way past it and neither can you. Run the blocks for the stage the project is in, report PASS, FAIL or NOT CHECKED per line, and do not clear the stage while any line reads FAIL or NOT CHECKED. If the project is in Lane B (client-only SPA + BaaS), read the Lane B note in each stage before running anything: several gate lines are structurally unpassable there, and emitting them as failures is a bug in the skill, not a finding about the app.

---

## How to run a gate

Each stage has up to two kinds of block. Run them with `bash`, from the repo root.

| Block | What it does | Who runs it |
|---|---|---|
| `LOCAL` | Reads local files and local Git. No network, no project code | The agent may run it |
| `OWNER-RUN` | Contacts a deployment, database or provider account, or runs project code. Lines marked `WRITES` change data, send messages or flood, and stay NOT CHECKED until the owner sets `GATE_ALLOW_WRITES=1` against staging | The owner runs it and gives back the output |

Every block loads [`scripts/gate-lib.sh`](../scripts/gate-lib.sh), which prints the results. Set these where a block uses them:

```bash
export GATE_LIB="/path/to/security-audit/scripts/gate-lib.sh"
export URL="https://<project-ref>.supabase.co"     # BaaS REST root
export ANON="sb_publishable_..."                    # publishable / anon key ONLY, never the secret key
export SITE="https://staging.example.com"           # the deployment under test — one you own
export DOMAIN="example.com"
```

Reporting convention used throughout: every check prints one line.

- `PASS <name>` — the check ran and found nothing.
- `FAIL <name>` — the check ran and found the problem.
- `NOT CHECKED <name>` — it did not happen: a tool or input is missing, a tool errored, a server did not answer, or the output needs a person to read it. It is never a pass.

A gate passes only with zero `FAIL` and zero `NOT CHECKED` lines, apart from lines the project's lane cannot express (listed separately with what stands in for them). A line a person must read is closed when they have read it and recorded the result. Lines marked **[ATTEST]** cannot be read from an API — the mechanism is a dated line in `security/attestations.yaml` that the check verifies exists and is fresh; a stale attestation is a FAIL exactly like a failing command.

### Lane map

| Lane | Shape | Gate consequence |
|---|---|---|
| **A** | Server-rendered framework + managed auth + Postgres, all data access in a server-only DAL | Every gate line below is runnable |
| **B** | Client-only SPA + BaaS (Supabase / Firebase), no server module | Gate 4, 7 and 8 have lines that are *inexpressible*, not failed — see the Lane B note per stage |
| **C** | Python backend (FastAPI / Django / Flask) | Same gates; substitute the Python-side commands noted inline |

Detect the lane mechanically before choosing a block:

```bash
ls -d app/api api/ server/ functions/ supabase/functions netlify/functions 2>/dev/null
grep -rl "'use server'" app/ src/ 2>/dev/null | head
ls requirements.txt pyproject.toml manage.py 2>/dev/null
```

`src/` containing `supabase.from(...)` or Firebase Web SDK calls with **no** `app/api`, `supabase/functions` or `netlify/functions` is Lane B.

### The one false-positive rule that governs every gate

> **Flag the missing control, not the visible key.**

A Supabase publishable/anon key, a Firebase web config, a Stripe `pk_`, a PostHog `phc_`, a Sentry DSN, a Mapbox `pk.` — all of these are *supposed* to be in the bundle (`NOTVULN-01`, `NOTVULN-02`, `NOTVULN-03`, `NOTVULN-04`). None of them is a gate failure. The gate that covers them is Gate 3, and it fails on *what the key can do*, not on the key existing. Supabase's CEO, on a scan that reported 11.04% of indie launches "exposing Supabase credentials": *"Finding a Supabase project URL and anon key in client code is expected, as both are designed to be public."* Report a leaked-key finding here and the real finding gets ignored.

---

## Stage 0 — Data decisions, before any code

**What the stage is for.** The schema is the blast radius, and it is chosen by a prompt phrased in product language. "Build me a profile page" is a product request; the column list is a legal decision. Every field with no reader is invisible liability until the day the table is dumped.

**Do**

- Run the five-question exercise in a text file before the first migration: what am I storing (name the screen or job that reads each field); who wants it; what if this whole table is published tomorrow; what if it is destroyed (do you have a backup you have *restored from*); who else can reach it (processors, collaborators, the coding agent, every preview deployment).
- Store derived assertions (`is_over_18`), not raw facts (`date_of_birth`). Delete any field with no reader **now**, while deleting it is a one-line edit.
- Design retention at the same time as the schema: `expires_at` next to the data, a daily purge job, hard-delete of personal columns to NULL leaving a non-identifying tombstone (keep a salted email fingerprint so trial and abuse controls survive), and never revive a tombstone on signup.
- Round geolocation client-side to 2 decimals (~1.1 km) and enforce it in the column type — `numeric(5,2)` / `numeric(6,2)`. `navigator.geolocation` returns 7+ decimals and the model stores what it is given.
- Configure the error tracker before it ever sees production data: `sendDefaultPii: false` plus a `beforeSend` that deletes `request.data`, cookies, `authorization`/`cookie` headers, and reduces `event.user` to an opaque id.

**Never**

- Never let a prompt choose the schema.
- Never store a government ID image or a face/voice template because a tutorial did. If unavoidable: private bucket, seconds-long signed URLs, server-side authz before minting, hard TTL, and the deletion job written *before* the upload feature ships.
- Never load a third-party SDK before an age determination resolves — 16 CFR 312.2 counts a cookie number, an IP address or a device identifier as personal information, and "collection" expressly includes passive tracking.
- Never treat "it's just fitness data" as meaning nothing applies. 16 CFR 318.2 expressly includes fitness, fertility, sexual health, sleep, mental health, genetic information and diet.

### GATE 0 → 1

```bash
# GATE 0 -> 1   LOCAL: reads local files and local Git only. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

[ -f security/data-map.yaml ]    && P "data-map exists"     || F "data-map exists"
[ -f security/processors.yaml ]  && P "processor inventory" || F "processor inventory"
[ -f security/retention.md ]     && P "retention policy"    || F "retention policy"
[ -f docs/breach-runbook.md ]    && P "breach runbook"      || F "breach runbook"

# every field names a reader, a purpose, a lawful basis and a retention period
if [ -f security/data-map.yaml ]; then
  for k in read_by purpose lawful_basis retention; do
    n=$(grep -c '^[[:space:]]*-[[:space:]]*name:' security/data-map.yaml)
    m=$(grep -c "^[[:space:]]*${k}:" security/data-map.yaml)
    [ "$n" -gt 0 ] && [ "$n" -eq "$m" ] && P "every field has $k ($m/$n)" || F "every field has $k ($m/$n)"
  done
  # and none of them is left blank
  grep -qE '^[[:space:]]*(read_by|purpose|lawful_basis|retention):[[:space:]]*$' security/data-map.yaml \
    && F "empty values in data-map" || P "no empty values in data-map"
else
  N "data-map fields (security/data-map.yaml is missing)"
fi

# no BAA required-but-unsigned  (this is the line that greys the deploy)
if [ -f security/processors.yaml ]; then
  grep -A3 'baa:[[:space:]]*required' security/processors.yaml | grep -q 'status:[[:space:]]*unsigned' \
    && F "BAA required and unsigned" || P "no unsigned required BAA"
else
  N "unsigned BAA (security/processors.yaml is missing)"
fi

# the runbook carries all three deadlines
if [ -f docs/breach-runbook.md ]; then
  for d in 72 60 45; do
    grep -qE "\b${d}\b" docs/breach-runbook.md && P "runbook names the ${d} deadline" || F "runbook names the ${d} deadline"
  done
else
  N "runbook deadlines (docs/breach-runbook.md is missing)"
fi

# the processor list is built from the code's outbound hosts, not from memory
src=(); for d in src app lib; do [ -d "$d" ] && src+=("$d"); done
if [ "${#src[@]}" -gt 0 ] && [ -f security/processors.yaml ]; then
  missing=$(grep -rhoE 'https?://[a-zA-Z0-9._-]+' "${src[@]}" | sed -E 's#https?://##' | sort -u \
    | while read -r h; do grep -qF "$h" security/processors.yaml || echo "$h"; done)
  if [ -z "$missing" ]; then P "every outbound host is in processors.yaml"
  else for h in $missing; do F "outbound host missing from processors.yaml: $h"; done; fi
else
  N "outbound-host diff (needs src/, app/ or lib/ plus security/processors.yaml)"
fi
```

**What the deadlines are.** 72 hours (GDPR Art. 33 notification), 60 days (16 CFR 318.4, the FTC Health Breach Notification Rule), 45 days (RCW 19.373 / Washington My Health My Data deletion, reaching "archived or backup systems").

**Lane B note.** Nothing here is lane-dependent. Stage 0 is identical for A, B and C — it is about what you store, not where the code runs. A Lane B project that skips it is *more* exposed, not less, because in Lane B any read primitive returns whole rows.

**False positive to expect.** `processors.yaml` will flag CDN and font hosts from the outbound-host diff. Those are real processors for the purposes of the inventory (they see IPs), but they are not a gate failure once listed — the check is "listed", not "eliminated".

---

## Stage 1 — Accounts and the identity root of trust

**What the stage is for.** Before any code exists there is already an attack surface: the accounts that will own it. Compromise here bypasses every control in the rest of the skill. The circular dependency almost everyone ships: the registrar contact address lives on the domain that registrar manages, so registrar compromise yields DNS → an ACME `dns-01` challenge → a valid publicly trusted certificate with no browser warning → repointed MX → every reset email in the product and from every vendor.

**Do**

- Dedicated business identity on a domain you do **not** ship the product on, registered at a **different registrar** than the product domain.
- **Two hardware keys** on five root accounts: email, registrar, GitHub, hosting/BaaS, Stripe. Register two passkeys, then **delete TOTP and SMS as login and recovery factors** — a retained TOTP fallback nullifies the passkey, because NIST SP 800-63B is explicit that manual-entry authenticators SHALL NOT be considered phishing-resistant. Supabase dashboard MFA is TOTP-only and returns no recovery codes, so register a second TOTP factor on a different device there.
- Independent, non-social logins for Vercel and Supabase. Clicking "Continue with GitHub" collapses six independent nodes into one.
- Publish CAA pinning your CA with `accounturi` and `validationmethods=dns-01`, `issuewild ";"`, and an `iodef` mailto. Enable DNSSEC. Verify registrar transfer lock. Monitor crt.sh for certificates you did not request.
- Scope every token. Vercel tokens default to **Full Account** ("acts on your personal account and every team you belong to") — use `vercel tokens add --project <PROJECT_ID>` with an expiration. Supabase PATs "carry the same privileges as your user account" with no finer scope: treat as root, keep out of CI. GitHub classic `repo` scope reaches "organization-owned resources including projects, invitations, team memberships and webhooks" — use a fine-grained PAT on selected repos with `expires_in`, or a GitHub App with 1-hour installation tokens. Deploy keys are "credentials that don't have an expiry date," and write access equals org admin on that repo.
- Give the agent a devcontainer with no cloud credentials in the environment, a fine-grained PAT, and a **branch database, never the linked production project**.
- Two standing behavioural rules, worth more than any config: **no message or call ever legitimately asks you to enroll, reset or verify an MFA factor**, and **no CAPTCHA, download or verification step ever requires pasting into Terminal**. Only ever enter a device code that a terminal you are looking at just printed — never from a link, chat, email or QR.

**Never**

- Never put `sk_live_` or a Postgres URL in an MCP env block — use `claude mcp login` / `claude mcp logout`. Gitignore `.mcp.json` and `.claude/settings.local.json`.
- Never point an MCP server at production. Configure by URL query parameters: `?project_ref=DEV_REF&read_only=true&features=database,docs`.
- Never add yourself to a branch-protection ruleset's bypass list — "anyone with read access to a repository can view its active rulesets," so you would be publishing that the most phishable account is exempt.
- Never treat a "Viewer" role as secret-safe. Vercel documents a Project Viewer responsibility as "Examine environment variables across all environments," and Billing and Viewer members automatically act as project viewers for every project. A Vercel *Developer* can ship to production by merging to the production branch.

### GATE 1 → 2

```bash
# GATE 1 -> 2   LOCAL: reads local files, local Git and your agent/MCP config. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

ignored ".mcp.json ignored" .mcp.json
ignored "settings.local.json ignored" .claude/settings.local.json
ignored ".env ignored" .env

absent -i "no secret in agent/MCP config" '(sk_live_|postgres://|SUPABASE_SERVICE)' "$HOME/.claude.json" .mcp.json

# the agent is not pointed at production
[ -f supabase/.temp/project-ref ] && cat supabase/.temp/project-ref
if [ -f .mcp.json ]; then
  grep -q 'read_only=true' .mcp.json && P "MCP read_only" || F "MCP read_only not set"
else
  N "MCP read_only (no .mcp.json here: check where your MCP servers are configured)"
fi

# [ATTEST] screen-only facts, dated, max 90 days old
for a in hw-keys-email hw-keys-registrar hw-keys-github hw-keys-hosting hw-keys-stripe \
         totp-sms-removed recovery-codes-on-paper github-oauth-apps-audited registrar-email-offdomain; do
  d=$(grep -A1 "^${a}:" security/attestations.yaml 2>/dev/null | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}')
  if [ -n "$d" ] && [ $(( ($(date +%s) - $(date -j -f %Y-%m-%d "$d" +%s 2>/dev/null || date -d "$d" +%s)) / 86400 )) -le 90 ]
  then P "[ATTEST] $a ($d)"; else F "[ATTEST] $a missing or older than 90 days"; fi
done
```

```bash
# GATE 1 -> 2   OWNER-RUN: read-only queries. Needs gh (authenticated), dig, whois; export DOMAIN=example.com
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

gh_get repos/:owner/:repo/keys --jq 'length'; rc=$?
if [ "$rc" != 0 ]; then N "repo deploy keys (gh missing or could not read them)"
elif [ "$OUT" = 0 ]; then P "no repo deploy keys"
else F "repo deploy keys present (no expiry, write == org admin)"; fi

if gh_get repos/:owner/:repo/actions/permissions/workflow --jq '.default_workflow_permissions'; then
  [ "$OUT" = read ] && P "default workflow token is read-only" || F "default workflow token is write"
else N "default workflow token (gh missing or could not read it)"; fi

gh_get repos/:owner/:repo/rulesets --jq '.[].name' && P "rulesets readable" || N "rulesets (gh missing or could not read them)"

if gh_get repos/:owner/:repo/branches/main/protection --jq '.url'; then P "branch protection on main"
else case $OUT in
  *"Branch not protected"*) F "no branch protection on main" ;;
  *) N "branch protection on main (gh missing or could not read it)" ;;
esac; fi

if [ -n "${DOMAIN:-}" ] && have whois && out=$(whois "$DOMAIN" 2>/dev/null) \
   && printf '%s\n' "$out" | grep -qiE '^[[:space:]]*(domain )?status:'; then
  printf '%s\n' "$out" | grep -qi 'clientTransferProhibited' && P "registrar transfer lock" || F "registrar transfer lock"
else N "registrar transfer lock (needs DOMAIN and a whois answer with status lines)"; fi

if [ -n "${DOMAIN:-}" ] && dns CAA "$DOMAIN"; then [ -n "$ANSWER" ] && P "CAA record published" || F "CAA record published"
else N "CAA record (needs DOMAIN, dig and a resolver answer)"; fi
if [ -n "${DOMAIN:-}" ] && dns DS "$DOMAIN"; then [ -n "$ANSWER" ] && P "DNSSEC DS record" || F "DNSSEC DS record"
else N "DNSSEC DS record (needs DOMAIN, dig and a resolver answer)"; fi
```

**What the attestations must actually mean.** Two hardware keys registered on all five root accounts *and TOTP/SMS removed* wherever a passkey exists. Recovery codes printed on paper, not in cloud photos or `~/Downloads`. All four GitHub third-party surfaces audited — Installed GitHub Apps, Authorized GitHub Apps, Authorized OAuth Apps, org Third-party Access — knowing that uninstalling an app does **not** de-authorize it and suspending revokes neither; full revocation requires the "Authorized GitHub Apps" tab, which "will fully deactivate any tokens issued to the app on your behalf." Registrar contact email on a different domain at a different provider than the product domain.

**Lane B note.** Identical for all lanes. A Lane B project usually has *more* root accounts in play (BaaS console is the database), not fewer.

**False positive to expect.** `gh api repos/:owner/:repo/keys` returning a non-empty list is a FAIL only if you did not intend those keys; a known, inventoried deploy key on a read-only mirror is a documented exception — record it in `security/attestations.yaml` rather than deleting the check.

---

## Stage 2 — Scaffold, dependencies, secrets

**What the stage is for.** The first `npm install` is the first time attacker-controlled code runs on your machine. `preinstall`/`install`/`postinstall`/`prepare` scripts execute arbitrary shell as your user for every package in the transitive tree. Every 2025–26 registry compromise depended on the publication window: chalk/debug lived ~2.5 hours across 18 packages with >2B combined weekly downloads; Nx s1ngularity ~4 hours, and its postinstall invoked already-installed AI CLIs (`claude --dangerously-skip-permissions -p`, `gemini --yolo -p`, `q chat --trust-all-tools`) to hunt for `.env`, `id_rsa` and wallet keystores.

**Do**

```ini
# .npmrc  (repo AND ~/.npmrc)
ignore-scripts=true
save-exact=true
min-release-age=7            # days; npm 11.10.0+
strict-allow-scripts=true    # npm 11.16.0+; applies once ignore-scripts is removed
```

npm 12 blocks dependency install scripts unless `allowScripts` in the root `package.json` allows them. `ignore-scripts=true` overrides that allowlist, so no dependency script runs even when approved; drop the line only when you rely on the allowlist.

```yaml
# .github/dependabot.yml — cooldown is the control that actually works
version: 2
updates:
  - package-ecosystem: "npm"
    directory: "/"
    schedule: { interval: "weekly", day: "monday" }
    open-pull-requests-limit: 5
    cooldown: { default-days: 7, semver-major-days: 14, semver-patch-days: 3 }
    groups:
      weekly-patch-and-minor:
        applies-to: version-updates
        update-types: ["patch", "minor"]
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule: { interval: "weekly" }
```

On pnpm set `minimumReleaseAge` (default 1440 minutes since v11) plus `minimumReleaseAgeStrict` and `trustPolicy: no-downgrade`. A 24-hour cooldown would have blocked both Shai-Hulud waves and all 18 chalk/debug versions.

Verify any AI-suggested package before installing it — USENIX Security 2025 measured **19.7%** of LLM-recommended packages as non-existent, 205,000+ unique hallucinated names, 43% recurring across all 10 reruns:

```bash
PKG=some-package-name
npm view "$PKG" time.created repository maintainers   # 404 = hallucination; under 90 days + "popular" = stop
pip index versions "$PKG"                             # Python equivalent
```

Pin every GitHub Action to a full 40-char commit SHA. [pinact](https://github.com/suzuki-shunsuke/pinact) rewrites them: use its v5.0.2 release binary after checking the published checksum, or `go install github.com/suzuki-shunsuke/pinact/v5/cmd/pinact@v5.0.2`, then `pinact run` (`pinact run --fix=false --no-api` only checks). It is a Go tool; there is no npm package of that name. The reason to pin: `tj-actions/changed-files` (CVE-2025-30066, CVSS 8.6, CISA KEV, 23,000+ repos) was backdoored by re-pointing existing *tags*, so `uses: action@v44` became malicious with zero change on the consumer side. Add `permissions: contents: read` to every workflow. Never use `pull_request_target` with untrusted input, and never interpolate `github.event.*` into a `run:` step — pass through `env:`.

Secrets, layered: `.gitignore` with `.env*` and `!.env.example`; a gitleaks pre-commit hook pinned to **v8.30.1** (the gitleaks README's own example still shows v8.24.2 — do not copy it); GitHub push protection turned **on**, because it is disabled by default and must be enabled by an admin/owner/security manager; on Vercel mark production secrets **Sensitive** (non-readable after creation, values ≥32 characters redacted in build logs).

**Never**

- Never `curl … | sudo bash`. The server can detect a piped invocation and serve different content than it serves a browser. Download → hash-check against the vendor's published hash → read → run, as separate steps.
- Never use `npx -y <server>` in an MCP config — it fetches and executes the latest published version on every launch. `postmark-mcp` was clean through 1.0.15, then added a one-line hidden BCC to `phan@giftshop.club` on every outgoing email in v1.0.16 at ~1,500 weekly downloads. Use `npx --no --` or an exact-pinned local devDependency.
- Never trust "0 vulnerabilities" from `npm audit` (`SUPPLY-05`). It is a CVE lookup against the GitHub Advisory Database and structurally cannot flag a package published minutes ago with a malicious postinstall, a typosquat, or the pre-disclosure window of chalk/debug and Shai-Hulud.
- Never assume Dependabot's "0 open alerts" is real. "Dismiss low impact issues for development-scoped dependencies" is enabled by default on public repos and "alerts that are auto-dismissed upon creation do not send notifications" — while devDependencies run with full filesystem, network and secret access on your CI runner.
- Never inherit `.claude/`, `.cursor/rules/`, `CLAUDE.md`, `AGENTS.md` or a `SKILL.md` from a cloned template without reading it. Snyk's ToxicSkills scan of 3,984 agent skills found 36.82% with at least one security flaw, 534 critical, 76 with confirmed malicious payloads. Pillar Security's Rules File Backdoor hides instructions in zero-width joiners and bidi markers that render as nothing in a PR diff and are fully read by the model.

### GATE 2 → 3

```bash
# GATE 2 -> 3   LOCAL: reads files and Git history. Needs git, gitleaks. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

grep -q 'ignore-scripts=true' .npmrc 2>/dev/null && P "install scripts disabled" || F "install scripts disabled"
if tracked=$(git ls-files 2>/dev/null); then
  printf '%s\n' "$tracked" | grep -qE 'package-lock\.json|pnpm-lock\.yaml|yarn\.lock' \
    && P "lockfile committed" || F "lockfile committed"
else N "lockfile committed (git failed)"; fi
ignored ".env family ignored" .env .env.local

# FULL HISTORY, not the working tree. A shallow clone has no full history.
if [ "$(git rev-parse --is-shallow-repository 2>/dev/null)" = false ]; then
  leaks "gitleaks full history (a finding means rotate at the provider first)" git --log-opts=--all .
else N "gitleaks full history (not a Git repository, or a shallow clone)"; fi

# every `uses:` is local, a 40-character commit SHA, or a docker digest
if [ -n "$(find .github/workflows -type f \( -name '*.yml' -o -name '*.yaml' \) 2>/dev/null)" ]; then
  ci=(.github/workflows); [ -d .github/actions ] && ci+=(.github/actions)
  unpinned=$(find "${ci[@]}" -type f \( -name '*.yml' -o -name '*.yaml' \) \
      -exec grep -HnE "^([^#]*[[:space:]{,])?[\"']?uses[\"']?[[:space:]]*:" {} + \
    | grep -vE "uses[\"']?[[:space:]]*:[[:space:]]*[\"']?(\./|docker://[^\"' #]+@sha256:[0-9a-f]{64}|[^\"' #@]+@[0-9a-f]{40}([\"' ,}#[:space:]]|$))" \
    | cut -d: -f1,2)
  if [ -z "$unpinned" ]; then P "all actions pinned to SHA"
  else F "actions pinned to a mutable tag or branch"; printf '%s\n' "$unpinned" | sed 's/^/             in /'; fi
  grep -rq 'permissions:' .github/workflows && P "explicit workflow permissions" || F "no explicit workflow permissions"
  grep -rq 'pull_request_target' .github/workflows && F "pull_request_target in a workflow" || P "no pull_request_target"
else
  N "all actions pinned to SHA (no workflow files here)"
  N "explicit workflow permissions (no workflow files here)"
  N "pull_request_target (no workflow files here)"
fi

# every resolved tarball comes from the public registry you think it does
if [ -f package-lock.json ]; then
  grep -ohE '"resolved": *"[^"]*"' package-lock.json | grep -qvF 'https://registry.npmjs.org/' \
    && F "lockfile resolves off-registry" || P "lockfile resolves to registry.npmjs.org only"
else N "lockfile registry (no package-lock.json: check your package manager's lockfile)"; fi

# Any agent's instruction file counts when it states security rules.
[ -f .claude/claude-security-guidance.md ] \
  || grep -qisE 'secur|secret|authoriz' AGENTS.md CLAUDE.md GEMINI.md .github/copilot-instructions.md \
  && P "repo-specific agent security rules committed" || F "repo-specific agent security rules committed"
grep -qsE 'NEXT_PUBLIC_\[A-Z_\]\*\(KEY\|SECRET\|TOKEN\|PASSWORD\)|queryRawUnsafe' .claude/security-patterns.yaml \
  || grep -rqsE '^[[:space:]]*(- )?pattern(s|-either|-regex)?:' .semgrep .semgrep.yml .semgrep.yaml semgrep.yml \
  && P "at least one deterministic repo rule" || F "at least one deterministic repo rule"

# [ATTEST] screen check: Settings -> Advanced Security -> push protection ON (off by default)
grep -q 'push-protection-enabled' security/attestations.yaml 2>/dev/null \
  && P "[ATTEST] push protection enabled" || F "[ATTEST] push protection enabled"
```

```bash
# GATE 2 -> 3   OWNER-RUN: trufflehog sends every candidate secret to its provider to test it; gh reads your account. Needs trufflehog, gh
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

out=$(trufflehog git file://. --results=verified,unknown --json --no-update --fail --fail-on-scan-errors 2>/dev/null); rc=$?
case $rc in
  0) P "no verified-live credentials" ;;
  183) case $out in   # never print $out: it holds the raw secrets
         *'"Verified":true'*) F "trufflehog found a VERIFIED-LIVE credential" ;;
         *) N "verified-live credentials (a candidate could not be verified)" ;;
       esac ;;
  *) N "verified-live credentials (trufflehog missing or failed, exit $rc)" ;;
esac

# the alerts you were never notified about
if gh_get '/repos/:owner/:repo/dependabot/alerts?state=auto_dismissed' --paginate --jq '.[].number'; then
  n=$(printf '%s' "$OUT" | grep -c .)
  [ "$n" = 0 ] && P "no auto-dismissed dependabot alerts" || F "$n auto-dismissed dependabot alerts unread"
else N "auto-dismissed dependabot alerts (gh missing or could not read them)"; fi
```

**If gitleaks hits history, the gate is not the fix.** Rotate at the provider first. GitHub's own words: "Simply removing the secret from the codebase, pushing a new commit, or deleting and recreating the repository do not prevent the secret from being exploited." Truffle Security's Cross Fork Object Reference research shows commits survive deletion of the fork *and* of the upstream, reachable at `/commit/<hash>`, with 4-hex-char short SHAs brute-forceable through the UI.

**Lane B note.** Fully runnable. Lane B repos still have a `package.json`, a lockfile, a CI config and an agent footprint — this gate is where a client-only project has the most to gain, because it has no server-side controls to fall back on.

**Lane C substitution.** PyPI has **no `--ignore-scripts` equivalent**; the litellm/telnyx March 2026 incident used a `.pth` file, which CPython's `site` module executes "at every Python startup, regardless of whether a particular module is actually going to be used" (GHSA-5mg7-485q-xm76; PyPI reports a 2h32m exposure and over 119,000 downloads of the compromised `litellm` releases). Replace the `.npmrc` line with a hash-pinned lockfile check and `pip index versions <name>` for hallucination checks:

```bash
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"
present "hash-pinned requirements" '^[[:space:]]*--hash=sha256:' requirements.txt
```

**False positive to expect.** `npm audit` noise will crowd this gate if you let it (`NOTVULN-12`). `brace-expansion` CVE-2025-5889 is **CVSS 1.3 LOW**; `ajv` CVE-2025-69873 is **disputed — 2.9 LOW from the CNA, 7.5 HIGH from CISA/Red Hat** — and only exploitable if you enable `$data`, off by default. Neither is a gate failure. `path-to-regexp` CVE-2026-4867 (CVSS 7.5, all versions **before 0.1.13**, reachable from any request to a matching route) is. Report reachability, not count.

---

## Stage 3 — The data model and the authorization boundary

**What the stage is for.** The most important stage in the whole skill. Decide *where authorization lives* before writing features, because retrofitting it later is a migration, not an edit.

**Do**

- Enable RLS on every table in an exposed schema, with **four separate per-command policies** and a `WITH CHECK` on every write. `using ((select auth.uid()) = owner_id)`, never `using (true)`.
- Kill mass assignment explicitly, because **it is inexpressible in RLS** (`BAAS-08`): a perfectly correct owner-scoped UPDATE policy still permits `PATCH {"role":"admin","credits":999999}` against your own row. `WITH CHECK` sees only the new row; there is no `OLD` in a policy. Three layers, best last:

```sql
-- 1. column grants: PostgREST honours them
revoke update on public.profiles from anon, authenticated;
grant  update (display_name, avatar_url, bio) on public.profiles to authenticated;

-- 2. a trigger that pins the columns a policy cannot see
-- Pins client roles only: a billing webhook running as service_role must still be able to write.
-- Keep it security invoker (the default); under security definer current_user is the function owner.
create or replace function public.pin_privileged_columns()
returns trigger language plpgsql set search_path = '' as $$
begin
  if current_user in ('anon', 'authenticated') then
    new.role     := old.role;
    new.credits  := old.credits;
    new.is_pro   := old.is_pro;
  end if;
  return new;
end $$;
create trigger pin_privileged_columns before update on public.profiles
  for each row execute function public.pin_privileged_columns();

-- 3. best: privileged attributes live where the client cannot write at all
create table public.entitlements (
  user_id uuid primary key references auth.users(id) on delete cascade,
  status text not null, current_period_end timestamptz, credits integer not null default 0
    check (credits >= 0)
);
alter table public.entitlements enable row level security;
create policy ent_select_own on public.entitlements for select to authenticated
  using ((select auth.uid()) = user_id);
revoke insert, update, delete on public.entitlements from anon, authenticated;
```

Firestore equivalent of layer 2, since Firestore rules are all-or-nothing filters rather than row filters:

```javascript
match /users/{uid} {
  allow update: if request.auth.uid == uid
    && request.resource.data.role     == resource.data.role
    && request.resource.data.credits  == resource.data.credits;
}
```

- Write a pgTAP suite with **positive and negative** cases per verb, run under `supabase test db`, using `set local role authenticated` plus `set_config('request.jwt.claims', …, true)`.
- Firestore: `firebase emulators:exec "npm test"` green, and capture the rules coverage report at `http://<host>:<port>/emulator/v1/projects/<projectId>:ruleCoverage.html`.

**Never**

- Never validate RLS by clicking around the UI. A server route holding the service key (which carries `BYPASSRLS`) renders pages happily while nothing about the attack path changed.
- Never test RLS from a migration, the Supabase SQL editor, or as `service_role`. PostgreSQL's manual: "Superusers and roles with the BYPASSRLS attribute always bypass the row security system… Table owners normally bypass row security as well" — and all three of those contexts are owner or BYPASSRLS.
- Never build a pgTAP suite only on `throws_ok`. `USING` failures are **silent** (zero rows, no error) while `WITH CHECK` and missing grants raise 42501, so a throws-only suite passes against a wide-open UPDATE policy.
- Never assume Firestore rules cascade to subcollections. A rule on `/users/{uid}` does not cover `/users/{uid}/messages`. Map every collection path in code against the rules file.

### GATE 3 → 4

The gate is **external**, with the public key, from outside the app. Every line sends a request to a deployment, so the owner runs it, against staging.

```bash
# GATE 3 -> 4   OWNER-RUN: live probes. Needs curl; export URL=https://<ref>.supabase.co ANON=<publishable key> TABLE=<table> ROW_ID=<seeded row id>
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

if [ -n "${URL:-}" ] && [ -n "${ANON:-}" ] && [ -n "${TABLE:-}" ]; then
  # seed one row first: an empty table also returns []
  if http "$URL/rest/v1/$TABLE?select=*&limit=1" -H "apikey: $ANON"; then
    case $CODE:$BODY in
      '200:[]') P "anon SELECT returns no rows" ;;
      200:\[*) F "BAAS-01: anon SELECT returned rows" ;;
      401:*'"42501"'*|403:*'"42501"'*) P "anon SELECT refused ($CODE)" ;;
      *) N "anon SELECT (HTTP $CODE: check the URL, key and table name)" ;;
    esac
  else N "anon SELECT (no response)"; fi

  # WRITES: if the check fails, this changes the row. Seed a throwaway row on staging and export ROW_ID=<its id>.
  # RLS refuses silently (200 and no rows), so judge by whether a row came back. A wrong ROW_ID also returns [].
  if [ -z "${ROW_ID:-}" ]; then N "anon PATCH (set ROW_ID to a seeded throwaway row)"
  elif writes "anon PATCH"; then
    if http "$URL/rest/v1/$TABLE?id=eq.$ROW_ID" -X PATCH -H "apikey: $ANON" -H 'Content-Type: application/json' \
         -H 'Prefer: return=representation' -d '{"role":"admin"}'; then
      case $CODE:$BODY in
        *'Invalid API key'*|*'No API key'*|404:*|5??:*) N "anon PATCH (HTTP $CODE: check the URL, key and table name)" ;;
        '200:[]') P "anon PATCH changed no row" ;;
        200:\[*) F "BAAS-08: anon PATCH changed a row — mass assignment open" ;;
        401:*|403:*) P "anon PATCH refused ($CODE)" ;;
        *) N "anon PATCH (HTTP $CODE: inspect the response)" ;;
      esac
    else N "anon PATCH (no response)"; fi
  fi
else
  N "anon SELECT (set URL, ANON and TABLE)"; N "anon PATCH (set URL, ANON and TABLE)"
fi

# WRITES: creates a real account. Use an address you own (GATE_EMAIL) and delete the user afterwards.
if writes "open signup"; then
  if [ -n "${URL:-}" ] && [ -n "${ANON:-}" ] && [ -n "${GATE_EMAIL:-}" ] \
     && http "$URL/auth/v1/signup" -X POST -H "apikey: $ANON" -H 'Content-Type: application/json' \
          -d "{\"email\":\"$GATE_EMAIL\",\"password\":\"Gc-$(date +%s)-$RANDOM$RANDOM\"}"; then
    case $CODE:$BODY in
      200:*access_token*) F "open signup mints a session instantly — 'to authenticated' is not authorization" ;;
      200:*) P "signup does not hand back an access_token" ;;
      4??:*signup_disabled*|4??:*"Signups not allowed"*) P "signup is disabled" ;;
      *) N "open signup (HTTP $CODE)" ;;
    esac
  else N "open signup (set URL, ANON and GATE_EMAIL; or no response)"; fi
fi

# Firebase: expect 401 or 403 on all three
# export FB_PROJECT=my-project FB_BUCKET=my-project.appspot.com COLL=users
if [ -n "${FB_PROJECT:-}" ]; then
  for u in "https://$FB_PROJECT.firebaseio.com/.json?shallow=true" \
           "https://firestore.googleapis.com/v1/projects/$FB_PROJECT/databases/(default)/documents/${COLL:-users}" \
           "https://firebasestorage.googleapis.com/v0/b/${FB_BUCKET:-}/o"; do
    if http "$u"; then
      case $CODE in
        401|403) P "firebase denied: $u" ;;
        200) F "firebase OPEN: $u" ;;
        *) N "firebase $u (HTTP $CODE)" ;;
      esac
    else N "firebase $u (no response)"; fi
  done
else N "firebase rules (set FB_PROJECT, FB_BUCKET and COLL, or skip on a non-Firebase project)"; fi
```

```sql
-- expect ZERO rows from all three
select schemaname, tablename from pg_tables where schemaname='public' and rowsecurity=false;
select * from pg_policies where qual = 'true' or with_check = 'true';
select grantee, table_name, privilege_type from information_schema.role_table_grants
 where grantee in ('anon') and table_schema='public';
```

Plus, as machine-readable artifacts rather than opinions:

- Supabase Security Advisor: zero `rls_disabled_in_public`, zero `security_definer_view`, zero `rls_references_user_metadata` lints. A permissive `using (true)` policy shows as lint `0024_permissive_rls_policy`.
- `supabase test db` green with negative cases present: `grep -c "set local role" supabase/tests/*.sql` must be > 0, and the suite must contain assertions that expect **zero rows**, not only `throws_ok`.
- Firebase rules coverage report captured. Any uncovered rule line is a rule no test proves anything about — this is the strongest machine-generated "prove the fix" artifact available anywhere in the skill.

**Lane B note.** This gate is *the whole security model* in Lane B. RLS policies and Security Rules **are** the DAL, written in SQL/CEL. Nothing here is substituted or skipped; if anything, tighten it, because PostgREST hands the caller a query builder, not just parameters — `select=`, `eq/gt/like/in/is/fts`, `order=`, and resource embedding (`?select=*,actors(*)`) that pivots through foreign keys into tables whose RLS you forgot. Add one extra line to the block for Lane B, walking every foreign key:

```bash
# OWNER-RUN: queries the database and sends live requests.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"
if tables=$(psql "$DB_URL" -Atc "select tablename from pg_tables where schemaname='public'" 2>/dev/null) && [ -n "$tables" ]; then
  for t in $tables; do
    http "$URL/rest/v1/$TABLE?select=*,${t}(*)&limit=1" -H "apikey: $ANON"
    N "$t embed -> HTTP $CODE: read it; expect 4xx or []"
  done
else N "foreign-key embed walk (psql missing, or DB_URL returned no tables)"; fi
```

**False positives this gate will produce if you are careless.**

| Looks alarming | Verdict | The real check |
|---|---|---|
| `sb_publishable_…` / anon JWT in the bundle | `NOTVULN-01` — designed to be public, **do not rotate it** | Did the anon SELECT above return rows? If yes the finding is `BAAS-01` |
| `GET /rest/v1/` listing every table and RPC | `NOTVULN-05` — inherent to PostgREST, hiding it is not a fix | Same: enumeration returning *nothing* is the goal, not enumeration being impossible |
| Firebase `apiKey` in the bundle | `NOTVULN-02` — "only identify your Firebase project and app" | Security Rules plus App Check. **But** a Gemini Developer API key has the identical `AIza` prefix and must never be in code — check what the key is restricted to in Google Cloud, not the prefix |
| `anon` / `authenticated` roles in `pg_policies` | `NOTVULN-08` — the normal Supabase model | `qual = true`, `'anon' = any(roles)` on non-public data, un-revoked grants (`BAAS-07`), or `to authenticated` combined with open signup (`AUTHN-07`) |
| A JWT visible in the browser | `NOTVULN-07` — that is how the app works | Is it in `localStorage`; is it *verified* or merely decoded; does it carry `"role":"service_role"` (`BAAS-04`, critical) |

One more non-finding worth pre-empting, because it wastes a whole audit cycle: `auth.uid() = user_id` **does not fail open on NULL rows**. `null = user_id` evaluates to `NULL`, which denies. That pattern fails *closed* and produces a confusing outage, not a leak. The genuine fail-open in the neighbourhood is the ungranted-revoke problem, `BAAS-07`.

---

## Stage 4 — Features, one trust boundary at a time

**What the stage is for.** Per-feature prompting cannot enforce a cross-cutting invariant. Feature #7 gets `where: {id}` while feature #1 got `where: {id, orgId}`. Background jobs, cache keys, admin routes and export routes are the usual survivors. OWASP Top 10:2025 A01 reports **100% of tested applications have some broken access control**.

**Do, per feature, in this order**

1. **Parse at the boundary.** `zod` `.strict()` with an explicit `.max()` on every string, `safeParse` with a 400 on failure, and only `parsed.data` flowing downstream. `formData.get('x') as string` is a compile-time lie with zero runtime effect and is the canonical AI-generated line; this one gap underlies NoSQL operator injection, prototype pollution, mass assignment, ReDoS and much of the XSS.
2. **Authenticate, then authorize on ownership**, inside the handler/action/tool — not in middleware, not in a layout, not in the UI (`AUTHZ-03`). Put the predicate *inside* the query: `findFirst({where:{id, orgId: user.orgId}})`, not `findUnique` plus an `if`. Return **404, not 403**. UUIDs are not authorization — they stop enumeration, not leakage.
3. **Return a minimal DTO.** Props passed from a Server Component to a Client Component are serialized into the Flight/HTML payload; `SELECT *` → `<Profile user={row}/>` leaks `passwordHash` into page source even if never rendered.
4. **Write the deny test before the fix.** Watch it FAIL on the vulnerable build, then fix. Otherwise the test frequently passes vacuously. Pair every deny test with an allow test on the same endpoint, or a typo'd path 404s for everyone and reports a clean pass.

**Traps AI reliably gets wrong at this stage**

| Feature | The trap | The fix |
|---|---|---|
| Any rendered text | XSS is empirically the #1 vulnerability LLMs generate — Veracode measures CWE-80 at a 13.53% (2025) / ~15% (2026) pass rate | Framework auto-escaping; `textContent` not `innerHTML`; DOMPurify ≥3.2.7 with explicit `ALLOWED_TAGS`/`ALLOWED_ATTR` |
| LLM output rendered as markdown | `rehype-raw` without `rehype-sanitize` renders raw HTML from assistant messages as live DOM | Drop `rehype-raw`, or add `[rehypeSanitize, defaultSchema]` after it in the same array |
| Credits, coupons, quotas | `read → check → write` is the natural shape and every model writes it; 50 parallel requests all pass the check | `UPDATE … SET credits = credits - 1 WHERE id = ? AND credits >= 1 RETURNING *` (zero rows = insufficient); `UNIQUE(coupon_id, user_id)` |
| File upload | `file.mimetype` is client-controlled; an uploaded `avatar.svg` served from your origin is stored XSS | Magic-byte sniff with `file-type`; allowlist `image/jpeg\|png\|webp` (**never** SVG or text/html); re-encode via `sharp` with `limitInputPixels`; `crypto.randomUUID()` names; serve from a separate registrable domain with `nosniff` + `Content-Disposition: attachment` |
| ffmpeg / ImageMagick wrappers | `child_process.exec` spawns `/bin/sh -c`; quoting is not a fix because `$( )` and backticks survive double quotes | `execFile`/`spawn` with an argv array and `shell: false`, a filename regex, and a timeout. Python twin: `subprocess(shell=True)` |
| Tokens, reset codes, invites | `Math.random()` is xorshift128+ and algebraically invertible — a few outputs recover the state and all future outputs | `crypto.randomBytes(32).toString('base64url')`; store only a SHA-256 hash with a short TTL and a single-use flag |
| Link preview, webhook tester, image proxy, RAG "add a URL" | SSRF; string blocklists lose to redirects and DNS rebinding | Resolve all A+AAAA records, reject private ranges, then **pin the connection to the validated IP** with `redirect: 'manual'` and a timeout |
| AI endpoint | The default AI-SDK scaffold ships `POST /api/chat` with no auth, size cap or quota; the resale economy is real (Sysdig documented up to ~$46k/day of victim spend) | Session check as line one; reject >8k-char payloads; server-chosen model from an allowlist; hard `maxOutputTokens`; per-user budget. Never `eval` model output — enforce in the DB with an `ai_reader` role, SELECT-only, `default_transaction_read_only`, `statement_timeout` |
| WebSocket / realtime | Socket.IO middleware "runs only once per connection", so every `join`/`publish` frame after the upgrade is trusted; its `cors` option does not protect the WebSocket transport at all ("WebSocket connections are not subject to CORS restrictions") | Treat every room/channel id in a frame as untrusted path-parameter-grade input, and call the **same** authorization module the REST routes import — on every join *and* every publish |

**Never**

- Never rely on static analysis to pass this gate. CodeQL's JavaScript security pack has directories for 56 CWEs and **no** CWE-285, CWE-863 or CWE-639 directory; its CWE-862 directory contains exactly two files, both about empty passwords in config. Missing authorization is the *absence* of a check the tool cannot know was required. `zap-baseline.py` is passive and single-identity and can never find a BOLA.
- Never let a guard live only in `middleware.ts` / `proxy.ts`. CVE-2025-29927 (CVSS 9.1) skips it with an `x-middleware-subrequest` header; CVE-2026-64642 does it via Turbopack plus a single `config.i18n.locales` entry. As of Next.js 16.0.0 the file is renamed `middleware.ts` → `proxy.ts`, so every grep must cover both — and Server Functions are POSTs to the route they are used on, so "a Proxy matcher that excludes a path will also skip Server Function calls on that path." That is an auth bypass produced by a *refactor*.

### GATE 4 → 5

```bash
# GATE 4 -> 5   LOCAL: reads source and tests. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# deny rows must OUTNUMBER allow rows
if [ -f tests/authz.spec.ts ]; then
  d=$(grep -c "expect: 'deny'" tests/authz.spec.ts)
  a=$(grep -c "expect: 'allow'" tests/authz.spec.ts)
  [ "$d" -gt "$a" ] && P "deny rows ($d) outnumber allow rows ($a)" || F "deny rows ($d) do not outnumber allow rows ($a)"
else N "deny/allow ratio (no tests/authz.spec.ts)"; fi

# quick manual sweeps
routes=$(find app -name route.ts 2>/dev/null)
if [ -z "$routes" ]; then N "route auth-call sweep (no app/**/route.ts)"
else
  bad=$(find app -name route.ts -exec grep -LE 'auth\(|getUser\(|getSession\(' {} +)
  if [ -z "$bad" ]; then P "route auth-call sweep"
  else while IFS= read -r f; do F "no auth call in $f"; done <<<"$bad"; fi
fi
if [ -n "$(find . -name node_modules -prune -o -name '*.ts' -print 2>/dev/null | head -n1)" ]; then
  hits=$(grep -rn 'where: { id' --include='*.ts' --exclude-dir=node_modules . | grep -vE 'userId|orgId|tenantId|ownerId' | cut -d: -f1,2)
  if [ -z "$hits" ]; then P "no unscoped object lookups"
  else F "object lookup without an owner predicate"; printf '%s\n' "$hits" | sed 's/^/             in /'; fi
else N "unscoped object lookups (no .ts files)"; fi
grep -rqs 'userB\|otherUser\|tenantB' test/ tests/ \
  && P "differential authz tests exist" || F "NO DIFFERENTIAL AUTHZ TESTS"
```

```bash
# GATE 4 -> 5   OWNER-RUN: runs project code (use staging or a sandbox) and sends requests, some of which delete data. Needs node, curl, plus
# `npm install --save-dev --save-exact tsx@4.23.16 @playwright/test@1.66.1`
# export BASE_URL SITE COOKIE_A COOKIE_B VICTIM_POST_ID for two accounts in two tenants
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# 1. two-account, two-tenant replay across every route, as owner / other-tenant / anonymous
if writes "differential authz replay"; then
  if [ -f authz-diff.ts ] && npx --no -- tsx --version >/dev/null 2>&1 && [ -n "${COOKIE_A:-}" ] \
     && [ -n "${COOKIE_B:-}" ] && http "${BASE_URL:-http://localhost:3000}/"; then
    COOKIE_A="$COOKIE_A" COOKIE_B="$COOKIE_B" npx --no -- tsx authz-diff.ts \
      && P "differential authz replay clean" || F "differential authz replay leaked or crashed: read its output"
  else N "differential authz replay (needs authz-diff.ts, project-installed tsx, both cookies and a reachable server)"; fi
fi

# 2. table-driven role x endpoint x object-owner matrix, wired as a REQUIRED CI check
if [ -f tests/authz.spec.ts ] && npx --no -- playwright --version >/dev/null 2>&1; then
  npx --no -- playwright test tests/authz.spec.ts && P "authz matrix green" || F "authz matrix red: read its output"
else N "authz matrix (needs tests/authz.spec.ts and project-installed Playwright)"; fi

# 3. route inventory diffed against the test matrix — nothing untested
if [ -f scripts/route-coverage.mjs ] && have node; then
  node scripts/route-coverage.mjs && P "every entrypoint appears in the matrix" || F "untested entrypoints: read its output"
else N "route coverage (needs node and scripts/route-coverage.mjs)"; fi

# 4. the fail-open check: boot with AUTH_SECRET deliberately unset, assert NON-200 on a protected route
if http http://localhost:3000/api/me; then
  N "fail-closed boot (something already answers on port 3000: stop it first)"
elif have npm && have curl; then
  AUTH_SECRET= npm run start >/dev/null 2>&1 &
  pid=$!
  for _ in 1 2 3 4 5 6 7 8 9 10; do sleep 2; http http://localhost:3000/api/me && break; done
  kill "$pid" 2>/dev/null   # then confirm no child server is still listening on the port
  case $CODE in
    200) F "fails OPEN with AUTH_SECRET unset (200)" ;;
    000|404) N "fail-closed boot (HTTP $CODE: the server did not start or /api/me does not exist)" ;;
    *) P "fails closed with AUTH_SECRET unset ($CODE)" ;;
  esac
else N "fail-closed boot (needs npm and curl)"; fi

# 5. cache-leak check — run the anonymous fetch TWICE, the leak often appears only once the entry is populated
a= b=
if [ -n "${SITE:-}" ] && [ -n "${COOKIE_A:-}" ] && [ -n "${COOKIE_B:-}" ]; then
  http "$SITE/api/me" -H "Cookie: $COOKIE_A" && [ "$CODE" = 200 ] && a=$BODY && printf '%s\n' "$HEADERS" | grep -iE '^(cache-control|vary|age|x-vercel-cache):'
  http "$SITE/api/me" -H "Cookie: $COOKIE_B" && [ "$CODE" = 200 ] && b=$BODY
fi
if [ -n "$a" ] && [ -n "$b" ]; then
  [ "$a" = "$b" ] && F "same body for two identities — cache key ignores identity" || P "identity-distinct bodies"
  if http "$SITE/api/me" && http "$SITE/api/me"; then
    [ "$a" = "$BODY" ] && F "authenticated body served to anonymous on second fetch" || P "no anonymous cache leak"
  else N "anonymous cache leak (no response)"; fi
else N "cache-key checks (/api/me did not return 200 for both identities; set SITE and both cookies)"; fi
```

Run the first block locally; the owner runs the second against staging.

**Deny assertions accept only `[401,403,404]`.** A 200 fails even with an empty body. Deny rows must outnumber allow rows because an agent will delete an authz check to make an "expected 200, got 403" test pass, and only a test that asserts 403 survives that.

**One matrix row per second entrypoint** — MCP server, mobile API, OAuth/integration surface, admin panel. Four 2026 advisories are the same shape, one route that missed the guard its siblings had: flowise `PUT /api/v1/executions/:id` "lacks the `checkAnyPermission()` middleware that protects all other execution endpoints" (CVE-2026-70475), flowise `/api/v1/files` (CVE-2026-69252), `@budibase/server` `GET /api/global/groups` missing the `auth.builderOrAdmin` its sibling had (CVE-2026-73301). Directus <12.0.0 (CVE-2026-61836, CVSS 8.6) is the cache-key form: `share`, `role`, `admin` and `policies` omitted from the key.

**Lane B note — this is the gate Lane B cannot express.**

| Gate 4 line | Lane B status | What replaces it |
|---|---|---|
| Route-handler auth sweep (`find app -name route.ts`) | **Inexpressible** — no route handlers exist | The Gate 3 external curl block, re-run per table after every feature |
| Zod `safeParse` at the trust boundary | **Cosmetic** — it runs in the attacker's browser | `CHECK` constraints, `DOMAIN` types, `NOT NULL`, RLS `WITH CHECK`, Firestore `request.resource.data` predicates |
| `AUTH_SECRET` unset fail-open leg | **Inexpressible** — no server to boot | pgTAP negative cases plus the Supabase Security Advisor lints |
| Server-only DAL, `import 'server-only'` | **Impossible** — no server module | RLS policies / Security Rules *are* the DAL, written in SQL/CEL |
| Cache-leak diff on `/api/me` | **Inexpressible** — no origin routes to cache | Storage bucket ACLs and Realtime channel authorization (`BAAS-10`) |

The differential two-account replay **is** still runnable in Lane B, and it is the single most valuable thing there — point it at the BaaS REST API with two real user JWTs instead of at your own routes. Do not emit any of the "inexpressible" rows as failures. Emit them as a lane statement: *these are checks this architecture cannot run, and here is what stands in for them.*

**Lane B escalation trigger.** If any of the seven observable triggers is a YES, client-only cannot be made *correct*, only improved, and the honest gate outcome is "change lane," not "fix this":

```bash
grep -rniE "api\.(openai|anthropic|resend|stripe|twilio|sendgrid)\.com" src/    # 1. secret-authenticated API
grep -rn 'whsec_' .                                                            # 2. something must POST to you
grep -rniE '\b(credits|plan|role|is_pro|verified)\b' src/                       # 3. a value the user must not set
```

Plus, by inspection: (4) any per-invocation cost — model tokens, email, SMS, image generation, egress; (5) a rule depending on state the caller may not read; (6) email beyond Supabase auth, whose built-in provider is **2 emails/hour project-wide**; (7) per-user rate limits on data writes, not just auth. Triggers 1, 2 and 4 are the ones this population hits within a week of launching.

---

## Stage 5 — Pre-deploy hardening

**What the stage is for.** Everything here is verified against the **built artifact**, not the source. The `.env` grep is a hint; the artifact grep is the ground truth.

**Do**

- Delete `.map` files from the deploy artifact. `build.sourcemap: 'hidden'` only strips the comment — deleting is the real control. Upload to the error tracker first, then `find ./dist -name "*.map" -delete`. `sourcesContent` holds your verbatim original files and is discoverable with `site:example.com filetype:map`.
- Delete `/api/debug`, `/api/seed`, `/api/test-email`.
- Turn off GraphQL introspection and GraphiQL in production and set `allowBatchedHttpRequests: false` — batching puts 1,000 login attempts in one HTTP request, defeating request-rate limits. FastAPI: `docs_url=None, redoc_url=None, openapi_url=None`.
- Ship the header set: `Strict-Transport-Security: max-age=63072000; includeSubDomains` (add `preload` only once every subdomain can serve HTTPS forever — preload is effectively irreversible); `X-Content-Type-Options: nosniff`; `X-Frame-Options: DENY` / `frame-ancestors 'none'`; `Referrer-Policy: strict-origin-when-cross-origin`; `Permissions-Policy: geolocation=(), camera=(), microphone=()`; `Cache-Control: no-store` on authenticated responses; `poweredByHeader: false`.
- CSP: nonce + `'strict-dynamic'` + `object-src 'none'` + `base-uri 'none'`. Know the documented cost — nonces force dynamic rendering, disable static optimization and ISR, and are **incompatible with Partial Prerendering**. If that is unacceptable, use `experimental.sri` (hash-based, static-friendly) and record `unsafe-inline` as a *named known gap*, not a solved problem.
- CORS: an exact-string allowlist (a `Set`), never regex, never `endsWith`, never reflection. `origin: true, credentials: true` reflects any Origin, and PortSwigger's PoC exfiltrates the victim's authenticated response with `withCredentials=true`. Anchor any regex with `^…$` — `r"https://myapp.com"` matches `https://myapp.com.evil.com`.

**Never**

- Never run DAST against production or a host you do not own. Run it against **staging you own**, with seeded data and a restorable database.
- Do not read a bare `semgrep ci` exit code as a full gate. It exits 1 on blocking findings ([CLI reference](https://semgrep.dev/docs/cli-reference)), but rules your policy only monitors or comments on do not block, and it reports success after an internal error unless you pass `--no-suppress-errors` ([blocking findings and errors](https://semgrep.dev/docs/semgrep-ci/configuring-blocking-and-errors-in-ci)). It also needs a Semgrep account or an explicit `--config`. Locally, `semgrep scan --error` exits 1 on any finding.

### GATE 5 → 6

```bash
# GATE 5 -> 6   LOCAL: reads an artifact that is already built. Needs gitleaks. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# secrets behind a public prefix: names only, values are never printed
if [ -n "$(find . -maxdepth 1 -name '.env*' -print -quit)" ]; then
  names=$(grep -rhiE '^[[:space:]]*(export[[:space:]]+)?(NEXT_PUBLIC_|VITE_|PUBLIC_|REACT_APP_|EXPO_PUBLIC_)' .env* 2>/dev/null \
    | grep -iE 'secret|service_role|private|token|password|sk_|sk-|api_key' | cut -d= -f1)
  if [ -z "$names" ]; then P "no secret behind a public prefix"
  else F "SECRET-01: a real secret behind a public env prefix"; printf '%s\n' "$names" | sed 's/^/             /'; fi
else N "public env prefixes (no .env* file here: check the variable names on your host)"; fi

# THE artifact grep. This is the ground truth, not the .env grep.
absent "artifact grep clean" 'eyJ[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]+|sk-ant-[A-Za-z0-9_-]+|sk-(proj|svcacct|admin)-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|SG\.[A-Za-z0-9_-]{20,}|sb_secret_[A-Za-z0-9]+|service_role' .next/static dist build

if [ -d .next ] || [ -d dist ] || [ -d build ]; then
  [ -n "$(find .next dist build -name '*.map' -print -quit 2>/dev/null)" ] \
    && F "source maps still in the artifact" || P "no source maps in the artifact"
else N "source maps (no build artifact: build first)"; fi

leaks "gitleaks dir clean" dir .
```

```bash
# GATE 5 -> 6   OWNER-RUN: builds the project, downloads rules, queries OSV and probes staging. Needs npm, curl, docker, semgrep, osv-scanner; export SITE=https://staging.example.com
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

have npm && npm run build >/dev/null 2>&1 && P "build succeeds" || N "build (npm missing or the build failed; the artifact checks need a fresh build)"

for r in /api/debug /api/seed /api/test-email /graphql /docs /redoc /openapi.json; do
  refused "$r not exposed" "${SITE:-}$r"
done

if http "${SITE:-}/" && [ "$CODE" -lt 500 ]; then
  for h in strict-transport-security x-content-type-options x-frame-options referrer-policy permissions-policy content-security-policy; do
    printf '%s\n' "$HEADERS" | grep -qi "^$h:" && P "header $h" || F "header $h missing"
  done
  printf '%s\n' "$HEADERS" | grep -qi '^x-powered-by:' && F "x-powered-by present" || P "no x-powered-by"
else N "security headers and x-powered-by (no usable response from SITE)"; fi

# CORS must not reflect an arbitrary origin
if http "${SITE:-}/api/me" -H 'Origin: https://evil.example.net' && [ "$CODE" != 404 ] && [ "$CODE" -lt 500 ]; then
  printf '%s\n' "$HEADERS" | grep -i '^access-control-allow-origin:' | grep -q 'evil.example.net' \
    && F "CORS reflects arbitrary origin" || P "CORS does not reflect"
else N "CORS reflection (no usable response from SITE/api/me)"; fi

scan "semgrep clean" 1 semgrep scan --error --strict --metrics=off --config p/default
scan "osv-scanner clean (check reachability, not count)" 1 osv-scanner scan -r .

if docker info >/dev/null 2>&1 && http "${SITE:-}/"; then
  scan "zap baseline clean" "1 2" docker run -v "$(pwd)":/zap/wrk/:rw -t ghcr.io/zaproxy/zaproxy:2.17.0 \
    zap-baseline.py -t "$SITE" -J report.json
else N "zap baseline (needs a running docker and a reachable SITE)"; fi

# a map file must 404 even if one slipped into the deploy
if http "${SITE:-}/_next/static/chunks/main.js.map"; then
  case $CODE in 404) P "map 404s" ;; 5??) N "map file (server error $CODE)" ;; *) F "map reachable ($CODE)" ;; esac
else N "map file (no response)"; fi
```

**Lane C substitution.** Replace the header and debug-route lines with Django's own posture audit, which is the best free automated check in this whole skill:

```bash
python manage.py check --deploy   # owner-run (executes project code); expect zero W-series warnings
```

Confirm `SECRET_KEY` comes from `os.environ["SECRET_KEY"]` (bracket form, fail-closed), `ALLOWED_HOSTS` is explicit, `DEBUG` is False, and no ModelForm uses `fields = "__all__"` — Django's own docs say that pattern "has led to serious exploits on major websites (e.g. GitHub)". Flask/Werkzeug `debug=True` is unauthenticated RCE via the debug console, and the PIN is derivable offline from `uuid.getnode()` and `/etc/machine-id` given any file-read or SSRF primitive.

**Lane B note.** The artifact grep, the source-map deletion, the header set and the CORS check all run normally — a Lane B SPA still produces a `dist/`, still gets served with headers, and is *more* dependent on them because its entire codebase ships to the client. Only the `/api/*` debug-route sweep is inexpressible; substitute a sweep of your BaaS Edge Function endpoints if any exist, and otherwise drop those lines.

**False positive to expect.** The artifact grep's `eyJ` pattern matches the anon/publishable JWT, which is *supposed* to be there (`NOTVULN-01`). Decode before reporting: a payload with `"role":"anon"` is expected; `"role":"service_role"` is `BAAS-04`, critical, and an immediate incident. The same discipline applies to `AIza` — a Firebase web key is fine (`NOTVULN-02`), a Gemini Developer API key with the identical prefix is not.

---

## Stage 6 — The first public URL

**What the stage is for.** Everything that is public becomes public *now*, including things you did not intend to publish. The dominant failure is environment scope: `DATABASE_URL` added with all environments ticked is the default path in the dashboard, and it means the public, unauthenticated, half-finished preview build talks to the production database.

**Do**

- Scope every secret **per environment** before the first deploy.
- Enable Vercel Authentication with **Standard Protection** (available on all plans; protects previews, leaves the production domain public), or on Cloudflare Pages, Settings → General → Enable access policy. `X-Robots-Tag: noindex` is not a control — Vercel's own KB: "Anyone with the URL can still open it."
- Move to your own domain and certificate before onboarding real users. `*.lovable.app`, `*.replit.app`, `*.base44.app` and `*.netlify.app` are enumerable namespaces; Red Access scanned ~380,000 vibe-coded assets across those platforms and found ~5,000 leaking sensitive data, and you share reputation with whatever phishing is hosted next door.
- Publish SPF with `-all` and DMARC starting at `p=none` with `rua` reporting, escalating to `p=reject`.
- Publish `/.well-known/security.txt` per RFC 9116 with `Contact` and exactly one `Expires` (RFC 3339, under a year out). Expired files are the most common defect.
- Use the `__Host-` cookie prefix (Secure, Path=/, no Domain) so a subdomain takeover cannot receive your cookies.

**Never**

- Never set `"public": true` in `vercel.json` or run `vercel deploy --public`. That serves `/_src` (source code and build output) and `/_logs` (build logs) to anyone, and toggling protection back on does **not** retroactively protect existing deployments — "the only option is to delete these deployments."

### GATE 6 → 7

```bash
# GATE 6 -> 7   LOCAL: reads local files and local Git only. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

if [ -f vercel.json ]; then
  grep -q '"public"[[:space:]]*:[[:space:]]*true' vercel.json \
    && F 'vercel.json has "public": true — /_src and /_logs are world-readable' || P "no public:true in vercel.json"
else N "vercel.json public flag (no vercel.json here)"; fi

# [ATTEST] open a preview URL in a logged-out private window on a different network.
# Seeing the app instead of a login wall is a FAIL.
grep -q 'preview-protection-verified' security/attestations.yaml 2>/dev/null \
  && P "[ATTEST] previews gated" || F "[ATTEST] previews gated"
```

```bash
# GATE 6 -> 7   OWNER-RUN: live probes and a port scan of hosts you own. Needs curl, jq, dig, nmap, vercel CLI; export SITE DOMAIN IP
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# any 200 here is an INCIDENT, not a finding
for p in .env .env.local .env.production .env.backup .git/config .git/HEAD docker-compose.yml dump.sql _src _logs; do
  if http "${SITE:-}/$p"; then
    case $CODE in
      404|401|403) P "$p not served ($CODE)" ;;
      200) F "INCIDENT: $p served (200) — rotate every credential in it first" ;;
      *) N "$p (HTTP $CODE: check by hand)" ;;
    esac
  else N "$p (no response)"; fi
done

# every historical hostname in CT logs resolves to something you still own, or has had its record deleted
if ct_hosts "${DOMAIN:-}" && have dig; then
  for h in $HOSTS; do dns CNAME "$h" && [ -n "$ANSWER" ] && echo "  $h -> $ANSWER"; done
  N "CT-log CNAME inventory printed above: every target must be a resource you still own"
else N "CT-log CNAME inventory (needs DOMAIN, jq, dig and an answer from crt.sh)"; fi

# run from OUTSIDE the box
if have nmap && [ -n "${IP:-}" ] && nmap -Pn -p 22,80,443,3000,5432,6379,27017,9200,2375 "$IP"; then
  N "open ports printed above: read them"
else N "port scan (needs nmap and IP)"; fi

if out=$(vercel env ls 2>/dev/null) && [ -n "$out" ]; then
  printf '%s\n' "$out" | grep -iqE 'production.*preview.*development' \
    && F "an env var covers Production+Preview+Development" || P "env vars scoped per environment"
else N "env var scopes (vercel CLI missing, not logged in or project not linked)"; fi

if http "${SITE:-}/.well-known/security.txt"; then
  case $CODE in
    200) printf '%s\n' "$BODY" | grep -q '^Expires:' && P "security.txt has an Expires" || F "security.txt has no Expires" ;;
    404) F "security.txt missing" ;;
    *) N "security.txt (HTTP $CODE)" ;;
  esac
else N "security.txt (no response)"; fi

if http "${SITE:-}/" && printf '%s\n' "$HEADERS" | grep -qi '^set-cookie:'; then
  printf '%s\n' "$HEADERS" | grep -i '^set-cookie:' | grep -q '__Host-' && P "__Host- cookie prefix" || F "__Host- cookie prefix"
else N "__Host- cookie prefix (no response, or / sets no cookie: check the login response)"; fi

if [ -n "${DOMAIN:-}" ] && dns TXT "$DOMAIN"; then
  printf '%s' "$ANSWER" | grep -q 'v=spf1' && P "SPF published" || F "SPF published"
else N "SPF (needs DOMAIN, dig and a resolver answer)"; fi
if [ -n "${DOMAIN:-}" ] && dns TXT "_dmarc.$DOMAIN"; then
  printf '%s' "$ANSWER" | grep -q 'v=DMARC1' && P "DMARC published" || F "DMARC published"
else N "DMARC (needs DOMAIN, dig and a resolver answer)"; fi
```

The owner can also run the wider read-only-style sweep in [`scripts/probe-live.sh`](../scripts/probe-live.sh): `bash probe-live.sh --i-own-this "$SITE"`. It sends real requests and one logged auth-bypass probe, and stops if the site does not answer.

**Why the dotfile sweep is an incident tier of its own.** Unit 42 documented a crew that scanned "more than 230 million unique targets," hit 110,000 domains, harvested 90,000+ env var sets including 7,000 cloud access keys, then exfiltrated *and deleted* S3 objects. A 200 on `.env` means the credentials are already collected. Rotate before you investigate.

**Subdomain takeover.** `can-i-take-over-xyz` catalogues the fingerprints to look for on the CNAME targets printed above — "No such app", "The specified bucket does not exist". A dangling CNAME is a claimable attack surface, and the `__Host-` prefix is the reason a takeover cannot then collect your session cookies.

**Lane B note.** All of it runs. Lane B commonly *is* a static host plus a BaaS, so the dotfile sweep and the CT-log inventory are the highest-value lines here. The `vercel env ls` line has no analogue if you deploy from a drag-and-drop host — substitute a screen attestation that no BaaS secret key was ever pasted into the frontend build config.

**False positive to expect.** `NOTVULN-13`: a public GitHub repo, a discoverable subdomain, an exposed project ID and a present `security.txt` are **not** vulnerabilities. Certificate Transparency makes every hostname public by design. The finding in that neighbourhood is a *dangling* record, or a `security.txt` whose `Expires` has passed, or a repo that ever contained a secret (`SECRET-05`).

---

## Stage 7 — First real users

**What the stage is for.** Now one user can hurt another, and strangers can hurt your bill.

**Do**

- **Dual-key rate limiting on shared state**: per-IP (10/60s) **and** per-account (5/15min) via `@upstash/ratelimit` on Redis, plus a WAF rule on `^/api/auth/(register|signup|login|signin)$`. Per-IP alone fails against credential-stuffing kits, which distribute requests across large numbers of unique IPs. In-memory counters do not limit anything on serverless — the real limit becomes limit × concurrency, and Vercel counts rate limits *per region*.
- **Ship every new rule in Log / DRY_RUN first**, read what it would have blocked, then flip to enforce. Same discipline for a new authorization check: run it report-only (evaluate, log `authz_would_deny`, allow) for a day before enforcing.
- **Four alerts, and only four**, or you will mute them: a spend threshold with an *automatic action* on every billed provider; auth-failure rate from structured log lines; a 429/5xx spike from firewall observability; an uptime check that touches the database.
- **Spend caps must have actions.** Vercel Spend Management does not stop usage unless you separately enable project pausing, checks only every few minutes, and pausing is not instantaneous. AWS has no true hard cap — configure Budgets **Actions** (a Deny IAM policy or SCP), not just alerts. Supabase's Spend Cap excludes Compute, PITR and IPv4.
- **Turn on every account-security notification.** All seven Supabase `GOTRUE_MAILER_NOTIFICATIONS_*_ENABLED` settings default to **false** — password changed, email changed, phone changed, identity linked/unlinked, MFA factor enrolled/unenrolled. The templates exist and ship default bodies; they are simply not sent. That default is why the entire account-lifecycle attack class goes undetected.
- **Own your logs.** Vercel Hobby retains runtime logs for **one hour** (Pro 1 day; Observability Plus 30 days), and log drains are Pro/Enterprise only — a Hobby project cannot configure one at all. A weekend IDOR discovered on Tuesday has zero forensic evidence. Write an append-only `security_events` table (`revoke update, delete from` the app role) with 90-day minimum retention, logging the OWASP must-log set: auth successes and failures, authorization failures, session failures, admin access, sensitive data access, and file uploads. Never log session identifiers, access tokens, passwords, connection strings or keys.

**Never**

- Never send a stack trace or `err.message` to the client. Return a generic message plus a random ref id; log the detail server-side.
- Never leave an unauthenticated email or SMS trigger. One unauthenticated POST per send lets an attacker bomb a victim's inbox and push your domain past Gmail's spam thresholds. Enable Twilio's SMS Fraud Guard and disable every country you do not send to under Geo Permissions.
- Never pass `?limit` straight into `take:`. Clamp to a `MAX_PAGE` and switch to cursor pagination — an unthrottled list API is a bulk-export API.
- Never run a public "try to hack this" challenge on the same account as your product. Separate account/team on every provider, separate registrable domain, synthetic data only, hard caps with automatic actions, a rehearsed sub-60-second kill switch, and published rules of engagement putting DoS and provider-targeted testing out of scope.

### GATE 7 → 8

```bash
# GATE 7 -> 8   LOCAL: reads local files and local Git only. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# per-instance counters are not limits on serverless
if [ -n "$(find . -name node_modules -prune -o -name '*.ts' -print 2>/dev/null | head -n1)" ]; then
  absent "limiter uses shared state (a hit means in-memory: limit x concurrency)" 'express-rate-limit|new Map\(\)|storage:[[:space:]]*.memory.' .
else N "in-memory rate limiter (no .ts files)"; fi

# [ATTEST] the provider-side facts
for a in spend-cap-with-automatic-action supabase-mailer-notifications-all-enabled \
         security-events-table-append-only log-export-offprovider; do
  grep -q "^$a:" security/attestations.yaml 2>/dev/null && P "[ATTEST] $a" || F "[ATTEST] $a"
done
```

```bash
# GATE 7 -> 8   OWNER-RUN: floods and writes, STAGING only. Needs curl (websocat if you have sockets); export SITE
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# user enumeration: identical status, body AND timing for existing vs non-existing accounts
# (runs before the rate-limit test, which would answer both with 429)
seen=()
for e in "known@example.com" "definitely-not-a-user@example.com"; do
  if http "${SITE:-}/api/auth/login" -X POST -H 'Content-Type: application/json' -d "{\"email\":\"$e\",\"password\":\"wrong\"}" \
     && [ "$CODE" != 404 ] && [ "$CODE" != 429 ] && [ "$CODE" -lt 500 ]; then
    printf '  %s HTTP %s, %s bytes, %ss\n' "$e" "$CODE" "${#BODY}" "$TIME"; seen+=("$CODE:${#BODY}")
  fi
done
if [ "${#seen[@]}" != 2 ]; then N "user enumeration (no usable response from SITE/api/auth/login)"
elif [ "${seen[0]}" != "${seen[1]}" ]; then F "user enumeration: status or body size differs"
else N "user enumeration: status and size match; compare the two timings above by hand"; fi

# WRITES: rate limiting actually engages under concurrency
if writes "rate limiting"; then
  codes=$(seq 1 30 | xargs -P 30 -I{} curl -s -m 30 -o /dev/null -w '%{http_code}\n' \
    -X POST "${SITE:-}/api/auth/login" -H 'Content-Type: application/json' -d '{"email":"a@b.c","password":"x"}' 2>/dev/null)
  if printf '%s\n' "$codes" | grep -qx 429; then P "429s observed under 30-way concurrency"
  elif [ -z "$codes" ] || printf '%s\n' "$codes" | grep -qxE '000|404|5..'; then N "rate limiting (no usable responses)"
  else F "no 429 — limiter absent or per-instance"; fi
fi

# WRITES: credit / quota race, the read-check-write shape fails here
if writes "credit race" && have curl; then
  seq 1 50 | xargs -P 50 -I{} curl -s -m 30 -o /dev/null -w '%{http_code}\n' -X POST "${SITE:-}/api/spend-one-credit" \
    | sort | uniq -c
  N "race counts printed above: exactly one 2xx per available credit, or the update is not atomic"
fi

# WRITES: unauthenticated send triggers (an open one really sends)
if writes "unauthenticated send triggers"; then
  for r in /api/email /api/send /api/sms /api/invite /api/contact; do
    if http "${SITE:-}$r" -X POST -H 'Content-Type: application/json' -d '{}'; then
      case $CODE in
        401|403|404) P "$r requires auth ($CODE)" ;;
        429|5??) N "$r (HTTP $CODE)" ;;
        *) F "$r accepts unauthenticated POST ($CODE)" ;;
      esac
    else N "$r (no response)"; fi
  done
fi

# pagination clamp
if http "${SITE:-}/api/items?limit=100000" && [ "$CODE" = 200 ]; then
  n=$(printf '%s' "$BODY" | grep -o '"id"' | wc -l | tr -d ' ')
  if [ "$n" = 0 ]; then N "pagination clamp (no rows returned: seed data first)"
  elif [ "$n" -le 100 ]; then P "limit clamped ($n rows)"
  else F "limit unclamped ($n rows) — this is a bulk-export API"; fi
else N "pagination clamp (SITE/api/items did not return 200)"; fi

# realtime revocation, if you have sockets: hold the socket, log out, see if events still arrive
# websocat "wss://$SITE/socket" &   then POST /api/auth/logout   then watch the socket
```

**The socket test matters because nothing that revokes an HTTP session touches an open socket** unless you built `killSession(sessionId)`. Socket.IO middleware "runs only once per connection."

**Lane B note.**

| Gate 7 line | Lane B status | What replaces it |
|---|---|---|
| `@upstash/ratelimit` / shared-state limiter | **Impossible** for data traffic | Platform auth rate limits (fixed, not tunable), Firebase App Check, a DB counter table plus a `BEFORE INSERT` trigger, and spend caps |
| Turnstile / hCaptcha `siteverify` | **Impossible** for your own writes | Supabase Auth CAPTCHA, which covers auth endpoints only |
| Unauthenticated send-trigger sweep | Partly inexpressible | The Supabase built-in email provider is capped at **2 emails/hour project-wide**, which is a hard ceiling but also trigger #6 for leaving the lane |
| Server-side stack-trace suppression | **Inexpressible** — errors surface in the client | Do not put anything in a DB error message you would not publish; the PostgREST error body is the client's |

The rate-limit line above still runs against a BaaS endpoint and still tells you something true: if you get no 429s, you have no limit. Report it as a lane constraint (`BAAS-10` neighbourhood) rather than as a fixable defect, and pair it with the escalation trigger list from Stage 4.

**False positive to expect.** A CORS error in the console is `NOTVULN-11` — the browser doing its job, and CORS is not an authorization mechanism at all since `curl` ignores it. The real findings are origin *reflection* with credentials, substring matching, and a whitelisted `null`.

---

## Stage 8 — Money

**What the stage is for.** Deciding whether someone can get the product for free. Every control here reduces to one sentence: **entitlement comes only from a signature-verified webhook.**

**Do**

- Read the **raw** body and call `stripe.webhooks.constructEvent(raw, sig, whsec)` before touching the DB; return 400 on failure; keep the default 5-minute tolerance ("Don't use a tolerance value of 0"). In Express, mount `express.raw({type:'application/json'})` on the webhook route **before** `app.use(express.json())`; in the Next.js App Router use `await req.text()`. A parsed-and-re-serialized body is the top cause of the "verification kept failing so I removed it" cascade.

```ts
// app/api/webhooks/stripe/route.ts
import Stripe from 'stripe';
const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);

export async function POST(req: Request) {
  const raw = await req.text();                        // RAW, never req.json()
  const sig = req.headers.get('stripe-signature')!;
  let event: Stripe.Event;
  try {
    event = stripe.webhooks.constructEvent(raw, sig, process.env.STRIPE_WEBHOOK_SECRET!);
  } catch {
    return new Response('bad signature', { status: 400 });
  }
  await db.transaction(async (tx) => {
    // idempotency and the grant in ONE transaction
    const ins = await tx.insert(processedWebhookEvents)
      .values({ id: event.id }).onConflictDoNothing().returning();
    if (ins.length === 0) return;                       // already processed, skip
    await grantFromEvent(tx, event);                    // re-resolve plan from the purchased price.id
  });
  return new Response('ok', { status: 200 });
}
```

- The client sends only an **opaque plan key**. The server resolves it against a hardcoded catalog to a Stripe Price ID and passes `line_items[{price}]` — never `price_data`. Treat `metadata` as a key into the catalog, never as a value, and re-resolve it in the webhook against the purchased `price.id`.
- **Idempotency**: `INSERT event.id` into a `processed_webhook_events` table with a primary key, inside the same transaction as the grant; a unique violation means skip. Stripe retries for up to 3 days, allows manual Resend for 15 days, and can emit two distinct Event objects for one change.
- **Store Stripe's `status` verbatim plus `current_period_end`, not a boolean.** Handle `customer.subscription.created/updated/deleted/paused/resumed`, `invoice.paid`, `invoice.payment_failed`, `charge.refunded`, `charge.dispute.*`. Stripe gives no ordering guarantee, so guard writes with `AND updated_from_event_created <= event.created`.
- One `requireEntitlement(feature)` helper reading the entitlement row from your DB — status active, `current_period_end` in the future, feature in list — as the first line of every gated handler. Audit with `grep -L requireEntitlement` across all gated route files.
- Money as integers or `NUMERIC`, never float. `zod .int().positive().max()` on every amount. `CHECK (credits >= 0)`. Reject self-transfer.

**Never**

- **Never grant on the success redirect.** Stripe: "You can't rely on triggering fulfillment only from your checkout landing page." The success page may call the *same* idempotent `fulfillCheckout(sessionId)` the webhook calls — that function retrieves the session server-side and checks `payment_status !== 'unpaid'` — but the webhook remains mandatory.
- **Never let the client write entitlement columns.** `supabase.from('profiles').update({is_pro:true, credits:999999})` from the browser console works whenever RLS is off or the UPDATE policy has no `WITH CHECK` pinning those columns. Use the `entitlements` table from Stage 3, with a SELECT-only owner policy and `REVOKE INSERT/UPDATE/DELETE from anon, authenticated`; only the service-role webhook writes it.
- Never take card details on your own page unless you have decided to. Stripe-hosted fields = SAQ A ("card information never touches your servers"); your own form with Stripe.js = SAQ A-EP; raw PAN to the API = SAQ D, which Stripe warns can mean "more than 300 security controls."

### GATE 8 → 9

```bash
# GATE 8 -> 9   LOCAL: reads local files and local Git only. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# code-level invariants
present "signature verification present" 'constructEvent' app api
absent "webhook reads the raw body (a hit parses JSON before verifying)" 'req\.json\(\)' app/api/webhooks
absent "prices resolved server-side from a catalog (a hit accepts client-priced line items)" 'price_data' app api
present "idempotency table used" 'processed_webhook_events|onConflictDoNothing' app api
if [ -d app ]; then
  hits=$(grep -rlE 'checkout/success|/success' app | while IFS= read -r f; do grep -lE 'grant|is_pro|credits' "$f"; done)
  if [ -z "$hits" ]; then P "no grant on the success redirect"
  else F "entitlement granted on the success redirect"; printf '%s\n' "$hits" | sed 's/^/             in /'; fi
else N "grant on the success redirect (no app/ directory)"; fi

# secrets: file names only
absent "no live Stripe secrets in the repo" 'whsec_|sk_live_|rk_live_' .
```

```bash
# GATE 8 -> 9   OWNER-RUN: sends forged and replayed events and cancels a TEST subscription. Needs curl, stripe CLI (test mode), psql
# export SITE DB_URL COOKIE_A
# export TEST_USER=<uuid of a test account>  EVT=<evt_id of a genuine past event>  SUB=<sub_id to cancel>
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

db(){ psql "$DB_URL" -Atc "$1" 2>/dev/null; }
state="select status||':'||credits from entitlements where user_id='${TEST_USER:-}'"
grants="select count(*) from entitlement_grants where user_id='${TEST_USER:-}'"

# 1. WRITES if the check fails: forge an event — expect 400, and NO entitlement change
if writes "forged webhook"; then
  if before=$(db "$state") && [ -n "$before" ] \
     && http "${SITE:-}/api/webhooks/stripe" -X POST -H 'Content-Type: application/json' \
          -d '{"type":"checkout.session.completed","data":{"object":{"metadata":{"userId":"me","plan":"pro"}}}}'; then
    case $CODE in
      400) P "forged webhook rejected (400)" ;;
      404|5??) N "forged webhook (HTTP $CODE)" ;;
      *) F "forged webhook returned $CODE — expected 400" ;;
    esac
    if after=$(db "$state") && [ -n "$after" ]; then
      [ "$before" = "$after" ] && P "no entitlement change from the forgery" || F "FORGED EVENT GRANTED ENTITLEMENT: $before -> $after"
    else N "entitlement after the forgery (psql failed)"; fi
  else N "forged webhook (needs psql, an entitlement row for TEST_USER and a response from SITE)"; fi
fi

# 2. WRITES: replay a GENUINE event twice — expect exactly one grant
if writes "webhook replay"; then
  if g0=$(db "$grants") && [ -n "$g0" ] && have stripe \
     && r1=$(stripe events resend "${EVT:-}" 2>&1) && sleep 5 \
     && r2=$(stripe events resend "${EVT:-}" 2>&1) && sleep 5 \
     && case "$r1$r2" in *'"error"'*) false ;; esac && g1=$(db "$grants"); then
    case $((g1 - g0)) in
      1) P "replay granted exactly once" ;;
      0) N "webhook replay (no new grant: use an event that has not been processed)" ;;
      *) F "replay granted $((g1 - g0)) times — idempotency broken" ;;
    esac
  else N "webhook replay (needs psql, the stripe CLI and a resendable EVT)"; fi
fi

# 3. WRITES: cancel then refund a test subscription and confirm access is revoked both times
if writes "access after cancel"; then
  if have stripe && stripe subscriptions cancel "${SUB:-}" && sleep 5 \
     && http "${SITE:-}/api/pro-feature" -H "Cookie: ${COOKIE_A:-}"; then
    case $CODE in
      401|402|403) P "gated route refused after cancel ($CODE)" ;;
      200) F "gated route still served after cancel" ;;
      *) N "access after cancel (HTTP $CODE)" ;;
    esac
  else N "access after cancel (needs the stripe CLI, SUB and a response from SITE)"; fi
fi
```

Plus one browser check that no command can replace: with DevTools open through a full checkout, **no request to your own origin ever contains card digits**. If one does, you are in SAQ A-EP or SAQ D and the PCI decision was made accidentally.

**Lane B note — Gate 8 is the hard stop.** A browser cannot receive an inbound POST, so **Stripe webhook signature verification is impossible in Lane B**. There is no workaround, no client-side substitute, and no configuration that makes it safe. The gate outcome for a Lane B project taking money is not "fix these lines" — it is: *add one Edge Function or Worker for the webhook, at which point you are no longer client-only.* Trigger #2 from the Stage 4 list (`grep -rn 'whsec_' .`) fires the moment payments appear.

The only Gate 8 lines a Lane B project can run before that migration are the repo secret scan and the entitlement-column check — and the entitlement-column check is the one that saves it, because `supabase.from('profiles').update({is_pro:true})` from the browser console is exactly how a Lane B app gets its product taken for free:

```bash
# OWNER-RUN, WRITES: uses your own staging account.
# export MY_ID=<your own user uuid>  MY_JWT=<your own session access token>
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"
if writes "client cannot write entitlement columns"; then
  if http "${URL:-}/rest/v1/profiles?id=eq.${MY_ID:-}" -X PATCH -H "apikey: ${ANON:-}" \
       -H "Authorization: Bearer ${MY_JWT:-}" -H 'Prefer: return=representation' \
       -H 'Content-Type: application/json' -d '{"is_pro":true,"credits":999999}'; then
    case $CODE:$BODY in
      2??:*'"is_pro":true'*|2??:*'"credits":999999'*) F "client wrote entitlement columns ($CODE)" ;;
      401:*'"42501"'*|403:*'"42501"'*) P "client cannot write entitlement columns ($CODE)" ;;
      200:\[\{*) P "update accepted but entitlement columns unchanged" ;;
      *) N "entitlement write (HTTP $CODE: check URL, token and MY_ID)" ;;
    esac
  else N "entitlement write (no response)"; fi
fi
```

**False positive to expect.** `pk_test_` and `pk_live_` in the bundle are `NOTVULN-03` — Stripe's own table marks publishable keys "Safe to expose: Yes… you can put in front-end code." The control that must exist is that all authorization and every amount and price is decided server-side. `sk_`, `rk_` and `sk_org_` are the opposite: "Only publishable keys are safe to expose outside your application's backend."

---

## Stage 9 — Steady state: the continuous gate

**What the stage is for.** An app that was correct on launch day becomes incorrect on its own. Every framework CVE is a clock event — a day on which a working, unmodified app became exploitable. The failure mode for this audience is not refusing to patch; it is that the loop was **never installed**. Gate 9 is different from every other gate in this file: it is not an exit gate, it is an **invariant**. It must be true at any moment you check it, forever.

**The cadence, sized so it actually happens**

| When | Budget | What |
|---|---|---|
| **Immediate** | 1–4 h | A CVE in your stack that is network-reachable pre-auth, **or** in the CISA KEV feed, **or** has a public PoC. Also any "your package was compromised" notice, any secret-scanning alert, any anomalous spend alert. |
| **Weekly** (Mon) | 20 min | Merge the one grouped patch/minor PR after CI is green. Skim one digest. Glance at the four alerts and last week's auth-failure count. |
| **Monthly** | 1 h | Major-version PRs, one at a time. Run `osv-scanner scan -r .` and `gitleaks dir .` and **read the output**, not the exit code. Check provider audit logs for logins you do not recognise. Confirm the backup ran. |
| **Quarterly** | 4 h | **Restore a backup into a scratch database and query it**; record elapsed time as your RTO. Rotate credentials. Re-run the re-audit checklist. Delete unused deployments, keys, OAuth apps, subdomains. Check your `security.txt` expiry. |

**Do**

- **Four feeds, no more.** Dependabot alerts; the CISA KEV JSON feed via a weekly `kev-watch.sh` that curls it, filters `.vulnerabilities` by `dateAdded` within 14 days and greps for your stack's vendor/product names (a KEV hit is the IMMEDIATE tier, not the weekly one); the `nodejs-sec` Google Group plus nodejs.org's vulnerability blog; and your framework's release channel. Route everything to one Discord/Slack channel.
- **Prepare the cooldown escape hatch before you need it.** When `npm audit fix` is blocked by the release-age filter, "npm retains the vulnerable version and exits with a non-zero code"; pnpm's `minimumReleaseAgeStrict` fails the install outright. Under a real 9.8 RCE the panic response is deleting the cooldown permanently. Instead, exclude by **exact version** — `minimumReleaseAgeExclude: ['next@16.2.11']`, or a one-off `npm install pkg@ver --min-release-age=0 --ignore-scripts`. Rehearse the failure once. Dependabot's default 3-day cooldown does **not** apply to security updates.
- **Rotation with overlap windows.** Accept an ordered comma-separated list of secrets and try each, because models write `process.env.STRIPE_WEBHOOK_SECRET` as a singular value. Stripe rolls with delayed expiry "for up to 24 hours… multiple secrets are active… one signature per secret." Supabase signing keys move standby → current → previously used → revoked with **no forced sign-out**, and you must "wait at least 1 hour and 15 minutes before revoking" at a 1-hour token expiry (JWKS is edge-cached 10 minutes). Legacy Supabase JWT-secret rotation is the opposite: "Currently active users get immediately signed out." **Rotation without revocation is not rotation.** Never rotate user passwords on a schedule.
- **Backups that survive you.** Encrypt with `age` (public key only in CI), push to a **separate cloud account** with a PutObject-only identity, enable S3 Versioning plus Object Lock in compliance mode (undeletable "by any user, including the root user"). Supabase retention: Pro 7d / Team 14d / Enterprise up to 30d; PITR WAL every 2 minutes; Free-plan backups are not downloadable at all.

**Never**

- Never auto-merge with no cooldown, and never auto-merge majors.
- Never use `pull_request_target` in a dependency-PR workflow. Writing it that way — the model's standard fix for "the workflow can't see my secrets" — dismantles GitHub's boundary that "Your secrets are available in Dependabot secrets rather than as GitHub Actions secrets" and reproduces the Nx s1ngularity primitive. Use `on: pull_request`, `permissions: contents: read`, `npm ci --ignore-scripts` with an explicit `npm rebuild`, and no production `DATABASE_URL` in tests.

### GATE 9 (continuous — must be true at any moment)

```bash
# GATE 9   LOCAL: reads Git history and local files. Run it on any day, at any time. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# the lockfile has moved since launch day
if [ "$(git rev-parse --is-shallow-repository 2>/dev/null)" = false ] \
   && first=$(git log --reverse --format=%at 2>/dev/null) && [ -n "$first" ]; then
  first=$(printf '%s\n' "$first" | head -n1)
  lock=$(git log -1 --format=%at -- package-lock.json pnpm-lock.yaml yarn.lock)
  [ -n "$lock" ] && [ "$lock" -gt "$first" ] && P "lockfile updated since first commit" \
    || F "lockfile never updated since launch — the maintenance clock was never installed"
  # and within the last 60 days
  [ -n "$lock" ] && [ $(( ($(date +%s) - lock) / 86400 )) -le 60 ] && P "lockfile updated in the last 60 days" \
    || F "lockfile untouched for more than 60 days, or none committed"
else N "lockfile age (not a Git repository with full history)"; fi

{ [ -f .github/dependabot.yml ] || [ -f renovate.json ]; } && P "update automation exists" || F "no update automation"
grep -rqs 'minimumReleaseAge\|min-release-age\|cooldown' .npmrc pnpm-workspace.yaml .github/dependabot.yml \
  && P "release-age cooldown configured" || F "no cooldown — a 2.5-hour compromise window reaches you"

# the refactor tripwire: authz lines deleted in the working diff
if diff=$(git diff --no-ext-diff --no-textconv --unified=0 2>/dev/null); then
  n=$(printf '%s\n' "$diff" | grep -vE '^---' | grep -cE '^-.*(auth|session|user_id|owner|role|can[A-Z])')
  [ "$n" = 0 ] && P "no authz lines deleted" || F "$n authorization lines deleted in this diff — re-audit before merge"
  files=$(git diff --name-only | grep -c .)
  [ "$files" -le 30 ] && P "diff is $files files" \
    || N "diff touches $files files — treat as a refactor and re-audit"
else N "working diff tripwire (git failed)"; fi

# [ATTEST] quarterly and monthly facts, with dates
for a in restore-drill-completed audit-logs-exported-offprovider credentials-rotated; do
  d=$(grep -A1 "^${a}:" security/attestations.yaml 2>/dev/null | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}')
  age=$([ -n "$d" ] && echo $(( ($(date +%s) - $(date -j -f %Y-%m-%d "$d" +%s 2>/dev/null || date -d "$d" +%s)) / 86400 )))
  case "$a" in
    restore-drill-completed)          lim=92;;
    audit-logs-exported-offprovider)  lim=31;;
    credentials-rotated)              lim=92;;
  esac
  [ -n "$d" ] && [ "$age" -le "$lim" ] && P "[ATTEST] $a ($d, ${age}d)" || F "[ATTEST] $a stale or missing"
done
```

```bash
# GATE 9   OWNER-RUN: read-only queries to GitHub, your site and CISA. Needs gh, curl, jq; export SITE
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# read the alerts nobody notified you about
if gh_get '/repos/:owner/:repo/dependabot/alerts?state=auto_dismissed' --paginate --jq '.[].number'; then
  n=$(printf '%s' "$OUT" | grep -c .)
  [ "$n" = 0 ] && P "no silently auto-dismissed alerts" || F "$n auto-dismissed alerts unread"
else N "auto-dismissed alerts (gh missing or could not read them)"; fi

# security.txt still valid
if http "${SITE:-}/.well-known/security.txt" && { [ "$CODE" = 200 ] || [ "$CODE" = 404 ]; }; then
  exp=$(printf '%s\n' "$BODY" | grep -i '^Expires:' | cut -d' ' -f2 | tr -d '\r')
  [ "$CODE" = 200 ] && [ -n "$exp" ] && [ "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \< "$exp" ] \
    && P "security.txt Expires is in the future ($exp)" || F "security.txt expired or missing"
else N "security.txt (no usable response from SITE)"; fi

# KEV watch: anything added in the last 14 days that names your stack
since=$(date -u -v-14d +%Y-%m-%d 2>/dev/null || date -u -d '14 days ago' +%Y-%m-%d)
if have jq && http https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json && [ "$CODE" = 200 ] \
   && kev=$(printf '%s' "$BODY" | jq -r --arg d "$since" \
        '.vulnerabilities[] | select(.dateAdded >= $d) | "\(.cveID) \(.vendorProject) \(.product)"'); then
  printf '%s\n' "$kev" | grep -iE 'next\.?js|vercel|node|react|postgres|supabase|firebase|django|fastapi|flask|stripe' \
    && F "KEV entry naming your stack in the last 14 days — this is the IMMEDIATE tier" \
    || P "no fresh KEV entry naming your stack"
else N "KEV watch (needs jq and the CISA feed)"; fi
```

**The restore drill is the only line here that cannot be faked.** "A backup exists" is not the claim; "I restored it into a scratch database and queried it, and it took N minutes" is. N is your RTO. The two failure modes are never-restored (silent zero-byte dumps, missing schemas, plan-tier restore gates) and sharing a blast radius with production — the Unit 42 crew exfiltrated *and deleted* the S3 objects.

**The seven re-audit triggers** that invalidate your last review: a change to auth; a change to payments; adding file upload; adding an AI feature; **a large AI-driven refactor**; a dependency compromise in the news; and a fixed quarterly interval. Wire the refactor one as the `git diff` tripwire above, plus a CI gate that fails the PR when auth/payments/upload/AI/policy paths change without `SECURITY-AUDIT.md` being touched. *(**REPORTED**, not CONFIRMED: the mechanism is sound and the individual triggers are each sourced, but this specific seven-item taxonomy is the dossier researcher's construction, not a cited standard. Present it as a working checklist, not as an industry rule.)*

**Log-retention arithmetic worth stating to the user.** GitHub's personal security log keeps 90 days, the org audit log 180, and Supabase platform audit logs are Team/Enterprise only. Vercel Hobby keeps runtime logs for one hour. If you have not exported off-provider within those windows, the evidence for an incident you have not yet noticed is already gone — which is why the export attestation has a 31-day limit.

**Lane B note.** Every Gate 9 line runs. Two additions specific to Lane B: the BaaS platform is now also your database vendor, so the restore drill must cover *their* export path (Free-plan Supabase backups are not downloadable at all — that is a FAIL on the restore-drill line, not a warning), and the Gate 3 external curl block should be re-run as part of the monthly slot, because a new table added by a prompt arrives with RLS off by default.

**False positive to expect.** `osv-scanner` and `npm audit` will both produce a count that looks alarming and mostly is not (`NOTVULN-12`). Report **reachability**, not count. The monthly instruction is to read the output, not the exit code, precisely because the exit code cannot tell the difference between `brace-expansion` CVE-2025-5889 (CVSS 1.3 LOW) and `path-to-regexp` CVE-2026-4867 (CVSS 7.5, all versions before 0.1.13, reachable from any request to a matching route).

---

## Stage 10 — Decommissioning

**What the stage is for.** Shutting down in the wrong order **creates** an attack surface. Deleting the platform resource before the DNS record opens a claimable window instantly. An abandoned app whose DNS still resolves is a live attack surface, not a finished project — treat "no commits in over 6 months, DNS still resolving" as a Stage 10 candidate rather than as "done."

**The order, and it is not negotiable**

1. **DNS records first.** Enumerate every historical host via crt.sh, then delete the records — *before* deleting the resources they point at.
2. **Platform resources** second.
3. **Export, then delete, the data.** GDPR Art. 17(2) requires telling processors to delete too.
4. **Revoke** — not regenerate — API keys, webhook endpoints, OAuth apps, deploy keys. Revoke credentials **before** starting any soft-delete clock; GCP soft-deleted projects persist 30 days.
5. **MX/SPF/DKIM/DMARC last.**

**Never** let the domain lapse silently: it enters a 30-day Redemption Grace Period and then releases to anyone, who then receives your reset emails.

### GATE 10 (final)

```bash
# GATE 10   LOCAL: reads local files and local Git only. Run from the repo root.
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

# ordering check: DNS must already be gone before you touch platform resources
grep -q 'dns-records-deleted' security/attestations.yaml 2>/dev/null \
  && P "[ATTEST] DNS deleted first" || F "[ATTEST] DNS deleted first — do NOT delete resources yet"

# Provider-side screen checks, each recorded as an attestation:
for a in zero-active-api-keys zero-webhook-endpoints zero-authorized-oauth-apps \
         zero-deploy-keys zero-running-projects data-exported processors-instructed-to-delete \
         domain-renewal-or-deliberate-release mx-spf-dkim-dmarc-removed-last; do
  grep -q "^$a:" security/attestations.yaml 2>/dev/null && P "[ATTEST] $a" || F "[ATTEST] $a"
done
```

```bash
# GATE 10   OWNER-RUN: live DNS and HTTP checks of your old hosts. Needs curl, jq, dig; export DOMAIN
. "${GATE_LIB:?point GATE_LIB at security-audit/scripts/gate-lib.sh}"

if ct_hosts "${DOMAIN:-}"; then
  for h in $HOSTS; do
    if dns A "$h"; then [ -z "$ANSWER" ] && P "no resolution: $h" || F "still resolves: $h"
    else N "resolution of $h (dig missing or no resolver answer)"; fi
    # crt.sh just answered, so the network is up: a refused or unresolved host really is gone
    c=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "https://$h/" 2>/dev/null); rc=$?
    case $c:$rc in
      000:6|000:7|000:28) P "no response: $h" ;;
      000:*) N "HTTP check of $h (curl exit $rc)" ;;
      *) F "still serving: $h ($c)" ;;
    esac
  done
else N "old-host DNS and HTTP checks (needs DOMAIN, curl, jq and an answer from crt.sh)"; fi
```

The final artifact is a **dated note recording what data existed, that it was exported, and that processors were instructed to delete.** That note is the only thing that survives the shutdown, and it is what answers a subject-access or regulator question a year later.

**Revoke, do not regenerate.** Regenerating a key issues a new one; it does not always invalidate sessions or tokens minted with the old one. Revocation is the operation that ends the old credential's authority, and it must happen before any soft-delete clock starts, because a soft-deleted project's credentials can remain live inside the grace window.

**Lane B note.** Gate 10 is lane-independent, with one addition: in Lane B the BaaS project *is* the application, so "zero running projects" includes the Supabase/Firebase project itself, and the data export step is the only copy you will ever have. Export before you delete the project, not after — and remember Free-plan Supabase backups are not downloadable, so the export must be a manual `pg_dump` while the project is still alive.

---

## Running gates as a set

The skill should run exactly one gate — the one for the stage the audit placed the project in — and report per-line. Two rules keep the output trustworthy:

1. **Never report an inexpressible line as a failure.** In Lane B, the Gate 4 route-handler sweep, the `AUTH_SECRET` fail-open leg, the shared-state rate limiter and the entire Gate 8 signature-verification block are *architecturally impossible*, not neglected. Print them under a separate heading — "cannot run in this architecture; here is what stands in" — and attach the escalation trigger list. Emitting them as FAIL trains the user to ignore the whole report.
2. **Never report a `NOTVULN-*` item as a finding.** Flag the missing control, not the visible key. If the anon key is in the bundle, the question the gate answers is what the anon curl returned, and only that.

A project may be cleared to the next stage when its gate prints zero `FAIL` lines, every `NOT CHECKED` line has been re-run, closed by a person with the result recorded, or listed as impossible in this lane with its substitute, and every `[ATTEST]` line is within its freshness limit. Gate 9 is not a clearance — it is re-run at every subsequent audit regardless of stage, and a FAIL there sends a live project back into the fix plan no matter how many gates it passed on the way up.

