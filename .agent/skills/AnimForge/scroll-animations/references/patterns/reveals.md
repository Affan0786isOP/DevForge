# Visible-first reveals

Adapted from [Scrolltide reveals.md](https://github.com/scrolltide/ai-studio-skill/blob/c8f31ea93ee21ffc1531f7acdcc9a76d9775f062/skills/scrolltide-ai-studio/patterns/reveals.md) (MIT). DevForge's [motion policy](../../../references/motion-policy.md) and the approved project architecture take precedence. Examples are illustrative, not a required new stack.

Prefer an IntersectionObserver for a one-time decorative reveal; don't drive it from a scroll loop. Keep the baseline visible, including if initialization fails. Avoid a global JS class that hides all pending content.

```js
function enhanceReveals(root) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return () => {};
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) {
      observer.unobserve(entry.target);
      entry.target.animate(
        [{ transform: "translateY(6px)" }, { transform: "none" }],
        { duration: 220, easing: "ease-out" }
      );
    }
  });
  for (const item of root.querySelectorAll("[data-reveal]")) observer.observe(item);
  return () => { observer.disconnect(); };
}
```

Apply only to decorative wrappers without competing transforms. Cancel active motion when the preference changes or the component unmounts; native scroll and all text remain usable. Use CSS or the installed library when simpler. Never delay reading, links or keyboard interaction for an entrance.

## CSS-only scroll-linked fade

Progress follows the scroll position, with no script. Without timeline support (Chrome 115, Safari 26 and Firefox 159 have it) or with reduced motion on, the section simply stays visible. `view()` tracks the nearest scroll container, and an ancestor with `overflow: hidden` counts as one, which freezes the animation: use `overflow: clip` there.

```css
@supports (animation-timeline: view()) and (animation-range: entry) {
  @media (prefers-reduced-motion: no-preference) {
    .fade-in-view {
      animation: fade-in-view 1ms linear both;
      animation-timeline: view();
      animation-range: entry 0% entry 60%;
    }
  }
}

@keyframes fade-in-view {
  from { opacity: 0; transform: translateY(12px); }
}
```
