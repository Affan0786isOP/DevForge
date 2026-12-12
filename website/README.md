# DevForge website

Static, dependency-free pre-launch marketing site. Lives in the private product repository, but the public output is strictly limited to `dist/index.html` and `dist/robots.txt`. No skill tree, project documents, credentials, analytics, payments or external network dependencies enter the build.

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

Use a commercial-use-permitted hosting plan. For Vercel, configure the project root as `website`, with no source files outside that root, and use the checked-in `vercel.json`. Build command: `npm run build`; output directory: `dist`. Prefer a protected preview and verify the served routes, headers and artifact boundary before production. Do not publish the repository, docs, source skill files or repository secrets. Do not upgrade a paid account without approval.

The build currently emits a `noindex, follow` meta tag for pre-release review. Before the intentional public launch, change this only after the production host and canonical URL are approved, add the final canonical/OG URL, then verify indexing and headers against the deployed site. The page does not collect personal data. Pricing, product licensing and distribution are separate release gates; the public website is not the skill distribution itself.

## Design and product context

- [PRODUCT.md](PRODUCT.md) — product truth and constraints
- [DESIGN.md](DESIGN.md) — implemented design direction
- [Product audit](docs/product-audit.md), [design exploration](docs/design-directions.md), [landing brief](docs/landing-page-brief.md), [verification](docs/verification.md) — internal, never public build inputs
