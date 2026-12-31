# Web gesture handoff

Use the project's accessible primitive if it already supports the interaction. Keep keyboard, button and assistive alternatives for every drag action. For a modal sheet, preserve focus containment while open and restore focus on dismissal. Apply the [motion policy](../../references/motion-policy.md).

## Track

- Choose an axis and keep native scrolling and pinch zoom available where compatible. For a horizontal swipe inside a vertical feed, consider `touch-action: pan-y pinch-zoom` on the handle. Test the scrollable body separately.
- On grab, stop the current settling animation and sample the displayed position. Add pointer displacement to that position. Track the active pointer only and release capture on completion. Follow the finger directly within bounds. Drive related visuals such as backdrop opacity from the same clamped progress.
- Keep a recent, timestamped velocity sample along the axis. Use consistent units for distances, speeds and spring inputs. Ignore samples with no elapsed time and expire stale velocity after a pause.

## Settle

1. On `pointercancel` or unexpected capture loss, restore the last committed state. Clear tracking once so a later end callback cannot dismiss twice.
2. Express displacement and velocity relative to the dismissal direction. A decisive flick toward home cancels even after crossing the distance threshold. Otherwise accept sufficient progress or a fast outward release. Use the component's own thresholds. After a pause, decide by position alone.
3. Commit the destination immediately and settle from the displayed position with the release velocity. Use one momentum driver. Disable library inertia if a custom spring owns release. Reduce bounce and travel under reduced motion while keeping direct manipulation.

Test short outward flicks, reversal past the threshold, pause before release, native scroll takeover and grabbing mid-settle on a touch device. For a hold action, cancellation or loss of focus must clear progress without committing the action.
