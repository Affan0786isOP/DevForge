# Dark Mode Implementation and Bug Registry

Wiring themes into an application and fixing the ways they break. Colour values and tokens are in [design.md](design.md).

## Contents

- [Choose one strategy](#choose-one-strategy)
- [Semantic roles](#semantic-roles)
- [Tailwind](#tailwind)
- [No flash on load](#no-flash-on-load)
- [Framework provider or server rendering](#framework-provider-or-server-rendering)
- [Browser chrome colour](#browser-chrome-colour)
- [React Native and Electron](#react-native-and-electron)
- [Bug registry](#bug-registry)
- [Audit checklist](#audit-checklist)

## Choose one strategy

Match the existing project. Keep one theme initializer, one stored preference and one source of truth.

1. **Utility classes** (for example Tailwind `dark:`), driven by a class or attribute on the root element.
2. **Design tokens** (CSS custom properties), whose values change with the theme.

Do not mix them in the same component layer: a `dark:bg-[...]` override on a token-driven surface breaks the cascade that the tokens rely on.

## Semantic roles

| Role | Token in [design.md](design.md#tokens) |
|---|---|
| Page background | `--surface-page` |
| Card or bar | `--surface-raised` |
| Menu, dialog, popover | `--surface-overlay` |
| Primary, secondary and muted text | `--text`, `--text-secondary`, `--text-muted` |
| Disabled text | `--text-disabled` |
| Divider, control outline | `--border-subtle`, `--border-control` |
| Action fill and its label | `--accent`, `--on-accent` |
| Selected background and its text | `--accent-subtle`, `--on-accent-subtle` |
| Focus ring | `--focus` |

## Tailwind

By default `dark:` follows `prefers-color-scheme`, so a manual toggle that only adds a class does nothing. Point the variant at the class.

Tailwind v4, in the CSS entry file:

```css
@import "tailwindcss";
@custom-variant dark (&:where(.dark, .dark *));
```

Tailwind v3.4.1 or later, in `tailwind.config.js` (older v3 uses `'class'`):

```js
module.exports = { darkMode: 'selector' };
```

For a data attribute in v4 use `@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *));` and set `color-scheme` from the same attribute.

Either way the root also needs `color-scheme` per theme (the token CSS in [design.md](design.md#tokens) does this), or form controls and scrollbars keep the system look. Token-driven Tailwind v4 projects can skip most `dark:` utilities by mapping tokens once:

```css
@theme inline {
  --color-surface: var(--surface-page);
  --color-ink: var(--text);
}
```

## No flash on load

Use this only when the project has no theme provider or initializer. It goes inline in `<head>`, before stylesheets, without `defer`, `async` or `type="module"`. It stores `light` or `dark`; no stored value means follow the system.

```html
<meta name="color-scheme" content="light dark">
<script>
(() => {
  const KEY = 'theme';
  const root = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: dark)');
  // Storage throws when the browser blocks it; the toggle must still work.
  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  let choice = read();
  const apply = () => {
    const dark = choice === 'dark' || (choice !== 'light' && system.matches);
    root.classList.toggle('dark', dark);
    root.classList.toggle('light', !dark);
  };
  window.setTheme = (next) => { // 'light', 'dark' or 'system'
    choice = next === 'system' ? null : next;
    try {
      if (choice) localStorage.setItem(KEY, choice);
      else localStorage.removeItem(KEY);
    } catch {}
    apply();
  };
  system.addEventListener('change', apply);
  addEventListener('storage', (event) => {
    if (event.key === KEY || event.key === null) { choice = read(); apply(); }
  });
  apply();
})();
</script>
```

The toggle calls `setTheme(...)` and shows the stored choice (including "system"), not only the resolved theme. A strict Content Security Policy needs a nonce or hash for the inline script. Without JavaScript the tokens still follow the system; `dark:` utilities do not, because no class is set.

## Framework provider or server rendering

- Prefer the initializer the project already has. With `next-themes`, set `attribute="class"` for the class variant above (its default is `data-theme`) and put `suppressHydrationWarning` on `<html>`. Do not add a second script or storage key.
- If the server knows the choice (cookie or account setting), render the class on `<html>` in the response.
- During server rendering the browser preference is unknown. Render theme-dependent markup from CSS, or wait until mounted before showing a toggle's state.

## Browser chrome colour

`theme-color` with one `media` variant per scheme covers Android Chrome and installed web apps. Safari 26 and later ignore it for ordinary tabs and derive the bar from the page, so the page and any fixed header must already have the right background. Details: [mobile-native](../../mobile-native/references/fixes.md#10-browser-chrome-colour-does-not-match).

## React Native and Electron

- **React Native:** read the system theme with the `useColorScheme()` hook so views re-render when it changes. An in-app override uses `Appearance.setColorScheme()`. Handle a missing value as light, and define colours per scheme in one theme object. Prefer platform system colours for standard surfaces.
- **Electron:** set `nativeTheme.themeSource` to `system`, `light` or `dark` in the main process. It drives native menus and dialogs and makes `prefers-color-scheme` match in renderers, so web tokens that follow the system update without a second mechanism. Persist the choice yourself.

## Bug registry

### Bug 1: Layout shift on theme toggle
- **Symptom:** The page, navigation bar or layout jumps by a few pixels when the theme changes.
- **Cause:** Size or spacing depends on the theme.
- **Fix:** Keep dimensions, padding and margins identical in both themes.

### Bug 2: Hard-coded SVG stroke and fill
- **Symptom:** Icons or decorative shapes show light borders in dark mode.
- **Cause:** Literal colours in SVG attributes bypass the theme.
- **Fix:** Use `currentColor` or a token. Keep an existing theme hook if the project already uses one for SVG; do not add a second mechanism.

### Bug 3: Animation overrides theme colours
- **Symptom:** Animated elements return to light-theme colours during or after animation.
- **Cause:** The animation library writes a literal colour as an inline style.
- **Fix:** Animate to `currentColor` or a token such as `var(--accent)`. Route animation API changes through AnimForge.

### Bug 4: Modal or portal renders light
- **Symptom:** Dialogs, popovers or tooltips are bright in dark mode.
- **Cause:** The portal mounts outside the element carrying the theme class, or the component has no dark styles.
- **Fix:** Put the theme class on `document.documentElement` so every portal inherits it. With tokens, style the portal from tokens. With utilities, give it its own `dark:` classes.

### Bug 5: Selected state is unreadable
- **Symptom:** Selected tabs, cards or rows disappear in dark mode.
- **Cause:** The selected style was designed only against a light background.
- **Fix:** Use a paired background and text for selection, plus a non-colour cue:
  ```css
  [aria-selected="true"] {
    background: var(--accent-subtle);
    color: var(--on-accent-subtle);
    box-shadow: inset 0 -2px 0 var(--accent);
  }
  ```

### Bug 6: Surfaces diverge across web, mobile or desktop
- **Symptom:** One client is correct and another has unreadable text or mismatched colours.
- **Cause:** Separate token sets with no cross-client check.
- **Fix:** Share the token source where possible and verify the matching views on every client.

### Bug 7: Toggle changes nothing
- **Symptom:** The class changes on `<html>` but `dark:` styles follow the system setting.
- **Cause:** Tailwind's `dark:` variant still uses the media query.
- **Fix:** Add the [Tailwind](#tailwind) selector configuration.

### Bug 8: Inputs and scrollbars stay light (or dark)
- **Symptom:** A manual theme changes the page but not native controls, or `light-dark()` values ignore the toggle.
- **Cause:** `color-scheme` is still `light dark`.
- **Fix:** Set `color-scheme: dark` or `light` with the theme class.

## Audit checklist

- [ ] Root and page surfaces use a theme token or a `dark:` class
- [ ] All text levels, including muted and placeholder, are defined and readable
- [ ] Borders, outlines and dividers adapt
- [ ] SVG, canvas and charts respond to the theme
- [ ] No animation writes a literal colour
- [ ] Portals, drawers and tooltips inherit the theme
- [ ] Form controls are themed and `color-scheme` matches
- [ ] Manual theme works against the opposite system setting
- [ ] Hard reload shows no flash
- [ ] Toggling causes no layout shift
- [ ] Other clients in the repository match
