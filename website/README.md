# DevForge website

The source of [devforge.affan.co.in](https://devforge.affan.co.in/). It is a static site with no framework: `build.js` reads the skills in this repository and writes plain HTML, CSS and JavaScript to `dist/`.

**Adding, removing or renaming a skill or family? Follow [UPDATING.md](UPDATING.md).**

## Run it

You need Node 22 or newer. From this directory:

```sh
npm ci --ignore-scripts
npm test
npm run build
python -m http.server 8000 --directory dist
```

Then open <http://localhost:8000>. Edit the source files, never `dist/`: each build replaces it. Rebuild to see a change.

The browser tests also need Python Playwright and Chromium. Build first, then run them. Set `CHROMIUM` to use a Chromium you already have.

```sh
python browser.py
python recovery.py
```

## Find the right file

| To change | Edit |
| --- | --- |
| A skill's name or description | Its `SKILL.md`, not the website |
| Home page text, sections, questions and routing graph | `build.js` |
| Family labels, order and taglines | `data.js` |
| Family guides at `/skills/<slug>` | `guides.js` |
| Family drawings | `scenes.js` |
| The anvil | `mark.js` |
| Colours, type, layout and hovers | `style.css`, with the palette at the top |
| Search, the side panel, the graph's behaviour and the sparks | `app.js` |
| Scrollbar, tooltips, menus, shortcuts, share and drawing viewer | `extras.js` |
| 404, 500, offline and connection pages | `pages.js` |
| Offline behaviour | `sw.js` |
| Redirects and response headers | `vercel.json` in the repository root |
| The page at `/mcp` | `scripts/mcp.html`, which belongs to the MCP server |
| The image shown when a link is shared | Nothing by hand. Run `python share.py` after a build |

| Test | Covers |
| --- | --- |
| `data.test.js` | Skill numbers, and that every family has its text and drawing |
| `seo.test.js` | Guides, metadata, sitemap, redirects and indexing rules |
| `browser.py` | The home page in a real browser: layout, search, sparks and keyboard use |
| `recovery.py` | Recovery pages, offline use, scrolling, menus and dialogs |

GitHub runs all four on every push and pull request.

## Publish

**Merging to `main` doesn't publish anything.** `vercel.json` turns off automatic deployments, so a maintainer with access to the Vercel projects publishes by hand. In Vercel, open the `devforge` project, go to **Deployments**, create a deployment from `main` and make sure it is for production.

Or use the Vercel CLI from the root of an up-to-date `main` checkout. It uploads your local files, so have no uncommitted changes:

```sh
vercel deploy --prod --project devforge
```

If skills, rules, the routing index or the MCP server changed, publish the MCP server too. Follow [its instructions](../docs/native-routing.md#mcp-server), which include a test to run first.

Afterwards, open the live site and check the number in the headline and one page you changed. Visitors who have been before may see saved files only when they are offline.

### Indexing

A build is hidden from search engines unless both of these are set. The live project has them. Previews must not.

- `SITE_URL=https://devforge.affan.co.in/`
- `CATALOGUE_INDEXABLE=1`

With them, the build also writes `sitemap.xml` and `robots.txt`. The build stops if `CATALOGUE_INDEXABLE` is used with any other address. Without them, pages say `noindex, follow`, and `SITE_URL` only changes the address of the share image. A production build on Vercel always uses the live share image. The `devforge-mcp` project has its own `CATALOGUE_INDEXABLE`; keep the two the same.

## Fonts and artwork

Sofia Sans and Sofia Sans Extra Condensed are the Latin variable weight subsets from Fontsource 5.3.1. Their SIL Open Font License notices ship with the fonts. The favicon is the DevForge icon from the `devforge-web` branch, and the palette comes from it: navy, ember orange and cool off-white. The mockups in `design/` show the earlier layout and yellow palette.

## The forge

The page opens on an anvil. Each of the sparks above it is one real skill, and each spray is one family, so the picture grows with the inventory. Hovering a spark names its skill and clicking opens it. The same skills are ordinary links further down, so nothing depends on the canvas.

- `app.js` gives each family a wedge of the dome above the anvil and pushes neighbours apart, so every spark can be pointed at. A strike throws the sparks and springs carry them back. Positions are measured from the anvil on every frame. Drawing stops when the hero is off screen, the tab is hidden, or the sparks are paused and settled.
- `scenes.js` holds one line drawing per family. CSS view timelines draw it as its chapter scrolls in. Browsers without them show the finished drawing.
- With reduced motion there is no animation at all: the sparks, drawings and routing graph appear in their final state.
- Hover styles sit in one `(hover: hover) and (pointer: fine)` block, so touch screens never get stuck in them.

Search drops filler words, accepts a few everyday synonyms and ranks by name, then family, then description. When fewer than three skills match every word it adds the closest others and says so. Ctrl K or ⌘K focuses it.

`components/` holds the historical ComponentForge pieces used by this site, with their notices. They are local website assets, independent of UIForge component discovery.

## Recovery pages, scrolling and shortcuts

`extras.js` adds everything the page can do without: the scrollbar, progress line, tooltips, right-click menu, shortcuts, share dialog, drawing viewer and pull-to-refresh. It loads after `app.js` at low priority.

- **Recovery pages.** `pages.js` builds `404.html`, `500.html`, `offline.html` and `connection.html` with their styles, art and script inside. Vercel serves the first two itself. Browsers can only show the last two through the service worker, so they need one earlier visit over HTTPS.
- **Service worker.** `sw.js` asks the network for pages first, and uses saved copies only when that fails. `build.js` writes its file list and version, and versions the script and stylesheet addresses. To retire it, ship a `sw.js` that deletes its caches and unregisters itself; removing the file is not enough.
- **Scrolling stays native.** The scrollbar follows the page and is hidden from touch, forced colours and pages without JavaScript, which keep the browser's own.
- **Right-click.** Shift + right-click, text fields and long presses always give the browser's menu.
- **Shortcuts.** `/`, `[`, `]`, `S`, `T` and `?`. They do nothing while typing and can be turned off in the shortcuts dialog.
- **Structured data.** The JSON-LD lists only facts shown on the page or in the repository.

## Search and answer engines

Written with RankForge (seo-technical, seo-page, seo-schema, seo-programmatic and seo-geo).

- `guides.js` holds one hand-written guide per family, built to `/skills/<slug>`. Each needs its own title, description, example requests, limits and answers, taken from that family's skill files. There are no pages per skill, because a page that only rewords a description would be thin.
- A new family needs a guide. A test checks that guides match the inventory, are linked from the home page and use distinct titles.
- An indexable build lists the home page, `/mcp` and every guide in the sitemap. It has no `lastmod`, because the build can't know when a page's content really changed.
- `robots.txt` allows every crawler. Search crawlers such as `OAI-SearchBot` and training crawlers such as `GPTBot` are separate, so training can be blocked without losing AI search.
- `llms.txt` is for agents that read the site. Google doesn't use it.

## Responsive geometry

On desktop (a window of at least 768 CSS px at 100% zoom), the catalogue uses
the 1280 × 720 baseline. The page shell applies
`zoom = min(width / 1280, height / 720)`, measured on the window as it is at
100%, so browser zoom still enlarges everything. Its minimum height and each
first-fold section use `height / zoom` in design pixels. The hero subtracts the
measured, unscaled header height. Section content can grow naturally rather
than being clipped. The routing graph converts screen coordinates back to its
unscaled SVG space.

`app.js` reads the zoom level as `outerWidth / innerWidth`. Never size the
shell from the viewport alone: zoom shrinks the viewport by the same factor, so
the two cancel and text stops growing. A docked side panel also reads as zoom.
Firefox (Gecko) multiplies `outerWidth` by page zoom and embedded frames have no
`outerWidth` of their own, so neither can detect zoom. Those fall back to plain
responsive flow without desktop scaling (`data-no-zoom-detect`), keeping desktop
type ceilings below 768 px so text still enlarges at every step.

Layout breakpoints are container queries on the shell, so they follow design
pixels, not the viewport. Use `cqw`, not `vw`, inside them, and `@media` only
for elements outside the shell, such as dialogs. Under 768 design px the mobile
navigation and stacked graph take over. Reached by browser zoom, that layout
keeps desktop type sizes so no text shrinks on the way.

The native skill-detail dialog is outside the shell at all sizes. For a future
explicitly unscaled page, add `data-disable-scaling` to its shell; without
JavaScript or CSS zoom support the catalogue retains its responsive fallback.
Keep the browser tests' 0.05 px geometry tolerance when changing the stage
layout. The zoom tests need the full Chromium build; the headless shell ignores
page zoom.
