---
name: dark-mode-engineering
description: Complete dark mode design and engineering system for web and mobile applications. Combines atmospheric color theory and WCAG accessibility standards (elevation tints, contrast ratios, saturation dampening, dynamic environment theming) with dual-strategy implementation architectures (Tailwind CSS utility classes vs CSS custom property tokens, dark mode flash prevention, cross-surface parity, and bug debugging). Use when designing dark themes, implementing dark mode toggles, auditing theme contrast, or resolving theme synchronization bugs.
---

# Dark Mode Engineering

Unified architecture for designing, implementing, and debugging production-grade dark mode systems.

## When to Use & Routing

Evaluate whether the task is aesthetic/thematic design or code-level implementation:

1. **Aesthetic Theming, Palette Design & WCAG Contrast**
   - **Scope:** Crafting atmospheric dark palettes (slate, deep navy, obsidian vs pure black #000000), surface elevation layering, desaturating vibrant accent colors for dark surfaces, and ensuring WCAG AA/AAA contrast ratios.
   - **Reference File:** Read [design.md](references/design.md) for semantic tokens, elevation, contrast targets and typography weight notes.

2. **Code Implementation, Dual-Strategy Token Architectures & Bug Fixes**
   - **Scope:** Implementing dark mode via Tailwind CSS class strategy (dark:..., including the v4 `@custom-variant` setup) versus CSS Custom Properties (--bg-surface), preventing Flash of Unstyled Theme (FOUT/SSR theme mismatch), multi-surface synchronization (web, React Native, Electron), and fixing hardcoded hex overrides.
   - **Reference File:** Read [implementation.md](references/implementation.md) for Tailwind and provider setup, the no-flash script, native theme APIs, and the bug troubleshooting registry.

## Core Universal Invariants
1. **No Pure Black Surfaces in Custom Web Themes:** Use off-blacks to keep depth visible and reduce glare. Use pure black only when the product asks for it (for example for OLED). Native apps keep the platform's system backgrounds, which may be black.
2. **Elevation via Light, Not Shadow:** Shadows are hard to see on dark surfaces. Express depth mainly by lightening surface background colors per elevation layer.
3. **Adapt Brand Colors Deliberately:** Evaluate each brand color on its dark surface. Adjust chroma or lightness only when contrast, legibility or visual comfort requires it; do not apply a fixed percentage or alter an approved brand color that already works.
4. **Prevent SSR Theme Flash with one initialization strategy:** Prefer the theme provider or framework mechanism already used by the project (for example, `next-themes` when it is installed and configured). Add a custom synchronous `<head>` script only when the project has no existing initializer and the chosen persistence strategy requires it. Do not create a second localStorage key, provider or source of truth. Respect the user's saved preference and the system preference according to the product's theme policy.


## UIForge colour support

Own elevation, persistence, theme switching and flash prevention here. For paired palette design or computed contrast use [color-expert](../color-expert/SKILL.md). Return the result to this workflow without restarting routing.

If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.