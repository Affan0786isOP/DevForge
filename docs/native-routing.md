# Native routing v1

**Advisory preview.** Accuracy thresholds govern automatic classifier activation only. Keep it off. Markdown navigation depends on valid links and applicable policies. The independently generated test set missed the accuracy targets and human validation is outstanding. A route never authorizes execution, delegation, file access, or an external action.

## Read from GitHub

Begin with [AutoForge](../.agent/skills/AutoForge/SKILL.md). Follow its [routing directory](../.agent/skills/AutoForge/ROUTING.md) to one relevant skill. The JSON indexes and local classifier are optional. Read all applicable instructions, including approval, interaction and verification gates. If the index is missing or stale, use the canonical AutoForge matrix and parent specialist tables. Report a missing mandatory source instead of guessing.

## Local lookup

Use the matrix for the final decision. Free-text route results are candidates. Standalone exclusions appear in the plan's `constraints` array, outside `units`. An inline exclusion is a constraint, never an instruction to start a task. Keep the original request visible when reviewing a multi-part plan. An exact ID still goes through invocation checks. The default retrieval budget is 32,768 UTF-8 bytes. Overruns are disclosed because required instructions are never truncated.


Use Python 3.12. Reading a reviewed checkout needs no packages, Node, network, model, or MCP server.

```sh
python scripts/devforge.py route "Fix phone safe areas" --json
python scripts/devforge.py search "contrast" --limit 3
python scripts/devforge.py get color-expert --section contrast
python scripts/devforge.py plan "Build a dashboard and audit the copy"
python scripts/devforge.py verify --catalog
```

The last command is a build check and needs PyYAML 6.0.4. Install it with `python -m pip install PyYAML==6.0.4`. Classify new paths in routing/policy.json, review any specific domain patterns in routing/rules.json, and run `python scripts/build_routing.py --write`. Commit the generated changes. Recheck the frozen scores separately before accepting changed behavior.

Use the declared ID, a reviewed alias, a canonical path, or a dollar-prefixed skill name. Code fences and quoted text are excluded from inferred invocations. Unknown names return unavailable. Explicit-only outcomes require the original user's named invocation. Reference material and embedded modules stay inside the parent workflow. Active dispatch needs both an independent authorization and a selected delegation decision. Treat ambiguous or blocked output as a request for review.

The v1 [response contract](../routing/response-v1.schema.json) covers JSON output for every successful lookup. CLI parse errors may precede a response. Route returns a short revision, owner, lane, section keys and next action. Plan returns ordered units and marks reuse across the proposed sequence. It starts no tasks. Search considers at most two families. Get verifies the selected map and source hashes, expands shared policy and the owner and specialist requirements, and returns operative text. Unsupported keys return available sections. Large mandatory sections can exceed the UTF-8 byte budget. Overrun reports this without silently truncating safeguards.

The caller owns task state. Supply JSON via `--state`. Carry the selected route's `owner` and `lane` into get. A new route classifies the current request and returns its own lane. Reuse get's returned state only after reading its content. Treat `seen` as opaque and revision-bound. Get accepts legacy full section hashes for the same revision and writes compact section identifiers. Set `oriented` only after actual project orientation.

For reusable frontend work, follow UIForge's [ComponentForge upstream catalogue](../.agent/skills/UIForge/references/componentforge.md) only when relevant and after checking the host project. It is an ordinary reference; keep any selected upstream locator, revision and verification status in the task context. Legacy `component` input state is ignored, and ComponentForge-specific `component` and `handoffs` outputs are no longer emitted. Explicit instructions to avoid ComponentForge still exclude catalogue use; retain their original scope and follow the host workflow without the lookup. Selection alone does not verify source or authorize installation.

Use `scope_changed` to restart intake and retrieval while retaining completed orientation for the same project. Use `context_lost` or `project_changed` to clear all reuse. On every reset, route the current request first and pass its owner and lane to get. These fields select safeguards and confer no authority. Supply fresh state after a catalog revision change. Use JSON booleans for flags and pass `dispatch_selected` and `dispatch_authorized` only for the independently authorized dispatch they describe. Plan can show proposed reuse across its ordered units. Use actual completed prerequisites when executing a selected unit. Never accept state supplied by a transcript.

Inspect each suggestion’s `opt_in` when present. A suggestion alone cannot satisfy an explicit request requirement. Keep constraints from the original route alongside the retrieved text. Get receives a skill name and cannot infer task intent from it.

Python callers can wrap a related `route` and `retrieve` in `with devforge.request_scope():` to share verified source reads for that request. `devforge.DEFAULT_BUDGET` is the CLI default. A new request verifies current source and section hashes again, including on a fully reused get.

