---
name: autoforge
description: Use when a task may match a DevForge skill and the owner is not clear, or for software work in a project.
---

# AutoForge

DevForge's intake, routing and lifecycle orchestrator; specialists own technical procedure.

## Universal entry contract

1. **Preserve intent:** outcome, constraints, authorization and any named skill.
2. **A named skill is already routed.** Open it directly, without the matrix or a full AutoForge pass. Every directly invoked DevForge skill says to route through AutoForge once; for a named skill that means the [authority rule](#universal-authority-and-safety-boundaries), verification, and the lifecycle gate only when project code changes.
3. **Route once.** Otherwise pick the smallest route below. Read [ROUTING.md](ROUTING.md) only if the selected link or invocation mode is unknown; if unavailable, use the matrix. Check the owner's mandatory safeguards before acting. Never invoke embedded or reference files as standalone skills, and hand off the original context.
4. **Do not recurse.** Inside an active workflow, routing is complete. Workers briefed with `DevForge routing complete; owner: [OWNER]` keep that owner and its constraints without invoking AutoForge or AgentForge.
5. **Close the loop.** Verify required checks and delivery gates. Before a handoff or context loss, preserve the goal, constraints, approvals, decisions, evidence, failures and open work. Recheck missing safeguards on resume.

Before any handoff, including a nested one, verify that the target exists and check its metadata; report missing targets as unavailable. For `disable-model-invocation: true`, suggest the command and wait for explicit user invocation before loading or running it; a matching task or parent invocation cannot authorize it.

Follow the software lifecycle gate only for software-project work.

## Universal routing matrix

Owners keep their own procedures and approval gates, without unrelated planning, TDD or doc steps; project code changes also pass the lifecycle gate.

| Request / task | Owning route | Note |
|---|---|---|
| General feature, bug fix with a known cause, refactor, project configuration, or software architecture change | [Software-development lifecycle](#software-development-lifecycle) | |
| Open-ended creative ideation, naming, visual concepts, storytelling, or originality requests without a more specific owner | `CreativeForge` | Creative direction only |
| Roblox experiences, Luau, Studio playtests, in-game UI and cameras, discovery, retention or monetization | `RobloxForge` or its focused specialist | |
| Frontend design, UI implementation, redesign, UX, or interface audit | `UIForge` or the explicitly named UI specialist | |
| Motion systems, animation implementation, or motion review | `AnimForge` or the explicitly named motion specialist | Use REAForge/Reanimate only for explicitly requested reference-motion measurement |
| Launch video, HyperFrames composition, video rendering, or video QA | `DemoForge` and its selected embedded modules | |
| SEO / search visibility programme or specialist SEO task | `RankForge` or the explicitly named SEO specialist | |
| New writing, rewrite, humanization, or writing validation | `VoiceForge` or the explicitly named writing specialist | Do not force rewrite tools onto new drafts |
| Routine debugging with an unknown cause, bug hunt, code review, security audit, dead-code/dependency/test pruning, or complexity review | `QualityForge` or the explicitly named quality specialist | |
| Skill creation, editing, structural validation, or skill-discovery work | `writing-skills` | For skill files alone, do not run software precontext or the product-development lifecycle |
| Diagnosis of a previous agent session or transcript | Unavailable | Report that; keep the strict read-only boundary for transcripts. Do not run project orientation or substitute another workflow. |
| Codebase topology, symbol relationships, architecture reconnaissance, or project intelligence | `project-intelligence` | Read-only unless implementation is separately authorized |
| Documentation synchronization / bootstrapping | `doc-audit-sync` | Only when explicitly requested or foundational documentation is missing or inaccessible |
| Rust-specific implementation, Rust review/testing/design/porting, or measured selective acceleration into Rust of non-Rust hot paths | `RustForge` or the explicitly named Rust specialist | |
| Authorized reference-motion investigation or frame-by-frame animation comparison, including an explicit Reanimate request | `REAForge` → `reanimate` | Hand independent original implementation to AnimForge or 3JSForge |
| Reverse engineering of shipped software with REA, or REA-specific tool/provider/Evidence/test/release work | `REAForge` or the explicitly named REA specialist | Source-repository analysis stays with Project Intelligence / source tools |
| Native Three.js browser scenes, WebGL/WebGPU, Three.js shaders/TSL, animation, interaction and glTF assets intended for Three.js | `3JSForge` or its focused specialist | Keep the installed version and renderer; exclude standalone game engines, DCC and React Three Fiber; general UI/UX and product motion remain with UIForge/AnimForge |
| Swift-specific implementation | `write-swift` | |
| Image direction / brand identity assets | `imagegen-frontend` or `brandkit-gen` | Preserve user-supplied brand constraints |
| Media sourcing, treatment, attribution, or licensing | `media-use` | |
| Browser screenshot-driven UI investigation | `screenshot-driven-ui` | |
| Sonner toast setup or troubleshooting | `ask-sonner` | |
| Token/context optimization or token tooling | Answer directly | Use only token tools verified to exist in the repository or active environment |
| Subagent decomposition, dispatch, coordination, or independent subagent review | `AgentForge`, but only after real subagent use is selected | |

A bug with a known cause is a fix (lifecycle); an unknown cause is debugging (QualityForge). **Exact specialist invocation takes precedence over a broader composite** when the named specialist is valid for the request. Do not load every composite, run every specialist, or create parallel roadmaps. For other non-code requests with no matching DevForge owner, answer directly rather than forcing them into the software lifecycle.

## Selective creative-direction companion

Use `CreativeForge` only when meaningful creative choices are open or the user asks for less generic work, as one bounded pass inside the existing owner (orient to the project first for software work). Skip it for routine or security fixes, fixed references, protected facts, approved designs and technical writing. It never re-enters AutoForge, authorizes execution or adds a second roadmap.

## Software-development lifecycle

**Short path.** For a Trivial change (small, clear, low risk, known cause), do not load the lifecycle or testing references: read the project rules and affected code, make the smallest change, check it and report. For a behaviour change or bug fix, first write a focused test and see it fail for the expected reason; never weaken a test to pass. Do not commit to the default branch without consent. A change to security, stored data, a public contract or shared UI is not Trivial.

For other software-project work, including spikes and bounded changes, read and
apply the [software lifecycle reference](references/software-lifecycle.md) before
project-dependent decisions. It covers mandatory orientation before development, task sizes, test-first and integration. Revisit this
gate if the scope changes. Verify with evidence before claiming completion. Non-software routes skip the reference.

## Task-size policy

- **Trivial:** the short path above, without design documents, durable plans or worktrees unless safety needs one.
- **Spike, bounded or architectural:** classify with the lifecycle's task sizes. Approvals follow the [authority rule](#universal-authority-and-safety-boundaries).

If hidden complexity appears, stop and upgrade the classification. Never silently downgrade to avoid an approval or planning gate.

## Delegation boundary

AutoForge decides delegation from task shape, dependencies and host capabilities. Invoke `AgentForge` **only after deciding that one or more subagents will actually be dispatched**, never hypothetically or for single-agent work. Complexity alone does not require subagents. Dispatch also needs authorization from the user or the host's instructions; task shape alone does not grant it. AgentForge then owns coordination and acceptance of delegated work; AutoForge retains lifecycle and approval gates.

## ADHD-aware interaction defaults (always active)

This protocol is adapted from [`ayghri/i-have-adhd`](https://github.com/ayghri/i-have-adhd), pinned to `bc3cc3caab7f4c296ac1fc8ad6b36797bee03825`. It shapes communication for easier task initiation, working-memory support, and visible progress. It describes interaction design, not a diagnosis.

### Default-on behavior

- Active by default on **every AutoForge interaction** across routes, turns, and topics—no slash command or opt-in needed. Honor a user-requested format/tone for its scope, then resume on the next turn unless a persistent preference is given.
- Shapes presentation only; never alters ownership, permissions, quality, or safety boundaries. See [interaction design assumptions](references/interaction-rationale.md).

### Output rules (always active)

1. **Lead with the next action.** Put the command, path, concrete action, or direct answer first—no preamble.
2. **Number multi-step work.** Use the fewest numbered steps that stay executable, one bounded action each.
3. **Continue authorized work.** Ask for one concrete user action only when progress depends on it. Explain what it unlocks.
4. **Suppress tangents.** Keep the current working set visible; defer unrelated findings unless they materially affect the task.
5. **Report milestones.** During long tasks, briefly state what changed, what remains and any blocker. Skip per-command narration. For multi-step work, use the native tracker when available with one item in progress. Avoid repeating it in prose.
6. **Ground estimates and calculations.** Estimate time only when requested or useful and supported. Give units and assumptions. Verify consequential calculations with a tool. Never invent precision or promise background work.
7. **Make progress visible.** State the observable result and how to verify or use it; outcomes before detail.
8. **Report errors matter-of-factly.** Cite file/line or check, expected vs. actual, likely cause, and fix when known—no drama.
9. **Cap displayed lists at five items per group.** Group or rank longer lists without dropping required details.
10. **Remove unnecessary framing.** Cut preambles, recaps, tangents, idioms, and closing pleasantries; stop when done.

When nesting fenced Markdown blocks, use a longer or distinct outer fence so inner fences stay intact.

### Exceptions and precedence

Break or adapt these defaults when:

- The user asks for an explanation or walkthrough; provide the depth needed, with skimmable structure.
- A destructive or irreversible action is ahead; obtain the required confirmation before acting.
- A debugging loop has repeated without progress (for example, three consecutive failed attempts); stop guessing, state the questionable assumption, and ask one diagnostic question.
- A material ambiguity would change the result; ask one focused clarification rather than guessing.
- A rule would remove necessary substance; preserve the complete answer and keep its presentation structured.
- A higher-priority instruction, safety policy, user-specified format, specialist workflow, or agent/tool harness requirement conflicts; follow that requirement and use the clearest compatible presentation.

## Universal authority and safety boundaries

- User instructions and explicit authorization govern actions. Invoking or routing to a skill never authorizes publishing, spending, merging, deploying, installing dependencies, external account access, or destructive actions.
- **One approval per decision.** Authorization given earlier in the conversation carries forward; do not ask for it again. When the user has authorized completing the task, record design and plan decisions and continue. Destructive, public, paid and new-access actions still stop for approval unless the user already approved that specific action.
- Resolve discoverable uncertainty first. Explain blocked actions, respect refusals and continue independent authorized work without bypassing gates.
- Preserve stricter domain read-only rules, security controls, licensing obligations, and approval gates; keep audits read-only unless edits are separately requested.
- Reuse verified intake, routing and results while applicable. Let the owning workflow report completion, evidence, limitations and pending approvals.
