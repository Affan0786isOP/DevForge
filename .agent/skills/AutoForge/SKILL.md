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


### Project precontext: mandatory orientation before development

#### Execution contract

Run this orientation pass once after AutoForge routes a request into the software-development lane, and before project-dependent task classification, design, planning, implementation, or source/configuration changes. It is mandatory for software-project work, including spikes and bounded changes; scale the depth to the task's risk and scope without skipping the orientation pass. A trivial mechanical change may use a brief, targeted pass. Do not run this procedure for pure writing, media, video, SEO, skill-authoring, or past-session diagnosis tasks that remain in their non-development owner workflows.

Discover, read, and internalize the project's foundational context before deciding how to change it. Prefer existing project documentation and context; do not create or synchronize documentation merely because this procedure ran. Use the codebase knowledge graph when available. If the graph tools are unavailable, the project is not indexed, or coverage is stale/incomplete, fall back to focused repository reads and state the limitation rather than pretending graph inspection occurred.

Invoke the separately maintained `doc-audit-sync` skill only when required foundational project documentation is genuinely missing or inaccessible and must be bootstrapped before work can proceed. If relevant documentation exists, read it and continue. Do not use `doc-audit-sync` as a substitute for reading existing documentation or as a routine post-change sweep.
---

#### 1. Codebase Knowledge Graph Orientation (codebase-memory-mcp)

Before jumping into manual file searches or grepping, **always prefer `codebase-memory-mcp` tools** to discover the project structure, symbol graph, and call paths:

1. **High-Level Topology:**
   - Call `get_architecture` or `index_status` / `list_projects` to review the architectural layers, module breakdown, and indexing generation.
2. **Symbol & Dependency Tracing:**
   - Use `search_graph` to locate handlers, classes, routes, models, or core services by pattern.
   - Use `trace_path` (`direction="inbound"` or `"outbound"`) to map callers and dependencies before proposing any structural changes.
   - Use `get_code_snippet` to retrieve targeted implementation snippets without dumping whole files.
3. **Coverage Verification:**
   - Run `check_index_coverage` on candidate paths. If a section is unindexed, stale, or excluded, fall back to targeted reads or grep.
4. **Cypher Querying:**
   - Use `query_graph` for multi-hop relationship queries (e.g. endpoints to database models).

---

#### 2. Primary Required Reading (Discover & Read First)

Every agent must inspect core guidance files in the repository root, `docs/`, or `.ai/`/`.github/` directories prior to authoring non-trivial changes:

1. **AI Development Rules & Invariants:**
   - Look for: `RULES.md`, `.ai/RULES.md`, `.cursorrules`, `CLAUDE.md`, or `.agent/rules/`.
   - *Key topics to extract:* Architecture boundaries, data mutation rules, security invariants, design token constraints, and verification requirements.

2. **System Context & Technology Stack:**
   - Look for: `CONTEXT.md`, `.ai/CONTEXT.md`, `README.md`, or `docs/ARCHITECTURE.md`.
   - *Key topics to extract:* Platform architecture, authentication models, directory structure, dependency baselines, and deployment targets.

3. **Architectural Decisions Ledger:**
   - Look for: `DECISIONS.md`, `.ai/DECISIONS.md`, or `docs/decisions/` (ADRs).
   - *Key topics to extract:* Past architectural compromises, decommissioned endpoints, data flow designs, and why specific patterns were chosen.

---

#### 3. Domain-Specific Reading (Read Based on Task Scope)

Depending on the specific area of development, discover and inspect the relevant repository specifications:

##### A. Core Architecture & Environment
- **Architecture Overview:** `docs/ARCHITECTURE.md` or system diagrams in `docs/`.
- **Development Setup & Commands:** `docs/DEVELOPMENT.md`, `CONTRIBUTING.md`, or `README.md`.
- **Package & Dependency Manifests:** `package.json`, `Cargo.toml`, `go.mod`, `pyproject.toml`, or equivalent.

##### B. Data Models, Schemas & Security
- **Data Model & Database Schemas:** `docs/DATA_MODEL.md`, Prisma/Drizzle/SQL schemas, or ORM model directories.
- **Security Boundaries & Retention:** `docs/SECURITY.md`, `security_spec.md`, or API auth middleware.
- **Access Rules & Permissions:** `firestore.rules`, PostgreSQL RLS policies, IAM policies, or RBAC definitions.
- **Data Provenance & Ingestion Specs:** Specifications governing data ingestion, provenance signing, and audit trails.

