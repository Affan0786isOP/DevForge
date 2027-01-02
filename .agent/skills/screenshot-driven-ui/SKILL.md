---
name: screenshot-driven-ui
description: Verify a UI change in a real browser with a screenshot and inspection loop. Use for viewport checks, visual regressions, and feedback on rendered states. UIForge owns design and implementation.
---

# Screenshot-Driven UI (Visual Feedback Loop)

## Overview

**Core principle:** Visual reality over code assumptions.

CSS classes and JSX structure do not prove how pixels actually render. When modifying interfaces, you must establish an autonomous feedback loop: edit, refresh the preview, capture real browser screenshots across target viewports, inspect the rendered images directly with the available image viewer, critique the visual result, and iterate until the task is completely accomplished.

```
┌────────────────────────────────────────────────────────────────────────┐
│                   SCREENSHOT-DRIVEN VISUAL FEEDBACK LOOP                │
│                                                                        │
│   1. CODE    ──→  2. PREVIEW ──→  3. CAPTURE   ──→  4. INSPECT         │
│   (Surgical       (refresh or     (browser tool     (view PNGs         │
│    JSX/CSS)        build)          or script)        in context)       │
│                                                            │           │
│   5. CRITIQUE                                              ▼           │
│   - Contrast & legibility                                  │           │
│   - Alignment & responsive wrapping                        │           │
│   - Dynamic states (active card, open modals, menus)       │           │
│                                                            │           │
│   IF DISCREPANCY OR FLAW DETECTED ─────────────────────────┘           │
│   └─→ Tweak code & REPEAT loop until 100% accomplished                 │
└────────────────────────────────────────────────────────────────────────┘
```

---

## When to Use

### Use When:
- Implementing, styling, or redesigning web UI components, hero sections, carousels, or dialogs.
- Changing typography, font scales, line heights, or text truncation.
- Introducing or altering light/dark mode surfaces, card backgrounds, or color palettes.
- Fixing responsive layout bugs, overflow issues, or awkward wrapping on laptop/mobile screens.
- Adding or adjusting iconography, brand logos, badges, or glowing assets.

### Do NOT Use When:
- Writing pure backend logic, API routes, database schemas, or CLI scripts.
- Running headless data migrations or unit math functions with no visual footprint.

---

## The 5-Step Iterative Cycle

### 1. Code
Apply surgical changes to the component JSX, CSS, or Tailwind tokens. Keep modifications focused strictly on the user's brief.

### 2. Refresh the preview
Use the existing local development server and hot reload when available. Run the project's documented build for production checks or when the preview cannot reflect the change. For example, in an npm project with a build script, run
```bash
npm run build
```
Ensure the server is accessible (e.g. static preview server or Vite dev server).

### 3. Capture
Use the browser or screenshot tool the environment already provides: load the target route at each size in the **Standard Viewport Matrix**, capture the full page, read the console, and check for horizontal overflow (`scrollWidth > clientWidth`).

Without such a tool, use the script below, only where Playwright and its browser are already installed. Ask before installing either; otherwise report the capture as not run. Set `UI_URL` to the route, and run again with `COLOR_SCHEME=dark` or `REDUCED_MOTION=reduce` when the UI responds to them.

```javascript
// scratch/verify-ui.mjs
import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';
import { resolve } from 'node:path';

const dir = resolve(process.env.ARTIFACT_DIR || 'scratch/ui-captures');
const colorScheme = process.env.COLOR_SCHEME || 'light';
const reducedMotion = process.env.REDUCED_MOTION || 'no-preference';
await mkdir(dir, { recursive: true });
const browser = await chromium.launch();
try {
  for (const [width, height] of [[1440,900],[1366,768],[1280,720],[390,844],[375,667]]) {
    const page = await browser.newPage({ viewport: { width, height }, colorScheme, reducedMotion });
    const errors = [];
    page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(process.env.UI_URL || 'http://127.0.0.1:5173/');
    await page.evaluate(() => document.fonts.ready.then(() => true));
    await page.screenshot({
      path: resolve(dir, [width, height, colorScheme, reducedMotion].join('-') + '.png'),
      fullPage: true
    });
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
    console.log(JSON.stringify({ viewport: `${width}x${height}`, overflow, errors }));
    await page.close();
  }
} finally {
  await browser.close();
}
```

For an interaction state (open modal, next slide, switched tab), add a step for this page that targets one control, scoped to its container: a name shared by two controls stops a Playwright locator. Content revealed on scroll can be blank in a full-page capture, so scroll to it first.

### 4. Inspect
Open each PNG in the available image viewer. If visual inspection is unavailable, report which checks remain unverified.

Never claim a UI change is done without having inspected the rendered image.

### 5. Critique & Iterate
Audit the image against the visual checklist below. If any defect or contrast issue is observed:
1. Identify the root cause in code.
2. Adjust the code.
3. Refresh the preview. Rebuild only if required by Step 2.
4. Capture again.
5. Re-inspect new screenshot.
6. **Repeat until all criteria are satisfied.**

---

## Standard Viewport Matrix

Always capture across these distinct form factors to guarantee responsive resilience:

| Device Tier | Viewport | Target Checks |
|---|---|---|
| **Primary Laptop / Desktop** | `1440 × 900` | Header layout, content centering, max-width constraints |
| **Standard Laptop** | `1366 × 768` | Header button wrapping, hero title wrap point, side padding |
| **Compact Laptop** | `1280 × 720` | Tightest desktop container breakpoint, ensure zero horizontal overflow |
| **Modern Phone** | `390 × 844` | Mobile header logo, touch target sizes ($\ge 44\text{px}$), card stacking |
| **Compact Phone** | `375 × 667` | Short viewport vertical scrolling, modal height boundaries, safe area |

---

## Visual Critique Checklist

When inspecting screenshots, check the following details.

1. **Luminance Contrast & Clarity:**
   - Are text, thin lines, icons, and light or glowing assets clearly visible against their background?
2. **Theme Cohesion:**
   - Do all cards, inactive states, and surfaces share the same unified theme?
   - Avoid unintentional dual-tone states (e.g. dark inactive cards stacked next to a light active card).
3. **Typography & Truncation:**
   - Are labels clipping, wrapping onto awkward lines, or overlapping?
   - Is text readable at small mobile viewports?
4. **Brand Integrity:**
   - Do the project's logos and brand assets render as intended at each viewport, not missing or replaced by fallback text?
5. **Interactive States:**
   - Did paging a carousel, opening a modal, or switching tabs render smoothly without broken geometry?

---

## Common Pitfalls

| Pitfall | Root Cause | Fix |
|---|---|---|
| Claiming "looks great" without viewing image | Relying on code syntax alone | Inspect the screenshot in the available image viewer before reporting results |
| Testing only 1920×1080 | Missing laptop and mobile constraints | Capture the 5 viewports in the matrix |
| First-visit modals blocking hero | Fresh local storage in browser context | Use `addInitScript` to pre-seed dismissed flags in test script |
| Server unreachable in Windows sandbox | Cross-process local network isolation | Start, probe and stop the server in the same command. If it is still unreachable, ask for the permission the environment requires through its normal approval flow, or report the check as not run |


**Direct invocation** — route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.