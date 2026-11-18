# Step 1: Inspect the project or capture the live product

First identify the evidence source. Follow the **Evidence-source routing** in the Brag entrypoint. This reference describes the repository/source path; it is not the default route for a supplied live URL.

## Source-inspection route (repository or local project)

Use this route when the user supplies the current project, a repository/source tree, or asks you to inspect the code. Do not substitute a browser screenshot for source evidence about product behavior, claims or implementation. If a live URL is also supplied, keep the source and browser evidence separate and use both.

## Live-browser capture route (supplied URL)

Use this route when the user supplies a live website/product URL or explicitly asks to capture the running product. Do not inspect a local source tree unless the user also supplied the repository/project or asked for source analysis.

1. Open the supplied URL in a real browser using Playwright. Capture the rendered page, not a reconstruction based on HTML/CSS inspection.
2. Cover the standard viewport matrix when responsive behavior matters:
   - Desktop: 1440 × 900
   - Laptop: 1366 × 768
   - Compact laptop: 1280 × 720
   - Phone: 390 × 844
   - Compact phone: 375 × 667
3. At each viewport, wait for navigation and layout to settle and for `document.fonts.ready` before taking a full-resolution PNG. Save captures in the current Brag output directory with filenames that identify route, viewport and state.
4. Capture meaningful interactive states when they demonstrate the product: open menus/dialogs, selected tabs, expanded panels, carousel advances, or the primary happy-path action/result. Do not capture every possible state; prioritize the 2–3 strongest product moments.
5. Open and inspect the actual screenshots. Check contrast and legibility, theme consistency, typography and truncation, alignment and responsive wrapping, horizontal overflow, brand assets, touch-target sizing, and interactive-state geometry. Do not claim visual inspection based on DOM/CSS or a successful screenshot command alone.
6. If the live site visibly fails or blocks capture, record the limitation. Do not silently replace missing content with invented UI or modify the website. For access-denied, authentication, bot-check or incomplete renders, treat the affected view as unavailable and do not present it as verified evidence.

This route is for observation and evidence capture only. Do not run a website code/build/repair loop unless the user separately asks you to change the UI. For an editable HyperFrames project, use the separate HyperFrames capture command and its documented success/blocked-output checks; Playwright screenshots remain the independently inspectable visual evidence.

---

## What to look for

Read these in priority order:

1. **Entry page** (`index.html` or framework equivalent) — inspect the relevant sections first: title, hero, section headings, CTAs and claims. Read the full file only when it is small or structure cannot be understood selectively.

2. **Styles/tokens** — inspect CSS variables, theme tokens and the styles attached to selected UI. Extract palette, typography and spacing; avoid dumping unrelated stylesheets.

3. **`README.md`** — if present, extract: project name, one-line description, any listed features.

4. **`package.json`** — if present, extract: `name`, `description`.

5. **Relevant routes/components** — open only files needed to understand the chosen user flow and 2–3 strongest product moments. Search filenames/symbols first; do not recursively read every route.

6. **The user flow / happy path** — scan beyond marketing pages. The brag's strongest material is usually the product *in use*, not the product's marketing of itself. Look at:
   - **Routes** (`app/`, `pages/`, route files) — the screens beyond the landing page.
   - **Key feature components** — the upload form, the editor, the result view, the dashboard.
   - **State machines, stores, or step components** — how a session progresses.
   - **README "how it works" or "usage" sections** — the project's own description of the flow.
   - **Example or demo folders** — sample inputs and outputs the team tested with.

   Identify the 2–3 beats of *using* the product: **entry → key action → result.**

7. **Assets** — list filenames/metadata first; inspect only candidate logos, screenshots, images or icons selected for the storyboard.

## The 9-question rubric

After reading, answer all nine. Write these down before moving to Step 2.

