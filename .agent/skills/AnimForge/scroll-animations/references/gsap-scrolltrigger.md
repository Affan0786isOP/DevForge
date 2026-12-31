# ScrollTrigger with native scrolling

Use this only after [scroll technique selection](../SKILL.md). Register ScrollTrigger once on the client. Keep a complete static layout and create motion inside a scoped `gsap.matchMedia()` handler for users who allow it and viewports that can fit the scene. Revert the media context on unmount. Check that changing preferences while pinned restores document flow.

1. Measure the trigger against the actual scroller. Define start and end using the visible content interval, accounting for sticky headers. For a dynamic distance use a function for `end`, function-based tween values and `invalidateOnRefresh: true`. Skip the effect when the interval collapses.
2. Give one top-level tween or timeline ownership of each scroll interval. Use `scrub: true` for precise tracking, with linear easing for proportional movement. Child durations divide the available distance. Keep independent enter/leave playback on separate triggers using toggle actions. Avoid giving a nested tween its own scroll clock.
3. Pin only a stable wrapper and animate descendants. Build pins in document order because the space reserved upstream affects later measurements. For simulated horizontal travel, a linear carrier tween can drive child triggers via `containerAnimation`. Those child triggers cannot pin or snap.
4. Coalesce `ScrollTrigger.refresh()` after geometry settles following font, image or asynchronous content changes. Avoid refreshing on each scroll event. Keep native scrolling and remove debugging markers before shipping.
5. Use [scoped teardown](../../animation-engineering/references/gsap/framework-integration.md). Test remounts and backward navigation for extra spacers or duplicate triggers. Confirm keyboard focus never lands behind a pinned surface. Run [scroll verification](verification.md) for substantial changes, including reverse travel and short viewport checks.

[GreenSock source](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-scrolltrigger/SKILL.md) · [MIT notice](../../animation-engineering/references/gsap/LICENSE-MIT)
