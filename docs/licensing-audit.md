# MIT licensing readiness audit — 2026-12-22

**Status: BLOCKED for a repository-wide MIT declaration.** This is a preparatory branch, not a license grant. The proposed license is in [proposed-mit-license.txt](proposed-mit-license.txt). The owner must approve the copyright name, verify ownership/consent for pre-existing contributions, and resolve the findings before moving it to the root.

Baseline: `be2faa637bd9423a79c38bee50ca195e795548d8` (1,461 tracked blobs, complete recursive GitHub tree). No root LICENSE or CONTRIBUTING.md (including .github/CONTRIBUTING.md) existed. The source register and current third-party notices are the existing provenance policy.

## Findings and required actions

| Source / area | Evidence | Action |
|---|---|---|
| Token Optimizer / resume-checkpoint | [Current upstream LICENSE](https://github.com/alexgreensh/token-optimizer/blob/HEAD/LICENSE) is PolyForm Noncommercial 1.0.0 with separate small-business permission. SOURCES.md lists adaptations and resume-checkpoint and its script still exist. No import pin established. | Block MIT coverage and commercial redistribution of the affected material until import revision and grant are verified. Obtain explicit MIT permission or independently replace/remove affected copies. |
| Tracecat / QualityForge security-audit | [Pinned upstream LICENSE](https://github.com/TracecatHQ/tracecat/blob/d10d919d93c5ecb80929512e3181e02104bfae8c/LICENSE) AGPL-3.0; SOURCES.md describes composite adaptation, not exact copy. | Determine whether protected expression was incorporated, rather than concepts alone. Retain AGPL if applicable or replace independently/get permission. Do not assert MIT-only. |
| b-open-io/prompts / bug-hunt | No LICENSE, LICENSE.md, LICENSE.txt or COPYING retrieved at recorded pin beb6b1da4ee6e4bf877e9bcf2f21371ab374d01a. | Check skill-specific license and written permission; if unavailable replace/remove copied expression. |
| trailheadtechnology/over-engineering | No root license retrieved on default branch; source register claims exact file match. | Locate original import revision and grant, or remove/replace. |
| scroll-animations and project-intelligence | SOURCES.md identifies unresolved origins; current tree has AnimForge/scroll-animations and project-intelligence; reconcile stale paths. | Verify individual files, ownership, provenance and mirrors. Unknown is not original. |
| UIForge/ui-craft | Current SKILL.md declares Apache-2.0 AND CC-BY-4.0; historic notices refer to now-absent standalone impeccable and unslop LICENSE paths. | Carry forward actual upstream texts, change markers, any NOTICE, and CC attribution; verify image/script-specific rights and both packaging lanes. |
| HyperFrames | [Apache-2.0 at pinned revision](https://github.com/heygen-com/hyperframes/blob/9d148d288aa1ea1ad4ea687fc21d92f8b5008286/LICENSE); 121/270 historical exact matches per SOURCES.md. | Preserve upstream license, any NOTICE and changed-file notices; audit embedded references individually. |
| COCO / media-use | [Default-branch LICENSE](https://github.com/coco-research/coco/blob/HEAD/LICENSE) Apache-2.0; exact match reported in SOURCES.md. | Confirm import revision, component/asset exceptions, include notices. |
| FLOW / seo-flow | [Current LICENSE.md](https://github.com/AgriciDaniel/flow/blob/HEAD/LICENSE.md) separates CC BY 4.0 content from code. | Identify actual import pin and content/code boundary, retain correct attribution. |
| Gravitas and brag | Pinned roots are MIT; source register documents adaptation and separate Kenney CC0 assets. | Preserve full notices and asset provenance; no MIT relabel of CC0. |
| VoiceForge | Current upstream roots: humanizer and humanize MIT; sloptrim Apache-2.0. Local license files and sloptrim NOTICE present. | Confirm pinned snapshot rights, carry notices on extraction and distribution. |
| Superpowers, Emil skills, VibeCurb, claude-seo, Never-Get-Hacked | Root MIT text retrieved at source-register pins. | Verify every adapted/exact copy retains notice, including scripts and mirrors. |
| some_claude_skills, SuperAntigravity | Default-branch MIT root texts retrieved, import pins not verified here. | Establish import revisions and confirm file-level license. |
| RustForge, CreativeForge, 3JSForge, REAForge, Earshot, FFmpeg, UI UX Pro Max, other documented integrations | Existing local notices and source records describe MIT, BSD-3-Clause, optional dual license, or specific exclusions. | Preserve original grants; verify every pinned source independently and every distributed file. |
| Color Expert / Unslop | CC BY 4.0 recorded; Unslop current root license confirmed. | Retain author, source link, license link and changes; do not relabel as MIT. |

## Merge gates

- Confirm owner-controlled work and all past contributor permissions (including extracted work); MIT applies only to rights the owner can grant.
- Complete a file-level inventory for imported/adapted/reference-only materials, including packaged copies, images, fonts, scripts, audio and dependencies; resolve unknown and restrictive entries.
- Restore moved notices and any upstream NOTICE, mark modified Apache files, preserve CC attribution with modifications, and ensure selective copies retain license notices. Validate canonical/package parity.
- Keep original upstream notices; never replace them with Affan's notice. Copy the proposed standard MIT text to root LICENSE only after approval and gates pass. Then update README and contribution guidance to explicitly scope MIT to owner-controlled material and require provenance/redistribution permission for new imports.
- Run repository validation/CI before merge. No test run claimed; GitHub API review only, local clone failed TLS verification. This is a source-register and targeted-file audit, not a legal clearance or exhaustive byte comparison.

## References

- [MIT license](https://opensource.org/license/mit)
- [Apache-2.0 section 4](https://apache.org/licenses/LICENSE-2.0.html)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Existing source inventory](../SOURCES.md) and [notices](third-party-notices.md).
