# Coordinate a group

Use this when several elements respond to one event. Apply the [motion policy](../../references/motion-policy.md) to the group as well as each part. An individual transition can feel quick while its stagger makes the final control arrive late.

1. Name the change the user should notice. Pick one lead element. Keep persistent controls and unrelated content still. For example, when a compact player expands, the artwork can connect the two layouts while the transport controls remain usable.
2. Start independent changes together. Overlap related motion around a meaningful event, such as a check appearing as the progress ring completes. Wait only for an actual dependency. Use timeline labels or a common progress value when several tracks depend on the same event.
3. For a stagger, budget the entire wave. For N items of equal duration, the last ends at duration + (N − 1) × gap. With N > 1, cap the gap at the remaining time divided by N − 1. If nothing remains, reveal together. Animate only changed items and preserve list identity on reorder.
4. During replacement, reserve the correct layout space. Give only the active view focus and input. Avoid serial exits that hold the next view off screen. Cancel pending delays when intent changes.

Verify with a single item, a long list, and a second action during the sequence. Under reduced motion, remove stagger and decorative movement. Keep explanatory steps individually accessible. For a handoff, identify the lead, simultaneous changes, dependencies, stationary elements and the time when controls become usable.
