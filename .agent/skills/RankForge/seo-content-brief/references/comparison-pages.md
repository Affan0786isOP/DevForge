# Comparison, Alternatives and Roundup Pages

Use this for "X vs Y", "alternatives to X", "best [category] tools" and feature
comparison briefs. Structured-data rules checked against Google's documentation
on 2027-01-02.

## Page types

| Type | What it contains | Typical query |
|---|---|---|
| X vs Y | Head-to-head comparison, balanced feature analysis, a justified verdict | `[A] vs [B]` |
| Alternatives to X | Several alternatives, each with a short summary, pros, cons and who it suits | `[A] alternatives` |
| Category roundup | Curated list with the ranking criteria stated | `best [category] tools` |
| Comparison table | Feature matrix across several products | `[category] comparison` |

Related intents: `[A] vs [B] for [use case]`, `[A] vs [B] pricing`,
`[A] review`, `is [A] better than [B]`. Quote search volume only from a named
data source.

## Feature matrix

```
| Feature          | Your Product | Competitor A | Competitor B |
|------------------|:------------:|:------------:|:------------:|
| Feature 1        | Yes          | Yes          | No           |
| Feature 2        | Yes          | Partial      | Yes          |
| Pricing (from)   | $X/mo        | $Y/mo        | $Z/mo        |
| Free tier        | Yes          | No           | Yes          |
```

Use words or icons with text labels, never colour or an icon alone.

## Accuracy and fairness

- Every competitor claim is verifiable from a public source; link it.
- Pricing carries "as of [date]". Include hidden costs (setup fees, per-user
  pricing, overage).
- Write "Not publicly available" instead of guessing.
- Test features where possible, otherwise cite documentation.
- Never make false or misleading claims about a competitor.
- Acknowledge competitor strengths, and state clearly which product is yours.
- Review quarterly, or when a competitor ships a major change.

## Layout and trust

- A short comparison summary near the top, with the primary call to action.
- A call to action after the table and with the final recommendation; none
  inside competitor descriptions.
- Testimonials and migration stories that match the comparison criteria.
- "Last updated" date, author with relevant expertise, methodology and
  affiliation disclosure.

## Titles and headings

- `[A] vs [B]: [key difference]`
- `[N] [A] Alternatives ([Free and Paid])`
- `Best [Category] Tools, Compared`

Add a year only when the page was actually re-checked that year. The H1 matches
the title's intent.

## Internal links

Link to your own product pages from comparison sections, between related
comparisons, to feature pages and case studies, and use a breadcrumb such as
Home > Comparisons > [Page].

## Structured data

- **Do not add rating or review markup for third-party products**, and never
  mark up ratings collected from other sites (G2, Capterra, Trustpilot and the
  like). Google: "Don't aggregate reviews or ratings from other websites"
  ([review snippet](https://developers.google.com/search/docs/appearance/structured-data/review-snippet)).
- Google's product rich results support only pages about a single product
  ([product snippet](https://developers.google.com/search/docs/appearance/structured-data/product-snippet)),
  so do not mark a comparison or roundup page up as `Product`.
- `WebPage`, plus `ItemList` for an ordered roundup, may describe the page.
  Expect no rich result: Google's `ItemList` carousel covers only course, movie,
  recipe and restaurant lists
  ([carousel](https://developers.google.com/search/docs/appearance/structured-data/carousel)).

```json
{
  "@context": "https://schema.org",
  "@type": "ItemList",
  "name": "Best [Category] Tools",
  "itemListOrder": "https://schema.org/ItemListOrderDescending",
  "numberOfItems": 1,
  "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "[Product Name]", "url": "[Product URL]"}
  ]
}
```

## Deliverables

- Page brief with sections, feature matrix and the evidence readers need to decide
- Primary and related queries, and gaps against existing comparison pages
- Markup recommendation following the rules above
- Improvements to existing comparison pages and new page opportunities

## When evidence is missing

| Situation | Action |
|---|---|
| A competitor URL is unreachable | Name it, continue with the available data and note the gap |
| Pricing or features unavailable | "Not publicly available" |
| The products serve different markets | Say so, and suggest closer alternatives or a category roundup |
