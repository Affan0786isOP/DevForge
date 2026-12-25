# Website verification and release gate

## Completed locally

- Node 22 dependency-free production build, strict output allowlist, and 4 automated tests: output disclosure checks, eleven Forge families and Coming Soon/noindex metadata, unique IDs/valid anchors, and exact CSP hashes.
- Real Chromium rendering of the built HTML at 1440x900, 1024x768, 768x1024, 390x844 and 320x720. Each viewport passed overflow, three route selections and active state, FAQ keyboard activation, in-page anchor navigation, zero console/page errors and zero external HTTP requests. The no-JavaScript fallback passed. Inspected desktop hero, tablet/full-page and mobile screenshots; refined diagram layout and touch targets, then re-ran checks.
- Browser environment blocked navigation to both local file and loopback URLs. Tests therefore used STATIC_RENDER=1 to render the exact built HTML; the same test script defaults to real HTTP navigation in CI. Local results are not evidence of successful hosted HTTP delivery or deployment headers.
- No new dependencies or external assets. Build creates a fresh dist directory from three exact source files; no recursive repository import, network calls or customer data. Inline CSS/JS allowed only through generated CSP hashes. Vercel header config includes MIME, frame and permissions hardening; actual hosting behavior remains unverified.
- UIForge landing and UI Craft guidance applied manually; Impeccable engine 0.1.31 unavailable and GitHub download DNS failed. No seeded visual round or automated Impeccable review claimed. Final visual brand and product positioning should be confirmed from rendered preview. No comprehensive accessibility certification, cross-browser or SEO ranking claim.

## Release gates

1. Website CI must pass real HTTP browser checks; review changes and rendered preview before main integration.
2. The owner changed DevForge to a genuinely free, non-commercial skillset and authorized public deployment. Vercel Hobby is now the intended hosting plan; no account upgrade or DNS purchase is authorized. Deploy only the website allowlist.
3. Verify protected preview, production URL, response headers and artifact boundary. Retain intentional noindex for Coming Soon; configure canonical URL/indexing only on a separate decision. Public Coming Soon deployment is explicitly authorized; distribution of the skillset is not.
4. Before distributing the skillset, even for free, resolve the upstream provenance/license blockers recorded in product-audit.md. No skill files are distributed by this site.

## Free positioning revalidation — 2026-12-12

Updated hero, metadata, FAQ, availability and footer to free/non-commercial. Added regressions for the new wording and absence of paid positioning. Local Node tests 4/4 passed; real Chromium static-document smoke checks passed at all five original viewports, including the free FAQ and no-JavaScript fallback. Local HTTP navigation was again blocked by the browser environment (ERR_BLOCKED_BY_ADMINISTRATOR); no hosted HTTP verification or remote CI success is claimed here. Previous PR CI failed with inaccessible logs. Keep main integration gated on CI resolution.

## Brand asset integration — 2026-12-13

Replaced the provisional chevron/wordmark and favicon with the supplied SVG artwork. Header uses the emblem plus a crop of the original wordmark; footer uses the complete logo. Removed the old chevron from the routing diagram. Original SVGs are preserved; the build still emits only index.html and robots.txt. Five Node tests passed, and Chromium static-document checks passed at 1440, 1024, 768, 390 and 320 CSS px, including loaded brand images, 44px minimum logo-link height, route controls, FAQ keyboard interaction, and no-JavaScript fallback. Inspected desktop and mobile renders. This scoped update does not resolve the remaining UIForge audit or remote CI/live HTTP verification gaps.

## Logo-derived color system — 2026-12-13

Applied UIForge UI Craft colorize and craft-floor guidance to the existing Engineering Atlas world. Original logo/icon bytes unchanged. Replaced former blue/cream colors throughout CSS, SVG diagram, control states, focus/selection, and browser theme metadata. Navy and steel form the structure; ember is the action accent; burnt orange provides accessible contrast on light surfaces. The new token regression verifies 17 foreground/background combinations (text >= 4.5:1 and control boundaries >= 3:1). All six Node tests passed. Real Chromium static-document smoke tests passed at all five original viewport sizes, including no-JavaScript fallback, and inspected desktop/mobile/full-page captures. Additional computed-style checks at 1440px and 390px verified color roles, selected/unselected button state, focus, SVG and compact diagram colors, and preserved selection semantics under forced colors. The prior Impeccable, physical-device, hosted HTTP and remote CI limitations remain. This is a scoped color refinement, not completion of the broader UIForge correction plan.

## Two-family typography system — 2026-12-13

UIForge UI UX Pro Max's Tech Startup pairing and UI Craft typeset/craft-floor informed the selection of Space Grotesk (heading/display) and DM Sans (body/UI/notation). Original brand artwork and palette are unchanged. Fontsource's pinned Latin WOFF2 blobs were transferred with upstream Git hashes verified; original OFL notices are included in the explicit public artifact allowlist. Browser smoke tests now assert loaded font faces and computed heading/body/diagram/button assignments. Vercel's build command runs npm test before publication. Direct binary download into the local browser environment is unavailable; actual webfont rendering must not be claimed until browser checks run with the real assets. The prior remote CI and Impeccable limitations remain.

## Native custom scrollbar — 2026-12-13

UIForge craft-floor browser-surface refinement: native CSS scrollbar color and platform width on fine-pointer devices, legacy WebKit fallback, and native styling on touch and forced-color modes. No new scripts, dependencies, scroll containers or scroll hijacking. The exact new CSS was tested in an isolated Chromium fixture using the existing brand tokens: computed desktop colors, touch and forced-colors native defaults, programmatic scrolling and keyboard End navigation all passed where applicable. Added production-build CSS regression and browser smoke assertions. Full deployed-page browser verification and legacy WebKit rendering remain unverified in this environment.
