# HyperFrames upstream provenance

- Repository: https://github.com/heygen-com/hyperframes
- Original import: v0.8.49, commit `cb9ca4f0af1fd5d4e8f5e42690e5d72b5377b4ee`. In the baseline, 261 of 270 files match that import after line-ending normalization, including six binary matches.
- Partial update: v0.10.63, commit `78f4432694ed91817a9be6b62e2c02fb46026855`. CLI and registry guidance, current root references and frame presets follow this revision with DemoForge adaptations. The HyperFrames CLI is installed separately.
- Core recipes, animation, keyframes, audio, and most creative references retain their original layout. Retained scripts include audio carve and audio-data extraction. The voiceover carve and buses note is DevForge guidance.
- DemoForge owns the production workflow, local render authorization and external-operation consent. The embedded modules omit upstream plugin installation, unattended setup, telemetry, usage and automatic cloud/feedback instructions. The CLI is pinned, with telemetry disabled and installation of further skills skipped.
- Composition rules added on 2027-01-02 from later upstream commits [`644b28613`](https://github.com/heygen-com/hyperframes/commit/644b28613b500d14016f12e9b9ff8efabeebdd96) (declare variables before binding), [`805304e79`](https://github.com/heygen-com/hyperframes/commit/805304e79d619f880949bf9d41e0eb5991dd93bf) (no timers inside `waitUntil`), [`723f0bbd1`](https://github.com/heygen-com/hyperframes/commit/723f0bbd1cfabbe958862213eec34c41bb30b92f) (one captions track) and `d92ee43a6` (renders started in the same second). Each was checked against the 0.10.63 behaviour or limit it describes; the pin did not move. Desktop handoff, Framey and telemetry text were not taken.
- The upstream Apache 2.0 notice is in [LICENSE](LICENSE). Each bundled font family has its SIL Open Font License beside the font files.

The old route, interview, production-loop and review-loop documents are v0.8.49 history. Use [DemoForge Steps 1–4](../../SKILL.md) for active production. These historical files also supply context for retained Media Use references and frame-packet consumers.

## Maintainer checks

Run the DemoForge tests when updating this integration. The Python suite includes the validator, SFX restorer, render helpers and real FFmpeg fixtures:

```bash
python -m unittest discover -s <skill-dir>/scripts -p 'test_*.py' -v
```

Run `run_hyperframes_render_tests.py --suite --duration 24 --output-dir <isolated-run-dir>` for the rendered fixture. These maintainer checks cover implementation behavior. For a user deliverable, run the production checks in [Step 4](../step-4-deliver.md).
