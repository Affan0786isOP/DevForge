# Sources and Upstream Acknowledgements

This document is the central source register for DevForge. It records upstream Git repositories, individual skills, and external reference material that DevForge imports, adapts, combines, or consults.

For exact imported paths and migration coverage, see [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md). For license and copyright notices, see [docs/third-party-notices.md](docs/third-party-notices.md).

## Confirmed upstream repositories

| Upstream repository | DevForge skills / components | Relationship and evidence |
|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | `dispatching-parallel-agents`, `finishing-a-development-branch`, `test-driven-development`, `using-git-worktrees`, `using-superpowers` | Five `SKILL.md` files are byte-for-byte identical by Git blob SHA. Other workflow skills may be adapted; see the unresolved list below. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `ask-sonner`, `break-ui`, `animation-performance`, `animation-vocabulary`, `apple-design`, `emil-design-eng`, `write-swift` | Corresponding upstream skill files and strong content matches were identified. Treat these as adapted/related matches, not all as byte-identical copies. |
| [Yu-369/VibeCurb](https://github.com/Yu-369/VibeCurb) | `brandkit-gen`, `imagegen-frontend`, `pixel-perfect`, `frontend-craft/visual-redesign` | Corresponding source skills identified. DevForge copies are shorter/adapted rather than exact copies. |
| [alexgreensh/token-optimizer](https://github.com/alexgreensh/token-optimizer) | `token-optimizer`, `token-coach`, `token-dashboard`, `fleet-auditor`, `resume-checkpoint` | Corresponding upstream skills identified. Content has been edited or expanded; the Resume Checkpoint match is especially close. |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | The complete SEO skill family: `seo` router and specialists `seo-agentic`, `seo-audit`, `seo-backlinks`, `seo-cluster`, `seo-competitor-pages`, `seo-content`, `seo-content-brief`, `seo-dataforseo`, `seo-drift`, `seo-flow`, `seo-geo`, `seo-google`, `seo-image-gen`, `seo-images`, `seo-page`, `seo-plan`, `seo-programmatic`, `seo-schema`, `seo-sitemap`, `seo-sxo`, and `seo-technical`. | Source family confirmed across the DevForge SEO directory. Specialist metadata identifies AgriciDaniel as author for the adapted 2.5.x skills; `seo-content-brief` credits Puneetindersingh. DevForge's `/seo` lifecycle router is substantially customized. `seo-flow` retains separate attribution to the FLOW framework at [AgriciDaniel/flow](https://github.com/AgriciDaniel/flow). Previously recorded source commit: `468ed5b0d9e3249394783710e54abb02837e326b`. |
| [blader/humanizer](https://github.com/blader/humanizer) | `humanization/blader-rewrite` | The retained upstream skill file is byte-for-byte identical by Git blob SHA. |
| [shir-danishyar/humanize](https://github.com/shir-danishyar/humanize) | `humanization/shir-validation` | The retained upstream skill file is byte-for-byte identical by Git blob SHA. |
| [seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim) | `humanization/sloptrim-validation` | The retained upstream skill file is byte-for-byte identical by Git blob SHA. |
| [latent-spaces/brag](https://github.com/latent-spaces/brag) | `brag` | Strong content match (approximately 88% normalized word overlap). DevForge's workflow should be treated as adapted, not byte-identical. |
| [udaysharmadev/Gravitas](https://github.com/udaysharmadev/Gravitas) | `gravitas` | Upstream skill identified at `skills/gravitas/SKILL.md`, compared at commit `e0d22cd4f7639b1af3899bc3e70d314b2ae6339a`. The DevForge file is an adapted version, not a byte-for-byte match. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Brag's embedded HyperFrames references: animation, audio, CLI, core, creative, keyframes, registry, and root reference areas | Compared against upstream commit [`9d148d288aa1ea1ad4ea687fc21d92f8b5008286`](https://github.com/heygen-com/hyperframes/tree/9d148d288aa1ea1ad4ea687fc21d92f8b5008286): 121 of 270 files in the embedded reference tree are byte-for-byte identical. The `hyperframes-animation/SKILL.md` entrypoint is an exact match. |

## Skill-level source relationships

| DevForge skill / area | Upstream relationship |
|---|---|
| `frontend-craft/visual-redesign` | Adapted from the corresponding VibeCurb skill. Other Frontend Craft specialists are not yet source-verified. |
| `gravitas` | Adapted from `udaysharmadev/Gravitas`; not byte-identical. |
| `motion-engineering` | Composite router over motion specialists. Individual specialist origins remain under investigation. |
| `screenshot-driven-ui` | Source not yet verified. |
| `seo` | The complete router-and-specialist family originates from `AgriciDaniel/claude-seo`. DevForge's `/seo` lifecycle router is substantially rewritten; specialist skills are adapted. `seo-flow` also credits the separate FLOW framework source. |
| `brag` | Adapted workflow related to `latent-spaces/brag`; uses embedded HyperFrames reference material from `heygen-com/hyperframes`. |
| `humanization` | Combined workflow: rewrite, independent validation, and diagnostics from the three repositories listed above. |
| Token Optimizer family | Five corresponding upstream skills identified in `alexgreensh/token-optimizer`; top-level and nested copies should be reconciled during a later deduplication/provenance pass. |
| Superpowers development workflow | Five exact skill-file matches confirmed. Other similarly named workflow skills are not assumed to originate there without a file-level match. |

## Authored in DevForge

The following skills were identified by the project owner as original work and are not treated as imports:

- `.agent/skills/precontext/SKILL.md`
- `.agent/skills/doc-audit-sync/SKILL.md`

## Skills with no confirmed upstream source yet

The following 32 current `SKILL.md` paths remain without a confirmed upstream source after recording the SEO family and Gravitas attribution. **Not found does not mean original**; it means no reliable upstream match has been established yet.

### General development and review

- `.agent/skills/brainstorming/SKILL.md`
- `.agent/skills/bug-hunt/SKILL.md`
- `.agent/skills/code-review-workflow/SKILL.md`
- `.agent/skills/dead-code-cleanup/SKILL.md`
- `.agent/skills/diagnosing-superpowers/SKILL.md`
- `.agent/skills/over-engineering-review/SKILL.md`
- `.agent/skills/project-intelligence/SKILL.md`
- `.agent/skills/prototype/SKILL.md`
- `.agent/skills/security-audit/SKILL.md`
- `.agent/skills/subagent-driven-development/SKILL.md`
- `.agent/skills/verification-before-completion/SKILL.md`
- `.agent/skills/writing-plans/SKILL.md`
- `.agent/skills/writing-skills/SKILL.md`

### Frontend Craft

- `.agent/skills/frontend-craft/SKILL.md`
- `.agent/skills/frontend-craft/dark-mode-engineering/SKILL.md`
- `.agent/skills/frontend-craft/frontend-design/SKILL.md`
- `.agent/skills/frontend-craft/landing-page-design/SKILL.md`
- `.agent/skills/frontend-craft/mobile-native/SKILL.md`
- `.agent/skills/frontend-craft/pick-ui-library/SKILL.md`
- `.agent/skills/frontend-craft/unslop/SKILL.md`

### Motion and animation

- `.agent/skills/animation-engineering/SKILL.md`
- `.agent/skills/awwwards-motion/SKILL.md`
- `.agent/skills/find-animation-opportunities/SKILL.md`
- `.agent/skills/improve-animations/SKILL.md`
- `.agent/skills/remove-animations/SKILL.md`
- `.agent/skills/review-animations/SKILL.md`
- `.agent/skills/scroll-animations/SKILL.md`

### Humanization

- `.agent/skills/humanization/SKILL.md`
- `.agent/skills/humanizer/SKILL.md`

### Other

- `.agent/skills/media-use/SKILL.md`
- `.agent/skills/motion-engineering/SKILL.md`
- `.agent/skills/screenshot-driven-ui/SKILL.md`

## What counts as a source

- **Exact match**: file content is byte-for-byte identical to an upstream file, verified by Git blob SHA.
- **Adapted / strong match**: a corresponding upstream skill is identified, but DevForge's content differs.
- **Composite**: multiple upstream skills or projects form one DevForge workflow.
- **Reference**: consulted for guidance, without necessarily copying its files.
- **Unverified**: no reliable upstream origin has yet been established.
- **Local**: authored for DevForge; no external upstream is asserted.

## Provenance and maintenance policy

1. Add an entry whenever an external repository, skill, reference, script, template, or asset is introduced.
2. Record the canonical repository URL, exact skill/file path, pinned commit or release where practical, license, relationship (imported/adapted/combined/reference), and DevForge destination path.
3. Keep copyright and license text in [docs/third-party-notices.md](docs/third-party-notices.md); this register is an index, not a substitute for license notices.
4. When a source is removed or replaced, update this register and the import manifest in the same change.
5. Do not describe this register as exhaustive until every current skill entrypoint and supporting file has been checked for upstream provenance.

## Audit status

The current tree contains 95 `SKILL.md` paths: 56 have a confirmed upstream relationship recorded above, two are owner-identified original skills, and 32 remain unverified. The remaining five paths are duplicate entrypoint copies of already-counted definitions in the token-optimizer family. This is a search snapshot, not proof that unverified skills are original. Continue the provenance audit before claiming complete source coverage.
