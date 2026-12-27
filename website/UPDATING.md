# Updating the website when skills change

Use this when you add, remove, rename or move a skill, specialist or family. [README.md](README.md) explains how the site is built.

The site reads `routing/policy.json` and the front matter of each `SKILL.md`. Change the skill there first, then rebuild. Most of the page follows.

## What updates itself

- Every skill count, including the headline, page title and search box
- The skill's card, side panel, search result and spark
- The family's section, its count and its entry in the bar of family links
- The skill list on the family's guide, and the structured data
- `llms.txt`, the sitemap and the offline file list
- The totals in `browser.py`

## What you edit by hand

| File | What to change | When | What happens if you forget |
| --- | --- | --- | --- |
| `data.test.js` | Expected number of skills, standalone skills and families' lead skills | Any count changes | `npm test` fails |
| `share.png` | Run `python share.py` | The number of skills changes | **Nothing warns you.** Shared links show the old number |
| `guides.js` | Example requests, limits and answers | A family gains, loses or renames a skill worth mentioning | A removed skill in `asks` fails `npm test`. **Names in other text go stale silently** |
| `data.js` | Label in `families`, sentence in `taglines` | A family is added, removed or renamed, or its purpose changes | A missing label stops the build |
| `scenes.js` | The family's line drawing | A family is added or removed | `npm test` fails |
| `build.js` | `picks`, the example skill for each family in the routing graph | The example skill is removed or renamed | The build stops and names it |
| `app.js` | `synonyms`, everyday words for search | People would search with a word the skill doesn't use | Nothing warns you |

## Which skills appear

`mode` in `routing/policy.json` decides:

- `owner`, `specialist`, `explicit_only` and `helper` appear.
- `reference` and `embedded` don't. This is why the site shows fewer skills than `IMPORT_MANIFEST.md` lists.

The first folder in `path` is the family, so `UIForge/website-polish/SKILL.md` belongs to UIForge. An `owner` that no other listed skill belongs to appears under **Standalone**.

## Add a specialist to a family

1. Create `.agent/skills/<Family>/<skill-id>/SKILL.md` with `name` and `description`. The website shows the description as written.
2. Add it to `routing/policy.json`:

   ```json
   "my-skill": {
     "mode": "specialist",
     "owner": "uiforge",
     "path": "UIForge/my-skill/SKILL.md"
   }
   ```

3. Add the skill to the table in the family's own `SKILL.md`, and correct any count there and in the root `README.md`. `IMPORT_MANIFEST.md` has a generated list, but its notes further down are written by hand. For imported work, also follow [CONTRIBUTING.md](../CONTRIBUTING.md).
4. If plain requests should find it, add a pattern to `routing/rules.json`.
5. From the repository root, rebuild the index:

   ```sh
   python scripts/build_routing.py --write
   ```

