# MIT licensing readiness audit — 2026-12-22

> Historical snapshot of the December 22 audit baseline. For current terms and source revisions see the [approved license](../LICENSE).

**Status: BLOCKED for a repository-wide MIT declaration.** This is a preparatory branch, not a license grant. The proposed license is in [proposed-mit-license.txt](proposed-mit-license.txt). The owner must approve the copyright name, verify ownership/consent for pre-existing contributions, and resolve the findings before moving it to the root.

Baseline: `be2faa637bd9423a79c38bee50ca195e795548d8` (1,461 tracked blobs, complete recursive GitHub tree). No root LICENSE or CONTRIBUTING.md (including .github/CONTRIBUTING.md) existed. The source register and current third-party notices are the existing provenance policy.

## Findings and required actions

| Source / area | Evidence | Action |
|---|---|---|
| Token Optimizer / resume-checkpoint | [Upstream license at examined revision](https://github.com/alexgreensh/token-optimizer/blob/356c23e4bc0ee90a4024466579c8efb8666c4254/LICENSE) is PolyForm Noncommercial 1.0.0 with separate limited small-business permission. Local `pull_checkpoint.py` exactly matches upstream blob `d56ab00b0c264376921b0124b8ce0e9a4acc797c`; added locally on 2026-11-25 after upstream switched from AGPL to PolyForm on 2026-04-06. The exact imported revision and historical grant are not established. | Block MIT treatment; obtain explicit grant or replace/remove affected code and workflow text. Reconcile historical token-family references. |
| Tracecat / QualityForge security-audit | Parent repository AGPL, but the [skill-specific MIT license](https://github.com/TracecatHQ/tracecat/blob/d10d919d93c5ecb80929512e3181e02104bfae8c/tracecat/agent/skill/library/skills/security-audit/LICENSE) explicitly covers the skill; 17 local files match pinned upstream blobs. Original Cloudflare copyright and MIT license restored, with [file inventory](../.agent/skills/QualityForge/security-audit/PROVENANCE-LICENSE.md). | Tracecat-specific AGPL blocker resolved for the verified skill material. Audit remaining composite sources and files; preserve notice. |
| b-open-io/prompts / bug-hunt | Complete pinned tree `beb6b1da4ee6e4bf877e9bcf2f21371ab374d01a` contains no license or notice file; no redistribution grant found in reviewed README or skill materials. | Seek written permission or independently replace/remove affected expression. |
| trailheadtechnology/over-engineering | No license or notice in the examined current tree or original skill-addition commit `424eb0331e103d87628445fe9969da9f901e35a4`. SOURCES reports a historical exact match, but the current local skill blob differs from current upstream. | Obtain permission or independently replace/remove affected expression; do not treat edits as a grant. |
| scroll-animations and project-intelligence | Scrolltide-derived MIT patterns and scripts have a locally retained license and explicit excluded assets; earlier scroll-animations baseline origin still unresolved. Project Intelligence first appeared in local PULSE import commit `08416a1f5e17e37baf5fc918f418f179ddf6461d`; this indicates repository provenance, not ownership or third-party clearance. | Verify earlier baseline and PULSE-derived material ownership and dependencies. |
| UIForge/ui-craft | Current SKILL.md declares Apache-2.0 AND CC-BY-4.0; pinned Impeccable and current-snapshot Unslop license texts restored alongside the skill, with source and changes documented. | Complete actual per-file Apache modification notices and any NOTICE, verify original Unslop import revision, image/script-specific rights and package distribution. |
| HyperFrames | [Apache-2.0 at pinned revision](https://github.com/heygen-com/hyperframes/blob/9d148d288aa1ea1ad4ea687fc21d92f8b5008286/LICENSE); 121/270 historical exact matches per SOURCES.md. | Pinned Apache license restored alongside embedded references. Preserve any NOTICE and changed-file notices; audit embedded references and media individually. |
| COCO / media-use | [Default-branch LICENSE](https://github.com/coco-research/coco/blob/HEAD/LICENSE) Apache-2.0; exact match reported in SOURCES.md. | Confirm import revision, component/asset exceptions, include notices. |
| FLOW / seo-flow | [Current LICENSE.md](https://github.com/AgriciDaniel/flow/blob/HEAD/LICENSE.md) separates CC BY 4.0 content from code. | Identify actual import pin and content/code boundary, retain correct attribution. |
| Gravitas and brag | Pinned roots are MIT; source register documents adaptation and separate Kenney CC0 assets. | Preserve full notices and asset provenance; no MIT relabel of CC0. |
| VoiceForge | Current upstream roots: humanizer and humanize MIT; sloptrim Apache-2.0. Local license files and sloptrim NOTICE present. | Confirm pinned snapshot rights, carry notices on extraction and distribution. |
| Superpowers, Emil skills, VibeCurb, claude-seo, Never-Get-Hacked | Root MIT text retrieved at source-register pins. | Verify every adapted/exact copy retains notice, including scripts and mirrors. |
| some_claude_skills, SuperAntigravity | Default-branch MIT root texts retrieved, import pins not verified here. | Establish import revisions and confirm file-level license. |
| RustForge, CreativeForge, 3JSForge, REAForge, Earshot, FFmpeg, UI UX Pro Max, other documented integrations | Existing local notices and source records describe MIT, BSD-3-Clause, optional dual license, or specific exclusions. | Preserve original grants; verify every pinned source independently and every distributed file. |
| Color Expert / Unslop | CC BY 4.0 recorded; Unslop current root license confirmed. | Retain author, source link, license link and changes; do not relabel as MIT. |

## Follow-up review scope

The canonical tree at the audited branch head contains no tracked `claude/skills/` directory. Historic mirror references are not evidence of current packaging parity. Verify any subsequently generated or separately distributed packages include their applicable notices. These changes restore confirmed license texts; no workflow code was deleted or altered. The token optimizer historical path query failed; the exact original upstream import revision remains unverified.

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
