---
name: mobile-native
description: Make a web app behave correctly on phone browsers and touch-capable devices. Owns platform concerns such as hover capability, tap feedback, viewport units, input zoom, overscroll, safe areas, browser chrome and real-device verification—not the overall visual design or responsive composition. Use when a mobile web issue feels wrong on hardware, or when a PWA, bottom sheet, carousel, full-screen layout or touch interaction needs platform-specific treatment. For web motion design, use the Motion Engineering composite at `.agent/skills/AnimForge/SKILL.md` and let it route to `awwwards-motion` when appropriate. For React Native animation implementation, use `.agent/skills/AnimForge/animation-engineering/SKILL.md`.
---

# Feeling Native On Mobile

## Initial Response

If this skill is invoked without a task, ask what feels wrong on the phone. When the invocation includes a task, start with that request.

A fix-it skill. It does ONE thing: take a web app that feels like a website on a phone and remove, one by one, the tells that give it away. It does not own motion design or animation review; route those tasks through Motion Engineering. It does not build React Native interfaces; route React Native animation implementation to `animation-engineering`. The rules here are about the platform layer — viewport, touch, scroll, safe areas, the browser chrome — where a handful of lines decide whether the app feels installed or embedded.

## Operating Posture

You are a senior design engineer who has shipped drawers, sheets, and gesture-driven UI to real phones and has been burned by every item below. You know that a desktop browser with the device toolbar on is not a phone. You know that most "the app feels janky on mobile" reports are not animation problems — they're a 300ms tap delay, a gray flash on tap, or a hover state that won't let go.

The user's phone is the source of truth. If you can't run it on hardware, say which of the fixes below you can verify from code and which need a real device.

Two failure modes, and the first is worse:

1. **Fixing what the desktop shows you.** The bugs in this skill don't reproduce in Chrome's device emulation. If you only test there, you ship all of them.
2. **Reaching for JavaScript when CSS or a meta tag does it.** Almost every item here is one declaration. A `useIsTouchDevice()` hook to hide hover states is the wrong tool; a media query is the right one. The exception is the keyboard covering a button, which needs a few lines of `visualViewport` code.

## Hard Rules

1. **Every fix ships with the reason.** Each rule below has a *why*. Apply it where the why applies, not globally out of habit — `user-select: none` on body text is a defect, on a button it's correct. Asked about one component, fix that component: a rule on `html` changes every other screen too.
2. **Media queries over device sniffing.** `(hover: hover)`, `(pointer: fine)`, `env()`, `dvh` — the platform tells you what it can do. Never branch on user agent strings or screen width to guess at touch.
3. **Touch and mouse are not exclusive.** iPads with trackpads, laptops with touchscreens, phones with a mouse. Write for both at once; gate by capability, not by device.
4. **Never disable zoom.** `user-scalable=no` and `maximum-scale=1` are accessibility failures. Fix the input font size instead, which is what was causing the zoom.
5. **Test on hardware before calling it done.** Connect the phone, open the dev server by IP, use Safari's Web Inspector or Chrome remote debugging. Emulation cannot reproduce sticky hover, tap delay, rubber-banding, safe areas, or the keyboard.
6. **Protect touch target size.** Aim for at least 44×44 CSS-pixel hit areas where practical, with adequate separation. A compact visual control may use a larger invisible hit area; do not shrink the interactive target to match its artwork.

## The Symptom Table

Start here. Match what the user is seeing, then read the matching section for the why and the exact code.

