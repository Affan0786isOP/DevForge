# 9-Layer Unslopping Execution Steps

## 1. Spacing

- Start from the scale in [tokens.md](tokens.md) only when the project has no established system, and keep repeated relationships consistent. Do not flag an off-scale value by itself: retain deliberate values required by the brief, existing design system, content geometry or optical alignment. Remove one-off values only when they weaken rhythm or have no clear reason.
- Keep repeated items consistent by default. Rows in a list and sibling cards share dimensions and padding unless content, state, hierarchy or touch-target needs justify a difference.
- Space shows grouping. Space inside a group is smaller than space between groups, so a list reads as one block and sections read as separate ones.
- Things line up. Icons sit in one column, labels start on one line, numbers align right in one column. Nothing is nudged off the line with a stray translate or odd margin.
- Padding follows density. Use the starting values in [tokens.md](tokens.md) and preserve the project's established component spacing.
- For dense desktop or pointer-first navigation, use the starting proportions in [tokens.md](tokens.md); on touch interfaces, preserve the target-size guidance in Mobile Native without relying on a visually oversized row. Icons sit in one column and labels on one line. A section label sits closer to its own items than to the section above it. Measure the sidebar after the pass.
- Remove one-off values only when they disrupt rhythm or lack a defensible reason; do not normalize values solely to match the scale in `tokens.md`.

## 2. Color

- Build from one neutral ramp, tinted toward the world from the direction. Pick graphite, warm or ink from the tokens, or tint your own the same way. Background, raised surfaces, borders and text all come from that ramp.
- For dense apps and dashboards, start with neutral surfaces (graphite or a similarly low-chroma ramp) so long sessions remain readable and the content carries the color. A world-tinted surface is valid when the product, brand or brief gives it a clear role and contrast remains strong; otherwise let the world show through accents, charts and key moments. Landing pages may use a broader tint when it supports the story.
- Three text roles, primary, secondary and muted. Not ten slightly different lavenders.
- In the chrome, one accent, used rarely. It marks the primary action, the selection or the one number that matters.
- The moments from the direction are the exception. Inside them color can be rich, several hues in a chart, a rendered object with real materials, an image with its own light, as long as it stays inside the world and each color means something.
- If the brand has a real color, it becomes the accent and leaves the surfaces. If there is no real brand color, take the accent from the world.
- Accent with text on it reaches 4.5 to 1 contrast. If it does not, darken it or put dark text on it. Accent used as text or ink on a light surface needs the same contrast, so use a darker shade of it there.
- On dark themes the primary button can be an off white from the ramp with dark text, and the accent can live in a smaller place like the selection or a key figure. This often looks more deliberate than a colored button.
- Semantic colors only carry meaning, like green for a good change and red for an error, and they are toned down to sit inside the palette.
- Remove decorative hue gradients on surfaces, gradient text, colored glows and colored shadows, radial color washes and blobs behind content, and neon borders. Preserve light effects only when they represent a real emitter or serve a deliberate product-specific purpose.
- Borders are quiet hairlines, the text color of the ramp at 6 to 10% opacity.
- On dark themes depth comes from surface steps and hairlines, not from shadows. A window or object floating over an image may keep a soft neutral shadow. On light themes shadows are neutral, soft and small.
- A gradient is allowed only as a small tone shift inside one neutral, like an active row going from #2b2b2b to #1f1f1f. Never from one hue to another.

## 3. Icons

- Every emoji used as an icon or as decoration in a label becomes a line icon from one set. Use the set the project already has, otherwise lucide.
- One size and one stroke everywhere, 16 or 18px with a 1.5 stroke.
- Icons take the color of their text role, usually secondary or muted. They never get their own colors.
- The icon box has the same width in every row and the gap to the label is fixed, 8 or 10, so labels align.
- Drop icons that add nothing, like an emoji in every card title or before every section label. Categories that need color get a small status dot.

## 4. Copy