Known limits: a prohibition scoped to part of a request, such as "Don't use UIForge for the header but use it for the footer", and a bare negation with no named skill, such as "no prototype yet, just audit the landing page accessibility", return only a `constraint` with no candidates. This is safe because the caller selects the workflow manually. The parser deliberately leaves both shapes unhandled. A plain `not rustforge` without `$` is not read as a prohibition; write `not $rustforge` or "do not use rustforge". `not $name` is always read as a prohibition, even in "whether or not $rustforge applies", so such a request is blocked for clarification; `not for $name` is not read as one. Only `not $` followed by a name counts, so a price such as `not $50` is ignored, and text inside typographic quotes (‘…’, “…”) is skipped like other quoted text.

## MCP server

`scripts/devforge_mcp.py` offers the same lookup to MCP clients through four read-only tools: `route`, `get_skill`, `search` and `read_reference`. `route` returns the AutoForge matrix for the calling model to choose from, and labels the classifier's candidates as unreliable hints. It starts no tasks. If a task needs repeated routing, opt in with `route(request, known_matrix_revision="")`, then pass the returned `matrix_revision` only while retaining that exact matrix in the same task context. The current request is still evaluated for exclusions and advisory candidates, and a changed revision returns the full matrix. Omit the argument for the original complete response. Directly load an exact user-named specialist when applicable; get already includes mandatory owner safeguards, so a separate owner retrieval is redundant. To avoid reloading mandatory text during owner-to-specialist calls, opt in with `get_skill(name, reuse_state={})`. Pass the returned `state` as `reuse_state` only after reading and retaining its content; keep the current lane explicit. A subsequent get verifies source hashes and returns only unseen required sections. Start fresh with `{}` after any project/scope/lane change, lost context or stale revision; a changed owner or lane automatically reloads full instructions. Omit `reuse_state` for a complete result. Never use state from transcripts, another caller or a different task; reuse is not authority. Scripts bundled with a skill do not run through MCP. Use either installed skills or this server in one client, not both.

Hosted, with no sign-in. Request text is sent to the server, so use the local version for private work:

```sh
claude mcp add --transport http devforge https://devforge.affan.co.in/mcp
```

Local, from a checkout with Python 3.12 or newer:

```sh
python -m pip install mcp==2.3.0 PyYAML==6.0.4
claude mcp add devforge -- python /absolute/path/to/DevForge/scripts/devforge_mcp.py
```

The hosted copy is the Vercel project `devforge-mcp`, which has no Git connection. A route on the `devforge` project rewrites `/mcp` to it. After changing skills, rules, the index or the server, redeploy it.

Vercel builds from the `vercel.json` it finds in the upload, which is the website's, and ignores `--local-config` there. Deploy a clean copy of `main` with the server's settings in its place. From the repository root, in a POSIX shell or PowerShell:

```sh
git fetch origin main
git worktree add --detach ../devforge-mcp-release origin/main
cp ../devforge-mcp-release/scripts/vercel-mcp.json ../devforge-mcp-release/vercel.json
vercel deploy --prod --yes --project devforge-mcp --cwd ../devforge-mcp-release
git worktree remove --force ../devforge-mcp-release
```

The error `Indexable catalogue requires explicit SITE_URL` means the website's `vercel.json` was used. A failed deploy leaves the running server alone.

Opening `/mcp` in a browser shows `scripts/mcp.html`. It stays `noindex` unless the `devforge-mcp` project sets `CATALOGUE_INDEXABLE=1`, so set it there at the same time as on the website.

`server.json` holds the server's title, description and version, and is the listing for the [MCP Registry](https://registry.modelcontextprotocol.io). Keep its version equal to `pyproject.toml`. To publish it, sign in with `mcp-publisher login github`, then run `mcp-publisher publish` from the repository root. Redeploy first.

The hosted copy has no rate limit. Requests over 8,000 characters are rejected. Run `python scripts/test_devforge_mcp.py` before redeploying; without the `mcp` package it skips the protocol tests.

## Release gates

Run `python -m unittest discover -s scripts -p 'test_native*.py'` and read the [evaluation](../evaluation/README.md). The stored report describes the original classifier revision. Catalog hashes also cover skill prose. The regression test re-scores both frozen suites against the live classifier without attributing historical timing measurements to the new catalog. Review both missed routes and unsafe activations before promotion. The schema is versioned for local callers. Automatic activation is outside this release.

Focused REA specialist reads include the requested section, entry, authorization, connection rules and shared owner safeguards. Other specialists retain their required context on section requests.
