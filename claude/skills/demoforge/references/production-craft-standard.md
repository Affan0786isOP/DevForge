# DemoForge production craft and reliability standard

DemoForge is a production and post-production engine for small projects. It makes competent editing accessible to people who do not want to learn an editor. It is not a scriptwriter, creative planner, storyboard author, or video-strategy assistant.

## Input and editorial boundary

Use user-supplied editorial intent: an existing script, narration, storyboard, edit brief, shot list, timeline, reference video, source footage, or explicit edit instructions. Preserve supplied words, order, claims, shots, and intended meaning unless the user explicitly authorizes a change.

DemoForge may make the implementation decisions needed to realize approved material: trims, timing, transitions, motion, framing, compositing, typography, color treatment, sound placement, mixing and rendering. It must not silently invent or rewrite the script, narration, hook, story, storyboard, narrative order, claims, product capabilities, metrics, testimonials, CTA, or promotional copy. Do not make recreated UI or conceptual imagery look like genuine product evidence. Label illustrative material when a viewer could reasonably mistake it for a real capture.

If essential creative intent is missing, ask for it rather than filling the gap with a generic AI concept. Do not require a formal plan for simple work; use the smallest reliable production path that preserves the supplied intent.

## Transitions

- Give every non-cut transition a clear editorial reason: connect an action, spatial relationship, shape, color, direction, scale, object, typography, or sound between adjacent scenes.
- Choose the transition from the two shots it connects. Suitable techniques include match cuts, shared-element movement, continuous camera/scroll movement, object or typography transformation, motivated wipes, action cuts, parallax/depth handoffs, split/recompose, graphic bridges, and audio pre-laps/post-laps when audio is enabled.
- Do not use crossfades, generic wipes, card slides, or transition packs as the universal default. Do not add effects merely to make a simple cut look elaborate.
- Keep transitions technically stable at arbitrary timestamps. Inspect the last settled frame before the boundary, the transition itself, the first settled frame after it, and intermediate points. If the effect cannot render correctly from an arbitrary frame seek, simplify it to a motivated cut.
- A transition passes only when it connects the adjacent material, preserves legibility and focal hierarchy, has no blank/stale/clipped frame, and settles cleanly into the next scene.

## Continuity

- Maintain the source project's visual identity: brand colors, typography, UI proportions, image treatment, and established motion language.
- Preserve screen direction, camera direction, spatial scale, focal hierarchy, and the position or movement of recognizable anchors across connected scenes.
- For website/app transitions, retain an anchor when footage supports it: cursor, device/window frame, UI element, shape, text baseline, camera position, or scroll direction. Prefer shared-element/match-move, continuous scroll/camera, masks, object morphs, or action cuts over unrelated page-slides.
- Vary shot scale, composition, rhythm, and stillness without making the sequence feel random. Use a consistent pace and intentional breathing room; do not let one scene's exit fight the next scene's entrance.
- Continuity is reviewed across the complete sequence, not just one attractive frame. A transition that looks good alone but breaks direction, geography, brand, or pacing fails.

## Motion

- Motion must reveal, connect, transform, emphasize, or clarify something. Keep a recognizable focal point and a readable establish → action → settle shape.
- Preserve adequate settled reading time for all text. Beat alignment never outranks comprehension or the user's supplied timing.
- Implement seek-safe, deterministic animation. Derive animated values from the requested absolute frame/time; do not depend on playback history, wall-clock state, timers, network responses, or unseeded randomness.
- Load fonts and local assets deterministically. Any intentional randomness must be seeded and the seed recorded in the production brief.
- Test cold starts and arbitrary seeks at the opening, representative midpoints, every transition boundary, and the ending. No stale state, flashes, blank frames, jumps, or animation that only works during continuous playback.
- Use the smallest motion treatment that achieves the intended result. Stillness is valid; gratuitous movement is not.

## Typography

- Use the source project's actual brand fonts and weights when identifiable and available. Otherwise use a deliberate, locally available and appropriately licensed fallback; do not fetch fonts from a runtime network dependency.
- Preserve user-provided copy verbatim. Do not rewrite or shorten text to make a layout fit unless explicitly authorized. If text does not fit, adjust layout, line breaks, sizing, timing, or composition while preserving the wording.
- Establish a clear type hierarchy for headline, supporting copy, labels, captions, and UI evidence. Maintain consistent weights, sizes, line heights, tracking, and alignment across scenes.
- Keep text inside the output and platform safe areas. Check clipping, overlap, truncation, collisions with controls/edges, small-size legibility, and contrast at the actual delivery resolution—not only in a large editor preview.
- Allow sufficient settled time for a viewer to read every required line. Do not use motion, beat sync, or transitions to rush text.
- Run the HyperFrames contrast/layout checks and inspect the rendered frames. A passing automated contrast report does not prove that font loading, wrapping, hierarchy, or real-world readability is correct.

## Visual specificity and evidence

