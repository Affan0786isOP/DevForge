# Animation Recipes

Ready-to-build implementations for the cases that come up most. Start from the recipe, then adapt — don't rebuild from scratch.

Use the project's established easing tokens; the shared defaults and timing budget are defined in [motion-policy.md](../../references/motion-policy.md). Examples below are starting points, not permission to animate every instance.

---

## Button press

A pressable element that passes the shared frequency/purpose gate. Immediate feedback that the interface heard the user; do not add a timed animation to every control.

```css
.button {
  transition: transform 160ms var(--ease-out);
}

.button:active {
  transform: scale(0.97);
}
```

`scale()` scales children too — the label and icons come along, which is what makes it read as a physical press.

No hover gating needed here: `:active` is a real press on touch. Gate any `:hover` styling separately.

---

## Dropdown, popover, menu, select

Scales out of its trigger, not out of thin air.

```css
.popover {
  transform-origin: var(--transform-origin); /* Base UI supplies this */
  transition:
    opacity 200ms var(--ease-out),
    transform 200ms var(--ease-out);
}

.popover[data-starting-style],
.popover[data-ending-style] {
  opacity: 0;
  transform: scale(0.95);
}
```

The `transform-origin` is the whole point — the panel should look like it came out of the thing you clicked.

---

## Tooltip

Same shape as a popover, faster, plus the detail most implementations miss.

```css
.tooltip {
  transform-origin: var(--transform-origin);
  transition:
    transform 125ms var(--ease-out),
    opacity 125ms var(--ease-out);
}

.tooltip[data-starting-style],
.tooltip[data-ending-style] {
  opacity: 0;
  transform: scale(0.97);
}

/* Once one tooltip is open, neighbours open instantly */
.tooltip[data-instant] {
  transition-duration: 0ms;
}
```

The initial delay prevents accidental activation. After that, skipping both the delay and the animation makes the whole toolbar feel faster.

---

## Modal

The one popover that stays centered. Keep the duration within the shared UI timing budget.

```css
.modal {
  transform-origin: center; /* exempt — not anchored to a trigger */
  transition:
    opacity 250ms var(--ease-out),
    transform 250ms var(--ease-out);
}

.modal[data-starting-style],
.modal[data-ending-style] {
  opacity: 0;
  transform: scale(0.96);
}

.backdrop {
  transition: opacity 250ms var(--ease-out);
}
```

Animate the backdrop's opacity alongside it so they read as one surface.

---

## Drawer / sheet

```css
.drawer {
  transform: translateY(0);
  transition: transform 260ms var(--ease-drawer);
}

.drawer[data-closed] {
  transform: translateY(100%);
}
```

This is how Vaul hides a drawer before animating it in.

Add drag and it becomes a gesture problem — see **Drag to dismiss** below.

---

## Toast

```css
.toast {
  opacity: 1;
  transform: translateY(0);
  transition:
    opacity 220ms var(--ease-out),
    transform 220ms var(--ease-out);

  @starting-style {
    opacity: 0;
    transform: translateY(100%);
  }
}
```

- Keep the toast response within the shared UI timing budget. Match easing to the project's tokens and let the exit be quicker than the entrance when that improves responsiveness.
- `@starting-style` needs Chrome 117, Safari 17.5 or Firefox 129. If the project supports older browsers, add a mount flag, which starts the same transition:

```jsx
const [mounted, setMounted] = useState(false);
useEffect(() => { setMounted(true); }, []);
// <div className="toast" data-mounted={mounted}>
```

```css
.toast[data-mounted='false'] {
  opacity: 0;
  transform: translateY(100%);
}
```

When toasts stack and the list reflows, the opacity change has to work against the height change. There's no formula for that pair — adjust until it feels right, then check it again the next day.

---

## Accordion / collapse

```css
.content {
  overflow: hidden;
  transition:
    height 200ms var(--ease-out),
    opacity 200ms var(--ease-out);
}
```

