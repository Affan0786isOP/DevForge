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

## Shop and inventory

Use fixtures or an authorized test environment. Preview one item beside the equipped item. Before confirming, ask the player which slot will change and what they gain or lose. Follow a successful purchase into inventory, equip the item, then reopen the panel. Check that the old item returns to the right place and the new selection persists.

Repeat with a locked item, insufficient funds, a duplicate and a full bag. Show why an action is unavailable and what the player can do next. On rejection, confirm the balance and equipment stay unchanged. Distinguish owned from equipped. Use [monetization](../monetization/SKILL.md) for pricing, eligibility, receipts and durable grants.

## Native UI

Keep design review read-only. An approved mockup alone grants no permission to edit a place. Treat Team Create edits as shared writes. Check authorization separately for asset uploads and publication.

Find the source of the target `ScreenGui` in `StarterGui` or the code that creates it. Decide whether it should survive respawn, then verify that behavior in Play. Compare the actual `PlayerGui` with the approved screen on phone and desktop. Can players see the first complete card and its main action before scrolling, and reach the close control? Record missing assets, visual differences, unwired actions and untested sizes.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#panels).
