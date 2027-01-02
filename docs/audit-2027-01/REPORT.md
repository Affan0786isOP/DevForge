# DevForge engineering audit

Audited commit: `4bab35a45138977b3ee38697acb15c5b3d3034bc` (equal to GitHub `main` when this report was finalised).
Date: 2 January 2027. Audit and planning only: no DevForge file, installed skill or branch content was changed.

The `findings/` files mentioned below hold the full evidence and are not part of this repository. Links go to the matching section of [FINDINGS.md](FINDINGS.md).

**How to read the evidence labels.** VERIFIED: a command, file or primary source was checked. REPRODUCED: the lead re-ran it independently. HYPOTHESIS: plausible, not proven. ESTIMATE: a calculated or judged number. Finding IDs such as `QUALITY-12` point to the full entry, with file, line, evidence, fix and check, in `findings/<SCOPE>.md`; `report/FINDINGS.md` lists every one.

## 1. Executive summary

DevForge is well built, and its routing works. Its main problems are facts that have aged, a few unsafe commands, too much ceremony for small tasks, and almost no proof that most skills improve results. **Fix the unsafe and outdated items first, then build evidence, then refine.** No new skill is justified today.

**The five results that matter most**

1. **One critical wrong fact.** A bundled rule calls React 19.2.1 safe. A critical flaw there was fixed in 19.2.9 and 19.3.1 (UPSTREAM-01, REPRODUCED).
2. **Some safety checks fail open.** Three security gates print PASS when the scanner, GitHub CLI or server is missing. Two commands install package names that returned 404 from their registries on the audit date. On Windows, Node started a harmless program planted in the project folder, the same lookup media-use relies on (all REPRODUCED).
3. **Routing is the strongest asset, and can be cheaper.** With the AutoForge matrix, two models chose the right owner for 98.3% and 95.9% of requests. Plain descriptions scored 90.0% and 90.9%; rewriting just two of them raised that to 97.9% and 95.9% on the same prompts. Before changing how the matrix loads, compare both approaches on fresh prompts.
4. **Most skills are unproven, not disproven.** In ten matched pairs on small tasks, skills did not raise the number of problems found, while output tokens rose 68%. The tasks were too easy to show more. One clear benefit appeared: a current fact the smaller model did not know.
5. **Small tasks pay for large ones.** A one-line fix loads 24,637 characters of instructions, and larger work can stop for approval three times.

**Scale of the audit.** 125 skill entrypoints judged, 418 findings (1 P0, 91 P1, 213 P2, 113 P3), 20 scored eval runs plus two gap probes, 7 routing runs of 315 requests, 8 competing libraries inspected, and every pinned upstream compared. A worker's "VERIFIED" means it checked the evidence; the items marked REPRODUCED were also re-run by the lead.

**Verdicts.** 51 Enhance, 45 Keep, 19 Slim, 6 Consolidate, 3 Rewrite, 1 Remove.

**Recommended start:** approve Phase 0 (section 17), nine contained fixes for unsafe or wrong content. Section 20 lists the seven decisions needed.

**Main limits**

1. One run per eval cell, small fixtures, AI-written routing labels.
2. Live Roblox Studio, macOS, real phones, paid APIs and long renders were not tested.
3. Most P2 and P3 findings rest on one worker's evidence.
4. This machine's Context Mode plugin trims files over about 4 KB when an agent reads them whole. That affects your own use of DevForge: 75 of 125 entrypoints are larger. It is a local setup matter, not a DevForge defect.

## 2. Inventory and architecture assessment

| Part | What is there | Assessment |
|---|---|---|
| Skills | 125 `SKILL.md` entrypoints under 24 top-level packages; 747 reference Markdown files | Sound owner-to-specialist structure. Median entrypoint is 5,451 bytes with LF line endings, smaller than 7 of 8 compared libraries |
| Routing | Matrix inside `AutoForge/SKILL.md` (5,868 characters), chosen by the model; `ROUTING.md` is extra, conditional detail | Accurate: 98.3% and 95.9%. Rewritten descriptions nearly matched it on the reused prompt set (section 5) |
| Keyword helper | `scripts/devforge.py` | Advisory only. Its recorded score is 137/241, so it must stay advisory |
| MCP server | `scripts/devforge_mcp.py`, four read-only tools, hosted on Vercel | Path traversal blocked. Output size, hints and redeployment need work (section 8) |
| Packaging | `.agent/` source, generated `claude/` mirror, `npx skills` installs | Mirror verified in CI. All four documented installer commands produced 24 packages |
| Tests | `scripts/validate.py`, 20 commands | 20/20 pass on Windows in 1m43s. They prove structure and routing, not that skills help |
| Website | `website/` | 11 tests and build pass. Browser zoom is cancelled on desktop (REPOSEC-09) |

**What works and should be protected**

1. Routing decided by the model. Do not replace it with keywords or embeddings.
2. Composite owners with nested specialists, which keep the visible list at 24 instead of 125.
3. Pinned upstream sources with recorded commits and licences.
4. Read-only MCP design with no script execution.
5. Hash-checked routing corpora and a generated, verified Claude mirror.

**Structural weaknesses**

1. Almost no outcome evidence. One small, non-reproducible CreativeForge comparison exists (INFRA-01).
2. Copied facts age: security floors, Search Console behaviour, browser behaviour, package names.
3. Upstream documents were copied with commands whose scripts are not shipped (RANKA-01, RANKB-12, CORE-17 to 20).
4. Personal and single-project rules sit in a public library (CORE-04, CORE-31, UIA-30, UIA-31, UIB-37).
5. Small tasks carry the same start-up load as large ones (CORE-02, CORE-03).

**Earlier decisions re-examined**

| Decision | Evidence now | Verdict |
|---|---|---|
| Model-owned routing, not keywords | 98.3% and 95.9% owner accuracy, against 56.8% for the keyword helper | Keep |
| Loading the matrix for every task | With two descriptions rewritten, descriptions alone scored 97.9% and 95.9% on single-owner requests, on prompts their author had seen | Test first: compare both on fresh single-owner, non-skill and mixed requests |
| Composite owners | Visible list stays small; names still hide the job in Codex | Keep, improve descriptions and metadata |
| ComponentForge retired into one reference | Verdict Keep for the reference; no lost capability found | Keep |
| Context reuse in MCP | A full route, owner and specialist flow was 25.1% smaller in the domain lane and 31.8% smaller in the software lane (one flow, INFRA) | Keep, and deploy it |
| Website desktop scaling (requested by the owner) | Zoom from 100% to 200% leaves text at 29 device pixels | Needs the owner's decision (D3) |

## 3. Individual report for every skill and specialist

All 125 entrypoints have a verdict. The full text per skill (purpose, strengths, tokens, upstream, limits) is in the linked scope file.

| Verdict | Count | Meaning |
|---|---|---|
| Enhance | 51 | Keep the scope, fix the listed items |
| Keep | 45 | Good as it is, at most small fixes |
| Slim | 19 | Same job with less text |
| Consolidate | 6 | Move into a neighbour |
| Rewrite | 3 | Right job, content no longer fit |
| Remove | 1 | Does not earn its place |

### 3JSForge (13)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `3JSForge` | Keep |  | MOTION3D-27 P3 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/animation` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/asset-pipeline` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/fundamentals` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/geometry` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/interaction` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/lighting` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/loaders` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/materials` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/performance` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/postprocessing` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/shaders` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `3JSForge/textures` | Keep | Shared verdict; loads its mistake list too late (MOTION3D-06 | MOTION3D-06 P2, MOTION3D-29 P2 | [MOTION3D](FINDINGS.md#motion3d) |

