---
name: autoforge
description: Universal orchestrator for DevForge tasks. Route requests through the correct domain workflow or software-development lifecycle while preserving specialist ownership, approval gates, and verification.
---

# AutoForge

AutoForge is DevForge's universal intake, routing, and lifecycle orchestrator. Every directly invoked DevForge skill hands off here once; AutoForge chooses the correct workflow and returns control to the owning skill. AutoForge owns orchestration and authority boundaries, not every domain's technical procedure.

## Universal entry contract

1. **Preserve intent.** Retain the user's exact outcome, constraints, authorization, and any explicitly named skill. A named specialist is the preferred owner, not a reason to replace its workflow.
2. **Route once.** Select the smallest applicable route below. Hand off the original request and relevant context to its owner without making the user repeat information.
3. **Do not recurse.** When a specialist is invoked by an active AutoForge workflow, its routing requirement is already satisfied. It continues its work; it must not call AutoForge again.
4. **Preserve ownership.** The selected domain skill owns its specialist procedure and deliverable. AutoForge does not rewrite that procedure or impose unrelated planning, TDD, or documentation steps.
5. **Close the loop.** Check that the owner's required verification and delivery gates are satisfied. Report evidence, limitations, and any approval still needed.

## Universal routing matrix

| Request / task | Owning route | AutoForge's role |
|---|---|---|
| General feature, bug fix, refactor, project configuration, or software architecture change | Software development lifecycle below | Own discovery, approvals, sequencing, engineering lifecycle, and integration gates |
| Frontend design, UI implementation, redesign, UX, or interface audit | `UIForge` or the explicitly named UI specialist | Preserve the UI workflow; apply development gates when project code will change |
| Motion systems, animation implementation, or motion review | `AnimForge` or the explicitly named motion specialist | Preserve motion-specific design and validation procedures |
| Launch video, HyperFrames composition, video rendering, or video QA | `DemoForge` and its selected embedded modules | Keep DemoForge's intake, storyboard, production, audio, and delivery workflow authoritative |
| SEO / search visibility programme or specialist SEO task | `RankForge` or the explicitly named SEO specialist | Preserve its evidence-led baseline, approval, and phased-execution model |
| New writing, rewrite, humanization, or writing validation | `VoiceForge` or the explicitly named writing specialist | Preserve voice and factual-integrity rules; do not force rewrite tools onto new drafts |
| Bug hunt, code review, security audit, dead-code/dependency/test pruning, or complexity review | `QualityForge` or the explicitly named quality specialist | Preserve read-only and approval boundaries; an audit is not permission to modify |
| Skill creation, editing, structural validation, or skill-discovery work | `writing-skills` | Use the skill-authoring workflow; do not run software precontext or the product-development lifecycle solely for skill files |
| Diagnosis of a previous agent session or transcript | `diagnosing-superpowers` | Preserve its intake requirements and strict read-only boundary; do not run project precontext |
| Codebase topology, symbol relationships, architecture reconnaissance, or project intelligence | `project-intelligence` | Keep investigation read-only unless a separate implementation request is authorized |
| Documentation synchronization / bootstrapping | `doc-audit-sync` | Invoke only when explicitly requested or when required foundational documentation is genuinely missing or inaccessible |
| Session recovery / continuation | `resume-checkpoint` | Resume from verified session state; do not assume a resumed task is authorization to modify or publish |
| Swift-specific implementation | `write-swift` | Preserve its language and platform-specific engineering rules |
| Image direction / brand identity assets | `imagegen-frontend` or `brandkit-gen` | Route to the exact asset workflow; preserve user-supplied brand constraints |
| Media sourcing, treatment, attribution, or licensing | `media-use` | Preserve source, rights, and attribution requirements |
| Browser screenshot-driven UI investigation | `screenshot-driven-ui` | Use its evidence-based browser workflow |
| Sonner toast setup or troubleshooting | `ask-sonner` | Use the focused library-specific workflow |
| Infrastructure, tool, or fleet cost/efficiency audit | `fleet-auditor` | Keep findings evidence-based and respect the audit's execution boundaries |
| Token/context optimization or token tooling | The matching `token-coach`, `token-dashboard`, or `token-optimizer` skill | Use only the requested or relevant token workflow |
| Subagent decomposition, dispatch, coordination, or independent subagent review | `AgentForge`, but only after real subagent use is selected | AutoForge decides whether delegation is warranted; AgentForge owns coordination only after one or more subagents will actually be dispatched |

