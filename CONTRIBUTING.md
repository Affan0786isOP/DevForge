# Contributing to DevForge

Start with a dedicated branch and keep changes scoped to one workflow. Read the relevant owner and specialist before editing. Preserve explicit invocation, approval and failure handling. Keep source examples separate from instructions to execute them.

## When a change is accepted

A **behaviour change** is anything meant to make an agent act differently: a new skill, or a new or reworded rule, workflow, gate, default or trigger description. It needs an observed failure first: what the agent did on a real task or an [evaluation case](evals/README.md), which model and harness, and what it should have done. "This might help" is not enough.

Factual, safety and documentation fixes do not need an observed failure. Show the evidence for the fix instead: the primary source you opened or the command you ran, the unsafe path the old text allowed, or the broken link.

If a factual or documentation edit also changes what an agent is told to do, it is a behaviour change. Say when an effect on agents was not measured.

## Source and generated files

1. Edit canonical files under .agent/skills. Never hand-edit the generated Claude mirror or routing index.
2. For a new entrypoint, review routing/policy.json, aliases and retrieval sections. Update README and IMPORT_MANIFEST.md. Add provenance in SOURCES.md and docs/third-party-notices.md for imports. Record the commit, license, local changes and exclusions. Do not import material without adequate permission.
3. Use Python 3.12 with PyYAML 6.0.5. Run python scripts/build_routing.py --write and review the generated diff. Keep frozen evaluation cases unchanged.
4. Run python scripts/validate.py --core for routing and distribution. Run python scripts/validate.py with Node 24, FFmpeg and Git for the wider offline checks. Windows shell fixture tests use Git for Windows in its standard Program Files location. Symlink checks may require Developer Mode. Component discovery uses UIForge's local upstream catalogue; no separate checkout is required.
5. Exercise changed behavior with a positive fixture and a failure case. For skill behaviour, add or extend a case under evals/ and report skill-off and skill-on results, or say that they were not run. Include platform and skipped checks in the handoff. Browser, render, media, Python detector and Rust runtime jobs have separate dependencies documented in their workflows.
6. For MCP server changes, install mcp==2.4.1 and run python scripts/test_devforge_mcp.py. CI installs the `pyproject.toml` pins (`mcp==2.4.1`, `PyYAML==6.0.5`). Merging does not update the hosted server. A maintainer [redeploys it](docs/native-routing.md#mcp-server) after skill, rule, index or server changes.
7. When a skill or family is added, removed or renamed, update the website too. Follow [website/UPDATING.md](website/UPDATING.md).

The default mirror build (`python scripts/sync-claude-skills.py`) replaces generated output under claude/skills. Keep local edits elsewhere. A missing package dependency, unsupported OS flag or unavailable renderer means verification is incomplete. Preserve the failure report. Never weaken safety checks to make a platform pass.
