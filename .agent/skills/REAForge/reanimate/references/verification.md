# Motion verification

A comparison is only meaningful between two scoped, comparable observations. Read the parent skill's authorization and fidelity boundary. For third-party motion characterization compare against an abstract specification, not a required pixel-identical proprietary page. Pixel parity is restricted to owned/licensed designs and assets.

## Capture equivalence

Use the same viewport/crop dimensions, source frame rate, device scale, trigger timestamp and path, scroll values, duration, pre-roll, clock, seed, and renderer when applicable. Record all differences. If recorded media is the baseline, match its known crop and timebase; do not manufacture precision by resampling. The media helper records the source presentation times: `sourceIntervalMs` is the widest gap between them in the slice, and `compare.ts` reports timing unknown when that gap exceeds the timing tolerance or is not recorded (re-extract older frame sets). A recorder that duplicated frames into a higher rate is not detected, so check for repeated frames before relying on such a recording. Missing frames, empty tracks, ambiguous region/time alignment, insufficient movement, or unavailable metadata invalidate affected assertions rather than passing them.

Check reference-repeat differences before comparing stochastic scenes. Report the observed noise floor; a virtual clock does not establish repeatability across workers, GPUs or browsers. Do not align away a trigger delay: record any alignment offset and check timings relative to the original trigger. Resolve capture inconsistencies before tuning the implementation.

## Acceptance baseline

Define criteria at scope time. For every applicable row:

| Metric | Suggested parity budget |
| --- | --- |
| Start, end and visible duration | Each within 80 ms |
| Stagger | Same order, each gap within 40 ms |
| Movement | Same direction, travel distance within 10% when normalized to element size |
| Curve | Same fitted family; normalized track mean error within 5% of its reference range |
| Quiescence | No unrequested motion in stationary intervals |
| Owned/licensed exact visual parity only | Mean pixel mismatch within 2%; no frame above 5%; rest mismatch within 0.5% |

These are reference-comparison targets from upstream, not general motion-policy constraints. The bundled strict frame-comparison helper accepts at most 2% mean and worst-frame mismatch, does not infer rest intervals, and cannot prove per-property curve or stagger acceptance by itself; apply the stricter reported result and evaluate the remaining rows independently. For original adaptations use criteria chosen for the destination and authorized specification. An unavailable, degenerate or unsupported measurement is unknown even if a different metric passes. Treat zero-range tracks separately; division by zero is not a match. Pixel mismatch measures rendered appearance, not whether curve/trigger timing passed. If using masks or blur, state the criteria before comparison and report unmasked/sharp metrics where available; never silently relax thresholds.

Reduced motion, keyboard/touch usability, accessibility and representative-device performance are independent implementation gates; a close recorded comparison cannot replace them.

## Interpret the result

- Offset: where the candidate timeline is aligned to the reference. Preserve the raw trigger error even if alignment helps assess shape.
- Mean/worst frame mismatch: appearance discrepancy, only an acceptance target for authorized pixel parity.
- Activity curve and change window: aggregate first/last change and peak timing; corroborate every important element/property individually.
- Track mean/max absolute error, fitted family and overshoot: assess shape and units; an aggregate activity peak can hide stagger mistakes.
- Inspect relevant timestamped side-by-side views; check still intervals, clipping, missed transitions and unsupported channels. Count comparable samples and disclose gaps.

If the motion lags by a uniform amount, check trigger and pre-roll before easing; if shape differs, inspect per-property timing and curve; if the final state differs, check fill/end state. Movement in an unexpected interval, missing channels and changed scroll thresholds are distinct failures. For nondeterministic output report both sharp and blurred/noise-aware evidence, but cannot claim exact parity from blurred evidence.

Use a fresh comparison directory for each round. Hand measured discrepancies to the authorized implementation owner; cap refinement at five rounds. Stop earlier if scope, missing rights, unsupported tools or noise make a row unverifiable. Retain failure data and report rather than dropping rows or claiming a pass.