### AgentForge (3)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `AgentForge` | Enhance |  | CORE-12 P2, CORE-13 P2, CORE-14 P3 | [CORE](FINDINGS.md#core) |
| `AgentForge/dispatching-parallel-agents` | Consolidate | into AgentForge (medium | none | [CORE](FINDINGS.md#core) |
| `AgentForge/subagent-driven-development` | Enhance |  | CORE-15 P1, CORE-16 P3 | [CORE](FINDINGS.md#core) |

### AnimForge (10)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `AnimForge` | Slim |  | MOTION3D-11 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/animation-engineering` | Enhance |  | MOTION3D-01 P1, MOTION3D-02 P2, MOTION3D-03 P2, MOTION3D-09 P2, MOTION3D-15 P3, MOTION3D-16 P3, MOTION3D-18 P3, MOTION3D-19 P3, MOTION3D-20 P3, MOTION3D-21 P3 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/animation-performance` | Keep |  | MOTION3D-22 P3 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/animation-vocabulary` | Keep |  | none | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/awwwards-motion` | Enhance |  | MOTION3D-08 P2, MOTION3D-17 P3, MOTION3D-14 P3 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/find-animation-opportunities` | Consolidate | into improve-animations, medium | MOTION3D-13 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/improve-animations` | Enhance |  | MOTION3D-04 P2, MOTION3D-25 P3 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/remove-animations` | Keep |  | none | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/review-animations` | Enhance | Keep it separate | MOTION3D-07 P2 | [MOTION3D](FINDINGS.md#motion3d) |
| `AnimForge/scroll-animations` | Enhance |  | MOTION3D-05 P2, MOTION3D-10 P2, MOTION3D-26 P3 | [MOTION3D](FINDINGS.md#motion3d) |

### AutoForge (5)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `AutoForge` | Enhance | on the gate and loading findings, medium on behavioural effect | CORE-01 P1, CORE-02 P2, CORE-03 P2, CORE-04 P2, CORE-05 P2, CORE-06 P3, CORE-07 P3 | [CORE](FINDINGS.md#core) |
| `AutoForge/finishing-a-development-branch` | Keep |  | none | [CORE](FINDINGS.md#core) |
| `AutoForge/test-driven-development` | Keep | , with one small fix (high | CORE-08 P3 | [CORE](FINDINGS.md#core) |
| `AutoForge/using-git-worktrees` | Keep |  | CORE-09 P3 | [CORE](FINDINGS.md#core) |
| `AutoForge/visual-companion` | Slim |  | CORE-10 P2, CORE-11 P3 | [CORE](FINDINGS.md#core) |

### DemoForge (13)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `DemoForge` | Enhance |  | DEMO-01 P1, DEMO-02 P1, DEMO-03 P1, DEMO-04 P2, DEMO-05 P2, DEMO-06 P2, DEMO-07 P2, DEMO-08 P3 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/earshot/earshot` | Keep | models not run | none | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/earshot/real-sound` | Keep | mixer not run | DEMO-10 P3 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/ffmpeg` | Enhance |  | DEMO-09 P2 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/ffmpeg/upstream` | Keep |  | none | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes` | Enhance |  | DEMO-11 P2 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-animation` | Enhance | rules and blueprints sampled | DEMO-12 P2 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-audio` | Enhance |  | DEMO-13 P2 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-cli` | Keep |  | none | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-core` | Keep | references sampled | none | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-creative` | Consolidate | for the preset copies only | DEMO-14 P2 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-keyframes` | Enhance |  | DEMO-15 P2 | [DEMO](FINDINGS.md#demo) |
| `DemoForge/references/hyperframes/hyperframes-registry` | Keep |  | none | [DEMO](FINDINGS.md#demo) |

### QualityForge (9)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `QualityForge` | Keep |  | QUALITY-01 P3 | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/bug-hunt` | Enhance |  | QUALITY-02 P1, QUALITY-03 P2, QUALITY-04 P2, QUALITY-05 P3, QUALITY-06 P3, QUALITY-07 P3 | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/code-review-workflow` | Enhance | with a light slim, medium confidence | QUALITY-08 P2, QUALITY-09 P3, QUALITY-10 P3 | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/over-engineering-review` | Keep |  | none | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/prune-dead-code` | Keep |  | none | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/prune-dependencies` | Keep |  | none | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/prune-docs-and-comments` | Enhance | (one fix), high confidence | QUALITY-11 P2 | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/prune-tests` | Keep |  | none | [QUALITY](FINDINGS.md#quality) |
| `QualityForge/security-audit` | Enhance | Do not cut by size: the topic files are good, and a normal run loads a small part of them. The problems are contradictions, a missing index entry and unsafe gate blocks | none | [QUALITY](FINDINGS.md#quality) |

### RankForge (22)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `RankForge` | Enhance |  | RANKA-03 P1, RANKA-04 P2, RANKA-44 P2, RANKA-45 P2, RANKA-05 P3, RANKA-06 P3, RANKA-07 P3, RANKA-46 P3, RANKA-47 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-agentic` | Enhance |  | RANKA-08 P1, RANKA-09 P2 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-audit` | Enhance |  | RANKA-10 P1, RANKA-11 P2, RANKA-12 P2, RANKA-13 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-backlinks` | Rewrite |  | RANKA-14 P1, RANKA-15 P2, RANKA-16 P2 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-cluster` | Slim |  | RANKA-17 P2, RANKA-18 P2, RANKA-19 P2, RANKA-20 P3, RANKA-48 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-competitor-pages` | Consolidate | (into seo-content-brief | RANKA-21 P1, RANKA-22 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-content` | Slim |  | RANKA-23 P2, RANKA-24 P2, RANKA-25 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-content-brief` | Enhance |  | RANKA-26 P2, RANKA-27 P3, RANKA-28 P3, RANKA-29 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-dataforseo` | Slim | (turn into a provider reference | RANKA-30 P2, RANKA-31 P2, RANKA-32 P3, RANKA-33 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-drift` | Enhance |  | RANKA-34 P1, RANKA-35 P1, RANKA-36 P2, RANKA-37 P2, RANKA-38 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-flow` | Remove |  | RANKA-39 P2 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-geo` | Slim |  | RANKA-40 P1, RANKA-42 P1, RANKA-41 P2, RANKA-43 P3 | [RANKA](FINDINGS.md#ranka) |
| `RankForge/seo-google` | Rewrite | (SKILL.md; keep and correct the references | RANKB-12 P1, RANKB-13 P1, RANKB-14 P2, RANKB-05 P2, RANKB-15 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-image-gen` | Consolidate | (into seo-images | RANKB-10 P2, RANKB-11 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-images` | Enhance | (repair the optimisation half | RANKB-01 P1, RANKB-02 P1, RANKB-03 P1, RANKB-04 P2, RANKB-06 P2, RANKB-07 P2, RANKB-08 P2, RANKB-09 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-page` | Slim |  | RANKB-30 P2, RANKB-31 P2, RANKB-32 P2, RANKB-33 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-plan` | Slim | (keep templates, drop its own roadmap | RANKB-34 P1, RANKB-35 P2, RANKB-36 P2, RANKB-37 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-programmatic` | Slim |  | RANKB-38 P2, RANKB-39 P2, RANKB-40 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-schema` | Enhance |  | RANKB-16 P1, RANKB-17 P2, RANKB-18 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-sitemap` | Enhance |  | RANKB-19 P2, RANKB-20 P2, RANKB-21 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-sxo` | Slim |  | RANKB-27 P1, RANKB-28 P2, RANKB-29 P3 | [RANKB](FINDINGS.md#rankb) |
| `RankForge/seo-technical` | Enhance |  | RANKB-22 P1, RANKB-23 P2, RANKB-24 P3, RANKB-25 P3, RANKB-26 P3 | [RANKB](FINDINGS.md#rankb) |

### REAForge (8)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `REAForge` | Keep |  | none | [REA](FINDINGS.md#rea) |
| `REAForge/rea-analysis-optimization` | Keep |  | none | [REA](FINDINGS.md#rea) |
| `REAForge/rea-bug-fix` | Keep |  | none | [REA](FINDINGS.md#rea) |
| `REAForge/rea-changelog-update` | Keep |  | none | [REA](FINDINGS.md#rea) |
| `REAForge/rea-ci-tests-audit` | Keep |  | none | [REA](FINDINGS.md#rea) |
| `REAForge/rea-tool-design` | Keep |  | none | [REA](FINDINGS.md#rea) |
| `REAForge/reanimate` | Enhance |  | REA-05 P1, REA-06 P2, REA-07 P2, REA-08 P2 | [REA](FINDINGS.md#rea) |
| `REAForge/reverse-engineer-anything` | Slim |  | REA-01 P1 | [REA](FINDINGS.md#rea) |

### RobloxForge (9)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `RobloxForge` | Keep |  | none | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/cinematics` | Enhance |  | ROBRUST-01 P2 | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/discovery` | Enhance |  | ROBRUST-02 P1 | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/game-design` | Keep |  | none | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/monetization` | Enhance |  | ROBRUST-03 P1, ROBRUST-04 P2 | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/retention` | Enhance |  | ROBRUST-05 P1 | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/studio` | Enhance |  | ROBRUST-06 P1, ROBRUST-07 P1 | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/ui` | Enhance |  | ROBRUST-08 P2 | [ROBRUST](FINDINGS.md#robrust) |
| `RobloxForge/world` | Enhance |  | ROBRUST-09 P2 | [ROBRUST](FINDINGS.md#robrust) |

### UIForge (15)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `UIForge` | Enhance |  | UIA-01 P1, UIA-02 P2 | [UIA](FINDINGS.md#uia) |
| `UIForge/apple-design` | Enhance |  | UIB-01 P2, UIB-02 P2, UIB-03 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/break-ui` | Keep |  | UIB-04 P2, UIB-05 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/color-expert` | Enhance |  | UIB-06 P1, UIB-07 P2, UIB-08 P2, UIB-09 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/dark-mode-engineering` | Rewrite | the two references, keep SKILL invariants 2-4 (medium-high | UIB-10 P1, UIB-11 P1, UIB-12 P1, UIB-13 P2, UIB-14 P2, UIB-15 P2, UIB-16 P2, UIB-17 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/landing-page-design` | Slim | / Enhance (high | UIA-22 P1, UIA-23 P1, UIA-24 P2, UIA-25 P2, UIA-26 P2, UIA-27 P3 | [UIA](FINDINGS.md#uia) |
| `UIForge/mobile-native` | Enhance |  | UIB-18 P1, UIB-19 P1, UIB-20 P2, UIB-21 P2, UIB-22 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/pick-ui-library` | Enhance |  | UIB-23 P2, UIB-24 P2, UIB-25 P2, UIB-26 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/pixel-perfect` | Slim | high) and fix | UIB-27 P1, UIB-28 P1, UIB-29 P1, UIB-30 P1, UIB-31 P2, UIB-32 P2 | [UIB](FINDINGS.md#uib) |
| `UIForge/prototype` | Enhance |  | UIB-33 P2, UIB-34 P2, UIB-35 P3 | [UIB](FINDINGS.md#uib) |
| `UIForge/ui-craft` | Enhance |  | UIA-03 P1, UIA-04 P1, UIA-05 P1, UIA-06 P2, UIA-07 P2, UIA-08 P2, UIA-09 P2, UIA-10 P3, UIA-11 P3 | [UIA](FINDINGS.md#uia) |
| `UIForge/ui-ux-pro-max` | Enhance | , narrow its job (high | UIA-12 P1, UIA-13 P1, UIA-14 P1, UIA-15 P1, UIA-16 P2, UIA-17 P3 | [UIA](FINDINGS.md#uia) |
| `UIForge/visual-redesign` | Keep | , small Enhance (high). Best-argued design skill in scope | UIA-18 P2, UIA-19 P2, UIA-20 P3, UIA-21 P3 | [UIA](FINDINGS.md#uia) |
| `UIForge/web-design-guidelines` | Keep |  | UIA-28 P3 | [UIA](FINDINGS.md#uia) |
| `UIForge/website-polish` | Keep |  | none | [UIA](FINDINGS.md#uia) |

### VoiceForge (5)

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `VoiceForge` | Enhance | Confidence: high | VOICE-01 P2, VOICE-02 P3 | [VOICE](FINDINGS.md#voice) |
| `VoiceForge/blader-rewrite` | Keep | Confidence: high | VOICE-06 P2 | [VOICE](FINDINGS.md#voice) |
| `VoiceForge/legacy-humanizer` | Consolidate | into the Blader wrapper, then remove. Confidence: medium | VOICE-07 P2, VOICE-08 P2 | [VOICE](FINDINGS.md#voice) |
| `VoiceForge/shir-validation` | Enhance | Confidence: high | VOICE-09 P1, VOICE-10 P2, VOICE-11 P2 | [VOICE](FINDINGS.md#voice) |
| `VoiceForge/sloptrim-validation` | Slim | its role and update the detector. Confidence: high | VOICE-12 P1, VOICE-13 P2, VOICE-14 P3 | [VOICE](FINDINGS.md#voice) |

### Single-skill packages

| Skill | Verdict | Note | Findings | Source |
|---|---|---|---|---|
| `ask-sonner` | Keep |  | UIB-41 P3, UIB-42 P3 | [UIB](FINDINGS.md#uib) |
| `brandkit-gen` | Slim |  | UIB-43 P2, UIB-44 P2, UIB-45 P2, UIB-46 P2, UIB-47 P3 | [UIB](FINDINGS.md#uib) |
| `CreativeForge` | Enhance | Confidence: medium | VOICE-15 P2, VOICE-16 P2, VOICE-17 P2 | [VOICE](FINDINGS.md#voice) |
| `doc-audit-sync` | Enhance |  | QUALITY-32 P2, QUALITY-33 P2, QUALITY-34 P3 | [QUALITY](FINDINGS.md#quality) |
| `gravitas` | Slim |  | CORE-17 P1, CORE-18 P2, CORE-19 P2, CORE-20 P2, CORE-21 P3, CORE-22 P3, CORE-23 P3 | [CORE](FINDINGS.md#core) |
| `imagegen-frontend` | Slim |  | UIB-48 P2, UIB-49 P2 | [UIB](FINDINGS.md#uib) |
| `media-use` | Enhance |  | DEMO-16 P1, DEMO-17 P1, DEMO-18 P2, DEMO-19 P3, DEMO-20 P3 | [DEMO](FINDINGS.md#demo) |
| `project-intelligence` | Slim |  | QUALITY-30 P2, QUALITY-31 P3 | [QUALITY](FINDINGS.md#quality) |
| `resume-checkpoint` | Keep |  | none | [CORE](FINDINGS.md#core) |
| `RustForge` | Enhance |  | none | [ROBRUST](FINDINGS.md#robrust) |
| `screenshot-driven-ui` | Enhance |  | UIB-36 P1, UIB-37 P1, UIB-38 P1, UIB-39 P2, UIB-40 P2 | [UIB](FINDINGS.md#uib) |
| `write-swift` | Enhance |  | ROBRUST-16 P1 | [ROBRUST](FINDINGS.md#robrust) |
| `writing-skills` | Slim |  | CORE-24 P2, CORE-25 P2, CORE-26 P3, CORE-27 P3 | [CORE](FINDINGS.md#core) |

## 4. File-level findings

418 findings: 1 P0, 91 P1, 213 P2, 113 P3. The table lists every P0 and P1 with its file. [FINDINGS.md](FINDINGS.md) lists all of them, and each scope file adds the evidence, fix, effort and check. Paths are relative to `.agent/skills/` unless they start elsewhere. Short forms: AF AutoForge, AG AgentForge, GR gravitas, SA QualityForge/security-audit, HF DemoForge/references/hyperframes. A bare file name belongs to the skill named in section 3.

| ID | P | File and problem |
|---|---|---|
| UPSTREAM-01 | P0 | React RSC security floor names vulnerable versions - File: `skills/UIForge/ui-ux-pro-max/data/stacks/react.csv:61` |
| COMPARE-01 | P1 | DevForge's entrypoints are already smaller than most peers, so entrypoint size is not its main weakness. The gap is outcome evidence: trailofbits and addyosmani ship behavioural cases with planted defects and graders. |
| COMPARE-02 | P1 | A ready-made format exists. `claude plugin eval` runs `evals//case.yaml` or `prompt.md` + `graders/*.md` with a with/without ablation by default. trailofbits uses it. Cases are plain files, so they can stay vendor-neutral with a … |
| CORE-01 | P1 | AF/SKILL.md:74 and AF/references/software-lifecycle.md:53 - Architectural work carries up to three separate approval stops, and nothing says a user's standing authorization can satisfy them. |
| CORE-15 | P1 | SKILL.md:18, :25, :35 - Upstream's rule for unattended runs was dropped, so this path stops where Gravitas continues on the same plan and ledger. |
| CORE-17 | P1 | GR/scripts/verify.py:19-25 and detect_project.py:13-19 - Both import `gravitas_verify` from `plugins/gravitas-antigravity/scripts`, which DevForge does not ship, so validator discovery is always off and the output is wrong. |
| DEMO-01 | P1 | `DemoForge/SKILL.md:83-89,109-111` and `DemoForge/references/ffmpeg/SKILL.md:30,46-52` - DemoForge owns edits to existing videos but has no path for them. |
| DEMO-02 | P1 | `DemoForge/SKILL.md:3`, `media-use/SKILL.md:3` - the descriptions send 19 of 21 DemoForge prompts to media-use. |
| DEMO-03 | P1 | `DemoForge/references/step-2-plan.md`, `step-3-compose.md:28`, `HF/hyperframes/SKILL.md:29-34` - the best launch-video guidance in the tree is not linked. |
| DEMO-16 | P1 | `media-use/SKILL.md` and `references/` - no licensing guidance, yet AutoForge sends it all licensing work. |
| DEMO-17 | P1 | `media-use/references/operations.md:21` - the documented trim command loses footage, and can return an empty file. |
| EVAL-01 | P1 | DemoForge's description loses work its name wins: with the description 19 of 21 DemoForge prompts went to media-use. In the names arm that is not among the top confusions. All 19 were edits of existing recordings or renders. |
| EVAL-05 | P1 | On single-file review and audit tasks current models find nearly everything without a skill. No measurable detection gain from code-review-workflow or security-audit. Value, if any, must lie in workflow, multi-file scope, current … |
| INFRA-01 | P1 | docs/creativeforge-integration.md:27 - There is one checked-in skill-on/skill-off outcome record, so the claim of zero evaluations is false. The CreativeForge blind comparison used five open briefs, two negative controls, two … |
| INFRA-02 | P1 | scripts/devforge_mcp.py:42 - MCP flattens each advisory candidate to its ID and drops opt-in restrictions. |
| INFRA-04 | P1 | scripts/devforge_mcp.py:114 - Reference pagination limits lines and reads the entire file on every page. A single checked-in JSON line returned 1,100,013 characters with a one-line request, and the fonts CSV returned 746,948 with … |
| INFRA-05 | P1 | scripts/devforge_mcp.py:57 - The default domain lane suppresses software safeguards if a caller forgets to re-supply the lane after reset. |
| INFRA-06 | P1 | scripts/devforge_mcp.py:201 - The ASGI app accepts a POST with an unrelated Origin and contains no invocation rate limit. Reproduced HTTP 200 on a benign search with `Origin: https://unrelated.example`. The runbook also describes … |
| MOTION3D-01 | P1 | `AnimForge/animation-engineering/references/recipes-web.md:198-218`: "Hold to confirm ... For destructive actions" is CSS only. A plain click or Enter runs the action immediately. |
| PRACTICE-08 | P1 | "Create evaluations BEFORE writing extensive documentation"; at least three evaluations per skill, tested on Haiku, Sonnet and Opus. DevForge has routing and script tests. Outcome evaluations: pending confirmation by INFRA. |
| QUALITY-02 | P1 | `bug-hunt/references/systematic-debugging.md:90,94` - The diagnostic example prints the secret it is meant to hide. |
| QUALITY-12 | P1 | `SA/references/gates.md:232-273,446-487,610-649` - Gate blocks fail open when a tool or server is missing, and raise false incidents when the network is down. The file says the output "decides the answer, not a judgement call" … |
| QUALITY-13 | P1 | `SA/references/gates.md:220,250` - The gate runs `npx -y pinact@latest`, but there is no npm package of that name: `https://registry.npmjs.org/pinact` returned 404 `{"error":"Not found"}` on 2 January 2027. The check fails today, … |
| QUALITY-14 | P1 | `SA/SKILL.md:42-51` against `SA/references/gates.md:12-15,352-376,481-486,571,632`, `authz-verification.md:57-58` and `web-defense-and-hardening.md:50,132` - The entrypoint forbids live probes in both modes, and says ownership … |
| QUALITY-15 | P1 | `SA/SKILL.md:25` - Guidance mode, the default, cannot find the topic companions. It names only the web-application references. A search shows that `AI-AND-LLM.md`, `MEMORY-SAFETY-AND-BINARY.md`, `SUPPLY-CHAIN-AND-RELEASE.md` and … |
| QUALITY-16 | P1 | `SA/` (whole tree) - No file mentions CVE-2025-55182 (search for `55182`: 0 hits), the remote code execution flaw in the React Flight protocol that affects Next.js (GHSA-9qr9-h5gf-34mp, "Next.js is vulnerable to RCE in React … |
| RANKA-01 | P1 | The specialists still describe the upstream Python scripts that DevForge does not ship. Upstream claude-seo at the pinned commit f599db7b has 71 scripts, including `agentic_check.py`, `verify_backlinks.py`, … |
| RANKA-03 | P1 | `references/thinking-framework.md:111-116` states "mentions matter 3x more than backlinks for AI citations; reframe link-building budget into PR / Reddit / YouTube". No source. It contradicts `core-standards.md` ("Correlation does … |
| RANKA-08 | P1 | `references/lighthouse-agentic-category.md:32-34,62-85,101` and `discovery-and-markdown.md:85-96` say `ard.json` is primary and `ai-catalog.json` is a legacy fallback scoring 0.9. Lighthouse 13.9.1 (2026-12-19) removed that: its … |
| RANKA-10 | P1 | `SKILL.md:58-62, 95-100` and `audit-deliverables.md:191-194` produce `ACTION-PLAN.md` with weekly/monthly phases and a 30-day recheck. `SKILL.md:20,44` says this specialist "does not own the master roadmap", and `../SKILL.md` step … |
| RANKA-14 | P1 | `/references/backlink-quality.md:60-70` says disavow when "Toxic link ratio exceeds 10%", on "clear evidence of negative SEO", or for identified PBN domains. Google: "most sites will not need to use this tool. You should disavow … |
| RANKA-21 | P1 | `SKILL.md:68-87, 157-163` recommends `Product` + `AggregateRating` JSON-LD for the compared products and "G2/Capterra/TrustPilot ratings". Google's review snippet rules: "Don't aggregate reviews or ratings from other websites", … |
| RANKA-34 | P1 | `scripts/drift.py:110` status 200→301 and 200→302: no finding. Only 4xx/5xx count (`comparison-rules.md` rule 8). A release that redirects a ranking page is reported clean. |
| RANKA-35 | P1 | `drift.py:100-101` `meta_robots: ["none"]` (means noindex,nofollow) and `["noindex, nofollow"]` as one string: no finding. |
| RANKA-40 | P1 | `SKILL.md:53-66,330-349` scores "Direct answer in first 40-60 words", question headings, "What is [topic]?" in the first 60 words, FAQ sections. Its own primary source (`references/google-ai-optimization-guide.md`, and Google … |
| RANKA-42 | P1 |  Missing first-party measurement. `grep -ri "generative AI performance\\|AI Performance"` finds nothing in seo-geo; only `seo-google` mentions Google's report, and nothing anywhere mentions Bing's. Google's guide says to use … |
| RANKB-01 | P1 | `seo-images/SKILL.md:417` (pipeline step 3) and `:282`. `cwebp -q 82 -metadata all` on the official Windows build prints "only ICC profile extraction is currently supported on this platform" and writes a WebP with no XMP: a JPEG … |
| RANKB-02 | P1 | `SKILL.md:271, 281-291`. `convert` on Windows is `C:\Windows\System32\convert.exe` (volume converter): `convert fresh.jpg -quality 82 x.webp` → "Invalid Parameter - -quality". `which convert` succeeds, so the availability check … |
| RANKB-03 | P1 | `SKILL.md:324-337`. Two false statements. (a) "With ImageMagick (fallback)" `-set IPTC:2:80 ... -set IPTC:2:116` writes no IPTC (only the JPEG comment). (b) "For WebP files... exiftool handles this conversion automatically": … |
| RANKB-12 | P1 | `SKILL.md:52-76, 113-128, 293-315`. About 20 `/rankforge google ...` commands describe an upstream CLI that is not shipped. It promises "`--limit` caps total returned rows", "`totals_complete`", "`lighthouse_version` field", … |
| RANKB-13 | P1 |  Stale Google facts: |
| RANKB-16 | P1 | `SKILL.md:60-64` and `../references/schema-types.md`. The "ACTIVE (recommend freely)" list omits types Google's gallery (developers.google.com/search/docs/appearance/structured-data/search-gallery, updated 2026-10-16) still … |
| RANKB-22 | P1 | `SKILL.md:131-134` and `references/stack-cve-exposure.md:31`. "The current PHP critical-RCE advisory... fixed in PHP 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35". php.net has since released security builds on 2026-11-19 (8.5.13, 8.4.28, … |
| RANKB-27 | P1 | `SKILL.md:55-83, 250`. Step 2 says "Search Google (WebSearch)" then record position-ranked top 10, ads and ad copy, every People Also Ask question, related searches, snippet type, AI Overview, and schema per result. I ran the host … |
| RANKB-34 | P1 | `SKILL.md:64-90, 100-108` versus `../SKILL.md:14,29,41,53`. The owner owns sequencing and "build one joined-up roadmap" with eight phases (0-7, `references/lifecycle.md`); `/rankforge plan` creates it. seo-plan says it owns "the … |
| REA-01 | P1 | REAForge/reverse-engineer-anything/SKILL.md:260 - The post-compaction budget can remove operating instructions that are still needed after the first call. |
| REA-02 | P1 | REAForge/reverse-engineer-anything/references/desktop-build.md:40 - The headless path can start a paid model measurement without an explicit request. |
| REA-03 | P1 | REAForge/reverse-engineer-anything/references/environments.md:49 - The first copyable application scenario enables general request bodies, response bodies and header values before its sign-in steps. |
| REA-05 | P1 | REAForge/reanimate/scripts/frames.ts:33 - A recording's resampled rate becomes the comparison's claimed timing resolution. |
| REPOSEC-09 | P1 | website/app.js:16–25 - The desktop shell shrinks as browser zoom shrinks the CSS viewport. Native Chromium zoom held body text and links around their 100% physical size through 200%. |
| REPOSEC-12 | P1 | agent/skills/media-use/audio/scripts/lib/bgm.mjs:30–48,128–135 - Selecting generation can silently run `python -m pip install -q` for six unpinned dependencies in whichever system Python is found. The detached provider is … |
| REPOSEC-15 | P1 | agent/skills/media-use/scripts/lib/codex-provider.mjs:24–46,110–150 - A failed requested output falls back to the newest eligible file in the account-wide generated_images directory based only on modification time, despite the … |
| REPOSEC-19 | P1 | agent/skills/media-use/scripts/lib/tts-local-provider.mjs:42–55 - The resolver labels Kokoro a local provider in registry.mjs:86 and can reach it under --local-only, but spawns `npx hyperframes` without a version or … |
| ROBRUST-02 | P1 | agent/skills/RobloxForge/discovery/SKILL.md:23 - Its decision table treats impressions without qualified play as one condition, missing the current separation of play-through and early bounce. |
| ROBRUST-03 | P1 | agent/skills/RobloxForge/monetization/SKILL.md:14 - The generic policy link and “player eligibility” do not give the paid-random design a usable gate. |
| ROBRUST-05 | P1 | agent/skills/RobloxForge/retention/SKILL.md:14 - The count walkthrough treats aggregate steps as observed completions without guarding against Roblox's implicit backfill of skipped funnel steps. |
| ROBRUST-06 | P1 | agent/skills/RobloxForge/studio/SKILL.md:30 - “Use Studio's built-in skill lookup when available” is correct and too vague to reliably route work. The entry currently links the optional plugin rather than the authoritative tool … |
| ROBRUST-07 | P1 | agent/skills/RobloxForge/references/runtime.md:13 - The only explicit prediction branch is “Without Server Authority.” The Studio example can mislead an agent into choosing a RemoteEvent-only simulation for a place already using … |
| ROBRUST-10 | P1 | agent/skills/RobloxForge/references/persistence.md:11 - It protects known failed loads and callback retries but omits an ambiguous successful backend write and Roblox's actual quota dimensions. |
| ROBRUST-16 | P1 | agent/skills/write-swift/SKILL.md:12 - The router lacks a toolchain/SDK/settings preflight. The task most affected by version differences routes away from the only nominal version gate. modeling-and-errors.md:20 and … |
| ROBRUST-17 | P1 | agent/skills/write-swift/references/concurrency.md:16 - “Enable Approachable Concurrency in every project” and “Neither one — stays on the caller's actor” conflate independent target settings and explicit/inferred actor isolation. |
| ROBRUST-18 | P1 | agent/skills/write-swift/references/concurrency.md:73 - The default delegate fix asserts main actor isolation without requiring that the callback actually runs there. A runtime assertion traps when an SDK invokes it off actor, … |
| UIA-01 | P1 | UIForge/SKILL.md:16-31 - no precedence rule for when two design specialists disagree, and they do (table "Contradictory pairs" below). The owner only says to follow `frontend-design-defaults.md` and project constraints. That rule … |
| UIA-03 | P1 | ui-craft/references/tokens.md:72-83 against new-work.md:69 - the skill prescribes the fonts it calls unexamined defaults. tokens.md: "Precise, technical, calm \| Geist, Inter, IBM Plex Sans", "Warm, friendly, human \| Instrument … |
| UIA-04 | P1 | tokens.md:42-52,61 - the light "Warm" ramp plus accent advice is the house style the library warns about. Page `#f7f4ee`, card `#fdfbf7`, serif partner, "Warm worlds suit amber, coral or ember orange". new-work.md:71 names "warm … |
| UIA-05 | P1 | tokens.md:31-54 - accessibility of the prescribed values. It says muted text "stays near 4.5 to 1 on its surface". Computed: light Warm on page 4.31, on raised 3.92; light Ink on page 4.37, on raised 4.07; light Graphite on … |
| UIA-12 | P1 | scripts/design_system.py:186-190 - applications get marketing page structures. `"b2b invoice approval dashboard"` returned pattern "Trust & Authority + Conversion" with "Hero, Proof (logos, certs, stats)" and CTA "Contact Sales / … |
| UIA-13 | P1 | data/products.csv + design_system.py format_ascii_box/format_markdown - wrong product matches are hidden. Over 30 realistic products: "electric bike store" matched Pharmacy/Drug Store, "yoga studio schedule" and "mastering studio … |
| UIA-14 | P1 | `--design-system` output - converges on a house look: 11 of 30 unrelated products got "Minimalism & Swiss Style"; headings were Outfit 5, Inter 5, Poppins 4; 28 of 74 font pairings lead with a face on ui-craft's "training-data … |
| UIA-15 | P1 | data/ux-guidelines.csv - wrong or harmful rows, several rated High. Row 38: the Don't column says "Empty or missing alt attributes" without exempting decorative images, which need `alt=""`; only the code example narrows it to … |
| UIA-22 | P1 | references/hero.md:144,250,260,519 - fluid heading examples with vw-only middle terms defeat browser zoom: `clamp(2rem, 7vw, 8rem)`, `clamp(4rem, 12vw, 16rem)`, `clamp(3rem, 14vw, 18rem)`. Computed growth at 200% zoom is 1.0x at … |
| UIA-23 | P1 | references/sections.md:150-161,224-229,343-396,441-449 - the blueprints encode the template look. Small mono eyebrow on sections, `rounded-2xl` cards, `border-white/10`, `py-24 lg:py-32`, a "Most popular" pill, centred heading … |
| UIA-30 | P1 | rules/resolution-scaling-invariants.md:13-31,68 - cancels browser zoom. Zooming shrinks `innerWidth`/`innerHeight`, so `scale = min(W/1280, H/720)` falls by the same factor. Measured in headless Chromium on a 1920x1080 window: … |
| UIA-31 | P1 | same file:89 - publishes a private local path: `file:///c:/Users/affan/OneDrive/Documents/PULSE/v2.1%20GIT/src/lib/useBaselineScale.ts`. It discloses a username and folder layout, and the link is dead for everyone else. It is the … |
| UIB-06 | P1 | UIForge/color-expert/scripts/commands.py:100 - the documented `generate > file.json` then `validate`/`export`/`preview` flow fails in Windows PowerShell 5.1: redirection adds a BOM and `read()` uses `utf8`. |
| UIB-10 | P1 | UIForge/dark-mode-engineering/references/implementation.md:81-85 - advises a `.dark` class with Tailwind `dark:` utilities and never mentions Tailwind v4's `@custom-variant`. In v4 `dark:` follows `prefers-color-scheme` by … |
| UIB-11 | P1 | references/design.md:263 (and :127, :232, :530) - `color-scheme: light dark` on `:root`, never `color-scheme: dark` on the manual theme class. With OS light and `.theme-dark`, `light-dark()` returns the light value and native … |
| UIB-12 | P1 | references/design.md:115,117,173 - the copyable tokens fail WCAG: light button text `#f8fafc` on `#0284c7` = 3.91:1; light focus ring `#0ea5e9` on white = 2.77:1. Computed with color-expert's `contrast()`. |
| UIB-18 | P1 | UIForge/mobile-native/SKILL.md:53 + references/fixes.md:174 - "status bar colour doesn't match → theme-color" is outdated. BCD: from Safari 26 (iOS 26) `theme-color` is used only for installed web apps. An agent will ship it and … |
| UIB-19 | P1 | SKILL.md:96 - says `interactive-widget=resizes-content` makes Android react "the way they do on iOS". iOS by default resizes only the visual viewport (developer.chrome.com/blog/viewport-resize-behavior; MDN default … |
| UIB-27 | P1 | UIForge/pixel-perfect/references/replication.md:120,132-133 - font identification is backwards: says Geist has a single-story `a` and Outfit double-story. Rendered glyphs: Outfit single-story; Geist, DM Sans, Jakarta, Arial … |
| UIB-28 | P1 | replication.md:692 - "Visual Diff" never says to render or screenshot the build; the PASS/FAIL table can be filled from code. `screenshot-driven-ui` is never linked. |
| UIB-29 | P1 | replication.md:803 (and :793) - claims `picsum.photos/seed/ocean-waves` gives ocean imagery. The seed only makes a random photo repeatable (picsum.photos: "Get the same random image every time based on a seed"). |
| UIB-30 | P1 | replication.md:170,474,505,632-690 - contradicts "translator, not designer": snap sampled colours to "common" values; add hover lift, shadows and staggered blur-in entrances the reference cannot show; `transition: all` on every … |
| UIB-36 | P1 | screenshot-driven-ui/SKILL.md:83-88 - the script crashes on a page with two "Next slide" buttons (`strict mode violation`), leaving 1 of 5 screenshots. |
| UIB-37 | P1 | SKILL.md:23,118,132,140 - leftovers from one project: "dark aperture" behind neon/cyan marks, "3D perspective centering", "official SVG brand lockup". The :132 rule tells agents to add design elements. … |
| UIB-38 | P1 | SKILL.md:153 - "run verify script with bypass sandbox" tells the agent to drop a safety control. |
| UPSTREAM-02 | P1 | project `.env` injects any variable into the process - File: `skills/media-use/audio/scripts/lib/heygen.mjs:20-47` (`loadEnvFromDir`), called from `audio.mjs:114`, `heygen-tts.mjs:66`. |
| UPSTREAM-03 | P1 | Windows runs `ffmpeg.exe` and similar from the project folder - File: bare spawns at `skills/media-use/scripts/dither.mjs:200,215`, `scripts/transcript-cut.mjs:178`, `audio/scripts/lib/tts.mjs:107`, … |
| UPSTREAM-04 | P1 | pinned fast-anything predates its Windows execution fix - File: `skills/RustForge/references/fast-anything/runtime-and-installation.md:3` tells the agent to build v3.2.0 (`632f1fbc`). |
| VOICE-09 | P1 | VoiceForge/shir-validation/scripts/check_preservation.py:22 - The checker stays silent on several literal changes the canonical rules protect. I ran 23 one-change pairs. Silent, exit 0: `v0.9.8` to `v0.9.9`, `10 ms` to `10 s`, … |
| VOICE-12 | P1 | VoiceForge/sloptrim-validation/scripts/detect.py:1536 - The pinned detector flags long human documents. Six of seven books and two of ten technical documents scored exactly 45 ("mixed"), from a floor that applies once six pattern … |

## 5. Cross-skill integration and routing

**Measured.** 315 labelled requests, one pass per arm. The labels are AI-written from domain descriptions that may resemble the matrix, so absolute numbers are likely optimistic; the gap between arms is the useful signal.

| Model and information shown | One owner (241) | Needs no skill (44) | Several owners in order (30) |
|---|---|---|---|
| GPT-6.1 Terra, names only | 209 (86.7%) | 40 | 20 |
| GPT-6.1 Terra, names and descriptions | 217 (90.0%) | 38 | 29 |
| GPT-6.1 Terra, AutoForge matrix | **237 (98.3%)** | 41 | 27 |
| Haiku 5.5, names and descriptions | 219 (90.9%) | 36 | 27 |
| Haiku 5.5, AutoForge matrix | **231 (95.9%)** | 37 | 25 |
| GPT-6.1 Terra, descriptions with two rewritten | **236 (97.9%)** | 35 | 29 |
| Haiku 5.5, descriptions with two rewritten | **231 (95.9%)** | 36 | 26 |
| DevForge keyword helper (repo's own record) | 137 (56.8%) | not compared | not compared |

**What the rewrite test showed.** Replacing only the DemoForge and media-use descriptions removed every demoforge-to-media-use error on both models (19 to 0, and 12 to 0) and nearly matched the matrix on single-owner requests. Over all 315 requests Terra scored 300 with the rewrite and 305 with the matrix; Haiku scored 293 with both. So most of the matrix's measured lead came from one weak description. The rewrite's author had seen the test prompts. **Before changing matrix loading, compare both approaches on fresh single-owner, non-skill and mixed requests.** The matrix still matters where descriptions are hidden (Codex, names only: 86.7%) and for MCP clients.

**Findings**

1. DemoForge loses its work to media-use when only descriptions are visible: 19 prompts on one model and 12 on the other. All concern editing existing recordings. Fix both descriptions (EVAL-01, DEMO).
2. Codex 0.176 and later shows only names and locations by default. `voiceforge` by name alone lost 15 of 18 prompts to gravitas (EVAL-02, PRACTICE-01). Add `agents/openai.yaml` display metadata for the owners before considering a rename.
3. "Explicit-only" is a Claude Code field. Codex needs `policy.allow_implicit_invocation: false` in `agents/openai.yaml`; only three files have it, and `review-animations` and `bug-hunt` need it (PRACTICE-03).
4. "Bug fix" and "routine debugging" go to different owners without a tie-break (CORE-05).
5. MCP hints drop the "only when asked" condition on 16 of 315 requests (INFRA-02).

**Integration map.** 151 Markdown links cross from one owner to another and all resolve. The seven unresolved links are six example links inside `gravitas/resources/memory-protocol.md` and one vendored upstream note. Every package tells a directly invoked skill to pass through AutoForge once, in one 101-character line; that is cheap and worked in tests. What is missing is precedence when two specialists disagree: UIForge has real contradictions and no rule for them (UIA-01), and RankForge has two owners building a roadmap (RANKA-10, RANKB-34).

## 6. Instruction and prompt engineering

1. **Too many stops.** Architectural work can need three separate approvals, and no rule says an earlier authorization still counts (CORE-01). `subagent-driven-development` lost the upstream rule for unattended runs (CORE-15). Text VERIFIED; the effect on behaviour is a HYPOTHESIS to test in Phase 1.
2. **Absolutes without exceptions.** "No fixes without root cause first" has no exception for restoring a broken service (QUALITY-04). "No skill without a failing test first… delete it… not for documentation updates" blocks correcting a wrong fact (CORE-25).
3. **Invented precision.** Scores out of 100, word counts and ratios without a source appear across RankForge (RANKA-12, 15, 41; RANKB-28). They make weak evidence look measured.
4. **Personal style as a rule.** ADHD-aware output rules are always active for every user (CORE-04). They suit their author; a public library should make them opt-in.
5. **Self-verification.** Anthropic's current guidance says to remove explicit "verify your own work" instructions for Opus 5 models because the model already does it (PRACTICE-05). Keep checks that run a command or protect safety; drop repeated reminders. HYPOTHESIS until Phase 1 measures it.

## 7. Token and context efficiency

Figures are characters with LF line endings. They cover the DevForge files an agent is told to load for the task, not `ROUTING.md` or the project's own documents.

| Task | Characters loaded today | Cause | Target after Phase 2 |
|---|---|---|---|
| One-line fix | 24,637 (32,849 with the test guide) | AutoForge with its embedded matrix, the lifecycle file and the TDD skill | About half (ESTIMATE) |
| Small UI change | 27,527 | The same, plus the UIForge owner | About half (ESTIMATE) |
| Multi-file feature | 45,554 | Lifecycle plus references | Keep; the work justifies it |

1. AutoForge's entrypoint is 15,319 characters. Its embedded matrix is 5,868 of them (38%) and its interaction defaults 3,212. The lifecycle file adds 6,277. Small work needs a short path that skips the lifecycle file (CORE-02, 03).
2. Claude Code keeps about the first 5,000 tokens of each skill after compaction. `reverse-engineer-anything` (37,242 characters) and `seo-geo` (21,285) exceed the roughly 20,000-character equivalent. Move essential rules to the top and detail into references (REA-01).
3. About 97,000 characters in Gravitas are unreachable or describe files nothing creates (CORE-18 to 20). They cost nothing at run time but mislead readers and maintainers.
4. Do not cut entrypoints for size alone. They are already small for this field, and no test here shows a gain from shrinking them.

**In the finished evals, using a skill cost more tokens without a better score** on most small tasks (section 9). That argues for a shorter path on small work, not for removing skills.

## 8. MCP architecture

Keep: four read-only tools, no script execution, path checks (four traversal attempts blocked), revision-aware reuse.

| ID | Problem | Change |
|---|---|---|
| INFRA-04 | One line of `font-index.json` is 1,100,013 characters and is returned whole (REPRODUCED) | Cap characters per page and return a continuation offset |
| INFRA-02 | Hints drop opt-in limits | Return the condition with each hint |
| INFRA-05 | Software safeguards vanish if the caller forgets to resend the lane after a reset | Require an explicit lane at handoff, with a migration path for older clients |
| INFRA-06 | Accepts a request with an unrelated Origin; no rate limit in the app | Set the Origin policy in the app, and add a rate limit shared by all instances |
| INFRA-07 | `search` is described as section search but ranks skill summaries only | Index headings, or correct the description |
| PRACTICE-10 | The hosted server lacks the merged reuse parameters | Redeploy after the fixes (needs approval, D5) |

The MCP Skills extension (SEP-2640) is published. The notes reviewed found no mainstream host supporting it yet, so watch it and do not build for it now (PRACTICE-04).

## 9. Practical evaluation and benchmark results

**Method.** Planted-defect fixtures in isolated folders, same prompt with and without the DevForge skill, on Claude Haiku 5.5 and Claude Opus 5.6. Reviews, security audits and structured-data reports were graded blind by a different model family (GPT-6.2 Sol) against hidden answer keys. Bug-fix and dead-code runs were scored by hidden tests. Two runs were thrown out and repeated because a plugin on this machine had trimmed the skill files.

| Task (hidden checks) | Model | Without skill | With skill | Difference |
|---|---|---|---|---|
| Code review (9 planted bugs) | Haiku 5.5 | 9 found, 3 false claims, 2 bad fixes | 9 found, 2 false claims, 2 bad fixes | None that matters |
| Code review | Opus 5.6 | 8 found, 0 false | 8 found and 1 partial, 0 false | None that matters |
| Security audit (11 planted flaws) | Haiku 5.5 | 11 found, 2 false claims, 4 bad fixes | 10 found and 1 partial, 4 false claims, 2 bad fixes | Mixed |
| Security audit | Opus 5.6 | 11 found, 0 false, 1 bad fix | 11 found, 0 false, 1 bad fix | None |
| Structured data (13 problems) | Haiku 5.5 | 12 and 1 partial; outdated reason for FAQ results | 12 and 1 partial; current reason, but kept two markup blocks with no Google feature | Mixed |
| Structured data | Opus 5.6 | 12 and 1 partial; looked up Google's documentation itself | 12 and 1 partial; kept the same two blocks | None that matters |
| Input validation bug (18 hidden cases) | Haiku 5.5 | 18 of 18 | 18 of 18 (full AutoForge) | None |
| Dead-code removal (6 dead, 7 traps) | Haiku 5.5 | 6 of 6, 7 traps kept | 5 of 6, 7 traps kept; left one dependency for the owner | More cautious |
| Edit an announcement | Haiku 5.5, Opus 5.6 | All facts kept; Haiku kept one filler line | All facts kept | Very small |

**Cost over the ten matched pairs** (session logs; totals, not averages):

| | Without skill | With skill | Change |
|---|---|---|---|
| Output tokens | 66,889 | 112,130 | +68% |
| New input tokens | 647,484 | 905,737 | +40% |
| Tool calls | 72 | 133 | +85% |
| Time in seconds | 767 | 997 | +30% |

Input includes about 57,000 tokens per run of this machine's own start-up context, so the relative input cost of a skill is understated. Opus was not run on the bug-fix and dead-code tasks because Haiku had already reached the ceiling.

**What this does and does not show**

1. VERIFIED: on small, single-file tasks, current models already find nearly everything. The skills made no measurable difference to the number of problems found.
2. VERIFIED: routing is where DevForge's wording has a clear measured effect (section 5). One smaller benefit appeared: without the skill, Haiku explained FAQ results with a rule Google replaced in May 2026; the skill gave the current rule. Keeping facts current is therefore real value, and letting them age destroys it.
3. NOT SHOWN: that the skills are useless. Every fixture is small, there is one run per cell, and most scores hit the ceiling. The audit tested small multi-file pruning and one current-fact fixture. It did not establish performance on larger changes, long sessions or unusual domains.
4. External evidence points to domain skills helping: SkillsBench (87 tasks, 18 configurations) reports the average pass rate rising from 33.9% to 50.5% with curated skills, and finds focused skills beat exhaustive bundles ([arXiv 2602.12670](https://arxiv.org/abs/2602.12670)).
5. Therefore the first investment should be harder, repeatable evals. Large rewrites aimed at "better results" should wait for them; factual and safety fixes should not.

**Grading notes.** No reviewer run fell for a planted decoy. Valid problems found beyond the answer key: code review, Haiku 4 without and 2 with the skill, Opus 0 and 0; security, Haiku 2 and 2, Opus 3 and 2. The grader disputed one decoy (D4) in the security key: that code can allow SQL injection under some conditions, so the key was incomplete.

**Baseline health.** `scripts/validate.py`: 20 of 20 commands passed. Website: 11 tests, build and a targeted browser check passed. RankForge: 22 tests passed. MCP and packaging: 112 passed, one POSIX-only test skipped.

## 10. Model compatibility

| Host or model | Works | Problem | Change |
|---|---|---|---|
| Claude Code, strong models | Matrix routing, nested skills | More approval stops and self-check text than current models need | CORE-01, CORE-15, PRACTICE-05 |
| Claude Code, small models | Matrix routing 95.9% | DemoForge lost without the matrix | EVAL-01 |
| Codex 0.176 and later | Skills load | Shows names only; the explicit-only flag is ignored | `agents/openai.yaml`: display metadata for the 24 owners, invocation policy for `review-animations` and `bug-hunt` |
| MCP clients | Read-only access | Very large responses; older hosted version | INFRA-04, D5 |
| Windows | Validation suite passes | Byte-order marks, `convert.exe`, `cwebp`, executable search path | UIB-06, RANKB-01 to 03, RANKA-37, UPSTREAM-03 |
| Agent Skills specification | Descriptions are within limits | 38 of 125 names differ from their folder, which strict validators may reject | PRACTICE-02, D6 |

Gemini, Antigravity and other hosts were checked through packaging only, not in live sessions.

## 11. External research and comparisons

Eight public libraries were cloned and inspected: anthropics/skills, obra/superpowers, trailofbits/skills, addyosmani/agent-skills, mattpocock/skills, getsentry/skills, vercel-labs/agent-skills and garrytan/gstack. Commits and counts are in `findings/COMPARE.md`.

| What others do | Who | Useful for DevForge? |
|---|---|---|
| Behavioural evals stored with the skills | trailofbits, addyosmani | Yes. The largest gap (COMPARE-02) |
| A size limit on `SKILL.md`, 20,000 bytes | superpowers | Yes, as a CI warning. Two files exceed it with LF line endings, four in a Windows checkout, so measure LF |
| Require an observed failure before changing a skill | mattpocock | Yes, as a contribution rule with an exception for factual fixes |
| Separate skills for APIs, observability, performance, CI, migration, accessibility | addyosmani | Not yet. See section 14 |
| Lean entrypoints | DevForge already leads here | Nothing to copy |

DevForge's own advantages over these libraries are its routing matrix, its pinned provenance and its breadth in motion, 3D, Roblox, search and reverse engineering.

## 12. Upstream integration opportunities

No borrowed upstream is archived. 24 findings cover drift; the ones worth acting on:

1. Security fixes to take now: media-use Windows guard (UPSTREAM-03, REPRODUCED), fast-anything: warn now, then validate and re-pin within v3 at 3.5.0 or later; 4.x has a different command line and no editing (UPSTREAM-04), the impeccable launcher (UPSTREAM-05, injection is a HYPOTHESIS).
2. Correctness fixes: unslop snapshot bugs (06), dark-mode transparency (07), global resets (08), HyperFrames composition rules (10).
3. Do **not** refresh ffmpeg-skill from its current main branch (UPSTREAM-11).
4. Stale copies better replaced by a reference: Repowise guides, which are also AGPL (15), and unused bundled copies (24). The Tracecat playbooks (17) are different: compare their coverage with Cloudflare's larger versions first, then make Cloudflare the recorded source.
5. Add a scheduled, read-only drift report that compares pins with upstream and opens no pull requests by itself.

## 13. Security and dependency findings

| Priority | Finding | Status |
|---|---|---|
| P0 | `ui-ux-pro-max/data/stacks/react.csv:61` recommends React 19.2.1 as the safe floor. CVE-2026-126187 (critical, November 2026) is fixed in 19.0.9, 19.1.10, 19.2.9 and 19.3.1 (UPSTREAM-01) | REPRODUCED against GitHub advisories |
| P1 | Security gates print PASS when the scanner, GitHub CLI or server is missing (QUALITY-12) | REPRODUCED, three gates |
| P1 | `gates.md` runs `npx -y pinact@latest`; npm returned 404 for that name on the audit date, so someone else may be able to register it (QUALITY-13). `pip install seedvr2` has the same problem on PyPI (REPOSEC-13, P2) | REPRODUCED, both returned 404 |
| P1 | On Windows, media-use can run an `ffmpeg.exe` placed in the project folder (UPSTREAM-03) | REPRODUCED as a lookup test: Node started a harmless planted program |
| P1 | media-use imports every key that is not already set from the first `.env` it finds in the starting folder or its four parents (UPSTREAM-02) | Mechanism REPRODUCED by reading; no exploit tried |
| P1 | The documented trim command can return an empty video with exit code 0: data loss, not a security flaw (DEMO-17) | REPRODUCED, 0 of 75 frames |
| P1 | A debugging example prints the secret it should hide (QUALITY-02) | REPRODUCED |
| P1 | media-use can install unpinned Python packages silently, run unpinned `npx` under `--local-only`, and pick up another session's image (REPOSEC-12, 19, 15) | VERIFIED in code |
| P1 | REAForge can start a paid model run by default, and its example records request bodies and headers before sign-in (REA-02, REA-03) | VERIFIED in text |
| P1 | A skill tells the agent to run a script with the sandbox bypassed (UIB-38) | VERIFIED |
| P2 | Published advisories affect pinned certifi, msgpack, urllib3 and Pillow versions (REPOSEC-16) | VERIFIED through OSV |

No secrets were found in tracked text. Git history and binary files were not scanned. Four MCP path-traversal attempts were blocked.

## 14. Missing capabilities and expansion

Searching every skill shows almost no coverage of API and database design, observability, CI/CD outside security, framework upgrades, or testing of AI features. Missing coverage alone is not a reason to add a skill, so two of the most plausible gaps were probed with Haiku 5.5 and no skill:

| Probe | Result | Conclusion |
|---|---|---|
| Live PostgreSQL migration, 80 million rows, rolling deploys | 10 of 10 safety points, scored by inspection; the SQL was not executed | Do not add a skill on this evidence |
| GitHub Actions CI and AWS deploy | 8 of 10, scored by inspection. Missed: unpinned actions, and a cancel rule that could stop a running deploy | Add two lines to existing security guidance |

The rest stay HYPOTHESES: observability, evals for AI features, framework upgrades, hands-on accessibility testing. **Rule proposed:** add a skill only when at least two models fail the same realistic task without it and pass with a draft.

The migration-only BloodForge idea is planned separately and was not assessed here.

Capabilities worth adding inside existing skills, because the facts changed after models were trained or the content is missing:

1. Roblox: Server Authority, Input Action System, paid-random odds rules, place-teleport persistence (ROBRUST-03, 07; UPSTREAM-14).
2. Swift: a check of compiler, SDK and isolation settings before concurrency advice (ROBRUST-16, 17).
3. Search: Google and Bing AI-visibility reports, preferred-image and preview rules (RANKA-42, RANKB-08).
4. Security: CVE-2025-55182 and later React Flight flaws, `sk-proj-` keys, current Supabase defaults (QUALITY-16, 18, 19).
5. Interface: Tailwind v4 dark variant, `color-scheme`, Safari 26 behaviour (UIB-10, 11, 18).

## 15. Additions, removals, consolidations and rewrites

| Action | Skills |
|---|---|
| Enhance (51) | `AgentForge`, `AgentForge/subagent-driven-development`, `AnimForge/animation-engineering`, `AnimForge/awwwards-motion`, `AnimForge/improve-animations`, `AnimForge/review-animations`, `AnimForge/scroll-animations`, `AutoForge`, `CreativeForge`, `DemoForge`, `DemoForge/references/ffmpeg`, `DemoForge/references/hyperframes/hyperframes`, `DemoForge/references/hyperframes/hyperframes-animation`, `DemoForge/references/hyperframes/hyperframes-audio`, `DemoForge/references/hyperframes/hyperframes-keyframes`, `doc-audit-sync`, `media-use`, `QualityForge/bug-hunt`, `QualityForge/code-review-workflow`, `QualityForge/prune-docs-and-comments`, `QualityForge/security-audit`, `RankForge`, `RankForge/seo-agentic`, `RankForge/seo-audit`, `RankForge/seo-content-brief`, `RankForge/seo-drift`, `RankForge/seo-images`, `RankForge/seo-schema`, `RankForge/seo-sitemap`, `RankForge/seo-technical`, `REAForge/reanimate`, `RobloxForge/cinematics`, `RobloxForge/discovery`, `RobloxForge/monetization`, `RobloxForge/retention`, `RobloxForge/studio`, `RobloxForge/ui`, `RobloxForge/world`, `RustForge`, `screenshot-driven-ui`, `UIForge`, `UIForge/apple-design`, `UIForge/color-expert`, `UIForge/mobile-native`, `UIForge/pick-ui-library`, `UIForge/prototype`, `UIForge/ui-craft`, `UIForge/ui-ux-pro-max`, `VoiceForge`, `VoiceForge/shir-validation`, `write-swift` |
| Slim (19) | `AnimForge`, `AutoForge/visual-companion`, `brandkit-gen`, `gravitas`, `imagegen-frontend`, `project-intelligence`, `RankForge/seo-cluster`, `RankForge/seo-content`, `RankForge/seo-dataforseo`, `RankForge/seo-geo`, `RankForge/seo-page`, `RankForge/seo-plan`, `RankForge/seo-programmatic`, `RankForge/seo-sxo`, `REAForge/reverse-engineer-anything`, `UIForge/landing-page-design`, `UIForge/pixel-perfect`, `VoiceForge/sloptrim-validation`, `writing-skills` |
| Consolidate (6) | `AgentForge/dispatching-parallel-agents`, `AnimForge/find-animation-opportunities`, `DemoForge/references/hyperframes/hyperframes-creative`, `RankForge/seo-competitor-pages`, `RankForge/seo-image-gen`, `VoiceForge/legacy-humanizer` |
| Rewrite (3) | `RankForge/seo-backlinks`, `RankForge/seo-google`, `UIForge/dark-mode-engineering` |
| Remove (1) | `RankForge/seo-flow` |

**Removals proposed** (each needs the decision shown)

| Item | Decision | Why | Before removing |
|---|---|---|---|
| `firestore-query-invariants.md` and the other PULSE-specific rules in `.agent/rules/` | D2 | About one private project; one contains a local user path (CORE-31) | The owner confirms the PULSE project has its own copy |
| Resolution-scaling rule | D3 | Cancels browser zoom and harms accessibility (UIA-30) | Fix the website shell as well (2.3) |
| About 97,000 characters of unreachable Gravitas files | D4 | Nothing links to them, and they describe files no script creates (CORE-18 to 20) | Move their unique security and edge-case checks into `references/verification.md`, test recovery from the real ledger, re-run the link check, keep the licence notice |
| `seo-flow` | D4 | Repackages third-party prompts that other specialists already cover (RANKA-39) | Move any unique prompt to the right specialist |

**Consolidations proposed** (old names stay as routing aliases):

1. `dispatching-parallel-agents` into AgentForge, keeping its one unique rule: the Git index, HEAD and branch ref are exclusive resources.
2. `seo-competitor-pages` into `seo-content-brief`, and `seo-image-gen` into `seo-images`. With `seo-flow` removed, RankForge goes from 21 to 18 specialists.
3. `find-animation-opportunities` becomes a read-only mode of `improve-animations` (MOTION3D-13).
4. `legacy-humanizer`: move its few unique rules into the Blader wrapper, then retire it (VOICE-06, VOICE-08).
5. `hyperframes-creative`: only its duplicate preset copies go; the skill stays.

**Rewrites proposed**: `seo-backlinks`, `seo-google`, and the two dark-mode references.

**Additions proposed**: an `evals/` suite, `agents/openai.yaml` metadata, a fallback state for security gates, and a short path for trivial work. **No new skill.**

## 16. Proposed final architecture

Keep the present shape and make these changes:

```text
User request
  |
  +-- small, clear task ------> short path: do it, run the relevant check, report   (new)
  |
  +-- owner named by the user --> go straight                                        (new)
  |
  +-- owner clear from the description --> go straight         (only if the fresh routing test passes)
  |
  +-- unclear, several deliverables, or descriptions hidden
                       ------> AutoForge matrix, read by the model                  (keep)
                                   |
                                   +-- owner -> one specialist -> one reference      (keep)
  Approval: asked once per decision; earlier authorization carries forward           (change)

Library
  .agent/skills/      public, vendor-neutral content only                            (personal rules leave)
  evals/              with/without cases, run on at least two model families         (new)
  evaluation/         routing corpora                                                (keep)
  scripts/            validator, packager, MCP with size caps                        (change)
  agents/openai.yaml  owners: display metadata; explicit-only specialists: policy    (new)
```

What does not change: model-owned routing, nested owners, pinned sources, the read-only MCP design, and freedom for the agent to choose its method.

## 17. Prioritized roadmap

Size: S is a few lines or one file, M is several files, L is a sustained piece of work. Each phase is one reviewable pull request or a small set.

### Phase 0. Safety and wrong facts (do first)

| # | Change | Findings | Size |
|---|---|---|---|
| 0.1 | Raise the React floor to 19.0.9 / 19.1.10 / 19.2.9 / 19.3.1 and mention the React Flight flaws in security-audit | UPSTREAM-01, QUALITY-16 | S |
| 0.2 | Replace commands that point to unclaimed or abandoned packages | QUALITY-13, REPOSEC-13, REPOSEC-20 | S |
| 0.3 | Gates report PASS, FAIL or NOT CHECKED; a missing tool can never be PASS; separate live probes from read-only checks | QUALITY-12, 14, 17 | M |
| 0.4 | Stop printing secrets in examples; detect `sk-proj-` keys | QUALITY-02, 11, 19 | S |
| 0.5 | media-use: allow only known `.env` keys, add the Windows guard, ask before installing, honour `--local-only`, take only this run's image | UPSTREAM-02, 03; REPOSEC-12, 15, 19 | M |
| 0.6 | Remove the sandbox-bypass advice; make paid runs and body recording opt-in in REAForge | UIB-38, REA-02, 03 | S |
| 0.7 | Update dependency pins with advisories; warn about fast-anything 3.2.0 on Windows now, then validate and re-pin within v3 at 3.5.0 or later | REPOSEC-16, UPSTREAM-04 | S |
| 0.8 | Replace the media-use trim command, which can return an empty video with no error | DEMO-17 | S |
| 0.9 | Make the hold-to-confirm recipe for destructive actions ignore a quick click or Enter | MOTION3D-01 | S |

### Phase 1. Prove what helps

| # | Change | Findings | Size |
|---|---|---|---|
| 1.1 | Add `evals/` in the plain `claude plugin eval` format, with skill-on and skill-off runs | INFRA-01, COMPARE-02 | M |
| 1.2 | Write harder cases: multi-file changes, long sessions, current-fact questions, at least three per owner, starting with the five most used owners | EVAL-05 | L |
| 1.3 | Contribution rule: a behaviour change needs an observed failure; factual and safety fixes do not | CORE-25, COMPARE | S |

### Phase 2. Autonomy and load

| # | Change | Findings | Size |
|---|---|---|---|
| 2.1 | One approval per decision, earlier authorization carries forward, restore the unattended-run rule | CORE-01, 15 | S |
| 2.2 | Short path for trivial work; a named owner opens directly. Change matrix loading only if a fresh prompt set supports it | CORE-02, 03; EVAL-09 | M |
| 2.3 | Make ADHD output rules opt-in; move PULSE rules out; settle the scaling rule. After D3, fix the website shell and verify native zoom enlarges text through 200% with navigation, search and dialogs usable | CORE-04, 31; UIA-30, 31; UIB-37; REPOSEC-09 | M |
| 2.4 | Fix the broken Gravitas scripts and recovery guide; move unique checks, then retire unlinked files | CORE-17 to 20 | M |

### Phase 3. Routing across hosts

| # | Change | Findings | Size |
|---|---|---|---|
| 3.1 | Replace the DemoForge and media-use descriptions with the tested text in DEMO.md section 3; give media-use the licence guidance it is routed for | EVAL-01, DEMO-02, DEMO-16 | M |
| 3.4 | Give DemoForge a direct path for small edits that skips the full production steps | DEMO-01 | M |
| 3.2 | Add `agents/openai.yaml`: display metadata for the 24 owners, invocation policy for `review-animations` and `bug-hunt` | PRACTICE-01, 03; EVAL-02 | M |
| 3.3 | Tie-break between bug fixing and debugging; precedence between design specialists | CORE-05, UIA-01 | S |

### Phase 4. MCP

| # | Change | Findings | Size |
|---|---|---|---|
| 4.1 | Cap response size, return opt-in conditions, require an explicit lane at handoff with a migration path for older clients | INFRA-02, 04, 05 | M |
| 4.2 | Origin policy, a rate limit shared by all instances, whole-output tests, heading search or an honest description | INFRA-06, 07, 11 | M |
| 4.3 | Redeploy the hosted server | PRACTICE-10 | S |

### Phase 5. Domain accuracy

One pull request per family, in this order: UIForge (UIA, UIB), RankForge (RANKA, RANKB), RobloxForge and Swift (ROBRUST), DemoForge and media-use (DEMO), writing and creative (VOICE, starting with the preservation checker, VOICE-09, and the Sloptrim update, VOICE-12), motion and 3D (MOTION3D), REAForge (REA), QualityForge and doc-audit-sync (the rest of QUALITY). Each takes its P1 items, then its P2 items. Size L overall.

### Phase 6. Consolidation and upkeep

Make the section 15 consolidations, refresh upstream copies, remove duplicated CI runs (REPOSEC-04 to 07), add release tags and a changelog (REPOSEC-03), and schedule a read-only drift report. Size M.

### Phase 7. Expansion, only on evidence

Use the Phase 1 suite to test the remaining suspected gaps. Add a skill only if the section 14 rule is met.

## 18. Dependencies, risks and expected benefits

| Phase | Depends on | Expected benefit | Main risk and control |
|---|---|---|---|
| 0 | D1 | Removes advice that is unsafe today | A gate that used to pass may now say NOT CHECKED. That is intended; document it |
| 1 | D7 for the budget; can run beside Phase 0 | Shows which skills earn their place | Evals cost model usage and vary. Use hidden tests, repeat three times, set a cost cap |
| 2 | Phase 1 for measuring effect; 2.3 needs D2 and D3; 2.4 needs D4 | Fewer stops, about half the load on small tasks (ESTIMATE) | Losing a safety stop. Keep approval for destructive, public and paid actions |
| 3 | Nothing | Recovers misrouted video work and Codex discovery | Description edits can move other routes. Re-run all 315 prompts |
| 4 | 4.3 needs D5 | No more million-character replies | Clients that relied on full files. Return a continuation offset |
| 5 | Phase 1 cases help, not required for facts | Current, correct guidance | Large edits lose nuance. Keep each finding's fix small |
| 6 | D4; Phase 5 for RankForge | Fewer overlaps, faster CI | Broken old names. Keep aliases and run the link check |
| 7 | Phase 1 | Growth with proof | Adding skills for their own sake. The two-model rule prevents it |

## 19. Validation criteria for every proposed improvement

Every finding in `findings/` carries its own "Check". These are the acceptance tests per roadmap item:

| Item | Accept when |
|---|---|
| 0.1 | No file recommends a React version below the patched releases. React Flight fixtures on an affected and a fixed version of each supported line are classified correctly |
| 0.2 | Every install or `npx` command names a maintained, pinned package from the intended publisher that actually runs, or a fallback that works |
| 0.3 | With scanners, `gh` and the server absent, no affected line prints PASS. A scanner that fails is reported differently from a clean scan |
| 0.4 | The example run with a dummy secret prints no part of it; a dummy `sk-proj-` key is detected; the credential-replacement report redacts it too |
| 0.5 | An unrelated `.env` key is absent from the process; a planted `ffmpeg.exe` is not run; `--local-only` makes no network call; no install without consent; with two image runs at once and one output missing, neither takes the other's image |
| 0.6 | No text advises bypassing a sandbox; default REAForge flows make no paid call, record no bodies, and leave unrelated headers out of the capture |
| 0.7 | OSV reports no known advisory for the pinned versions. Advisory ranges are also compared directly, including the PyYAML advisory indexed by Git commit. The fast-anything warning is present, and the new v3 pin passes its edit and Windows tests |
| 0.8 | A 3-second cut from a 12-second clip with one keyframe decodes to 75 frames, within one, and starts and lasts where requested, within one frame |
| 0.9 | In a browser, a click, a tap and Enter do not fire the action; an early release cancels; holding for the full time fires exactly once, including by keyboard |
| 1.1, 1.2 | One command runs skill-on and skill-off on two model families, three repeats each, and the skill-off score is below 80% so there is room to improve |
| 1.3 | The contribution guide and pull request template ask for the observed failure |
| 2.1 | In a scripted architectural task with authorization given at the start, the agent stops at most once, and still stops for a destructive step |
| 2.2 | A one-line fix loads at most 13,000 characters and passes the same hidden tests; before any matrix change, accuracy stays within 2 requests of the matrix on fresh single-owner, non-skill and mixed sets |
| 2.3 | No file under `.agent/` contains a user path or a private project name; output rules load only on request. On the website, native zoom enlarges text at every step through 200%, and navigation, search and dialogs still work |
| 2.4 | Gravitas finds and runs the tests of a sample npm and a sample Python project; an interrupted task resumes from the ledger; each moved check is present in the live reference |
| 3.1 | On the current set the tested text already gives 0 and 0 (from 19 and 12). On 40 or more fresh prompts written by someone who has not seen the text, at most 2 are lost |
| 3.2 | In a live Codex session, owners show readable names, and `review-animations` and `bug-hunt` do not start on their own |
| 3.3 | Twenty new boundary prompts give the same owner on two models |
| 3.4 | A trim, a mute and a reframe request each finish with FFmpeg alone, no HyperFrames project and correct frame counts |
| 4.1, 4.2 | The full wire response never exceeds the cap; all content is reachable through paging; 16 of 16 opt-in hints carry their condition; an unrelated Origin is refused; the rate limit holds across two instances; a missing lane and a lane reset keep the safeguards, including with an older client; `search` does what its description says |
| 4.3 | The live tool schema matches the repository |
| 5 | Each corrected fact links to a primary source with a check date; P1 items have a regression test or a rerun of the finding's check |
| 6 | Every unique rule in a merged skill is present in its new home; links resolve, old names still route, and CI runs each suite once per change |
| 7 | Two models fail without the skill and pass with it |

All phases: `scripts/validate.py` stays 20 of 20, the Claude mirror verifies, and no existing trigger phrase loses its owner.

## 20. Decisions that need your approval

| # | Decision | Recommendation |
|---|---|---|
| D1 | Start Phase 0 now, ahead of the rest? | **Yes.** Nine contained safety and accuracy fixes |
| D2 | Remove PULSE-specific rules from public DevForge, and make the ADHD output rules opt-in? | **Yes**, once you confirm PULSE has its own copies |
| D3 | The desktop scaling on the website was your request, but it stops browser zoom from enlarging text. Keep it, or adapt it? | **Adapt it:** keep the design proportions and let zoom work. Drop it as a library-wide rule |
| D4 | Make the five consolidations in section 15, remove `seo-flow` and retire the unlinked Gravitas files? | **Yes**, after unique content is moved, with old names kept as aliases |
| D5 | Redeploy the hosted MCP server after Phase 4? | **Yes.** It currently lacks the merged context-reuse work |
| D6 | 38 skill names differ from their folder names, against the specification. Rename now? | **Not yet.** Add metadata first; rename only if a host rejects them |
| D7 | Budget for evals: how much model usage may each full run spend? | Start with five owners, three repeats, two models |
