# Canvas and GPU motion

Use this reference only after obtaining explicit authorization for the relevant graphics instrumentation. For a third-party reference, prefer an authorized screen recording and characterize generic visible motion; do not extract or port shader source, texture, geometry, model, buffer, scene serialization, asset URLs or script payloads. Even for user-owned/licensed targets, this integration is for motion investigation, not asset acquisition.

## What can be measured

Start with the pixels and supported native observations. If they are insufficient and the approved local runtime advertises a suitable numeric-channel capability, measure time-series values for authorized targets (object transform, generic animated uniform, camera position, draw cadence). Separate observed numeric facts from a hypothesis about the renderer. Use no GPU trace command until the actual supported flags and side effects are verified; if a tool cannot exclude out-of-scope data collection, do not use it.

- A continuously advancing clock is characterized by its rate and units.
- A transition has a from/to range, onset, duration, and fitted easing.
- A there-and-back channel is split at the turning point.
- An oscillation has period, amplitude, and optional phase.
- Stepped channels have a sequence of observed values and timestamps.
- A pointer-follow curve can be fit as a lag. Distinguish a per-frame response from the frame-time-independent response; record frame cadence and uncertainty.

For a scoped, authorized synthetic fixture, a controlled virtual clock and a recorded seed can improve repeatability. Capture the same settings twice and compare the noise floor. Workers, timer scheduling, network responses, video time, GPU hardware, drivers and asynchronous rendering may differ. Never promise identical frames solely because the tool offers a clock. Treat an unsupported channel or unobserved compute state as unknown; absence in a DOM inspection is not evidence of absence in a canvas.

Compare same-kind, semantically corresponding channels with equivalent trigger, region, capture rate, clock, seed, renderer and device settings. Use the [verification](verification.md) timing and curve criteria only when units and reference ranges are compatible. Record cadence differences and uncertainty, and report both sharp and blurred results when stochastic output needs a separately agreed density comparison.

Use 3JSForge for authorized original native Three.js implementation. Do not replace a new design with a reproduction of a protected scene; employ original shaders/models/geometry and accessible fallback behavior.