```
1. What is the app?
   One sentence. What does it actually do (or claim to do)?

2. What is the funniest or most impressive claim?
   The one line from the site that earns a reaction.

3. What is the visual hook?
   The strongest CSS visual: a color palette moment, a UI element, a diagram, a card.

4. What should be shown from the actual UI?
   Which section of the site has the most video-worthy content?
   (Hero? Feature section? Testimonial? The UI mockup?)

5. What is the shortest satisfying video?
   Would 15 seconds work? 20? What's the minimum to land the joke/claim?

6. What tone fits best?
   If the user specified a preset, use it.
   If the user gave freeform direction, preserve it and map it to the nearest preset.
   If the user did not specify, infer both:
   - Tone preset: one of the known presets
   - Creative direction: a short custom phrase for this project
   Examples:
   - Absurd product → preset: yc-parody; direction: fake startup launch
   - Earnest product → preset: polished; direction: quiet premium product film
   - Chaotic product → preset: chaotic; direction: overproduced social ad

7. What should the audio feel like?
   Decide the audio role and music direction before picking exact SFX files.
   Bias toward a polished audio layer: include music and tasteful SFX unless
   the user disabled them, assets are missing, or silence is clearly the
   strongest creative choice.
   Examples:
   - Warm corporate bed; SFX chosen later to match real UI motion
   - Low music bed with final fade; one dry logo hit if the composition supports it
   - Dense chaotic music; Hyperframes may align text/card reveals to beats
   - Cinematic bed with a low swell, restrained motion-matched accents, and subtle audio-reactive glow/presence if it supports the visual style

8. What should the share caption say?
   Draft one sentence. This becomes share-copy.txt.

9. What's the user flow worth showing?
   The 2–3 beats a real user goes through: entry → key action → result.
   Not the landing page's section list — the working app.
   Examples:
   - Upload long video → see it processing with progress → see 3 vertical clips ready
   - Type a message → assistant types back → user clicks "mark resolved"
   - Swipe right on Thunder's profile → match animation → chat opens
   If the project is a landing-page-only static site with no app, write
   "none — landing-page only" and rely on the strongest visual (Q3) instead.
```

## Color extraction

When reading CSS, look for custom properties like:

```css
:root {
  --primary: oklch(...);
  --bg: oklch(...);
  --accent: ...;
}
```

If no custom properties exist, scan for the most-used colors in background, color, and border rules.

Write down:
- Background color (exact value)
- Primary text color
- Accent/brand color
- Any gradient or special treatment

These colors are recorded in `composition-brief.md` and carry into the design spec the current hyperframes-creative workflow scaffolds.

## Font extraction

Look for:
- `font-family` declarations in `:root` or `body`
- Google Fonts `<link>` in `<head>` (the font families are in the URL query string)
- `@import` statements

Write down the display font (used for headings) and the body font separately.

## What to skip

Don't read:
- Generated build artifacts (`dist/`, `.next/`, `build/`)
- Lock files (`package-lock.json`, `yarn.lock`)
- Test files
- `.git/`
- Environment and secret files (`.env`, `.env.*`)
- Credential and key material (`.pem`, `.key`, `id_rsa`, service-account JSON, anything under a `secrets/` or `credentials/` directory)
- Local config that commonly holds tokens
- Any file the project's `.gitignore` excludes for the reasons above

## Rule: nothing secret leaves this step

Everything read in this step can end up on screen in a video the user posts publicly. Never carry secrets, API keys, tokens, internal hostnames or URLs, real customer or user names, email addresses, or any personal data into `brag-plan.md`, `composition-brief.md`, the composition, the rendered video, or share copy. If the product's real UI contains such data, substitute plausible fictional stand-ins and say so in the plan.



## Context discipline

- Start with metadata and targeted searches; expand only when evidence is missing or ambiguous.
- Prefer concise notes with file paths and exact claims over copying source into the plan.
- Do not load generated bundles, lockfiles, vendored dependencies or unrelated assets unless a specific question requires them.
- Record uncertainty. Never infer a feature, customer, metric or capability from a filename alone.