6. Raise the number in `data.test.js`.
7. If it answers a common request, add it to the family's entry in `guides.js`.
8. [Rebuild and check](#rebuild-and-check).

`website-polish` is a complete example: see [pull request 65](https://github.com/Affan0786isOP/DevForge/pull/65).

## Add a standalone skill

Follow the same steps, with these differences:

- Put it in `.agent/skills/<skill-id>/SKILL.md`.
- In the policy, set `mode` to `owner` and `owner` to the skill's own ID.
- Raise both the total and the `Standalone` number in `data.test.js`.
- Standalone skills have no guide, so skip `guides.js`.

If you later give it a specialist, it stops being standalone and needs everything in the next section.

## Add a family

A family is an owner with at least one specialist. Add those skills first, then:

1. In `data.js`, add the folder name to `families` and `taglines`, **in the same position in both**. That order is the order on the page. `Standalone` stays last.
2. In `scenes.js`, add a drawing to `drawings`. Keep it inside x 20–350 and y 10–275, and use the helpers at the top of the file. Pass `true` to a helper to draw that part in orange.
3. In `guides.js`, add a guide. Copy a neighbour's shape:

   | Field | Rule |
   | --- | --- |
   | `slug` | The address, `/skills/<slug>`. Don't change it once published |
   | `link` | Link text on the home page |
   | `title` | 60 characters or fewer, and unlike any other guide's |
   | `meta` | 90 to 160 characters |
   | `h1`, `lead` | The heading and opening paragraph |
   | `asks` | `[request, skill ID, what it does]`. The skill must be in this family |
   | `limits` | What the family won't do |
   | `questions` | `[question, answer]` |
   | `near` | Related families that have guides |

   Write it from the family's skill files. Don't promise anything they don't.
4. Optionally choose its example in `picks` in `build.js`. Without one, the graph shows its first specialist.
5. In `data.test.js`, raise the total and the `lead` number.
6. [Rebuild and check](#rebuild-and-check). Look at the family bar and the routing graph on a phone and a desktop, because both get more crowded.

To move a family to the top of the page, add it to `featured` in **both** `build.js` and `seo.test.js`.

## Remove a skill

1. Find every mention before deleting anything:

   ```sh
   git grep -n "skill-id"
   ```

2. Delete the skill's folder and its entry in `routing/policy.json`.
3. In `routing/policy.json`, also remove it from `specialist_opt_ins`, `focused` and any other skill's settings. Remove its pattern from `routing/rules.json`.
4. Remove it from the family's `SKILL.md`, the root `README.md` and links in other skills. Update any test in `scripts/` or the skill folders that names it. If it was imported, review its notices too.
5. Delete `routing/index/sections/<skill-id>.json`. The index build reports old files as `obsolete` but doesn't delete them.
6. Run `python scripts/build_routing.py --write`.
7. On the website, lower the numbers in `data.test.js`, and remove the skill from `guides.js` and from `picks` in `build.js`.
8. `browser.py` uses some real skills as examples, such as `security-audit` and `seo-audit`. If you removed one of those, choose another.
9. [Rebuild and check](#rebuild-and-check).

If you remove a family's last specialist, its owner becomes a standalone skill. Remove the family from the website as described next.

## Remove a family

Remove its skills as above, and delete `routing/index/families/<owner>.json` too. Then remove the family from:

- `families` and `taglines` in `data.js`
- `drawings` in `scenes.js`
- `guides`, and every other guide's `near` list, in `guides.js`
- `picks` in `build.js`, and `featured` in `build.js` and `seo.test.js`
- the family names used in `browser.py`

If its guide was public, add a permanent redirect from `/skills/<slug>` in `vercel.json`, and update the redirect test in `seo.test.js`.

## Rename or move a skill

Treat it as a removal and an addition. For a rename, keep the old ID in `aliases` in `routing/policy.json` so existing requests still work. Links such as `/#old-id` on the website won't follow.

## Change only a description

Edit `description` in the `SKILL.md`, run `python scripts/build_routing.py --write` and rebuild the site. Nothing on the website needs editing.

## Rebuild and check

You need Python 3.12 with `PyYAML==6.0.4`, Node 22 or newer, and Python Playwright with Chromium.

From the repository root:

```sh
python scripts/build_routing.py --write
python scripts/validate.py --core
```

Then from `website/`:

```sh
npm ci --ignore-scripts
npm run build
python share.py
npm test
npm run build
python browser.py
python recovery.py
```

The second build copies the new `share.png` into `dist/`. Open that image and check that the number is right.

Commit the generated files too: `routing/index/`, `IMPORT_MANIFEST.md`, `.agent/skills/AutoForge/ROUTING.md` and `website/share.png`. Don't commit `dist/`.

Merging doesn't publish the change. [Publish the website and the MCP server](README.md#publish).

## Fix a failure

| Message | Cause |
| --- | --- |
| `unclassified or stale skills` | A `SKILL.md` and `routing/policy.json` disagree. Add or remove the entry |
| `invalid rule` | `routing/rules.json` still has a removed skill |
| `invalid specialist opt-in` | `specialist_opt_ins` in `routing/policy.json` still has a removed skill |
| `obsolete …/routing/index/…` | Delete the file it names and run the index build again |
| `stale …` | Run `python scripts/build_routing.py --write` |
| `Missing family label for …` | Add the family to `data.js`. If it should be standalone, check its `owner` |
| `live routing inventory` fails | Update the numbers in `data.test.js` |
| `every family has a tagline and a drawing` fails | `families` and `taglines` differ in content or order, or a drawing is missing or left over |
| `each family has one accurate, linked guide` fails | A guide is missing or left over, names a skill outside its family, or breaks a length limit |
| `Choose another skill for … in picks` | Change that family's example in `picks` in `build.js` |
| `Cannot read properties of undefined (reading 'find')` | A removed family is still in `data.js` |
