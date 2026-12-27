# DevForge Catalogue

From this directory on Node 22 or newer, run `npm ci --ignore-scripts`, `npm test` and `npm run build`. Serve only `dist/` with `python -m http.server 8000 --directory dist`. For optional browser tests install Python Playwright and Chromium, then run `python browser.py`. Set CHROMIUM to use an existing Chromium executable.

The build reads the parent repository’s routing policy, skill front matter and blind evaluation. Review the inventory test, family labels, featured groups and social card when adding skills. Set `SITE_URL` to the full HTTPS URL, including any project path, for absolute social image metadata. By default the catalogue is a non-indexable preview with `noindex, follow`; it emits neither sitemap nor robots.txt. A preview uses its actual asset URL (including the legacy GitHub Pages project path) rather than assuming the production domain serves the catalogue. Vercel production builds (`VERCEL_ENV=production`) always use the canonical share image while remaining `noindex, follow`.

Only after explicit approval to launch the catalogue at the canonical domain, build with `SITE_URL=https://devforge.affan.co.in/ CATALOGUE_INDEXABLE=1 npm run build`. This requires the exact canonical root and emits a sitemap listing the homepage and `/mcp`, and robots.txt referring to it. Deploy the MCP server with its page first, and set `CATALOGUE_INDEXABLE=1` on the `devforge-mcp` project too. Keep the existing teaser's noindex and legacy Pages deployment unchanged until independently approved. `vercel.json` turns off automatic Vercel Git deployments for every branch.

Sofia Sans and Sofia Sans Extra Condensed are the Latin variable weight subsets from Fontsource 5.3.1. Their SIL Open Font License notices ship with the fonts. The favicon is the DevForge icon from the `devforge-web` branch. The page palette is taken from it: navy, ember orange and cool off-white, set at the top of `style.css`. The mockups in `design/` show the earlier yellow palette. The share card is a 1200 × 630 rendering of the catalogue typography.

## Responsive geometry

On desktop (viewport width ≥ 768 CSS px), the catalogue uses the 1280 × 720
baseline. The page shell applies `zoom = min(width / 1280, height / 720)`;
its minimum height and each first-fold section use `height / zoom` in design
pixels. The hero subtracts the measured, unscaled header height. Section
content can grow naturally rather than being clipped. Desktop typography and
spacing use baseline units, and the routing graph converts screen coordinates
back to its unscaled SVG space.

Below 768 CSS px the shell has no zoom, the mobile navigation and stacked
graph take over, and the page scrolls normally. The native skill-detail dialog
is outside the shell at all sizes. For a future explicitly unscaled page,
add `data-disable-scaling` to its shell; without JavaScript or CSS zoom support
the catalogue retains its responsive fallback. Keep the browser tests' 0.05 px
geometry tolerance when changing the stage layout.
