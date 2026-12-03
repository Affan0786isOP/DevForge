# Step 2: Prepare production inputs

This step prepares the supplied creative material for execution. It does not create a script, narration, concept, storyboard, scene plan, or edit strategy.

## Accepted editorial inputs

Use what the user provides: an existing script or narration, storyboard, edit brief, shot list, reference video, timeline, raw footage, screen recordings, image/audio assets, or direct editing instructions. Existing project material may supply product evidence and visual identity, but it does not authorize inventing the video's narrative.

## Preflight

1. Inventory supplied media and project files. Record file names, duration, frame size/rate, audio streams, orientation, codecs, and obvious integrity issues.
2. Preserve original assets. Put prepared/transcoded copies in the run's media folder and record their source mapping.
3. Identify exact creative constraints: supplied text to preserve verbatim, required shots, order, cuts, durations, transitions explicitly requested, output aspect ratio/resolution/frame rate, audio rules, and deliverable format.
4. Resolve missing fonts, broken links, unsupported codecs, missing media, and ambiguous instructions before composition. Ask one concise clarification when missing input materially affects the edit.
5. Do not force a 15–25-second format. Use the duration of the supplied edit or the user's requested target. For a simple task, skip unnecessary paperwork and proceed with the smallest reliable edit path.

## Production handoff

Always create production-brief.md as a factual input/output manifest—not a creative plan. Include the approved brief/script/storyboard and exact location; source media and prepared copies; required text/assets; technical constraints and permissions/licensing; unresolved blockers; and these machine-readable delivery fields. Replace the example values with the actual user-approved output specification; do not invent creative material:

```markdown
## Format: landscape — 1920x1080
## Duration: 18s
## Frame rate: 30/1
## Frame count: 540
## Audio mode: music=enabled; sfx=enabled; voiceover=disabled
## Audio profile: codec=aac; sample_rate=48000; channels=2
## Required asset: composition/assets/music/selected-track.mp3
## Required asset: composition/assets/fonts/project-font.woff2
```

Frame rate uses a rational value such as `30/1` or `30000/1001`. Frame count is the exact expected decoded video-frame count; keep it and duration consistent with the requested frame rate. The audio-mode line must record all three flags. When all layers are disabled, set all three to `disabled` and omit Audio profile. When any layer is enabled, declare the final mixed-track codec, sample rate and channel count. Add one Required asset line for every local composition asset that must exist; include assets referenced dynamically from code as well as fonts/media. Static HTML/CSS references are also inspected automatically. Do not add scene/story headings or invent a storyboard.

Do not convert this manifest into a new creative plan. Do not rewrite supplied copy. If no approved editorial direction exists, stop and ask for it.

## Gate

Before composition, confirm supplied intent is executable, required assets are available or marked unavailable, originals are preserved, and output specs are understood.