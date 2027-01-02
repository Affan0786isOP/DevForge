# Changelog

Notable changes to DevForge. There are no tagged releases yet, so install a commit to stay on a known version.

## 0.2.0 (remediation branch, 2027-01-02)

### Security and safety

- Raised React RSC security floor in `ui-ux-pro-max` (`react.csv`) to React 19.2.9+ / 19.3.1+ (GHSA-xqc2-xf4c-x3h3).
- Hardened `media-use` `.env` loading with an allowlist, guarded Windows executable search, added `%`-pattern and path validation, and switched temporary paths in `visual-companion` and `media-use` to exclusive temp directories.
- Updated `fast-anything` pin to v3.5.0 (`14d771da`) with Windows execution safeguards.
- Hardened `impeccable.cmd` launcher parsing, `snapshot.mjs` URL handling, and reduced-transparency dark-mode CSS.
- Updated `certifi`, `msgpack`, `urllib3` (DemoForge lock), `PyYAML` (`6.0.5`), and `mcp` (`2.4.1`). Pillow has no fixed release for GHSA-rr9w-vmjp-9cg9; it is a CI-only dependency here and the affected `ImageMath` operators are not used.

### Consolidated and retired

- Retired six superseded folders after migrating unique rules: `AgentForge/dispatching-parallel-agents` (into `orchestration-patterns.md`), `RankForge/seo-competitor-pages` (into `seo-content-brief/references/comparison-pages.md`), `RankForge/seo-image-gen` (into `seo-images/references/image-generation.md`), `RankForge/seo-flow` (into `RankForge/references/routing-matrix.md#flow-requests`), `AnimForge/find-animation-opportunities` (into `improve-animations` `find` mode), and `VoiceForge/legacy-humanizer` (into `blader-rewrite/SKILL.md`). All six old names remain as routing aliases.
- Updated `Sloptrim` to v0.9.10 (`c336e6f`), `Earshot` provenance to v1.0.0 (`7a7f7c5c`), `Gravitas` provenance to `65143747`, `3JSForge` provenance to `208aaaf9` (`three@0.188.0`), and `angular.csv` Spectator link to `ngneat-archive/spectator`.

### Fixed and improved

- Added optional `--license`, `--source-url`, and `--attribution` flags to `media-use` `resolve --from` and pinned remaining `npx hyperframes@0.10.63` script hints.
- Documented Codex CLI 0.176.0+ `omit_skill_descriptions = false` setting in `README.md`.
- Added `.agent/skills/gravitas/tests` to `scripts/validate.py` and `.github/workflows/autoforge-validation.yml`.
- Pinned `.github/workflows/brag-earshot-integration.yml` to Earshot commit `7a7f7c5c` (v1.0.0) and enabled `test-motion-recipes.mjs` in `animforge-scroll-validation.yml` using the existing Chromium install.
- Fixed `writing-skills/references/skill-discovery-optimization.md` relative graph paths, removed leftover `superpowers:` prefixes, and added contents lists to `skill-discovery-optimization.md` and `testing-and-anti-patterns.md`.
- Installed RustForge and writing-skills packages now include the documents they tell the agent to read.
- The package check now reports missing files linked at or below a document's folder.
- `scripts/validate.py --core` needs no Node. A bash launcher that cannot start on Windows now skips the shell tests.
- CI runs each suite once for each interpreter and platform configuration, and on pushes only for `main`.

## Releasing (repository owner)

No tag or release has been created. For the first one: rename "Unreleased" to the version and date, tag the reviewed commit, and publish a GitHub release with that section as its notes.