- Headlines say what the product does for whom, in plain words, so they could not fit another product. Use the facts already on the page and do not invent new ones.
- Keep punctuation restrained. Avoid repeated exclamation marks as a default, but follow the approved brand voice and the meaning of the message; punctuation is not a pass/fail style ban.
- No greeting headlines like `Welcome back, Damir! 👋`. The title names the context, like the page name or the period, for example `October 2026`.
- Short labels. `Search`, not `Search anything...`.
- A change says what it compares to, like `+12% vs last month` or `3 fewer vs last month`.
- Short UI labels usually omit terminal periods; use punctuation when grammar, localization, accessibility or the product's established voice calls for it. Apply one consistent convention within a component.
- Avoid habitual hype words such as supercharge, seamless, unlock, magic, revolutionize or game-changing. Keep a term when it is accurate, product-specific and part of the approved voice; do not add `AI-powered` as a generic label.
- Claims that cannot be checked, like `Loved by 10,000+ teams` or `10x faster`, become quiet and specific if the user confirms they are real, and are removed otherwise. Ask, and list them in the report.
- Clearly labelled sample data uses plausible values rather than obvious filler such as `[X]` or `123,456`; never present invented names, metrics or records as real evidence.
- Badges like `PRO`, `New ✨` or `Beta 🚀` go away unless the product really needs them, and then they are quiet text.

## 5. Type

- Choose type for the character in the direction, from the families in the tokens. Keep the project's font when it is part of a real brand. A default like Inter that nobody chose may be swapped when another family fits the character better. Use the role and family guidance in [tokens.md](tokens.md); do not duplicate its font shortlist or type-scale values here.
- Use a restrained weight system and a clear type scale. Heavy display weights or gradient text are not defaults, but may be used when the brand and direction justify them.
- Build hierarchy with size, spacing, color and weight together; do not rely on weight alone.
- Sentence case is the default. Use uppercase labels only when they carry a real brand, content or navigation role, not as repeated decoration.
- Small text never gets negative letter spacing. Readability on small text means bigger, a bit bolder or slightly looser. Tight tracking is only for large display text.
- Numbers use `tabular-nums` and one format across the screen. If one figure is `$48,210`, the next is not `$124,860.40`.
- Use italics only when the brand, content or reference gives them a clear role; do not use a single italic word as a generic accent.

## 6. Layout

- Keep the sections and their order. Inside a section, alignment and proportions may change when that makes the screen clearer.
- Apps and dashboards keep real app proportions. Use [tokens.md](tokens.md) for starting shell and content-width values, then preserve the project's actual architecture. The page is as long as its content, with more sections below the first screen. Never shrink an app into a narrow centered column. If the original was drawn as a small window on a backdrop, keep it visibly a window, with its frame and backdrop, and still give it desktop proportions inside.
- **For marketing heroes:** A scene-led composition is one option when the product world supports it. Choose it only when it best communicates the brief; other hero architectures in the landing-page reference remain valid. Do not create a generated image unless the user or approved direction explicitly includes a generated asset.
- Without a scene, choose an asymmetric split, text over a product view, a stacked layout or another architecture suited to the content. Avoid defaulting to a centered stack without checking whether it serves the product.
- In a scene hero, the text block sits in the upper part, between navigation and product view, at its optical center.
- In a split hero, center the text block vertically against the visual so neither side leaves a big empty corner. If the visual is much taller, shorten it instead of pushing the text down. Floating cards and devices next to the text are hard to balance; prefer one solid visual.
- Long headlines align left. Centered text works for one or two short lines.
- In a hero, use one primary action and at most one secondary action next to it. Anything else moves out of the hero.
- For a marketing header, keep navigation quiet: logo, the necessary links and one primary button. Log in is usually a quiet text link, not a second button. A floating pill header is not required. On small screens the links collapse into one menu button. This does not prescribe app/dashboard navigation.
- For a scene-led or full-screen marketing hero, compose the first screen as a whole and use the canonical viewport sizing from Mobile Native. Do not force an app/dashboard screen to fill the viewport; keep app layouts content-driven.
- On small screens, stack hero content in a meaningful reading order, use the mobile type values from the tokens, and place the visual where it best supports the user's next action. Simplify dense previews with fewer rows and columns instead of zooming them down; no text in a preview goes below 11px.

## 7. Details

