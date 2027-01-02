# Tokens

Scope: cleaning up an existing screen. For a new surface, [new-work.md](new-work.md) and its mode file (such as [mode-operate.md](mode-operate.md)) set the direction first, and their choices win over these values.

Starting values for each pass. When the project already has a good system, keep its values and only fix how they are used. These are starting points, not a house style, so let the direction move them.

## Spacing scale

4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128

- Inside a control: 4 to 12
- Between related items, like rows in a list: 2 to 8
- Between groups, like a label and its list or two cards: 12 to 24
- Between sections: 32 to 64, landing sections 80 to 128
- For touch interfaces, follow the hit-area guidance in Mobile Native; the visual row may remain compact only if its hit area is expanded.
- Hero: 96 to 128 from the navigation to the headline on desktop, 48 to 64 on mobile

## App layout

- Sidebar 240 to 280 wide, content fluid with page padding 24 to 32, capped around 1440 to 1600.
- Compact panels and sidebars use around 16px internal padding; cards commonly use 20 to 24px.
- Top bar or page header 56 to 64 tall.
- Navigation rows 32 to 36, gap 2 to 4, section labels 24 above and 8 below.
- Stat cards in a row usually share one height, with 3 or 4 compact cards per row on desktop. Lead with a label, figure and comparison; add a mini trend only when it represents meaningful real data.
- A common dashboard pattern is a main chart spanning around two thirds of the content width and 280 to 360px tall, with a narrower list or table alongside. Use similarly weighted charts when the task genuinely compares equally important data.

## Neutral ramps

For dense apps and dashboards, start with graphite or a similarly low-chroma neutral ramp. Use a world-tinted surface ramp when the product, brand or brief gives it a clear role and readability/contrast remain strong. For landing pages, choose a ramp whose tint matches the world in the direction. Warm suits paper, wood, food, craft and anything human; ink suits night, sky, water and technical products. There is no stock warm light ramp: warm cream is a common generated default, so derive a warm light theme from the subject's real materials and only when the product calls for it.

### Dark

| Role | Graphite | Warm | Ink |
| --- | --- | --- | --- |
| Deepest surface, like a sidebar | #0f0f10 | #12110f | #07080d |
| Page background | #141415 | #161513 | #0b0d14 |
| Card | #19191b | #1c1a18 | #11141c |
| Raised, like an active row or input | #232325 | #262421 | #1a1e28 |
| Hairline | primary text at 8% | primary text at 8% | primary text at 8% |
| Input border | #6d6d73 | #746e64 | #636b7f |
| Primary text | #ededed | #efe9de | #eef0f5 |
| Secondary text | #a1a1a6 | #aaa398 | #a3a9b8 |
| Muted text and icons | #8c8c92 | #928b81 | #828a9e |

### Light

| Role | Graphite | Ink |
| --- | --- | --- |
| Page background | #fafafa | #f5f7fa |
| Card | #ffffff | #ffffff |
| Raised, like an active row or input | #f4f4f5 | #eceff4 |
| Hairline | primary text at 8% | primary text at 8% |
| Input border | #86868b | #7b8496 |
| Primary text | #171717 | #111827 |
| Secondary text | #525252 | #4b5565 |
| Muted text and icons | #6b6b6b | #5f6778 |

Muted text is for meta and captions only and reaches at least 4.5 to 1 on every surface above. Body text uses primary or secondary. The hairline is a decorative divider; a boundary that identifies a control, such as an input or select, uses the input border, which reaches at least 3 to 1.

Semantic colors, toned to sit inside any ramp: positive #4cc38a on dark and #117a37 on light, negative #ec5d5e on dark and #c81e1e on light. Each reaches 4.5 to 1 as text on the surfaces above; pair it with a sign, icon or word so colour is not the only cue.

## Accent

- Keep a real brand color. A violet to blue or any other hue to hue glow gradient is slop, not a brand color, unless the user says otherwise.
- Without a brand color, take it from something real in the product's subject, such as a material, object or place, not from a mood word. Avoid the purple to blue family unless the brand really is purple.
- Text on the accent reaches 4.5 to 1 contrast. Darken the accent or use dark text when it does not.
- The accent covers a few percent of the screen, like the primary action, the selection and one key figure.

## Buttons

- Hero buttons 44 to 48 tall, with 16 to 20px horizontal padding. Navigation row sizing is defined in App layout; touch hit areas follow Mobile Native.
- Primary on dark: an off white from the ramp with dark text, or the accent. Primary on light: the primary text color as a fill with white text, or the accent.
- Secondary: the raised surface with a hairline, primary text.
- A soft top highlight like `inset 0 1px 0 rgba(255,255,255,0.12)` on dark buttons gives depth without a glow.

## Type families

Keep the project's fonts. When a screen needs one and the project has none:

- Interface text (labels, body, tables): a system stack, or a workhorse UI face that covers the product's scripts and weights, with tabular figures where numbers align. A system monospace serves figures and meta.
- Display headlines are a separate choice. Make it with [new-work.md](new-work.md) section 4, which names the faces that are unexamined defaults; do not pick a display face from a mood.

A display serif usually belongs to large headlines; use it in labels or buttons only when the brand and legibility clearly support that role.

For Korean, Japanese and Chinese, the families, weights and line heights are in [cjk.md](cjk.md). The weights and line heights below are for Latin.

## Type scale

| Use | Size | Line height | Weight |
| --- | --- | --- | --- |
| Small labels, meta, counts | 12 | 16 | 400, mono welcome |
| Secondary text, captions | 13 to 14 | 20 | 400 |
| Body, nav items | 14 to 15 in pointer-first app UI; at least 16 for body text and inputs on mobile | 20 to 24 | 400 to 500 |
| Logo wordmark | 16 to 18 | 1 | 500 to 600 |
| Hero subhead | 18 to 20 | 28 to 30 | 400, secondary color, at most 36rem wide |
| Card figures | 28 to 32 | 1 | 500, tabular |
| Page title | 28 to 36 | 1.15 | 400 to 500 |
| Hero headline | 56 to 72 desktop, 36 to 44 mobile | 1.02 to 1.08 | 400 to 500 |

Letter spacing is 0 for anything under 16px, slightly positive like 0.01em is fine for small muted text. Display text from 40px can go to -0.02em, and from 56px to -0.03em.

## Radius

These ranges are examples, not a required radius ladder: controls 8 to 10, cards 12 to 16, panels 14 to 20. Choose a primary radius that suits the product, derive any smaller/larger radii from that choice, and keep nested shapes mathematically coherent (inner radius = outer radius minus the padding between them, never less than 4). Avoid assigning every component the same radius when hierarchy calls for a distinction.

## Icons

lucide, 16 or 18px, stroke 1.5, color of the muted or secondary text role, 8 to 10px gap to the label.

## Depth

- Dark: surface steps plus a hairline. An active row can carry `inset 0 1px 0 rgba(255,255,255,0.12)` as a top highlight.
- Light: `0 1px 2px rgba(0,0,0,0.05)` for small things, `0 8px 24px rgba(0,0,0,0.06)` for floating ones.

## Motion

Motion values and implementation conventions are owned by AnimForge. Reuse the project's existing motion tokens; do not copy a timing table or introduce a second easing system from this visual token reference.


---

Part of unslop by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), CC BY 4.0. Keep this credit in copies and adaptations.
