# Backlink Quality Scoring Methodology

## Toxic Link Indicators (30 Patterns)

These are review prompts from practice, not Google criteria and not proof. One
match is not a reason to act; record what was observed.

### Strong signals (flag for review)
1. Link farm pages: very large lists of unrelated outbound links
2. Link from domain with no indexed pages in Google
3. Link from a newly registered domain that already links out heavily
4. The same exact-match anchor from several unrelated domains
5. Links from doorway pages (thin content, keyword-stuffed)
6. Links from hacked sites (pharma/casino injections)
7. Links from known link networks (check against known PBN lists)
8. Footer/sidebar site-wide links from unrelated domains
9. Links from auto-generated content (spun articles)
10. Links from domains with manual Google penalties

### Likely Spam (manual review)
11. Links from domains that mostly link out and receive little
12. Links in a language the audience does not use, with no evident reason (language alone is not spam)
13. Links from expired/auctioned domains repurposed for link building
14. Links from pages that are mostly unrelated outbound links
15. Links from sites with no real traffic (parked domains)
16. Systematic reciprocal link patterns across many domains
17. Links from Web 2.0 properties with thin content
18. Links from article directories (EzineArticles, ArticleBase)
19. Links from low-quality guest post networks
20. Links from unrelated niches (e.g., pet site linking to SaaS)

### Potentially Problematic (monitor)
21. Links from social bookmarking sites at scale
22. Links from forum profiles (not discussions)
23. Links from press release syndication networks
24. Links from coupon/deal aggregators
25. Links from generic directories (not industry-specific)
26. Links with hidden/invisible anchor text
27. Links from pages with cloaked content
28. Links from sites with thin affiliate content
29. Links from comment sections without editorial context
30. Links from nofollow-only domains (limited SEO value)

## Link Velocity Red Flags

Compare with the site's own history.

| Pattern | Signal | Action |
|---------|--------|--------|
| Sudden jump in new links far above normal | Campaign, news coverage or spam | Inspect the sources before concluding anything |
| Large sudden loss of links | Removed pages, site changes or provider recrawl | Verify a sample, check Search Console for manual actions |
| Long period with no new links | Content may not be attracting links | Review content strategy |
| New links concentrated in one TLD or country unrelated to the market | Possible coordinated or network links | Review those sources |

## Disavow Recommendations

Google ([Disavow links to your site](https://support.google.com/webmasters/answer/2648487),
checked 2027-01-02): it can usually work out which links to trust, so "most sites
will not need to use this tool", and "You should disavow backlinks only if":

1. there is a considerable number of spammy, artificial or low-quality links
   pointing to the site, **and**
2. the links have caused a manual action, or likely will cause one.

Both must hold. A provider's spam score or a share of "toxic" links is not a
trigger. Google also says to try to have the links removed first, and warns that
using the tool incorrectly can harm Search performance. Disavowing needs the
user's explicit approval.

**Disavow file format:**
```
# Links disavowed after manual review
# Date: YYYY-MM-DD
domain:spamsite1.example
domain:linkfarm2.example
```