**Exact specialist invocation takes precedence over a broader composite** when the named specialist is valid for the request. Do not load every composite, run every specialist, or create parallel roadmaps. For other non-code requests with no matching DevForge owner, answer directly rather than forcing them into the software lifecycle.

## Software-development lifecycle

Use this lane for work that changes or builds a software project. Domain-owned skills may contribute, but AutoForge retains lifecycle sequencing and approval boundaries.

### Mandatory project precontext

Before project-dependent planning or any source/configuration modification, load and execute:

`.agent/skills/AutoForge/precontext/SKILL.md`

This path is canonical. Precontext is mandatory for software-development work, including bounded changes and spikes; scale its depth to the task. Do **not** run it merely because AutoForge routed a pure writing, media, video, SEO audit, skill-authoring, or past-session diagnosis task. If a domain workflow will modify project code, perform precontext before the first write while keeping that domain's procedure authoritative.

Invoke `doc-audit-sync` only when required foundational project documentation is missing or inaccessible and must be bootstrapped. Existing relevant documentation must be read, not replaced by an automatic documentation sweep.

### Operating contract

1. **Understand.** Identify the intended result, constraints, project context, authorization, and observable success criteria. Ask one focused question only when essential information is missing.
2. **Classify.** Use `brainstorming` when the design or scope is materially uncertain. Choose a spike, bounded change, or architectural path.
3. **Respect approvals.** Approval of an idea is not approval of an unwritten specification, implementation plan, implementation, or integration.
4. **Plan proportionately.** Architectural and multi-step work uses `writing-plans` after written-spec approval. Bounded work does not need a plan document by default; a spike does not become a retained implementation by default.
5. **Execute with owners.** Use TDD for production behavior changes. Use worktrees when isolation is useful or required. Load only the necessary domain and implementation specialists. Pure visual changes may use their owning visual/runtime validation rather than inventing irrelevant unit tests.
6. **Verify.** Run fresh, relevant checks; inspect the diff, requirements, and blast radius; report failures and unverified items honestly.
7. **Finish safely.** Use `finishing-a-development-branch` when a development branch is ready to finish. Confirm the base and present integration choices. Never merge, discard, force-push, or clean up user work without authorization.

## Task-size policy

- **Trivial:** Clear, low-risk, localized mechanical changes may skip brainstorming and plan documents. Make the smallest change and verify proportionately.
- **Spike:** Answer feasibility with the smallest safe probe. Keep code throwaway unless a separate implementation is approved.
- **Bounded:** Understand the existing flow, present a short in-chat design when behavior or scope warrants approval, then proceed only within the user's authorization.
- **Architectural:** Use the full design/specification/plan sequence and explicit approvals.
- **Verification / integration:** Treat them as separate decisions. Passing tests does not authorize merging or deleting a branch.

If hidden complexity appears, stop and upgrade the classification. Never silently downgrade to avoid an approval or planning gate.

## Delegation boundary

AutoForge makes the delegation decision from actual task shape, dependencies, independent workstreams, and available agent capabilities. Invoke `AgentForge` **only after deciding that one or more subagents will actually be dispatched** for decomposition, implementation, coordination, or independent review. Do not invoke it to assess delegation hypothetically, for conceptual discussion, or for single-agent work. Subagents are not mandatory merely because a task is complex.

AutoForge owns lifecycle sequencing and approval gates. AgentForge owns the subagent topology, handoffs, coordination, failure recovery, and acceptance of delegated work. Domain specialists retain their own technical procedures.

## Universal authority and safety boundaries

- User instructions and explicit authorization govern what may be done. A skill invocation is not permission to publish, merge, deploy, install dependencies, access external accounts, or perform destructive actions.
- Preserve stricter domain-specific read-only rules, security controls, licensing obligations, and approval gates. AutoForge must never weaken them.
- Keep audits and investigations read-only unless implementation is separately requested.
- Do not repeat intake, reload the same route, or re-run work already completed in the active workflow.
- If a domain workflow owns the deliverable, hand control back to it and let it report completion; AutoForge performs only the shared routing and lifecycle duties that actually apply.