- Build a coherent visual language from the supplied project, source assets, genuine captures, or user-provided references. Avoid generic AI-card templates, repeated identical scenes, stock-like filler, random particles, gratuitous gradients, repeated zooms, and decorative motion without purpose.
- Use genuine source UI/footage as evidence. Never fake product behavior, screenshots, feature states, user counts, metrics, outcomes, or testimonials.
- Keep recreated UI, illustrative diagrams, and conceptual imagery clearly distinguishable from actual captured product behavior whenever confusion is possible.
- Every scene must earn its place by showing supplied material, useful evidence, context, or a visual relationship. Do not add a new narrative beat or claim to fill time.
- A simple composition is acceptable when it serves the material. Editor-grade means intentional, specific, coherent, and finished—not maximum complexity.

## Audio

- Treat `--no-music` and `--no-sfx` as hard opt-outs. Never add, restore, substitute, or derive a disabled audio layer. Disabled layers must remain absent from the composition and final export.
- Voiceover is opt-in only. Use supplied narration or exact user-approved narration text; do not write narration, transcribe ambient audio into a script, or generate speech without explicit authorization.
- When music is enabled, use one coherent bed unless the supplied edit calls for a deliberate change. Keep it subordinate to dialogue and important product sounds; duck it only when the approved voice track needs space.
- Use SFX sparingly and purposefully. Sync sequential-event effects to the corresponding visual frame, avoid repetitive or competing sounds, and keep peaks free of clipping/distortion.
- Check voice intelligibility, music/SFX balance, unwanted silence, clipping, and audio/video sync by listening to the complete exported video when audio is present. Measurements support listening; they do not replace it.
- If listening is unavailable, disclose that limitation and do not claim complete audio QA. Respect licensing and provenance requirements for every used external recording.

## Reliability and delivery

- Use local, verified assets and explicit fallbacks. Preserve source media and prepare copies; never modify originals as part of preparation.
- Keep scene/clip boundaries, keyframes, transitions, fonts, audio cues, source mapping, and render settings inspectable in the composition/project.
- Avoid runtime network assets, unstable font loading, wall-clock state, unseeded randomness, and undeclared dependencies. Repeated runs with identical inputs and settings should produce consistent timing and composition; byte-identical MP4 output is not guaranteed across encoder/OS versions.
- Run HyperFrames check and snapshot inspection before rendering. Test every transition boundary and representative midpoints, then inspect the exported MP4—not only the preview.
- Validate the MP4 container and sole H.264 video stream, exact requested dimensions, average frame rate, decoded frame count and duration with FFprobe. Validate audio presence/absence against the declared mode and every enabled stream's codec, sample rate, channels and start/end timing against video. Validate a separately decodable JPEG poster at the requested dimensions, all declared/static local assets, and the absence of alternate root-level video deliverables. Fully decode the MP4 and poster with FFmpeg; missing FFprobe or FFmpeg is a failed production gate.
- HyperFrames remains the only composition, audio-mix, and final-render system. FFmpeg is optional for supplied-source preparation and read-only exported-MP4 inspection; never patch or re-encode the finished MP4 to hide a defect.
- Deliver MP4 (H.264-compatible) only. Deliver the poster as a separate JPEG image; never bake it into frame zero or re-encode the video solely for thumbnail control.
- Deliver the editable composition/project and a concise factual delivery/QA report with inspected timestamps, audio review status, defects fixed, and any unavailable checks.

## Release gate

A run is production-ready only when all applicable checks pass:

- [ ] Supplied script/storyboard/edit intent and required claims/copy are preserved; no unapproved narrative or product claims were added.
- [ ] Every transition is motivated, seek-safe, and reviewed at its boundary and settle.
- [ ] Screen direction, spatial anchors, project identity, rhythm, and pacing remain coherent.
- [ ] Motion is purposeful, deterministic, and tested at arbitrary frame seeks.
- [ ] Fonts, copy, hierarchy, contrast, safe areas, wrapping, clipping, and reading time pass at final resolution.
- [ ] Visuals are source-specific; genuine evidence is not faked or confused with illustration.
- [ ] Audio opt-outs are honored; enabled audio is balanced, synced, licensed, and listened to—or its review limitation is disclosed.
- [ ] Original media is preserved; required local assets and fonts are present and verified.
- [ ] HyperFrames checks and exported-file review pass; MP4 metadata and separate poster validate.
- [ ] The editable project and factual QA report accompany the MP4.

A failed gate is not waived by a visually attractive preview. Fix the source composition and rerender; do not patch isolated QA frames or claim verification that was not performed.

## Existing skill routing (do not create new skills)

Use existing repository/installed skills and references only when needed: AnimForge for animation engineering, motion vocabulary, performance and review; UIForge for visual craft, typography, layout and polish; 3DForge for purposeful 3D/spatial work; QualityForge for validator/runtime/test review; existing HyperFrames animation/keyframe/creative/registry/CLI references for composition; Media-use/FFmpeg for source-media preparation and independent technical QA; Earshot only for explicitly requested real-recording audio.

Search the existing skill catalog and relevant upstream skill libraries before proposing a missing capability. Do not create a new skill as part of DemoForge improvement. Load only the relevant specialist; do not preload every skill.
