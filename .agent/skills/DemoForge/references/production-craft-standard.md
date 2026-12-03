# DemoForge production craft and reliability standard

DemoForge is a production and post-production engine for small projects. It makes competent editing accessible to people who do not want to learn an editor. It is not a scriptwriter, creative planner, storyboard author, or video-strategy assistant.

## Input contract

Use user-supplied editorial intent: an existing script, narration, storyboard, edit brief, shot list, timeline, reference video, or explicit instructions. Preserve supplied words, order, claims, and required shots unless the user explicitly authorizes changes. You may make implementation-level editing decisions required to realize the approved material (timing, trims, transitions, motion, sound placement, color, layout, compositing), but do not invent the story or write/rewrite scripts, narration, titles, CTA copy, or a storyboard.

If essential creative direction is missing, ask for it. Do not silently fill it with a generic AI concept. Do not require a formal plan for simple work: inspect the source, choose the smallest reliable production path, and deliver.

## Editor-grade craft

- Establish a coherent visual language from supplied references, source assets, or project identity. Keep it consistent while varying shot scale, rhythm, composition, and motion.
- Avoid generic SaaS cards, random particles, gratuitous gradients, repeated zooms, identical scene templates, stock-like filler, and motion that exists only to look busy.
- Use source UI/footage as evidence. Distinguish genuine captures from recreated graphics; never fake product behavior or claims.
- Prefer specific, surprising execution over familiar presets. Think laterally about how supplied content can be revealed, connected, transformed, or spatially staged—but stay grounded in approved material.
- Complexity must have purpose. A simple shot may be right; a sequence must not be simple merely because the system defaulted to cards and fades.

## Transitions and continuity

Transitions should connect scenes rather than merely separate them. Choose techniques that fit adjacent shots: match cuts on position/shape/color/direction/scale; continuous camera or spatial handoff; object or typography transformation; motivated wipe; action cut; parallax/depth handoff; split/recompose; graphic bridge; or an audio pre-lap/post-lap when audio is enabled.

Do not use crossfades as the universal default. Avoid transition packs that make every scene feel unrelated. Maintain screen direction, focal hierarchy, brand consistency, and readable settling time. A distinctive transition must be motivated and technically stable.

### Page and scene handoffs

For website/app page transitions, preserve a recognizable anchor (cursor, device frame, UI element, shape, text baseline, camera position, or scroll direction) across the handoff. Prefer shared-element/match-move transitions, continuous scroll or camera movement, mask reveals, object morphs, or action cuts when the actual source footage supports them. Avoid unrelated page-slides that make each page feel like a separate template. If a transition cannot be made stable at arbitrary frame seeks, simplify it to a clean motivated cut rather than ship a broken effect.


## Reliability rules

- Build deterministic, frame-seekable compositions. Avoid wall-clock state, unseeded randomness, runtime network assets, unstable font loading, and animations that depend on playback history.
- Use local, verified assets and explicit fallbacks. Preserve originals; prepare copies.
- Keep scene/clip boundaries, keyframes, transitions, audio cues, and render settings inspectable in the project.
- Run HyperFrames lint/check and inspect snapshots. Test every transition boundary and representative midpoints, then inspect the exported MP4—not only the preview.
- Validate the actual container, decodable video stream, codec, dimensions, duration, frame count, and poster dimensions with FFprobe. Missing FFprobe is a failed production gate.
- Listen to final audio when present; verify sync, clipping, intelligibility, and balance. If playback is unavailable, disclose it.
- Fix defects in the project and rerender. Do not patch isolated QA frames or claim verification that was not performed.

## Existing skill routing (do not create new skills)

Use existing repository/installed skills and references only when needed: AnimForge for animation engineering, motion vocabulary, performance and review; UIForge for visual craft, typography, layout and polish; 3DForge for purposeful 3D/spatial work; QualityForge for validator/runtime/test review; existing HyperFrames animation/keyframe/creative/registry/CLI references for composition; Media-use/FFmpeg for source-media preparation and independent technical QA; Earshot only for requested real-recording audio.

Search the existing skill catalog and relevant upstream skill libraries before proposing a missing capability. Do not create a new skill as part of DemoForge improvement. Load only the relevant specialist; do not preload every skill.

## Delivery standard

Deliver the finished MP4, editable composition/project, a separate poster image when useful, and a concise factual delivery/QA report. Do not generate promotional share copy unless separately requested. Keep the poster separate from the video; never re-encode the finished video solely to bake a thumbnail into frame zero.