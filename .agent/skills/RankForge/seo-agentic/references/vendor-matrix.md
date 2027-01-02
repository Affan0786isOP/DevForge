# Agent vendor matrix (dated, source-graded)

Fast-moving facts live here and nowhere else in this skill. Each row carries a
source grade: **P** = primary (vendor docs, spec, source code), **S** =
secondary only, **C** = conflicting sources. Refreshed **2027-01-02** against
primary pages. A row or cell marked "(2026-09)" was not rechecked then and
keeps its 2026-09-23 evidence. Refresh before quoting any fact older than 60
days (see "Refresh procedure").

## What each agent reads and whether it calls WebMCP

| Vendor / product | Reads | WebMCP | Identity | Grade |
|---|---|---|---|---|
| OpenAI: ChatGPT desktop built-in browser ("site tools") | ARIA / accessibility tree (publisher FAQ, 2026-09) | **Yes, imperative and declarative**, top-level and iframe documents (same-origin and cross-origin), can be turned off in Settings; runs only in the desktop built-in browser | ChatGPT-User; Web Bot Auth signing (2026-09) | P |
| OpenAI: cloud browser (ChatGPT Work), Codex outside the desktop browser | as above | no: site tools run only in the desktop app browser | Web Bot Auth (2026-09) | S |
| Google: Gemini in Chrome, Chrome auto browse | page elements and screen positions | no public evidence of consumption; Google co-edits the spec | Google-Agent (user-triggered, generally ignores robots.txt); experimenting with Web Bot Auth as `https://agent.bot.goog` | P (identity), S (reading) |
| Microsoft: Edge, Copilot Mode (2026-09) | not documented | Edge supports WebMCP for testing; no evidence Copilot consumes tools | not researched | P (Edge), S (Copilot) |
| Anthropic: Claude in Chrome (Claude Code, Cowork, Desktop), computer use | page text, DOM, console and network, screenshots | none (public issue reports discovery missing) | ClaudeBot, Claude-SearchBot, Claude-User; all honour robots.txt; IPs at claude.com/crawling/bots.json | P (bots), S (reading) |
| Perplexity: Comet | accessibility tree and screenshots | no public signal | PerplexityBot honours robots.txt; Perplexity-User generally does not | P (bots), S (reading) |
| Brave: Leo (2026-09) | not documented | experimental, Nightly behind `brave://flags/#enable-webmcp-testing` | not verified | S |
| Opera Neon, Dia, Sigma, Fellou (2026-09) | not documented | no public signal | not verified | S |
| Apple: Safari / WebKit | n/a | **opposes** (position label rechecked; the reasoning quoted elsewhere is secondary) | n/a | P (label), S (quotes) |
| Mozilla: Firefox (2026-09) | n/a | neutral; not implementing | n/a | P |

Two gaps to state plainly in reports: no primary source shows any consumer
agent sending `Accept: text/markdown`, and robots.txt behaviour for Dia,
Opera and Comet agent actions is unverified.

## Product status notes

| Item | Status | Grade |
|---|---|---|
| ChatGPT Atlas browser (2026-09) | reported stopped 2026-08-09; ChatGPT agent removed early Aug 2026 | S |
| ChatGPT Instant Checkout (2026-09) | reported moved to Apps in 2026-03 | S |
| Project Mariner (2026-09) | reported shut down 2026-05-04 | S |
| Chrome WebMCP | Origin trial from M149 (originally to M156; extensions to M162 and M166 filed). Chrome Status lists shipping at desktop M162 as "Proposed". Chrome stable was 160 on 2027-01-02, so it has not shipped | P (chromestatus API) |
| WebMCP spec | Community Group draft; last `index.bs` commit 2026-12-29 | P |
| Lighthouse | 13.9.1 (npm release 2026-12-19; package source read 2027-01-02). The version PSI serves is not verified: read `lighthouseVersion` | P (npm), unverified (PSI) |
| Web Bot Auth | `draft-ietf-webbotauth-httpsig-protocol-01` (2026-10-29), working-group Internet-Draft | P |
| AI training preference signal | Google says it intends to support `user-agent: __usage_ai-training` in early 2027 ([common crawlers](https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers)). Anthropic says that since 2026-10-30 it recognises a "no AI training" signal based on the IETF AIPREF draft, with rules naming ClaudeBot taking priority ([crawler article](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler)). `draft-ietf-aipref-vocab-09` is still a draft | P |
| Content-Signal | Cloudflare CC0 policy; IETF individual draft expired 2026-04-04; we found no Google statement about `Content-Signal` itself | P/S |
| MCP Server Card | SEP-2127 merged 2026-10-06 | P |

## Evidence of impact (flag vendor numbers)

- Cloudflare's token-reduction figures for Markdown are vendor-sourced.
- "Token efficiency" percentages for WebMCP come from marketing posts with no
  traceable benchmark. Do not cite them.
- Agent benchmarks such as WebArena measure models, not site quality.
- No controlled public study links accessibility-tree quality or WebMCP to
  agent task success. Treat such claims as hypotheses.

## Contested or unverified (do not quote without rechecking)

- Exact WebKit and Mozilla position dates and the WebKit quotes (secondary
  trackers, one written by an automated agent). Check the GitHub timeline.
- A WebKit suggestion of a new working group or TPAC workshop (vendor tracker
  paraphrase only).
- Anthropic and Perplexity Web Bot Auth signing (secondary only).
- Cloudflare verification of the dictionary-form `Signature-Agent` (reported
  mismatch, not tested).
- Whether Content-Signal is scoped per robots.txt group (no normative text).
- ChatGPT site-tools model requirements (vendor pages disagreed).

## Refresh procedure

1. PSI: obtain an authorized or supplied agentic-browsing report for a representative site. If
   `lighthouse_version` changed, diff the category `auditRefs` against
   `references/lighthouse-agentic-category.md`.
2. Lighthouse source: `npm view lighthouse version`, then read
   `core/config/default-config.js` and `core/audits/agentic/` for the new tag.
3. WebMCP: the spec's last commit (webmachinelearning/webmcp), chromestatus
   feature 5117755740913664, learn.chatgpt.com/docs/webmcp.
4. Bots: developers.openai.com/api/docs/bots, support.claude.com crawler
   article, docs.perplexity.ai/docs/resources/perplexity-crawlers, Google's
   common crawlers and user-triggered fetchers pages.
5. Drafts: datatracker.ietf.org for webbotauth and aipref.
6. Update the dates here, and in the other dated reference files you rechecked,
   in the same change.
