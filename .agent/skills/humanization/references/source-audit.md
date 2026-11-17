# Source audit and migration decisions

Audit snapshot: 17 November 2026. Source revisions are pinned below so future updates can be compared deliberately.

| Source | Revision | Scope reviewed | License | Integration decision |
|---|---|---|---|---|
| DevForge Humanizer copied from PULSE-2.1 | PULSE-2.1 `07afaf86f42e035a8c6fd38e4901048b4c073451` | SKILL, 32-pattern reference, examples, README, AGENTS, changelog, package validator, regression tests, manifests and workflow | MIT, Siqi Chen | Restored every missing support file; retained catalogues/examples as supporting reference, not a second rewrite pass |
| Blader Humanizer | `b48c832f0f809c1b5658edbb838c2521b72f2413` | 26-pattern SKILL, AGENTS, README, changelog, package manifest, package validation script, plugin/manifests inventory | MIT, Siqi Chen | Sole rewrite engine. Upstream SKILL retained verbatim; canonical no-invention rule overrides its v4.0.0 detail-addition clause |
| Shir Humanize | `024aa193966341e0706e96f0277f914092bed2c7` | 39-pattern SKILL, patterns/vocabulary/voice references, AGENTS, command, linter, tests, fixtures, README and CI inventory | MIT, Shirhussain Danishyar | Independent validator. Upstream SKILL is retained for its catalogue and validation guidance; generation/rewrite instructions are disabled by the composite wrapper |
| Sloptrim | `738fa1230cc7ea2b0510d461fc7d50e886d07319` | 71-pattern SKILL/catalogue, detector, ethics, licence/NOTICE, detector/test inventory, scripts/hooks/assets inventory | Apache-2.0, Seyed Ehsan Hadi | Detector and relevant offline tests integrated. Hooks, plugin activation, platform statusline, visual assets, benchmark dataset and upstream repository-specific docs checks are excluded to avoid side effects and unrelated dependencies |

## DevForge missing-file repair

The DevForge Humanizer entrypoint matched the PULSE-2.1 copy exactly, but its references and package support files were missing from the DevForge tree. Restored from the pinned PULSE source: references/patterns.md, references/examples.md, AGENTS.md, CHANGELOG.md, LICENSE, README.md, agents/openai.yaml, two package/plugin manifests, three issue templates, the package validation workflow, and the two Python validation scripts. The source prompt is preserved at UPSTREAM-SKILL.md; the active SKILL.md is now a compatibility router.

## Conflict decisions

1. Blader 4.0.0 says a rewrite may add a detail the model knows to be true. The composite forbids adding details absent from source text or user brief.
2. Shir's upstream skill supports both generation and rewriting. Its composite role is validation only.
3. Sloptrim's source skill is a complete rewrite workflow. Only the detector is integrated; Sloptrim is never a rewrite engine.
4. DevForge Humanizer's watch list overlaps heavily with Blader and Shir. It remains useful as a source catalogue and example bank, not another editing stage.
5. Shir's voice reference describes automatic voice-profile persistence. The composite requires explicit user permission before creating or storing such a file.
6. Sloptrim's --clean mutates characters and spaces. It is not part of the automatic validation pipeline.

## Deliberately excluded components

Blader's agent-specific plugin/package manifests were reviewed but not copied; the upstream prompt, licence, README, AGENTS guide, and changelog are retained. Shir's slash command and plugin manifests were reviewed but excluded because they would expose its rewrite role and duplicate the composite's routing. Shir's validator, references, README, AGENTS guide, test suite, and fixtures are retained.

Sloptrim's integrated detector has no network dependency and uses the Python standard library. Hooks, trackers, statusline scripts, install commands, plugin activation, and logo assets are not brought into DevForge: they could introduce agent-host side effects or irrelevant runtime dependencies. check_docs.py checks the original Sloptrim repository's own manifests/hooks/README and would not be a meaningful DevForge validator. benchmark_frontier.py requires an external dataset that the source project does not distribute; the dataset is not copied. The original Apache license and NOTICE are retained.
