# Sourcing and licences

Read this before finding, clearing or delivering an asset that someone else made. It is practical guidance, not legal advice: for disputes, high-value campaigns or unclear terms, tell the user that a lawyer should decide.

## Five steps for every asset

1. **Write down the use:** commercial or not, whether the asset will be edited (cropped, recoloured, trimmed, synced to picture all count), and where it will be published.
2. **Read the licence on the item's own page,** at the original host. A search result, an aggregator, a file name, "royalty free" with no licence text, and memory are not evidence. If two sources disagree, use the stricter one or drop the asset.
3. **Check the rights the licence does not cover:** recognisable people (publicity, privacy), trademarks and logos, artwork or private property in the picture.
4. **Record it:** title, creator, item-page URL, licence name and version, licence URL, the date you read it, and what you changed.
5. **Deliver the credit** with the work when the licence requires one, in the form the creator asks for.

When you cannot confirm a licence, say so and offer another asset. Never guess a licence or invent a creator.

## What common licences allow

| Licence | Commercial use | Edits | Credit | Watch for |
|---|---|---|---|---|
| CC0, public domain | yes | yes | not required | trademark, publicity and privacy rights still apply |
| CC BY | yes | yes | required | link the licence and say what changed |
| CC BY-SA | yes | yes | required | adaptations must carry the same licence |
| CC BY-ND | yes | no shared adaptations | required | use it unmodified or not at all |
| CC BY-NC, -NC-SA, -NC-ND | no | per the other letters | required | any commercial page or promo is out |
| A site's own licence (many stock, sound and model sites) | read it | read it | read it | limits on resale, redistributing raw files, people, trademarks |
| No licence stated | no | no | | treat as all rights reserved |

Sources: [Creative Commons licences](https://creativecommons.org/share-your-work/cclicenses/), [CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/), [CC BY 4.0 deed](https://creativecommons.org/licenses/by/4.0/).

## Writing a credit

Name the title, author, source and licence, link the last three where possible, and note changes ([Creative Commons: recommended practices](https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution)):

```text
"<title>" by <author> (<item page URL>), used under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) / Cropped from original
```

## Where to look, by asset type

The terms below are a starting point. Check each item.

For stock assets, save the item URL and licence with the download. Check API conditions separately if a tool retrieves the file.

- [Unsplash](https://unsplash.com/license) permits commercial use of free images without credit. Do not sell unchanged images or build a competing collection. Unsplash+ has separate terms.
- [Pexels](https://www.pexels.com/license/) allows free use and editing without credit. Avoid implied endorsements, unaltered resale and redistribution on stock or wallpaper sites.
- [Pixabay](https://pixabay.com/service/license-summary/) prohibits standalone distribution or sale. Check recognisable logos and brands before commercial use in connection with goods or services.
- [Google Fonts](https://github.com/google/fonts#license) publishes a licence per family. Keep the applicable notices with redistributed files and check reserved names before modifying a font.

| Asset | Sources | Licence notes |
|---|---|---|
| Photos, video, audio | [Openverse](https://openverse.org/) (discovery only), [Wikimedia Commons](https://commons.wikimedia.org/), stock sites | Commons files each carry their own licence and may have non-copyright restrictions ([reuse guide](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)). Stock sites use their own terms. |
| Fonts | Google Fonts, project releases, foundries | Read the font's licence file. The SIL Open Font License allows commercial design work with no credit, but the fonts may not be sold on their own, and modifying or redistributing them has conditions ([OFL FAQ](https://openfontlicense.org/ofl-faq/)). A desktop licence may not cover web or app embedding. |
| 3D models, textures, HDRIs | [Poly Haven](https://polyhaven.com/license), [ambientCG](https://docs.ambientcg.com/license/) (both CC0); model marketplaces | On marketplaces the licence is per model. Check the format you need (for the web, usually GLB) and that the licence allows shipping the file to a browser. |
| Maps | [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) (public domain), [OpenStreetMap](https://www.openstreetmap.org/copyright) | OpenStreetMap data is ODbL: credit OpenStreetMap and its contributors, including in video ([attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)). Map tile services add their own terms. |
| Archives, museums, government | national libraries, museum open-access collections, agency media libraries | Read the item's rights statement; a [RightsStatements.org](https://rightsstatements.org/page/1.0/) statement is information, not a licence. NASA material has [its own guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/): acknowledge NASA, imply no endorsement, and do not treat its insignia or third-party items as free. |
| Icons, brand logos | `resolve --type icon` / `logo`, icon sets | A file licence does not grant trademark rights ([Simple Icons disclaimer](https://github.com/simple-icons/simple-icons/blob/develop/DISCLAIMER.md)). Use logos to identify the brand, not to imply endorsement. |

Real-recording audio for a DemoForge film follows that skill's stricter allow-list and audit instead.

## Record it in the project

`resolve --from <file-or-url> --type <type> --project <dir>` accepts optional `--license`, `--source-url` and `--attribution` flags to store those fields in the manifest record. Also keep an entry per outside asset in `<dir>/.media/LICENSES.md`, and paste the required credits into the delivery:

```text
- file: .media/<path>
  title / creator:
  item page:
  licence (name, version, URL):
  read on:
  changes:
  credit line:
```

An asset from a provider's catalogue (`resolve` without `--from`) is covered by that provider's terms, not by these licences: read them before commercial delivery.