##### C. Domain Logic & Business Rules
- **Core Domain Specifications:** Functional specifications in `docs/specs/` or equivalent domain folders.
- **Validation Rules & Contracts:** Input validators, schema validations (Zod, Joi, Pydantic), and shared interfaces.
- **Server Engines & Core Processing:** Backend calculation engines, worker queues, and orchestration layers.

##### D. UI, Styling & Design System
- **Design System & Theme Tokens:** `docs/DESIGN_SYSTEM.md`, Tailwind config, CSS custom properties, or component library tokens.
- **Brand Guidelines:** `docs/BRAND_GUIDELINES.md` or visual specifications.
- **Canonical Navigation & Layouts:** Primary navigation shells and shared layouts.
- **Multi-Surface Structure:** Separate surface directories (e.g. `src/` for web, `mobile/src/` for mobile, `admin/` for internal tooling).

---

#### 4. Universal Pre-Modification Checklist

Before proposing or executing code changes:

- [ ] Have you queried `codebase-memory-mcp` (`get_architecture`, `search_graph`, `trace_path`) to understand relationships and callers?
- [ ] Have you checked for active vs deprecated routes, functions, or parameters to avoid re-introducing dead patterns?
- [ ] Are data mutations routed through authoritative backend/API handlers rather than untrusted client-side direct calls?
- [ ] Are project-specific precision, performance, or timing constraints preserved?
- [ ] If modifying shared components or layouts, did you check responsive viewports, multi-surface parity, and theme compatibility?
- [ ] Are all dependency versions and package manager commands aligned with repository requirements?
- [ ] Are your context notes, prompts, and tool calls compliant with the token optimization and context efficiency invariants?

---

#### 5. Token Optimization & Context Efficiency Protocol

All context gathering, prompt authoring, tool invocations, and response generation must obey strict token efficiency invariants:

##### A. Strict Optimization Rule
- **Core Invariant:** Optimise for the fewest tokens that preserve the full meaning, correctness, and usefulness of the task. Shorter is not automatically better if it causes ambiguity, missing requirements, or implementation errors.
- **Adaptive Application:** Simple tasks should receive minimal context and instructions; complex engineering tasks should retain sufficient detail for reliable execution.
- **Prevent Over-Compression:** Do not omit necessary implementation details, safety checks, test requirements, user constraints, or evidence. Never replace concrete instructions with vague phrases such as "fix everything" or "make it better."

##### B. Context & Information Prioritization
- **Context Efficiency:** Include only information relevant to the current task. Exclude unrelated history, repetition, redundant explanations, and unnecessary background.
- **Context Prioritization:** Prioritise the current request, explicit constraints, recent decisions, relevant project state, and essential historical context.
- **Preserve Critical Details:** Never remove requirements, filenames, paths, API contracts, error messages, edge cases, acceptance criteria, security constraints, or other information needed for correctness.

##### C. Agent, Prompt & Tool Execution Efficiency
- **Prompt Compression:** Use direct instructions, concise wording, compact bullet points, and clear labels. Prefer simple English over unnecessarily complex language.
- **Output Efficiency:** Avoid repeating the user's prompt, excessive introductions, unnecessary summaries, and verbose explanations. Deliver the requested result directly.
- **Agent and Tool Efficiency:** Avoid unnecessary tool calls, repeated searches, redundant file reads, duplicate investigations, and repeated work. Reuse verified findings and existing context whenever possible.
- **Coding-Task Efficiency:** Keep implementation instructions precise. Specify scope, required changes, constraints, validation commands, and completion criteria without unnecessary prose.
- **Planning and Auditing:** Consolidate overlapping findings, distinguish blockers from minor improvements, and provide actionable recommendations instead of repeating observations.
- **Long-Context Management:** Maintain compact, structured working notes containing decisions, current state, unresolved issues, and next steps. Retain critical facts when summarising.
- **Budget Awareness:** When a model or tool has a known token limit or cost constraint, adjust response length and investigation depth accordingly without sacrificing essential verification.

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
