# DemoForge SFX asset library

Source inventory: 260 Kenney recordings from the pinned latent-spaces/brag snapshot. The original upstream analysis metadata is retained.

## Restore missing files

The repository snapshot currently includes only a subset of the 260 recordings. Use the bundled verified sync script to restore missing files from the pinned source. It verifies each downloaded file against its Git blob SHA before writing, never modifies correct files, and refuses to replace mismatched existing files unless --overwrite is explicitly supplied.

```bash
python <skill-dir>/scripts/sync_sfx_assets.py --dry-run
python <skill-dir>/scripts/sync_sfx_assets.py
python <skill-dir>/scripts/sync_sfx_assets.py --verify-only
```

Offline or blocked network? Keep using present files and do not claim the full library is restored.

## Source and licence

The upstream SFX analysis identifies Kenney as the asset source. Kenney states that assets on its asset pages are public-domain CC0, usable commercially without required attribution; optional credit is Kenney.

- Casino Audio: https://kenney.nl/assets/casino-audio (CC0)
- Impact Sounds: https://kenney.nl/assets/impact-sounds (CC0)
- Interface Sounds: https://kenney.nl/assets/interface-sounds (CC0)
- UI Audio: https://kenney.nl/assets/ui-audio (CC0)
- Kenney licence FAQ: https://kenney.nl/support
- Pinned source snapshot: https://github.com/latent-spaces/brag/tree/06379432a9243c951dfcc051153be18d2d261044/skills/brag/assets/sfx
- Full file/hash inventory: source-manifest.json

Folder mapping follows the upstream source and analysis metadata. Keep this README and manifest with the assets.