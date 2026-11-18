# Sources and Upstream Acknowledgements

This document is the central source register for DevForge. It records upstream Git repositories, individual skills, and external reference material that DevForge imports, adapts, combines, or consults.

For exact imported paths and migration coverage, see [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md). For license and copyright notices, see [docs/third-party-notices.md](docs/third-party-notices.md).

## Confirmed upstream repositories

| Upstream repository | How DevForge uses it | Status / evidence |
|---|---|---|
| [Affan0786isOP/PULSE-2.1](https://github.com/Affan0786isOP/PULSE-2.1) | Source of the initial skill migration, including 89 `SKILL.md` entrypoint files (84 unique definitions), the Frontend Craft and Motion Engineering support trees, Brag workflow materials, and HyperFrames reference materials. | Imported and adapted; detailed path-level record in [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md). |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | Source of selected SEO support documents, templates, and reference materials restored into the Search Visibility skill. | Imported as reference material and locally adapted; commit `468ed5b0d9e3249394783710e54abb02837e326b`. See [third-party notices](docs/third-party-notices.md). |
| [obra/superpowers](https://github.com/obra/superpowers) | Upstream skills consulted for DevForge's development workflow and skill design. | Reference/skill source identified in the migration work; individual retained skills and exact file-level reuse require a provenance audit before claiming a complete import list. |
| [blader/humanizer](https://github.com/blader/humanizer) | Humanization workflow source used for rewriting. | Combined/adapted in the Humanization skill; exact retained files should be checked against the current skill tree. |
| [shir-danishyar/humanize](https://github.com/shir-danishyar/humanize) | Humanization workflow source used for independent validation. | Combined/adapted in the Humanization skill; exact retained files should be checked against the current skill tree. |

## Skill-level source relationships

| DevForge skill / area | Upstream skill or project | Relationship |
|---|---|---|
| `frontend-craft` | PULSE-2.1 component skills | Composite router over migrated specialist skills; see the import manifest for exact paths. |
| `motion-engineering` | PULSE-2.1 motion skills; optional `awwwards-motion` extension | Composite router; specialists and supporting references are migrated as documented in the manifest. |
| `seo` / Search Visibility | PULSE-2.1 SEO skills; AgriciDaniel/claude-seo references | Composite workflow with local routing/lifecycle design and imported supporting references. |
| `brag` | PULSE-2.1 Brag workflow and embedded HyperFrames skill references | Brag remains the workflow entrypoint; HyperFrames materials are supporting references, not standalone DevForge entrypoints. |
| `humanization` | `blader/humanizer`; `shir-danishyar/humanize`; Sloptrim diagnostics | Combined workflow: rewrite, independent validation, and local diagnostics. The exact Sloptrim upstream repository URL and file provenance are not recorded here yet. |
| Other migrated specialist skills | Primarily PULSE-2.1 migration | Consult [IMPORT_MANIFEST.md](IMPORT_MANIFEST.md); do not infer a separate upstream repository unless a source is explicitly recorded. |

## What counts as a source

- **Imported**: files or assets copied into DevForge from an upstream project.
- **Adapted**: upstream material materially changed for DevForge.
- **Combined**: multiple upstream skills or projects form one DevForge workflow.
- **Reference**: consulted for guidance, without necessarily copying its files.
- **Local**: authored for DevForge; no external upstream is asserted.

## Provenance and maintenance policy

1. Add an entry whenever an external repository, skill, reference, script, template, or asset is introduced.
2. Record the canonical repository URL, exact skill/file path, pinned commit or release where practical, license, relationship (imported/adapted/combined/reference), and DevForge destination path.
3. Keep copyright and license text in [docs/third-party-notices.md](docs/third-party-notices.md); this register is an index, not a substitute for license notices.
4. When a source is removed or replaced, update this register and the import manifest in the same change.
5. Do not describe this register as exhaustive until every current skill entrypoint and supporting file has been checked for upstream provenance.

## Audit status

The repository already has a path-level [import manifest](IMPORT_MANIFEST.md) and an SEO-specific [third-party notice](docs/third-party-notices.md). This register consolidates the upstream projects explicitly identified by those records and the Humanization/Superpowers migration work. **A full file-by-file provenance audit remains necessary** to identify every upstream used by every skill and supporting asset, especially older standalone skills and assets whose origin is not recorded in the current manifest.