- Nested radius. An inner radius equals the outer radius minus the padding between them, never less than 4. Controls 8 to 10, cards 12 to 16, panels 14 to 20. Not everything is a pill.
- Counts and meta become quiet text, often mono and muted, instead of glowing pills.
- Keyboard shortcuts become small keycaps.
- Charts sit on a muted grid with muted mono labels. No rainbow bars inside one series, no glowing bars, no uppercase day labels. If the chart is placeholder noise, replace it with data that tells something real.
- Charts have a hierarchy, like text. One main chart is clearly the biggest thing on the screen, drawn with care, like smooth lines or a mirrored comparison. Anything else that shows data is smaller and different in kind, like a ranked list with thin bars or a short table, never a second chart of the same size.
- One accent per chart. The thing that matters, like the current month, the line you are tracking or the plan that grew, gets the accent, and everything else sits in neutral steps of the ramp. Several hues only when the chart really has to tell series apart, and even then one leads and the rest are quiet.
- Stat cards are numbers. A label, a big figure and a change with what it compares to. No sparklines, tallies, mini bars or icons added to fill them, they read as decoration. A card can hold a real looking object when it is the very thing its number counts, like a paid receipt next to paid revenue or bank cards next to spend. Use as many as make sense for that dashboard, as long as each one reads on its own and none of them is a mini chart.
- Let hierarchy determine size. Vary cards when their importance or media differs; keep dimensions consistent when items are genuinely parallel and easier to compare (for example, pricing tiers or compact stat cards). Avoid repeating an equal-card pattern when it obscures meaningful differences.
- Pick the chart type for the data. A trend is a line, a comparison is bars, a share is one stacked bar or a list with bars, a single goal is a progress bar.
- The active state is a small surface step with a hairline highlight, not a gradient with a glow.
- Hover feedback is gated by input capability as described in Mobile Native; keep `:active` feedback for touch and visible focus for keyboard users. All states stay inside the palette.
- The logo is the product name in the main family, plus a simple mark if there is one. No gradient wordmark and no sparkle tile.
- The signature detail from the direction appears where it belongs and nowhere else.

## 8. Visuals

- Decorative filler goes. Glossy blobs, orbs, nebulas, floating cubes, glowing grids, holographic brains and robots say nothing about the product.
- When a landing hero uses a visual, it must show something true. A headline-led composition, live demo or product preview may be stronger; a visual is not mandatory.
- Dashboards and app screens almost never need generated images. Their moments come from the product itself: a chart drawn with care, figures set beautifully, real content like product photos or avatars, a status that feels alive. A physical thing the product deals with, like a payment card in a finance app, is usually better built in code with real materials, a soft gradient, a chip, a number.
- Generate images for an app only for empty states, onboarding and marketing moments, or when the user asks for it.
- If the user explicitly requests a generated scene, or the approved direction already includes one, use an image tool for a wide scene from the product's world. Otherwise, prefer a truthful product demo, preview or headline-led composition; do not generate an image as an unrequested prerequisite.
- Under the scene, or as the visual when there is no tool, show the product. Build a preview in code of what the page already promises, with the project's components or careful HTML and clearly labelled plausible sample data, like the main screen, one key card or the result the product produces. Showing what the copy already claims is not inventing a feature. In a scene hero it rises from the bottom edge and runs past it.
- The product view carries a moment, not just a plain card. A rendered object inside it, like a payment card on a figure, a rich chart or a small object from the world. These are kinds of objects, so using one that fits is fine.
- Before this pass, look at the references in [refs.md](refs.md). Take qualities from them, like composition, light, restraint and how the moment is placed, never their subject or layout.
- Use an image tool only for an explicitly requested or approved generated asset. Otherwise, build what can be represented truthfully in code; if a required, user-requested asset cannot be made, leave a clearly documented slot and prompt rather than presenting filler as real.
- How to pick the subject, the prompt recipe and how to place the image are in [visuals.md](visuals.md). Read it before this pass.

## 9. Motion

- Remove motion that loops for no reason, like `animate-pulse` or `animate-ping` on things that are not live, shimmer on headings, breathing glows, floating elements and parallax.
- Remove `transition-all`, bouncy springs, `hover:scale` on cards and anything that moves more than a few pixels on hover.
- Keep motion only when it explains a state or spatial change. Color feedback, a subtle press response, a short menu entrance or a number tween are possible patterns, not defaults; use the project's established behavior and route implementation details through Motion Engineering.
- For short state feedback, transition color, background, border, opacity and transform explicitly rather than using a catch-all. For continuous or spatial animation, prefer transform and opacity. Avoid animating layout-driving properties such as width, height, top, left and margins, or large blurs, because they can stutter on weaker devices.
- Check whether remaining motion has a consistent, purposeful feel. Reuse the project's established motion tokens; do not invent durations or easing values in this pass.
- At most one entrance on load, a short fade and rise for the main content with a small stagger. Not every card flying in from a different side.
