# DevForge website

Static, dependency-free Coming Soon showcase for a free, non-commercial AI development skillset. Lives in the private product repository, but the public output is strictly limited to `dist/index.html`, `dist/robots.txt` and `dist/font-licenses.txt`. No skill tree, project documents, credentials, analytics, payments or external network dependencies enter the build. The owner-supplied logo and emblem SVGs in `src/assets/` are embedded as data URLs; the header wordmark is a viewBox-only crop of the original logo.

## Local development

Requires Node.js 22+. From `website/`:

```sh
npm ci --ignore-scripts
npm test
npm run build
python -m http.server 8000 --directory dist
```

Open http://localhost:8000/. For a self-contained preview, `dist/index.html` can also be opened directly in a normal browser.

Browser checks (optional local, required in website CI):

```sh
python -m pip install playwright==1.57.0
python -m playwright install chromium
python tests/browser.py
```

Use `SCREENSHOTS=/path/to/screens` to capture browser screenshots, or `CHROMIUM_PATH=/path/to/chromium` for an existing browser. `STATIC_RENDER=1` renders the exact built HTML in a real browser without navigating to a server; it is a fallback for offline review, not a substitute for served-site CI checks.

## Deployment

Vercel Hobby is the approved target for the genuinely non-commercial showcase. Reassess hosting terms before adding commercial use. For Vercel, configure the project root as `website`, with no source files outside that root, and use the checked-in `vercel.json`. Build command: `npm test` (runs the build and validates it before publication); output directory: `dist`. Prefer a protected preview and verify the served routes, headers and artifact boundary before production. Do not publish the repository, docs, source skill files or repository secrets. Do not upgrade a paid account without approval.

The Coming Soon build intentionally retains `noindex, follow` until an explicit indexing decision and canonical URL are established. The page does not collect personal data. Product licensing and distribution are separate release gates even for free releases; the public website is not the skill distribution itself.

## Typography

Use only Space Grotesk (display/headings) and DM Sans (body/UI/diagram/metadata), via the shared CSS font tokens. Both Latin variable WOFF2 assets and the upstream SIL OFL 1.1 notices are pinned in `src/assets/fonts/`. The build embeds the fonts locally, includes `font-licenses.txt`, and verifies the exact upstream blob hashes. No third-party font requests or new packages.

## Design and product context

- [PRODUCT.md](PRODUCT.md) — product truth and constraints
- [DESIGN.md](DESIGN.md) — implemented design direction
- [Product audit](docs/product-audit.md), [design exploration](docs/design-directions.md), [landing brief](docs/landing-page-brief.md), [verification](docs/verification.md) — internal, never public build inputs
