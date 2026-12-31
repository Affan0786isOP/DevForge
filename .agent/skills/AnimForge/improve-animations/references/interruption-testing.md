# Interruption checks

Audit and plan modes remain read-only. Use disposable demo data on an authorized local or test surface. Skip consequential actions. Record code-only observations separately when interaction testing is unavailable. Use the [motion policy](../../references/motion-policy.md) for acceptance.

| Probe | Expected result | Investigate on failure |
|---|---|---|
| Reverse an opening and closing control near 30% and 70% progress | Movement continues from the displayed value | Remounts, replacement keyframes, stale target values |
| Toggle five times quickly or switch A → B → C | Last intent wins and persists after all timers finish | Queued work, outdated callbacks, disabled triggers |
| Dismiss a dialog with Escape during entry | Correct focus returns and modal blocking ends on dismissal | Focus traps, inert regions, overlays left active |
| Catch a settling sheet, reverse it, then cancel | No position jump or accidental commit | Competing springs, stale velocity, missing cancellation |

Observe at normal speed first. For a suspected jump, slow playback and sample the affected property or bounding rectangle on adjacent frames around the input. Distinguish an abrupt position discontinuity from an intentional velocity change. Repeat at full speed and with reduced motion. Verify semantic state and focus even if no animation plays.

Report the surface, action, expected and actual state, evidence location and any untested device path. Route a separately authorized fix to animation engineering. Replay the same probes after the change.
