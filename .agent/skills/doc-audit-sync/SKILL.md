---
name: doc-audit-sync
description: Systematic, token-optimized procedure for auditing, synchronizing, and bootstrapping multi-file documentation suites, ADRs, specs, and AI context files. Use when updating existing docs or generating missing README, CHANGELOG, ARCHITECTURE, DATA_MODEL, SECURITY, or AI context files after codebase changes.
---

# Documentation Audit & Synchronization Skill

## When to Use
Use this skill whenever:
- A major feature, architectural change, or refactor is completed.
- Codebase changes have occurred since documentation was last updated.
- Deprecated routes, APIs, or credentials (e.g. admin routes, passwords) are purged from code.
- Dependencies or engine floors (e.g. Node.js version, package manager) change.
- The project documentation suite (README, CHANGELOG, ARCHITECTURE, specs, ADRs, agent instruction files) needs verification against actual code.
- Essential documentation or AI orientation files do not exist yet and must be authored/bootstrapped from current codebase facts.

---

## Code Structure Verification
When documentation describes symbols, call paths or module boundaries, check them with whatever structural tool the session has (a code graph, language server or index) and confirm that it matches the current checkout. Without one, search and read the source. Configuration, Dockerfiles and other non-code files are read directly either way.

---

## Procedure

### Step 1: Discover, Map, and Identify Missing Documentation Files
1. Identify all existing doc files across root, `docs/`, `docs/specs/`, `docs/decisions/`, `security/`, and `.ai/`.
2. Check for missing baseline documentation files:
   - **Repository Root:** `README.md`, `CHANGELOG.md`
   - **System Architecture & Setup:** `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT.md`
   - **Data & Security Specs:** `docs/DATA_MODEL.md` (or schema specs), `docs/SECURITY.md`
   - **Agent instruction files:** the ones the project already uses (for example `AGENTS.md`, `CLAUDE.md`, rule files or an `.ai/` directory). Do not introduce a new family of them.
3. List missing foundational files. Creating them is gated by Step 5.

### Step 2: Use Git History to Set Priorities
For every target documentation file, find what changed since it was last edited and check those areas first. The last edit is not the last verification: a typo fix does not mean anyone rechecked the rest of the file.
1. **Find Last Update Commit:**
   - Run `git log -1 --format="%h %cd %s" -- <doc-file-path>` to identify the commit hash, date, and commit message of the file's most recent modification.
2. **Inspect All Commits Since Last Update:**
   - Run `git log <last-commit-hash>..HEAD --oneline` to review every commit made to the repository since that file was last touched.
3. **Inspect the Diff of Code Changes Since Last Update:**
   - Run `git diff <last-commit-hash>..HEAD --stat` for a summary of modified source files.
   - Run targeted diffs (e.g. `git diff <last-commit-hash>..HEAD -- <source-dir>`) or inspect specific commits to capture all newly introduced features, modified APIs, changed schemas, altered environment variables, or removed endpoints.
   - If a file is unversioned or newly created, audit changes against the entire recent git history (`git log -n 25 --oneline`).
4. **Check Every Factual Statement in Scope:**
   - Verify each command, path, version, endpoint, environment variable and configuration name in the file against the current code, whether or not the diff touched it. Older drift hides outside the window.

### Step 3: Extract Invariants from Source Code
Before touching or creating documents, cross-reference the git diff findings with true source invariants:
1. `package.json` / dependency manifests: Check `"name"`, `"version"`, `"engines"`, `"packageManager"`, and `"scripts"`.
2. Security boundaries: Inspect route definitions, security rules/policies, and server endpoints to confirm active vs deleted endpoints.
3. Structure: verify the symbols and module interactions that the documents describe.

### Step 4: Run Fast Scan for Obsolete Remnants
Run an in-session scan to search for stale keywords across all doc files:
- Deprecated routes or endpoints identified in the diff
- Obsolete secret keys, tokens, or passcodes
- Outdated runtime versions (e.g., old Node/Python runtimes)
- Inconsistent package managers (e.g., `bun` vs `npm` vs `pnpm`)

### Step 5: Apply Surgical Edits & Bootstrap Missing Files
- **For Existing Documents (Update with All Changes Since Last Commit):**
  - Bring documentation up to date with the findings of Steps 2 to 4.
  - Group updates by document tier.
  - Use surgical edits: replace only the lines that are wrong.
  - Never overwrite entire existing files unless authoring a completely new document.
- **For Missing Documents (Create New):**
  - List missing documents and explain their value. Only create files the user requested or approved, using verified facts from Steps 2 and 3. Possible examples include
    - Add to an agent instruction file only what passes the test below.
    - Create `docs/ARCHITECTURE.md` or `README.md` if the repository lacks orientation documents.
    - Create `CHANGELOG.md` seeded with initial version history or recent git commits.

### Step 6: Update Release Notes & AI Context
Only edit existing, in-scope files with authorization. Apply the Step 5 creation gate to any missing file. For a read-only audit, report proposed changes instead.

- Add entries to `CHANGELOG.md` under the current version reflecting all changes identified in the commit-level diff.
- Correct the project's existing agent instruction files so future sessions work from current facts. Keep them to what an agent cannot discover from the repository (exact commands, unusual tooling, traps, the owner's stated preferences), using the agent-file test in [prune docs and comments](../QualityForge/prune-docs-and-comments/SKILL.md). Do not add architecture overviews or directory tours.

### Step 7: Automated Link & Reference Verification
Run the project's link or documentation checker if it has one. Otherwise check each cross-referenced path and anchor in the changed documents directly.

This skill adds and updates. To remove redundant or unverifiable prose, use [prune docs and comments](../QualityForge/prune-docs-and-comments/SKILL.md).


**Direct invocation** — route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.