# Capture and runtime

Read the parent skill's authorization boundary before collecting any evidence. Native recording, timing, crop and media-analysis capabilities are preferred if supported and sufficient; do not install or run the fallback just to duplicate them.

## Optional local runtime

This adaptation supplies optional TypeScript analysis helpers, not a registered MCP server. Use an existing supported Node.js 24+ or Bun runtime, system FFmpeg/ffprobe, and (for local browser capture only) Playwright Chromium. Inspect the actual CLI help and use the supported features, not the upstream examples. No operating system is certified by this documentation. The upstream browser support was macOS/Linux; Windows remains unverified for this integration until actually tested.

Check readiness per command, from any shell, with `node "$SKILL/scripts/check.ts" frames sheet` (name the helpers you intend to run; no names checks all). It is read-only. `easing.ts` needs only the runtime, `frames.ts` needs `ffmpeg` and `ffprobe`, `sheet.ts` needs `ffmpeg`, `compare.ts` needs the locked image packages, and `capture.ts` needs Playwright and Chromium. After explicit approval for acquisition, run the step you need from the `scripts` directory: `bun install --frozen-lockfile --ignore-scripts` (verified with Bun 1.5.0; older lockfile-incompatible Bun versions fail closed), then, for capture only, `node node_modules/playwright/cli.js install chromium`, which requires Node even when the helpers run under Bun. `bash scripts/setup.sh` wraps the same three steps where Bash exists. Neither operation automatically grants permission to capture any target. Do not install unrelated prerequisites or disable TLS/browser protections to make setup succeed.

Paths below assume the skill directory is known and output paths are fresh children of a gitignored `.reanimate/` workspace under the intended project. Check the repository's ignore policy; keep raw frames, metadata, comparisons and any temporary logs local. Bound each time range, resolution, frame rate, sample count and run duration; stop unsupported or unapproved operations. The fallback limits captures to 20 seconds, 30 fps and 301 frames, with individual and cumulative decoded-pixel budgets; use smaller regions and shorter intervals. Use sanitized synthetic fixtures to test the tools.

## Local browser capture

The bundled fallback is deliberately limited to an explicit loopback HTTP origin and matching read-only network scope. It does **not** capture external websites, download assets, run user-supplied JavaScript, attach to existing authenticated profiles, or trace GPU/shader data. Use a safe local preview of user-owned/licensed material. Native scoped browser capabilities or a user-supplied recording may cover other authorized targets; when an external service blocks access do not bypass it.

For example, with an already-running authorized harmless fixture:

```bash
node "$SKILL/scripts/capture.ts" --url http://127.0.0.1:4173/fixtures/motion \
  --authorize-origin http://127.0.0.1:4173 --clip 0,0,640,360 \
  --viewport 640x360 --trigger load --duration 1000 --fps 25 \
  --track ".moving" --out .reanimate/example/reference
```

The helper limits request count, response bytes and parallel fetches, and releases each response. A response body is buffered before its size is known, so the byte limits decide what is admitted and counted; they do not cap memory. Use small trusted fixtures.

An origin argument is a technical restriction, not proof of permission. Use an isolated browser environment; confirm the exact navigation, crop, selectors and permitted trigger before capture. On a click/hover/scroll fixture, select a harmless target explicitly; never interact with controls that submit or change real service state. If frame content would include secrets or unrelated users, do not record it.

Record viewport, crop, capture rate, actual timestamps, trigger, relevant role/selectors and any sampling gaps. Capture long enough to see start, movement and settling, or note that the available window clips the effect. Real-time timing is bounded by rendering/scheduling accuracy; do not present it as a deterministic virtual-clock capture.

## User-provided video or GIF

Use an authorized local file, parse as untrusted media, and limit requested ranges and output size. Do not fetch a streaming/social URL or bypass download restrictions; ask the user to supply the file.

```bash
node "$SKILL/scripts/frames.ts" --in recording.mp4 --probe
node "$SKILL/scripts/frames.ts" --in recording.mp4 --out .reanimate/example/reference \
  --start 0 --end 2 --fps 25 --crop 0,0,640,360
```

Determine a useful crop from the existing recording; remove unrelated content, chrome and cursor if possible. Record any resizing and original rate, duration and timestamps. GIF durations and variable frame rates may limit timing precision: extracted frames are a resampling grid for appearance, while `frames.json` keeps `sourceTimestampsMs` and `sourceIntervalMs`, the finest timing the recording supports. No audio is needed for motion characterization; never reproduce protected musical content to synchronize an animation.

## User-provided animation export

For a local Lottie JSON file, inspect authorized layers and motion metadata as data; identify frame rate and in/out points without evaluating expressions or invoking referenced resources. Use a supplied rendered recording for binary Rive or a prototype export that cannot be safely parsed. No dedicated Lottie/Rive runtime is bundled.

## Compare equivalent captures

Determine actual output frame/track paths from the local run; run helpers only when the needed files are present. The fallback supports strict comparisons of like-sized frames from the same capture type and metadata over a comparable timebase. Browser-to-media comparisons require another verified native path; use native analysis where capture conditions are incompatible and report limitations instead of changing thresholds to force a pass. See [verification](verification.md).

```bash
node "$SKILL/scripts/compare.ts" --ref "$REF_FRAMES" --clone "$CANDIDATE_FRAMES" \
  --out .reanimate/example/comparison-1 --motion-threshold 0.08
node "$SKILL/scripts/easing.ts" --track "$TRACK" --selector ".moving" --prop y
```

Paired contact sheets (`sheet.ts compare`) apply the same compatibility checks as `compare.ts`, so sheets cannot pair different slices, crops or capture types; `sheets.json` lists both captures' times.

Read the actual output and report unknowns. FFmpeg can generate contact sheets; their frame labels and timestamps are recorded in the adjacent `sheets.json`, not burned into the image. For maintainers, run `node --test scripts/runtime.test.mjs scripts/runtime.integration.mjs` from the skill directory with dependencies already installed. The browser fixture is opt-in through an absolute `REANIMATE_TEST_CHROMIUM` executable path; never disable browser sandboxing to make a test pass. A local script completing successfully does not in itself prove a motion match. Use the available sheet helper or an equivalent native image viewer to inspect each relevant time interval, not just the first and last frame.
