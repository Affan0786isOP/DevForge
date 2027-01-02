# Free Backlink Data Sources

Reference for the seo-backlinks skill. Loaded on demand when analyzing backlinks
with free sources.

## Source Comparison

| Source | Auth | Any Domain? | What it can show |
|--------|------|-------------|------------------|
| **Search Console Links report** | Verified property | Verified sites only | Google's sample of linking sites, pages and anchor text |
| **Bing Webmaster** | API key (free) | Verified sites only | Bing's view of inbound links and anchors |
| **Common Crawl** | None (public) | Yes | Domain-level graph only |
| **Manual link check** | None | Yes | Whether one known link exists now |
| **DataForSEO** (paid) | API key | Yes | Commercial index with spam and rank estimates |

No source sees every link, and no published figure says what share each one
sees. Do not quote a coverage percentage.

## Confidence

Label each value instead of weighting it: **high** for a direct page check,
**medium** for a Search Console, Bing or commercial-provider record (a sample
from that provider's index), **low** for Common Crawl presence or rank.

**When only Common Crawl is available, do not produce a health score or verdict.**
It carries none of the referring-domain quality, anchor or toxicity data such a
summary would claim to reflect, so a weak-looking result would really mean "no
data." Report `Not Assessed`, surface the rank or presence data as
low-confidence findings, and note "limited to domain-level metrics". The same
applies to any finding written with `source: not-assessed`.

Review every finding against the eligibility rules in [Backlinks](../seo-backlinks/SKILL.md).

## Source Details

### Bing Webmaster Tools (Tier 1)
- **Endpoint:** `https://ssl.bing.com/webmaster/api.svc/json/`
- **Cost:** free for verified sites; check Bing's current API limits
- **Signup:** https://www.bing.com/webmasters (Microsoft account)
- **Comparison:** Backlink-domain gaps between two registered properties that
  are accessible to the same API account
- **Data:** Inbound-link source URL, target URL, anchor text, sampled link
  counts, and referring-domain comparison totals


- **Blind spots:** Only Bing-indexed pages, verified sites only, no authority
  metrics, no spam scoring

### Common Crawl Web Graph (when available)
- **Data source:** `s3://commoncrawl/projects/hyperlinkgraph/`
- **Releases:** Record the graph release and crawl months when using an available graph export.
- **No auth needed:** Public data, free to download
- **Data:** Domain-level graph in-degree, PageRank and harmonic centrality


- **Blind spots:** No anchor text, no page-level data, freshness limited to the release's crawl months,
  domain-level only (e.g., "nytimes.com links to example.com" but not which page)

### Manual link check
- Review known public link pages under the [URL evidence policy](operating-rules.md#url-evidence).
- **Data:** Whether the link is present, its anchor text and `rel` attributes
- **Input:** a list of source URLs
- **Polite fetching:** leave about a second between requests to the same domain
- **Best for:** Checking whether known backlinks still exist

## When to Recommend DataForSEO Upgrade

Suggest a paid DataForSEO connection when:
- User needs **toxic link detection** with spam scoring (free sources have none)
- User needs **competitor gap analysis** at scale or against an unregistered
  domain (Bing comparison is limited to properties accessible to the account)
- User needs **link velocity trends** (new/lost links over time)
- User needs **fresher data** than the free sources provide
- User manages **multiple client sites**

## Biases in Free Data

1. **Popularity bias:** popular sites are crawled more, so niche links are underrepresented
2. **Truncation:** exports and reports are capped or sampled, hiding the long tail
3. **Own-site restriction:** Search Console and Bing Webmaster only cover verified properties
4. **Missing quality metrics:** raw Common Crawl data has no spam or toxicity view
5. **Freshness lag:** a graph release or export describes the past