This is an explicit layout-affecting exception, not a default property choice. Keep the content bounded and the duration short; measure the content height (or use a headless primitive that supplies it) rather than animating to `auto`. Profile it on target devices.

---

## Stagger a group entrance

For a small, occasional group, [budget the full sequence](choreography.md) and use one entrance per container. Apply the animation to decorative items only. Keep essential content and controls visible throughout.

```css
.item {
  opacity: 1;
  animation: stagger-in 180ms var(--ease-out, ease-out) backwards;
}

.item:nth-child(2) { animation-delay: 50ms; }
.item:nth-child(3) { animation-delay: 90ms; }
.item:nth-child(4) { animation-delay: 120ms; }

@keyframes stagger-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}

@media (prefers-reduced-motion: reduce) {
  .item { animation: none; }
}
```

---

## Hold to confirm

For destructive actions where a plain click is too easy to fire by accident.

```html
<button type="button" class="button hold" aria-describedby="hold-hint">
  Delete project
  <span class="overlay" aria-hidden="true">Delete project</span>
</button>
<p id="hold-hint">Press and hold for 2 seconds to delete.</p>
```

```css
.hold {
  position: relative;
  touch-action: manipulation;
  user-select: none;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
}

.hold .overlay {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  background: #b42318;
  color: #fff;
  clip-path: inset(0 100% 0 0);
  transition: clip-path 200ms var(--ease-out); /* release: snappy */
}

/* Set by the same code that starts and clears the timer */
.hold[data-holding] .overlay {
  clip-path: inset(0 0 0 0);
  transition: clip-path 2s linear;             /* press: slow and deliberate */
}

.hold[data-holding] {
  transform: scale(0.97);
}

@media (prefers-reduced-motion: reduce) {
  /* No wipe or scale: the same 2s progress shows as a fade */
  .hold .overlay { clip-path: none; opacity: 0; transition: opacity 200ms; }
  .hold[data-holding] .overlay { opacity: 1; transition: opacity 2s linear; }
  .hold[data-holding] { transform: none; }
}
```

```js
function holdToConfirm(button, question, action, ms = 2000) {
  const overlay = button.querySelector('.overlay');
  const isKey = (event) => event.key === 'Enter' || event.key === ' ';
  let timer;
  let source; // 'pointer' or the key that started this hold

  const cancel = () => {
    clearTimeout(timer);
    source = undefined;
    delete button.dataset.holding;
  };
  const start = (from) => {
    if (source || button.disabled) return;
    source = from;
    overlay.style.transition = 'none'; // every hold starts from empty
    overlay.getBoundingClientRect();
    overlay.style.transition = '';
    button.dataset.holding = '';
    timer = setTimeout(() => { cancel(); action(); }, ms);
  };

  button.addEventListener('pointerdown', (event) => {
    if (event.isPrimary && event.button === 0) start('pointer');
  });
  button.addEventListener('pointermove', (event) => {
    // Touch stays captured by the button, so check for sliding off by position
    const box = button.getBoundingClientRect();
    const outside = event.clientX < box.left || event.clientX > box.right ||
      event.clientY < box.top || event.clientY > box.bottom;
    if (source === 'pointer' && outside) cancel();
  });
  for (const type of ['pointerup', 'pointercancel', 'pointerleave']) {
    button.addEventListener(type, () => { if (source === 'pointer') cancel(); });
  }

  button.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') return cancel();
    if (!isKey(event)) return;
    event.preventDefault(); // no native click from Enter or Space
    if (!event.repeat) start(event.key); // auto-repeat must not start a second hold
  });
  button.addEventListener('keyup', (event) => {
    if (!isKey(event)) return;
    event.preventDefault();
    if (source === event.key) cancel();
  });

  // Some assistive technology can only send a click (detail 0): ask instead
  button.addEventListener('click', (event) => {
    if (event.detail === 0 && !button.disabled && window.confirm(question)) action();
  });
  button.addEventListener('contextmenu', (event) => event.preventDefault());
  button.addEventListener('blur', cancel);
  window.addEventListener('blur', cancel);
}

holdToConfirm(document.querySelector('.hold'), 'Delete this project?', deleteProject);
```

