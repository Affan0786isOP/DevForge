# Briefing and Generating a New Image

Merged from `seo-image-gen`. Use the host's image-generation integration. If none
is available, deliver a prompt and production brief (subject, composition, aspect
ratio, resolution, brand constraints, delivery requirements) and record
generation as unavailable. An SEO audit may recommend an asset; it does not
generate one.

## Use cases

Sizes are starting points; use what the generator supports and then crop or
resize to the target.

| Use case | Target | Notes |
|---|---|---|
| Open Graph / social preview | 1200x630 (1.91:1) | Clean, room for text |
| Blog hero | 16:9, about 2K wide | Editorial, safe cropping |
| Schema image | 4:3 | Clear and descriptive, for `ImageObject` |
| Social square | 1:1 | |
| Product photo | 4:3, about 2K | White background, even studio lighting |
| Infographic | 2:3, high resolution | Check every word and number rendered |
| Favicon or icon | 1:1, 512 px | Simple and recognisable at small size |
| Pinterest pin | 2:3 | |

## Steps

1. Choose the use case and confirm the brand and product details supplied.
2. Write the prompt: subject, setting, framing, lighting, style, safe cropping.
3. Confirm settings, model and expected cost before calling a paid tool,
   especially for batches (default 3 variations). Quote prices only from the
   installed tool's current information, log each generation in its ledger when
   it has one, and use its usage summary for spend questions. Use the default or draft
   model for quick drafts and social previews, and a higher-quality or
   text-capable model for heroes, product images and infographics with text.
4. Crop or resize to the target. A 16:9 render is not 1200x630: crop it, for
   example `magick input.png -resize "1200x630^" -gravity center -extent 1200x630 og.png`,
   or declare its real dimensions.
5. Inspect the result and its actual dimensions before recommending publication.
6. For factual product photography, use authorised product assets and do not
   invent product details.

Report provider failures, rate limits and refusals with the provider's actual
response, and follow its rules.

## Publishing checks

- Alt text that describes the generated image; a descriptive file name.
- Serve a web format and check the file size. Convert with the workflow in
  [Image File Optimization](../SKILL.md#image-file-optimization), and keep the
  AI provenance metadata described there.
- `ImageObject` markup where it applies (see `seo-schema`).
- Social tags, with width and height equal to the real file:

```html
<meta property="og:image" content="https://example.com/images/og-image.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="Descriptive alt text" />
```

## Report

Saved path, the prompt sent, settings (model, aspect ratio, resolution), the
publishing checks, and any markup.