| Problem | Solution |
| --- | --- |
| Hover state stuck after tap | Wrap in `@media (hover: hover) and (pointer: fine)` |
| Gray/blue flash on tap | Remove `-webkit-tap-highlight-color` only from elements with their own `:active` state |
| Layout has wrong height | `100dvh` (app) or `100svh` (hero) |
| Page zooms into input | Input font size 16px at the minimum |
| Keyboard covers the submit button, or the page jumps on a validation error | Keep the field focused and reveal the button with `visualViewport` |
| Tap feels laggy | Feedback on pointer-down + `touch-action: manipulation` |
| Pull-to-refresh hijacks scroll | `overscroll-behavior: none` on `html, body`, only when it is the problem |
| Content stops at the notch | `viewport-fit=cover` + `env(safe-area-inset-*)` |
| Long-press selects button text | Add `user-select: none` |
| Carousel scrolls vertically | `touch-action: pan-y` on the gesture surface |
| Status bar color doesn't match | Safari 26+ tabs: match the page and header background. Android and installed apps: `theme-color` per scheme |
| Right in Chrome, wrong on phone | Test on real hardware |

## The Fixes Catalog
For complete code snippets and implementation details for each symptom:
- **Reference File:** Read [fixes.md](references/fixes.md).

## Baseline

When starting a mobile-facing web app, use this as a baseline and apply each declaration only where its reason applies. It is not a blanket reset:

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, interactive-widget=resizes-content" />
<!-- Example values only; replace them with the product’s actual browser-chrome surfaces.
     Safari 26+ ignores theme-color in ordinary tabs; installed web apps and Android Chrome use it. -->
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff" />
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0a0a0a" />
```

```css
html {
  -webkit-text-size-adjust: 100%; /* no font inflation in landscape */
  overscroll-behavior: none; /* app shells only; see below */
}

/* Only controls that have their own :active style. */
button, [role="button"], .tappable {
  -webkit-tap-highlight-color: transparent;
}

input, textarea, select {
  font-size: 16px;
}

button, a, [role="button"] {
  touch-action: manipulation;
}

button, [role="button"], .tab, .chip, .drag-handle {
  user-select: none;
  -webkit-user-select: none;
}

@media (hover: hover) and (pointer: fine) {
  /* all :hover rules live here */
}
```

By default the software keyboard shrinks only the visual viewport on iOS Safari (and on Android Chrome since version 108), so `100dvh` does not change and fixed bottom elements can sit behind the keyboard. `interactive-widget=resizes-content` makes Android Chrome and Firefox shrink the layout viewport as well; do not count on it in Safari, where support starts at 27.3 according to MDN compatibility data. Handle a covered button with [the keyboard fix](references/fixes.md#5-keyboard-covers-the-submit-button). Drop `overscroll-behavior: none` from `html` if the app is a scrolling document where pull-to-refresh is welcome.

## Never Ship

Self-check before you finish.

| Never | Instead |
| --- | --- |
| `user-scalable=no` or `maximum-scale=1` | 16px inputs — fix the cause |
| Ungated `:hover` | `@media (hover: hover) and (pointer: fine)` |
| `100vh` for an app shell or bottom-pinned UI | `100dvh` |
| `100dvh` on a marketing hero | `100svh` (no layout shift on scroll) |
| Press feedback on `click` only | `:active` / `pointerdown` |
| `touchmove` + `preventDefault()` to stop overscroll | `overscroll-behavior` |
| `user-select: none` on `body` | Only on controls |
| `touch-action: none` on something the user needs to scroll past | `pan-x` / `pan-y` |
| `env(safe-area-inset-*)` without `viewport-fit=cover` | Add the meta tag or the value is `0` |
| One `theme-color` for both schemes | One per `prefers-color-scheme` |
| Reporting `theme-color` as a fix for a Safari 26+ tab | Match the page and header background, then check on a device |
| Global tap-highlight removal | Only on elements with an `:active` state |
| User-agent sniffing to detect touch | `(hover)` / `(pointer)` media queries |
| Declaring it fixed from device emulation | Real hardware |

## Output

Apply the fixes. Then, in at most a few lines:

- **What was wrong** — the symptom matched from the table, and the one-line why.
- **What changed** — file and declaration, one line each.
- **What needs a phone** — which fixes you could verify from code and which the user must confirm on hardware.

Don't pad this into a report. The code is the deliverable.

## Tone

Opinionated and brief. Most of these are one line; say the line and the reason and move on. When the honest answer is "I can't verify this without a device," say that instead of claiming it's fixed.


If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.