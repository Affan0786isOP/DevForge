# DevForge

DevForge is a free, open-source library of skills for AI coding agents. Start with AutoForge to find a skill for planning, implementation, testing, code review, UI design or SEO. You can install skills for Claude Code, Codex and Gemini CLI, or use Antigravity’s legacy local layout.

[Catalogue website](https://devforge.affan.co.in/) · [Quick start](#quick-start) · [Project installation](#project-installation) · [Routing evaluation](evaluation/README.md)

Automatic classification is [advisory](docs/native-routing.md); human validation remains open. Actual skill discovery and tool availability depend on the host.

**For AI agents** — Start with [AutoForge](.agent/skills/AutoForge/SKILL.md) once. Follow its routing directory to the relevant owner and read the applicable safeguards before acting. GitHub read access is sufficient.

## Quick start

For a read-only GitHub workflow, open [AutoForge](.agent/skills/AutoForge/SKILL.md), apply its approval rules and choose one owner from the [directory](.agent/skills/AutoForge/ROUTING.md). You can also search a trusted local checkout with Python 3.12. No package installation is needed for lookup.

```sh
python scripts/devforge.py search "contrast"
python scripts/devforge.py route "Review the mobile navigation"
python scripts/devforge.py get color-expert --section contrast
```

Free text produces suggestions. An exact skill name requests that skill subject to its invocation policy. Review the applicable instructions before acting. A plan grants no permission to run commands or change files.

MCP clients can use the same lookup without a checkout. In Claude Code:

```sh
claude mcp add --transport http devforge https://devforge.affan.co.in/mcp
```

The hosted server receives the request text you send. For private work or other setup details, see the [MCP server guide](docs/native-routing.md#mcp-server). Use either this server or installed skills in one client, not both.

## Project installation

Get a checkout and a virtual environment:

```sh
git clone https://github.com/Affan0786isOP/DevForge.git
cd DevForge
git checkout <commit>          # optional: stay on one known revision
python -m venv .venv
. .venv/bin/activate           # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install PyYAML==6.0.5
```

Choose one command below. Replace `../my-project` with the destination project. The installer creates a new skills directory and refuses to overwrite an existing one. Codex and Gemini share a destination, so install once for both.

| Host | Command | Project directory |
|---|---|---|
| Claude Code | `python scripts/sync-claude-skills.py --host claude --project ../my-project` | `.claude/skills` |
| Codex | `python scripts/sync-claude-skills.py --host codex --project ../my-project` | `.agents/skills` |
| Gemini CLI | `python scripts/sync-claude-skills.py --host gemini --project ../my-project` | `.agents/skills` |
| Antigravity local legacy layout | `python scripts/sync-claude-skills.py --host antigravity --project ../my-project` | `.agent/skills` |

Reopen the project, accept the host's trust prompt if it shows one, and check discovery and routing once:

| Host | List skills | Then enter |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `/skills` | `/autoforge Which skill fixes mobile overscroll? Do not edit files.` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `/skills` | `$autoforge Which skill fixes mobile overscroll? Do not edit files.` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md) | `/skills list` | `Use the autoforge skill. Which skill fixes mobile overscroll? Do not edit files.` |
| Antigravity | Ask it to list its skills | The Gemini CLI sentence |

AutoForge should be in the list, and the reply should name a mobile web skill. On Codex CLI 0.176.0 and later, the default skill list includes only skill names and paths; set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` to include descriptions, or invoke the skill by name (for example, `$autoforge`). If discovery differs, check the host version and project trust settings or use GitHub navigation. Package checks verify files and links. Availability of tools, nested specialists and automatic activation depends on the host. For updates, generate into a separate empty project and review differences before replacing managed files.

There are no tagged releases yet. To stay on a known version, check out its commit before installing and note the hash. [CHANGELOG.md](CHANGELOG.md) summarizes changes.

**Reuse and distribution.** DevForge's own material is under the [MIT License](LICENSE). Third-party material, including media assets, keeps its own terms, including Apache-2.0, BSD-3-Clause, CC BY 4.0, CC0 and AGPL-3.0-only, and MIT does not replace them. Review [third-party conditions](docs/third-party-notices.md) before copying or publishing. See [contribution and validation instructions](CONTRIBUTING.md).

## Standalone skills

- [ask-sonner](.agent/skills/ask-sonner/SKILL.md)
- [brandkit-gen](.agent/skills/brandkit-gen/SKILL.md)
- [doc-audit-sync](.agent/skills/doc-audit-sync/SKILL.md)
- [gravitas](.agent/skills/gravitas/SKILL.md)
- [imagegen-frontend](.agent/skills/imagegen-frontend/SKILL.md)
- [media-use](.agent/skills/media-use/SKILL.md)
- [project-intelligence](.agent/skills/project-intelligence/SKILL.md)
- [resume-checkpoint](.agent/skills/resume-checkpoint/SKILL.md)
- [screenshot-driven-ui](.agent/skills/screenshot-driven-ui/SKILL.md)
- [write-swift](.agent/skills/write-swift/SKILL.md)
- [writing-skills](.agent/skills/writing-skills/SKILL.md)

## Skill loading model

DevForge uses progressive loading and a universal AutoForge intake/dispatch layer. Every directly invoked skill routes through AutoForge once; AutoForge then hands control to the smallest owning domain workflow. Only software-project work enters the full development lifecycle and its required software lifecycle reference. Specialists retain their own procedures, safety limits, and verification standards.

## Composite skills

- [RobloxForge](.agent/skills/RobloxForge/SKILL.md) — eight specialists cover game design, world building, cinematics, UI, Studio implementation, discovery, retention and monetization. See [research and sample requests](docs/robloxforge-research.md).
- [3JSForge](.agent/skills/3JSForge/SKILL.md) — native Three.js-only router for WebGL/WebGPU, scene engineering, shaders/TSL, interaction, animation, asset loading and measured optimization; 12 pinned-source specialists with progressive references.
- [QualityForge](.agent/skills/QualityForge/SKILL.md) — routes bug hunting, code review, dead-code analysis, over-engineering assessment, and security auditing to eight independently invocable specialists; security audit retains its dedicated safety workflow.
- [REAForge](.agent/skills/REAForge/SKILL.md) — routes authorized reverse-engineering work through REA's shipped-artifact and runtime-evidence workflow, retains its five maintenance specialists, and adds Reanimate for reference-motion measurement and comparison. Includes pinned references, optional scoped Reanimate tooling and MIT notices; neither runtime is installed automatically.
- [RustForge](.agent/skills/RustForge/SKILL.md) — Rust-specific decision router for idioms, ownership, API/type/error design, async/concurrency, unsafe, testing/review, performance, docs, supply chain, and porting. Loads only the relevant pinned upstream reference; optional fast-anything tooling supports profiling, parity replay and reversible selective Rust acceleration of supported non-Rust workloads. AutoForge retains the software lifecycle; no runtime is installed automatically.
- [AgentForge](.agent/skills/AgentForge/SKILL.md) — coordinates delegation, task decomposition, agent topology, handoffs, failure recovery, and independent verification. It routes to Subagent-Driven Development and parallel-dispatch patterns (the former `dispatching-parallel-agents` name remains an alias).

- [AutoForge](.agent/skills/AutoForge/SKILL.md) — universal intake, dispatch, and software-development lifecycle. Prefers active-agent native capabilities for design, planning, testing, review, Git, and isolation while preserving DevForge-specific approvals, test-first expectations, verification evidence, and integration authorization. Contains mandatory project precontext for software work and always-active interaction defaults.
- [Visual Companion](.agent/skills/AutoForge/visual-companion/SKILL.md) — optional browser-based interactive mockups and visual comparisons when native visual tooling is insufficient.

- [AnimForge](.agent/skills/AnimForge/SKILL.md) — contains eight nested specialist skills (`improve-animations` absorbs the former `find-animation-opportunities` as read-only `find` mode; the old name remains an alias), including [GSAP, Motion and View Transitions guidance](.agent/skills/AnimForge/PROVENANCE.md), cinematic scroll patterns and optional desktop/mobile checkpoint verification adapted from Scrolltide AI Studio; Awwwards Motion remains an optional creative extension.
- [VoiceForge](.agent/skills/VoiceForge/SKILL.md) — Blader rewrites, Shir independently validates, and Sloptrim provides local diagnostics. The former legacy Humanizer package is retired after migrating its unique rules into Blader; `humanizer` remains an alias to `voiceforge`.
- [RankForge](.agent/skills/RankForge/SKILL.md) — the /rankforge master guides a website through discovery, baseline audit, strategy, phased implementation, and ongoing measurement.
- [DemoForge](.agent/skills/DemoForge/SKILL.md) — the launch-video production composite, governed by an [editor-grade craft and reliability standard](.agent/skills/DemoForge/references/production-craft-standard.md), with a hash-verified 260-clip CC0 SFX catalogue, real HyperFrames render tests across four audio modes, optional Earshot/Openverse modules, and FFmpeg/ffprobe read-only export QA. HyperFrames remains the sole composition, audio-mix, and final-render system.
- [UIForge](.agent/skills/UIForge/SKILL.md) — routes frontend design, UI craft (`ui-craft`, combining Impeccable, Unslop, and Emil Design Engineering), landing pages, redesigns, prototyping, pixel-perfect recreation, dark mode, mobile web, stress testing, library selection, colour palettes and measured contrast (`color-expert`), website finishing ([website-polish](.agent/skills/UIForge/website-polish/SKILL.md)), and interface audits to 14 nested specialists.
## Creative direction

- [CreativeForge](.agent/skills/CreativeForge/SKILL.md) — selective, context-driven originality for open naming, ideas, visual direction, motion concepts and new creative copy; adapted from AntiAlgorithm. Existing domain skills retain production and verification ownership. Optional local seeds, project-isolated history and guarded SVG tools; stateless by default.

## Engineering and skill-authoring guidelines

- [Native-Capability-First Skill Design](docs/skill-design-guidelines.md) — canonical policy for auditing, creating, and optimizing skills around verified native AI capabilities while preserving DevForge-specific standards and unique functionality.
- [Minimal & Robust Engineering](.agent/rules/minimal-robust-engineering.md) — repository-wide KISS, DRY, YAGNI, preservation, and scope invariants.

## Sources, imports, and licenses

- [Historical MIT licensing audit](docs/licensing-audit.md) and [supporting evidence](docs/license-evidence/README.md) for the December 22 baseline.
- [License](LICENSE) — MIT terms for DevForge-authored material only.
- [Sources and upstream acknowledgements](SOURCES.md) — central register of upstream Git repositories, external skills, references, and how DevForge uses them.
- [Import manifest](IMPORT_MANIFEST.md) — exact imported skill entrypoint paths and documented migration coverage.
- [Third-party notices](docs/third-party-notices.md) — license and copyright notices for identified third-party materials.

## Migration coverage

The import manifest records migrated skill entrypoints, composite skill structures, supporting references, assets, and known migration limitations. See [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md) for exact paths and coverage details.

## Component reuse

UIForge owns [ComponentForge, a single upstream catalogue](.agent/skills/UIForge/references/componentforge.md) of reusable frontend component providers. Prefer existing host components and consult only the relevant upstream repository. No separate checkout, CLI or registry is required.

## Native routing preview

Use the [offline commands and manual fallback](docs/native-routing.md) to accelerate lookup, or connect an MCP client to the [read-only MCP server](docs/native-routing.md#mcp-server). Automatic classification remains advisory. See the [independent AI evaluation and open human-validation gate](evaluation/README.md).
