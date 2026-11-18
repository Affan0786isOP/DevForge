# Openverse audio sourcing for /brag

Openverse is a free, openly licensed media search API. Use it as a discovery
index, not as the authority for a recording's licence. Anonymous access is
available for ordinary searches; rate limits and pagination restrictions
apply. Do not scrape Openverse or crawl its catalogue. See the
[API documentation](https://api.openverse.org/v1/) and
[search algorithm documentation](https://docs.openverse.org/api/reference/search_algorithm.html).

## Search

Query the audio endpoint and limit the first pass to CC0 and CC BY candidates:

```bash
curl --get 'https://api.openverse.org/v1/audio/' \
  --data-urlencode 'q=close recorded mechanical keyboard click' \
  --data-urlencode 'license=cc0,by' \
  --data-urlencode 'page_size=20'
```

The `license` filter is a discovery filter, not a rights clearance. Anonymous
requests are subject to rate limits and restricted pagination depth; handle
HTTP 429 with backoff and narrow the query rather than paging deeply or
scraping. API registration and bearer-token authentication are optional for
higher limits. Never commit API credentials; do not add an API key as a
prerequisite to Brag.

## Verify every candidate at its source

For a candidate, retain the API's `identifier`, `title`, `creator`,
`creator_url`, `foreign_landing_url`, `url`, `license`,
`license_version`, `license_url`, `attribution`, `provider`,
`source`, `duration`, `bit_rate`, `sample_rate` and `filesize` where
available. Fetch the audio detail endpoint
`/v1/audio/{identifier}/` when the search result omits required metadata.

Then open `foreign_landing_url` (the original provider item page) and inspect
the actual item-level licence, uploader/creator, description, credit requests
and download conditions. Record the exact licence wording and the date it was
read in the real-sound audit manifest. The Openverse `license`,
`license_version`, `license_url` and `attribution` fields are useful
cross-checks, but never confirm a licence from aggregator metadata alone.
Reject the candidate if the original page is unavailable, contradictory,
missing its licence, or carries restrictions incompatible with the film.

## Licence policy

For Brag's commercial launch videos, accept only:

- CC0 1.0 / Public Domain Mark or clearly documented public domain.
- CC BY 2.0, 2.5, 3.0 or 4.0, with the required attribution.

Reject CC BY-NC, CC BY-ND, CC BY-SA, Sampling/Sampling+, editorial-only,
personal-use, custom, disputed or unverified terms. Do not infer that a
licence is allowed from the fact that an item appears in Openverse. Preserve
the full source-page URL and the licence URL.

For CC BY, the credit must identify title, creator, source item URL, licence
name and licence URL, and say that the recording was edited. An Openverse
attribution string may be used as a starting point only after checking it
against the original page and the required credit form.

## Download and track the recording

Only download after the original item page has been checked. Use the audio
`url` returned by the API where permitted by the provider, or use the
provider's own download mechanism. Download politely and sequentially; do not
bypass logins, anti-bot controls, paywalls or provider restrictions. If a
provider requires a manual download, give the user the item-page link and ask
them to place the file in the output asset folder.

Map the verified data into the real-sound manifest:

- `title`: item title
- `author`: verified creator/uploader
- `source`: `openverse` plus the underlying provider
- `page_url`: original provider item page (`foreign_landing_url`)
- `download_url`: verified API media URL or provider download URL
- `license`: full verified licence name and version (for example, `CC BY 4.0`)
- `license_url`: canonical licence URL
- `attribution`: the required, ready-to-paste CC BY credit; null for CC0/public domain
- `file`: local output-relative audio file path

Do not place downloaded third-party audio in the DevForge source tree or
commit it. Keep it in the Brag run's output directory, retain the manifest and
audit report, and include generated credits with the delivered video. The
vendored `real-sound/scripts/licences.py` allow-list and `audit.py` are the
final gate; do not relax them to admit other Openverse licence types.

## Earshot checks are separate from rights checks

Use the vendored `earshot/SKILL.md` for `rank`, `find`, `describe`,
`match` and `realness`. Run `realness` on the exact segment that will be
placed in the film. A likely-synthesized segment is not acceptable when the
user requested real recordings; an uncertain segment needs recorded evidence
and a trim-level re-check. This score describes acoustic evidence only. It
does not prove the recording's provenance, ownership or licence.
