# Motion analysis

Use measured motion parameters to characterize a reference or specify original work. Read the parent skill's authorization and fidelity boundary first. The specification is not source code or a license to copy protected expression. Use semantic role labels for third-party references and include visual/layout styling only for an authorized owned/licensed parity task.

## Specification

Record the reference identity and time range (redacted if necessary), region/crop and scale, viewport, source frame rate, trigger, clock mode/seed, pre-roll, duration, device/browser, uncertainty and evidence paths. Record the intended destination stack only if there is an implementation handoff; match its existing animation library.

A minimal row per property:

| Role | Property | From/to or range | Start/duration (ms) | Easing | Stagger/repeat | Evidence/confidence |
| --- | --- | --- | --- | --- | --- | --- |
| Example item | opacity | 0 → 1 | 100 / 200 | ease-out (fit) | 40 ms | track, high |

Use synthetic fixtures or owned/licensed material for examples. Describe motion-relevant bounds, transform origin, overflow, and clipping only as needed to interpret the measured trajectory. For scroll-linked motion, use scroll position or normalized scroll progress instead of wall-clock time. Record loops by period, direction and repeat count; record spring overshoot and settle time rather than guessing library-specific spring constants.

## Deriving measurements

Use the strongest *authorized* evidence available.

- Declared local CSS/WAAPI animation timing can establish delays, duration, keyframe easing, iteration and direction; transition values are not proof that a transition actually ran. Corroborate with rendered observations.
- For a numeric track, measure first and last change, normalize displacement by element size, fit a named curve family, and record residual error and overshoot. A fitted curve is not proof of original source code. Split multi-phase or there-and-back motion into separate intervals; preserve loop periods and stationary regions.
- For a known-rate frame sequence, anchor time zero to the trigger frame. Start time is (first changed frame − trigger frame) / fps; observed duration is (last changed frame − first changed frame + 1) / fps. Report at least one frame of uncertainty when only frames support the values; variable-rate sources require actual timestamps. Resampling does not improve original resolution. If the trigger is unknown, report relative timing only.
- A large early change with smaller late changes suggests ease-out; the reverse suggests ease-in; near-symmetric change suggests ease-in-out; uniform change suggests linear. Overshoot may indicate a spring or back easing; neither is uniquely identifiable from endpoints.
- Detect stagger by onset differences between sibling tracks; inspect all moving and expected-stationary elements, including opacity, clipping, shadows and scale. Label unseen phases unknown. Do not infer exact movement from a single still image.
- For scroll-linked effects, record value against scroll progress, entry/exit thresholds, pinned intervals and direction; distinguish a scroll-triggered time animation from a directly scroll-driven curve.
- For pixel-only sources, crop recorder chrome and cursors, note viewport versus encoded-pixel scale, and review the relevant entire timestamped sequence. Convert video-pixel motion to CSS-pixel estimates only when the crop/view scale is known.
- For an authorized Lottie JSON file, the frame rate and in/out points establish timeline units; parse it as data, never execute external resources or assume that declared keyframes match rendered behavior.

Keep evidence of what did not move, unexpected motion and ambiguities. Transfer a generic parameterized specification to the implementation owner; honor the [motion policy](../../../AnimForge/references/motion-policy.md) rather than copying measured values into an unsuitable product context.
