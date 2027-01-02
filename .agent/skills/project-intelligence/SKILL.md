---
name: project-intelligence
description: Explore an unfamiliar repository, trace call chains, check the blast radius before changing shared code, database schemas or public APIs, find technical-debt hotspots, or read and write Architectural Decision Records (ADRs, WHY comments). Read-only, source-cited codebase analysis.
---

# Project Intelligence

Read-only exploration of a repository: its structure, its recorded decisions, its weak spots and the reach of a proposed change.

## Establish the evidence

Use `list_projects` and `index_status` to match the index to the active checkout. For a current index, use `search_graph` to identify symbols, `trace_path` to follow calls, and `get_code_snippet` to inspect definitions. Call `check_index_coverage` for the paths supporting your conclusions. Use `rg --files`, `rg`, and direct source reads when the index or tool is unavailable, stale, or incomplete. Include coverage limits when a conclusion depends on dynamic calls, generated code, or other repositories.

| Task | Codebase-memory when available | Source-based workflow |
|---|---|---|
| Explore modules and trace calls | `get_architecture`, `search_graph`, `trace_path` | Read entry points and manifests, then follow imports, registration sites, and direct callers. |
| Understand decisions and tradeoffs | `manage_adr` with `mode: "outline"` or `"get"`, `get_architecture` | Read ADRs, WHY comments, and commit history. Ask for authorization before recording or changing a decision. |
| Audit code health | `search_graph`, `query_graph` | Inspect complex and frequently changed functions, check their tests, and confirm hotspots against Git history. |
| Assess blast radius before a change | `trace_path` in both directions and `detect_changes` for working-tree changes | Inspect call sites, imports, contracts, and tests. Check compatibility across public APIs, schema consumers, and deployment boundaries. |

Analysis is read-only. Cite the source reviewed and identify unknown dependents before making a risk claim.

## Before a risky change

Tell the user before editing when the target has many direct dependents, changes often, has no test on the path you will touch, or carries a decision record or WHY comment that the change would contradict. Name which of these applies and the evidence. When the change goes against a recorded decision, show the record and ask; after an approved change, offer to update it.

## With Repowise

[Repowise](https://github.com/repowise-dev/repowise) is an optional AGPL-3.0 tool that keeps its own index. Use it when the session already exposes it; installing it or building an index needs the user's approval. Its maintainers publish guides for [exploration](https://github.com/repowise-dev/repowise/blob/d3c9ca2e2199d13b96119c31ab5afe5e43dba05c/plugins/codex/skills/codebase-exploration/SKILL.md), [architectural decisions](https://github.com/repowise-dev/repowise/blob/d3c9ca2e2199d13b96119c31ab5afe5e43dba05c/plugins/codex/skills/architectural-decisions/SKILL.md), [code health](https://github.com/repowise-dev/repowise/blob/d3c9ca2e2199d13b96119c31ab5afe5e43dba05c/plugins/codex/skills/code-health/SKILL.md) and [checks before a modification](https://github.com/repowise-dev/repowise/blob/d3c9ca2e2199d13b96119c31ab5afe5e43dba05c/plugins/codex/skills/pre-modification-check/SKILL.md). Tool and command names change between releases, so check what the session offers before calling one. Treat its scores and summaries as leads and confirm them in source. See [provenance](PROVENANCE.md).

**Direct invocation** — route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.