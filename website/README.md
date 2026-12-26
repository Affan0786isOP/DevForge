# DevForge Catalogue

From this directory on Node 22 or newer, run `npm ci --ignore-scripts`, `npm test` and `npm run build`. Serve only `dist/` with `python -m http.server 8000 --directory dist`. For optional browser tests install Python Playwright and Chromium, then run `python browser.py`. Set CHROMIUM to use an existing Chromium executable.

The build reads the parent repository’s routing policy, skill front matter and blind evaluation. Review the inventory test, family labels, featured groups and social card when adding skills. Set SITE_URL to the full site URL including the project path without a trailing slash for absolute social metadata. The hosting configuration skips automatic builds for the implementation branch.

Sofia Sans and Sofia Sans Extra Condensed are the Latin variable weight subsets from Fontsource 5.3.1. Their SIL Open Font License notices ship with the fonts. The favicon is the DevForge icon from the `devforge-web` branch. The page palette is taken from it: navy, ember orange and cool off-white, set at the top of `style.css`. The mockups in `design/` show the earlier yellow palette. The share card is a 1200 × 630 rendering of the catalogue typography.
