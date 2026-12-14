---
name: fibonacci-palette
description: Generate coordinated light and dark UI palettes from a base hue using Fibonacci-derived HSB values and a 144-degree accent hue offset. Use for new UI colour palettes, explicit Fibonacci palette requests, or authorised colour-scheme redesigns when a palette is not already prescribed.
---

# Fibonacci Palette

## Generate candidates

1. Use an explicit base hue or derive it from approved brand references and the product's visual direction. If none exists, select a suitable hue and state the choice. Normalise hue H to [0, 360).
2. Use HSB (HSV), not HSL. The Fibonacci sequence is `1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144`. Set A = (H + 144) mod 360. Generate the requested theme(s); use the same H and A across both.

| Role | Light HSB (H, S%, B%) | Dark HSB (H, S%, B%) |
|---|---|---|
| Primary | H, 55, 89 | H, 34, 89 |
| Text | H, 89, 55 | H, 5, 89 |
| Background | H, 5, 100 | H, 21, 13 |
| Accent | A, 55, 89 | A, 34, 89 |
| Elevated surface (if needed) | Derive from actual design | H, 21, 21 |

Reduce dark-theme primary/accent saturation by one Fibonacci step (55 to 34), keep their brightness at 89, use lightly tinted text, and lift elevated surfaces from brightness 13 to 21. Do not invert RGB values or generate a different base hue for dark mode.

3. Convert HSB to sRGB and round channels to nearest 8-bit integer (half up) using a reliable calculation capability. Return hue, HSB, HEX and semantic tokens (`color.primary`, `color.text`, `color.background`, `color.accent`, optionally `color.surface`). Do not pass HSB coordinates into CSS `hsl()`.

Example for H = 220, A = 4:

| Role | Light | Dark |
|---|---|---|
| Primary | `#6690E3` | `#96B0E3` |
| Text | `#0F398C` | `#D8DBE3` |
| Background | `#F2F7FF` | `#1A1D21` |
| Accent | `#E36E66` | `#E39B96` |
| Elevated surface | — | `#2A2E36` |

## Validate before use

- Treat all generated values as candidates, not guaranteed accessible combinations. Calculate contrast from the final rounded sRGB values for actual foreground/background pairs: at least 4.5:1 for normal text, 3:1 for large text and essential non-text UI boundaries and states against adjacent colours, where applicable.
- Choose and verify separate on-primary/on-accent foregrounds; test black and white rather than assuming white text works. Check both themes, elevated surfaces, hover/focus/selected states and any text over images or translucent backgrounds. Surface elevation alone does not guarantee an accessible component boundary.
- If a required pairing fails, adjust the applied brightness/saturation or use a suitable accessible foreground/boundary. Preserve hue and the accent relationship when feasible. Report original candidates and corrected tokens separately. Never claim the formula itself guarantees compliance.
- Preserve approved brand colours unless the user authorises changes. Use semantic roles for error, success, warning, focus and other states as needed; never rely on colour alone for meaning.
- Within UIForge, let dark-mode-engineering own dark-theme implementation, elevation behaviour and theme auditing; use ui-ux-pro-max for product/style intelligence and token integration if needed. Do not allow its palette suggestions to silently overwrite an explicitly chosen Fibonacci palette.
- When implementation is authorised, map the validated tokens into the existing design system and verify relevant states and surfaces; avoid hard-coded duplicates. For palette-only requests, return candidates and contrast findings without editing the project.

## DevForge Orchestration (Mandatory)
- When invoked directly in DevForge, invoke AutoForge first to follow the central workflow, approval gates and verification standards.
- If already within AutoForge, do not re-enter it. Use AgentForge only when AutoForge determines subagents are needed.