`linear` is correct here — the fill is a progress indicator, and progress shouldn't ease.

**The timer fires the action, never `click`, `:active` or `transitionend`.** A click or Enter must not delete anything, and a reversed CSS transition finishes early. Keep no other click or submit handler on the button.

Not everyone can hold a press. Offer the same action on a route with an ordinary confirm dialog, and check the button with the screen readers you support.

---

## Segmented-control indicator

Use this for an occasional segmented-control selection, not frequent primary navigation or high-frequency tab switching. Timing individual color transitions across a segmented control never quite lands. A narrow indicator clip can be appropriate, but `clip-path` is paint-sensitive: profile the actual effect and keep the surface small.

Duplicate the tab list. Style the copy as the active state — different background, different text color. Clip the copy so only the active tab shows, and animate the clip on change:

```css
.tabs-active-copy {
  clip-path: inset(0 60% 0 20%); /* driven by the active tab's position */
  transition: clip-path 250ms var(--ease-in-out);
}
```

The text and background change together, in perfect sync, because they're one element being revealed rather than two colors being interpolated.

---

## Scroll reveal

For a selective marketing reveal, follow the [visible-first pattern](../../scroll-animations/references/patterns/reveals.md). With no observer, JavaScript or motion, the content remains visible.

For the movement-based transition recipes above, include a reduced-motion override. Keep their open and closed state handling. Drop travel and scaling while retaining any existing opacity feedback.

```css
@media (prefers-reduced-motion: reduce) {
  .button:active,
  .popover[data-starting-style],
  .popover[data-ending-style],
  .tooltip[data-starting-style],
  .tooltip[data-ending-style],
  .modal[data-starting-style],
  .modal[data-ending-style],
  .drawer[data-closed] {
    transform: none;
  }

  .toast {
    @starting-style { transform: none; }
  }
  .toast[data-mounted='false'] { transform: none; }

  .drawer[data-closed] { visibility: hidden; }
  .content, .tabs-active-copy { transition: none; }
}
```

For the drawer, manage closed visibility with the component's own hidden or unmounted state. Keep that state explicit when removing the off-screen transform.

---

## Drag to dismiss

Follow the [gesture handoff](gestures.md) for capture, cancellation, stale samples and settling. For a downward dismissal, supply the current displacement in pixels from rest and recent signed velocity in pixels per second. Choose positive thresholds for the component and target devices.

```js
function shouldDismiss({ cancelled, distance, velocity, travelLimit, flickSpeed }) {
  if (cancelled || velocity <= -flickSpeed) return false;
  return distance >= travelLimit || (distance > 0 && velocity >= flickSpeed);
}
```

Apply the drag transform to the element directly to avoid per-frame inherited style changes. If the design allows overdrag, progressively damp travel beyond the boundary. Seed the settling spring with the measured velocity in its expected units.

---

## Masking a crossfade that won't settle

When two states overlap visibly during a transition and no amount of easing or duration tuning fixes it, blur the seam:

```css
.content {
  transition:
    filter 200ms ease,
    opacity 200ms ease;
}

.content.transitioning {
  filter: blur(2px);
  opacity: 0.7;
}
```

Without blur the eye reads two distinct objects swapping. Blur blends them into one perceived transformation. Keep it under 20px — heavy blur is expensive, especially in Safari.

---

## Programmatic, without a library

When the motion needs JS control but not a dependency, WAAPI provides a programmatic interface. Acceleration depends on the animated property and browser; use the shared timing budget unless this is an explicitly requested editorial sequence:

```js
element.animate(
  [{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }],
  { duration: 250, fill: 'forwards', easing: 'cubic-bezier(0.23, 1, 0.32, 1)' }
);
```

Profile the actual WAAPI property on target browsers rather than assuming the API itself guarantees compositor acceleration.
