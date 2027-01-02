# Dark Mode Design Reference

Palette, tokens, elevation and contrast for custom web themes. The project's design system comes first: keep approved colours and token names, and use this file for what the project has not decided. Measure pairs with [color-expert](../../color-expert/SKILL.md). Setup, switching and flash prevention are in [implementation.md](implementation.md).

## Contents

- [Start from context](#start-from-context)
- [Contrast targets](#contrast-targets)
- [Tokens](#tokens)
- [Elevation](#elevation)
- [Native and Apple platforms](#native-and-apple-platforms)
- [Anti-patterns](#anti-patterns)
- [Testing checklist](#testing-checklist)
- [References](#references)

## Start from context

Dark mode is not better in every condition. It reduces glare in dim rooms and can save power on OLED screens, while light themes usually read better in bright surroundings and for some people with astigmatism. Follow the system preference and let the user override it.

Theming that changes with the time of day, weather or location is opt-in. Add it only when the product asks for it, and never let it override a saved light or dark choice.

## Contrast targets

| Element | Minimum | Notes |
|---|---|---|
| Body text, including muted and placeholder text | 4.5:1 | WCAG 2.2 AA; AAA is 7:1 |
| Large text (24px, or 18.66px bold, and up) | 3:1 | AAA is 4.5:1 |
| Focus indicators, control boundaries, meaningful icons | 3:1 | Against the adjacent colours |
| Disabled controls | none required | 2.5:1 is a useful design target; keep them weaker than muted text |
| Decorative dividers | none required | Use the control border token when the line identifies a control |

Very high contrast can feel harsh on dark surfaces. Off-white text on an off-black surface is a comfort choice, not a WCAG rule, and it must not push any pair under its minimum. Thin or small type often looks weaker on dark than on light: check real weights and sizes, and prefer one weight step up over lowering contrast.

## Tokens

Three tiers: primitives hold raw values, semantic tokens name a purpose and carry both themes, component tokens consume semantic ones. Components never reference primitives.

`light-dark()` picks a value from the element's `color-scheme`. Declaring both schemes on `:root` follows the system; a manual theme must narrow `color-scheme`, otherwise `light-dark()` and native controls keep following the system.

```css
/* Tier 1: primitives */
:root {
  --white: #ffffff;
  --slate-50: #f8fafc;
  --slate-100: #f1f5f9;
  --slate-200: #e2e8f0;
  --slate-300: #cbd5e1;
  --slate-400: #94a3b8;
  --slate-450: #8291a7;
  --slate-500: #64748b;
  --slate-600: #475569;
  --slate-700: #334155;
  --slate-800: #1e293b;
  --slate-850: #172033;
  --slate-900: #0f172a;
  --sky-100: #e0f2fe;
  --sky-300: #7dd3fc;
  --sky-400: #38bdf8;
  --sky-600: #0284c7;
  --sky-700: #0369a1;
  --sky-800: #075985;
  --sky-950: #0c3a5b;
}

/* Theme switch: the only place a theme class is needed for tokens */
:root { color-scheme: light dark; }
:root.light { color-scheme: light; }
:root.dark { color-scheme: dark; }

/* Tier 2: semantic, light value first */
:root {
  --surface-page: light-dark(var(--slate-50), var(--slate-900));
  --surface-raised: light-dark(var(--white), var(--slate-850));
  --surface-overlay: light-dark(var(--white), var(--slate-800));

  --text: light-dark(var(--slate-900), var(--slate-100));
  --text-secondary: light-dark(var(--slate-600), var(--slate-300));
  --text-muted: light-dark(var(--slate-500), var(--slate-400));
  --text-disabled: light-dark(var(--slate-450), var(--slate-500));

  --border-subtle: light-dark(var(--slate-200), var(--slate-700));
  --border-control: light-dark(var(--slate-500), var(--slate-500));

  --accent: light-dark(var(--sky-700), var(--sky-400));
  --accent-hover: light-dark(var(--sky-800), var(--sky-300));
  --on-accent: light-dark(var(--white), var(--slate-900));
  --accent-subtle: light-dark(var(--sky-100), var(--sky-950));
  --on-accent-subtle: light-dark(var(--sky-800), var(--sky-100));
  --focus: light-dark(var(--sky-600), var(--sky-400));
}

/* Tier 3: component */
.card {
  background: var(--surface-raised);
  color: var(--text);
  border: 1px solid var(--border-subtle);
}
.button { background: var(--accent); color: var(--on-accent); }
.button:hover { background: var(--accent-hover); }
.input {
  background: var(--surface-page);
  color: var(--text);
  border: 1px solid var(--border-control);
}
.input::placeholder { color: var(--text-muted); }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
```

The pairs these tokens are built for: every text token on all three surfaces, `--on-accent` on `--accent` and `--accent-hover`, `--accent` as link text on all three surfaces, `--on-accent-subtle` on `--accent-subtle`, and `--border-control` and `--focus` against all three surfaces. The focus ring keeps its 2px offset so it sits on a surface, not on the accent fill. After changing any value, measure those pairs again in both themes.

`light-dark()` needs Safari 17.5, Chrome 123 or Firefox 120. For older targets, declare the light values on `:root` and the dark values twice: under `:root.dark`, and under `@media (prefers-color-scheme: dark) { :root:not(.light) { ... } }`.

## Elevation

Shadows are hard to see on dark surfaces. Show depth mainly by making higher surfaces lighter, and keep a shadow or border where overlapping layers still blend together.

| Level | Light | Dark | Used for |
|---|---|---|---|
| Page | `--surface-page` | `--surface-page` | Background |
| Raised | `--surface-raised` plus a shadow | `--surface-raised` | Cards, bars |
| Overlay | `--surface-overlay` plus a larger shadow | `--surface-overlay` | Menus, dialogs, popovers |

Material Design 3 expresses this with named tonal surface roles (`surfaceContainerLowest` to `surfaceContainerHighest`). The white-overlay percentages often quoted for dark surfaces belong to Material 2; Material Components has replaced them with those roles. In a Material project use its roles.

## Native and Apple platforms

The tokens above are for custom web themes. Native apps should start from system colours, which already change with appearance, contrast settings and elevation. iOS uses dimmer base and brighter elevated background sets, so do not replace its system backgrounds just to avoid black. See [implementation.md](implementation.md#react-native-and-electron) for reading the system theme.

## Anti-patterns

| Anti-pattern | Instead |
|---|---|
| Pure black surfaces in a custom web theme without an OLED reason | Off-black base, lighter raised surfaces |
| Pure white body text on near black | Off-white text |
| Reusing light-theme accents unchanged | Measure each accent on its dark surface and adjust only what fails or glares |
| Inverting the light palette | Design the dark roles |
| Depth from shadow alone | Lighter surfaces, then shadow or border if needed |
| Forcing one theme | System default plus an override |
| Theme applied after first paint | Inline head script or the framework's initializer |
| `color-scheme` left at `light dark` under a manual theme | Set `light` or `dark` with the theme class |

## Testing checklist

Visual:
- Text, muted text and placeholders reach 4.5:1 on every surface they use, in both themes
- Focus rings and control borders reach 3:1
- Hover, active, selected and disabled states are distinguishable
- Images, charts, code blocks and logos remain legible
- Native controls, scrollbars and date pickers match the theme

Functional:
- System preference is respected on first load
- A saved choice survives reload and overrides the system, in both directions (dark on a light system, light on a dark system)
- No flash of the wrong theme on a hard reload
- Switching back to system follows a later system change

Real devices, when the result matters: an OLED screen for smearing while scrolling, low brightness at night, bright surroundings, and a colour vision simulation.

## References

- [color-expert](../../color-expert/SKILL.md): paired palettes and measured contrast
- [implementation.md](implementation.md): setup, switching, flash prevention, bug registry
- [UIForge](../../SKILL.md): overall visual direction and specialist routing
- [Apple Human Interface Guidelines: Dark Mode](https://developer.apple.com/design/human-interface-guidelines/dark-mode)
- [Material Components: dark theme](https://github.com/material-components/material-components-android/blob/master/docs/theming/Dark.md)
