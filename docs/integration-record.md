# Integration record

This branch reconstructs selected changes from upstream pins and the pre-sync baseline be2faa6. It is not a byte-for-byte restoration of the unavailable integration commit. Use the following record where earlier source entries describe a different revision.

| Scope | Integrated material and limits |
|---|---|
| AutoForge and AgentForge | Superpowers v7.1.0 (522986da), adapted session and delegation helpers with local authorization and review rules |
| QualityForge | Cloudflare validators ff8913ca, adapted Never-Get-Hacked 1d933416 and Superpowers debugging references. Independent over-engineering review. Full Audit requires safe file handling support. |
| UIForge | Impeccable d2467a4d, Unslop 7b01aa91, UI UX Pro Max d18aea91 and selected Emil Kowalski changes 82d613b2 |
| AnimForge and CreativeForge | Selected 82d613b2 motion updates, retained Scrolltide adaptations, local creative selection and history fixes |
| DemoForge | HyperFrames 0.10.63 contract and selected modules, retained older references subject to that contract. See the bundled HyperFrames upstream record. Local production approval remains required. |
| VoiceForge | Blader v5.0.2 and Sloptrim v0.9.10 (`c336e6f`) with local verification and compatibility policy |
| RankForge | Selected claude-seo f599db7b changes. Page, schema and technical retain partial 2.5.0 provenance. No upstream launcher or hooks. Local offline drift tools. |
| RustForge | fast-anything 3.5.0 at 14d771da. Optional external worker. |
| 3JSForge and REAForge | Three.js r188 guidance, defensive REA documentation updates. No external runtime bundled. |
| Reanimate (REAForge) | Optional motion-evidence specialist adapted from MIT-licensed `3f7a55a2986a84ca2173e86ee9127eefe31d046d`; [provenance](../.agent/skills/REAForge/reanimate/PROVENANCE.md) records scope and tooling limits. Existing REA entrypoints preserved; original motion implementation remains with AnimForge or 3JSForge. |
| Standalone | Emil Kowalski 82d613b2 Sonner and Swift adaptations. VibeCurb c324ba76 brief and strategy sections. Selective Gravitas updates. Native session handoff replaces Token Optimizer. |
| Media | [Standalone engine](../.agent/skills/media-use/PROVENANCE.md) retained with privacy changes. The newer CLI migration is deferred pending offline and audio parity. No earlier Pixabay recordings are bundled in this package. |

## Notices and source access

The root [MIT License](../LICENSE) covers DevForge's own material only. Third-party material keeps its own terms, so keep upstream notices with their files. Consult [third-party notices](third-party-notices.md) and the following package records. The hosted [MCP server](native-routing.md#mcp-server) also serves this third-party text publicly, so check the terms of new imports before redeploying it.

- [Repowise references and corresponding sources](../.agent/skills/project-intelligence/PROVENANCE.md) carry AGPL-3.0-only terms.
- [Original synthesized cues](../.agent/skills/media-use/audio/assets/sfx/CREDITS.md) are DevForge's own work under the root MIT License.
- [Brag](../.agent/skills/DemoForge/BRAG-LICENSE), [music attribution](../.agent/skills/DemoForge/assets/music/README.md#license) and [HyperFrames](../.agent/skills/DemoForge/references/hyperframes/LICENSE) have distinct notices. Retain the OFL files alongside the fonts.
- [VibeCurb](../.agent/skills/brandkit-gen/LICENSE-upstream.txt) and [Emil Kowalski](../.agent/skills/ask-sonner/LICENSE-upstream.txt) MIT notices also accompany their other standalone adaptations.

## Upstream documentation boundaries

- FFmpeg is pinned in DemoForge/references/ffmpeg/UPSTREAM.md. The upstream references to `../docs/contract.md` resolve locally at `.agent/skills/DemoForge/references/ffmpeg/upstream/docs/contract.md` (matching [the upstream contract](https://github.com/kajisho5/ffmpeg-skill/blob/6e452fe4f3f1d15787a02c061e4a7736bf1fa2b6/docs/contract.md)).
- The two images and `tests/edits.md` linked from the historical Blader upstream documents are not packaged. Use VoiceForge/blader-rewrite's local guide and provenance record instead.
- The migration plans, grouped roadmap and baseline search audit are historical. Use the [contributor guide](../CONTRIBUTING.md) for present-day maintenance.
