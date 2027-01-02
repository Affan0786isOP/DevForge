# `/llms.txt`: evidence, format and checks

## TL;DR

`llms.txt` is a community proposal for giving LLMs a curated map of a site. No
major AI search provider has confirmed consuming it, and **Google says in its own
docs that Google Search ignores it**. Create one only for a system the user cares
about, and never present it as a Google ranking or citation lever.

## Primary-source evidence

| Source | Date | What they said |
|---|---|---|
| **Google AI optimization guide** (docs) | page updated 2026-12-02, quote checked 2027-01-02 | "You don't need to create new machine readable files, AI text files, markup, or Markdown to appear in Google Search (including its generative AI capabilities), as Google Search itself doesn't use them." Creating llms.txt for other systems "will neither harm nor help your site's visibility or rankings in Google Search, **as Google Search ignores them**." |
| **John Mueller** (Google) | 2026 | Called the llms.txt discovery/differentiation use case "a dead end." |
| **John Mueller** (Google), Reddit + Bluesky | 2025 | "No AI system currently uses llms.txt." Compared the file to deprecated meta keywords. |
| **Gary Illyes** (Google), Search Central Live | July 2025 | Google has no plans to support llms.txt. |
| **SE Ranking**, 300k-domain study | November 2025 | Among the 50 most AI-cited domains, **only one** had an `/llms.txt`. |
| **OtterlyAI**, server-log audit | 2025 | **0.1%** of AI-bot traffic targets `/llms.txt` (84 of 62,100 requests). |
| **Anthropic, Stripe, Cloudflare, NVIDIA**, published files | 2024–2025 | All publish `llms.txt`. **None** have stated their crawlers consume third-party `llms.txt` files. |

The Google row was rechecked on 2027-01-02. The other rows are third-party or
reported statements from 2025-2026 that were not rechecked; verify one before
quoting it.

## Where it does matter

`llms.txt` is increasingly consumed by **AI coding agents** (Cursor,
Continue, Cline, Claude Code) when loading per-library documentation.
Mintlify auto-generates `/llms.txt` and `/llms-full.txt` for thousands
of developer-docs sites. For a developer-tooling site, publishing
`llms.txt` is a net win; it helps agents quote the docs accurately.

For a non-developer business site, the value is purely defensive: zero
cost, possible future-optionality if a major AI provider eventually
adopts it.

## Format

Location: `/llms.txt` at the root of the domain.

```
# Title of site
> Brief description

## Main sections
- [Page title](url): Description
- [Another page](url): Description

## Optional: Key facts
- Fact 1
- Fact 2
```

## How to treat `llms.txt`

- Report presence of `/llms.txt` and `/llms-full.txt`, and whether the file is
  well-formed Markdown with an H1, a description and working links to key pages.
- Give it **no** citation-ranking weight.
- If the user asks to generate one, produce a minimal valid example and say:
  "Google Search ignores llms.txt; no major LLM provider has confirmed
  consumption; ship it for the non-Google system that reads it, not for citation."

Lighthouse's Agentic Browsing category does score llms.txt (see `seo-agentic`);
that is a lab check, not a Google Search signal.

## When this guidance changes

Update this file when a major AI search system documents `llms.txt` consumption.
