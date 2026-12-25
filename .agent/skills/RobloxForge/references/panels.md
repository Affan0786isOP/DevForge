# Panel transition matrix

Populate the next panel before revealing it. Keep a single owner for the backdrop, focus and input capture. Cancel obsolete transitions and guard completion callbacks with the current transition ID. Snapshot previous focus and HUD visibility on first open and restore them once on final close.

| Reproduction | Inspect |
|---|---|
| Open inventory after switching profiles | First visible frame contains current values or an explicit loading state |
| Change tabs during an entrance | No stale rows, empty shells or competing selection highlights |
| Close during overshoot and reopen immediately | Old callbacks cannot hide the new view, no detached outline or invisible input blocker |
| Focus a search field, rotate and dismiss the keyboard | Field, selected row and exit remain reachable |
| Dismiss with controller, then respawn | Focus lands on an existing control and movement works again |

Repeat idle and with each panel open on compact and wide phones, tablet and desktop. Inspect actual PlayerGui rectangles against touch controls, insets and other ScreenGuis. Tap corners as well as centers. Check small-screen text after localization. Record untested screens explicitly.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#panels).
