<!-- Updated: 2027-01-02 (Search Gallery checked; page last updated 2026-10-16) -->
# Schema.org Types: Status & Recommendations (checked January 2027)

**Schema.org Version:** 30.1 (2026-09-16)

## Format Preference
Always use **JSON-LD** (`<script type="application/ld+json">`).
Google's documentation explicitly recommends JSON-LD over Microdata and RDFa.

**AI Search Note:** Do not claim a confirmed schema uplift for AI-generated answers without a cited primary source.

---

## Has a Google Search Rich Result (recommend when eligible)

Mirrors Google's [Structured Data Search Gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery)
(page updated 2026-10-16, checked 2027-01-02).

| Type | Use Case | Key Properties |
|------|----------|----------------|
| Organization | Company info | name, url, logo, contactPoint, sameAs |
| LocalBusiness | Physical businesses | name, address, telephone, openingHoursSpecification, geo, priceRange |
| SoftwareApplication | Desktop/mobile apps | name, operatingSystem, applicationCategory, offers, aggregateRating (conditional) |
| WebApplication | Browser-based SaaS | name, applicationCategory, offers, browserRequirements, featureList |
| Product | Physical/digital products (product snippet & merchant listing) | name, image, description, sku, brand, offers, hasAdultConsideration (adult items), hasCertification |
| Offer | Pricing | price, priceCurrency, availability, url, validFrom |
| MerchantReturnPolicy / OfferShippingDetails | Organization/product merchant policies | applicableCountry, returnPolicyCategory, returnPolicyCountry (recommended), shipping rate/handling/transit |
| LoyaltyProgram | Member pricing / loyalty cards | Added June 2025 |
| Article | Blog posts, news | headline, author, datePublished, dateModified, image, publisher |
| BlogPosting | Blog content | Same as Article + blog-specific context |
| NewsArticle | News content | Same as Article + news-specific context |
| BreadcrumbList | Navigation | itemListElement with position, name, item; desktop only since 2025-01-22 |
| VideoObject | Video content (plus BroadcastEvent, Clip, SeekToAction) | name, description, thumbnailUrl, uploadDate, duration, contentUrl; creator recommended since 2026-09-24; interactionStatistic real counts only |
| ImageObject | Image license metadata | contentUrl, license, acquireLicensePage, creditText, creator, copyrightNotice |
| Event | Events | name, startDate, endDate, location, organizer, offers; general-public physical-location events only (since 2025-06-05) |
| JobPosting | Job listings | title, description, datePosted, hiringOrganization, jobLocation |
| Course (list) | Educational courses | At least 3 courses plus Carousel (`ItemList`) markup |
| Carousel (`ItemList`) | Sequential lists / aggregator carousels (beta) | `Course`, `Movie`, `Recipe`, `Restaurant` (see gallery for supported combinations) |
| Movie | Movie carousel | name, image, dateCreated, director, review/aggregateRating (conditional) |
| Recipe | Recipes | name, image, recipeIngredient, recipeInstructions |
| MathSolver | Math solvers | See Search Gallery documentation for eligibility |
| VacationRental | Vacation rentals | See Search Gallery documentation for eligibility |
| Book actions | `Book` with `ReadAction` / `BorrowAction` | Still supported (June 2025 phase-out banner removed 2025-11-05) |
| EmployerAggregateRating | Employer ratings | Check eligibility and third-party rating rules |
| Paywalled content | Subscription / paywalled articles | `isAccessibleForFree: false`, `hasPart` with `cssSelector` |
| Speakable | Audio/voice playback (beta) | Beta; subject to change |
| DiscussionForumPosting | Forum threads | headline, author, datePublished, text, url |
| ProductGroup | Variant products | name, productGroupID, variesBy, hasVariant |
| ProfilePage | Author/creator profiles | mainEntity (Person), name, url, description, sameAs |
| QAPage | Genuine user Q&A pages (one question; users submit answers) | mainEntity (Question), acceptedAnswer, suggestedAnswer; expanded comment-thread props added 2026-03-24 |
| Education Q&A (Quiz) | Educational quiz / flashcard rich result | Quiz with Question, `eduQuestionType=Flashcard` |

## Valid Schema.org, No Google Search Rich Result

These types are valid structured data for general semantics, **not** Google Search rich results:

| Type | Use Case | Note |
|------|----------|------|
| Service | Service businesses | Valid description; no Google rich result |
| WebSite | Site-level identity | `potentialAction` (`SearchAction`) no longer earns a Sitelinks Search Box (retired 2024-11-21); drop `SearchAction` unless another consumer uses it |
| WebPage | Page-level | Valid description; no Google rich result |
| Person | Author/team | Use inside `ProfilePage` for profile rich result |
| ContactPage | Contact pages | Valid description; no Google rich result |
| SoftwareSourceCode | Code repositories | Valid description; no Google rich result |

## Conditional: check eligibility first

| Type | Use Case | Key Properties |
|------|----------|----------------|
| Review | Individual reviews | reviewRating, author, itemReviewed, reviewBody |
| AggregateRating | Rating summaries | ratingValue, reviewCount, bestRating, worstRating |

Limits from Google's [review snippet documentation](https://developers.google.com/search/docs/appearance/structured-data/review-snippet)
(checked 2027-01-02):

- Reviews that a business controls about itself, on `LocalBusiness` or
  `Organization` markup, are not eligible for star ratings.
- Do not aggregate reviews or ratings from other websites.

---

## No Google rich results: FAQPage

| Type | SERP status | Since |
|------|------------|-------|
| FAQPage | Rich results fully retired: no SERP feature for any site | May 7, 2026 |

> Google retired FAQ rich results entirely on **May 7, 2026**. This **supersedes** the
> Aug 2023 gov/health restriction; even authoritative sites no longer get the rich result.
> FAQ docs carried a notice on **2026-05-08** and were removed on **2026-06-15**.
>
> FAQPage AI-citation benefit is unconfirmed in this pack. Do not claim it lifts
> AI-citation probability or is used for claim verification.
> - **Existing FAQPage**: Flag at Info priority, not Critical. Recommend dropping it unless the site explicitly wants machine-readable FAQ markup for a known non-Google consumer or internal tooling (state the reason).
> - **Adding new FAQPage**: No Google SERP benefit; do not recommend it for Google SERP benefit.
> - **Genuine single-question pages** where users submit answers: use **QAPage** (Google's recommended type), not FAQPage.

---

## Deprecated: Never recommend

Retirement dates and replacements: [deprecated-types-2024-2026.md](../seo-schema/references/deprecated-types-2024-2026.md) is authoritative.

| Type | Status | Since | Notes |
|------|--------|-------|-------|
| HowTo | Rich results fully removed | September 2023 | Google stopped showing how-to rich results |
| SpecialAnnouncement | Deprecated | July 31, 2025 | COVID-era schema, no longer processed |
| CourseInfo | Retired from rich results | See deprecated-types reference | Not merged into Course; Course list is a separate result (three or more courses plus Carousel markup) |
| EstimatedSalary | Retired from rich results | See deprecated-types reference | No longer displayed |
| LearningVideo | Retired from rich results | See deprecated-types reference | Use VideoObject instead |
| ClaimReview | Retired from rich results | See deprecated-types reference | No Search rich result; the doc is still live and the markup is still used by Fact Check Explorer |
| VehicleListing | Retired from rich results | See deprecated-types reference | Vehicle listing structured data discontinued |
| Practice Problem | Retired from rich results | Deprecation notice 2025-11-05 | Tooling support removed starting January 2026; documentation removed 2026-01-06 |
| Dataset | No Google **Search** rich result | Clarified 2025-11-05 | **Not discontinued**: Dataset markup is used only by **Dataset Search** (which still exists and consumes it), not Google Search rich results. Don't tell users it was killed. |

> **Tooling-removal timeline:** for CourseInfo, ClaimReview, EstimatedSalary, LearningVideo, SpecialAnnouncement, and VehicleListing, Search Console rich-result reporting, the Rich Results Test and Search appearance filters dropped them on **2025-09-09**; the Search Console API supported them through **December 2025**. Docs for all but ClaimReview were removed 2025-09-09. Practice Problem followed the January 2026 timeline. Audits should stop telling users to validate these in the Rich Results Test or Search Console.

---

## Recent Additions (2024-2026)

| Type/Feature | Added | Notes |
|-------------|-------|-------|
| Product Certification markup | April 2025 | Energy ratings, safety certifications. Replaced EnergyConsumptionDetails. |
| ProductGroup | 2025 | E-commerce product variants with variesBy, hasVariant properties |
| ProfilePage | 2023-11-27 | Author/creator profile pages with mainEntity Person for E-E-A-T |
| DiscussionForumPosting | 2023-11-27 | For forum/community content |
| Speakable | Beta (checked 2026-09-28) | For voice search optimization; Google still labels it beta and subject to change |
| LoyaltyProgram | June 2025 | Member pricing, loyalty card structured data |
| Organization-level MerchantShippingPolicy markup | 2025-11-12 | Merchant-level shipping policy structured data under Organization; return policies under Organization clarified 2025-07-11. Search Console shipping and returns settings (no Merchant Center needed) predate this |
| ConferenceEvent | 2025-12-08 | Schema.org v29.4 addition (schema.org/docs/releases.html); no Google rich result |
| PerformingArtsEvent | Long-standing schema.org type | Event subtype; no dedicated Google rich result |
| hasAdultConsideration | 2026-05-20 | Product variant / Merchant listing; **required for adult-oriented products**; Google Search supports only `https://schema.org/SexualContentConsideration` |
| Product.category | 2026-07-07 | Accepts `Text`, `CategoryCode`, or arrays mixing both; use Google's taxonomy URL and `codeValue` for Google Product Categories |
| Offer sale duration | 2026-07-07 | Use `validFrom` plus `validThrough` or `priceValidUntil`, in ISO 8601 format |
| QAPage / DiscussionForumPosting comment-thread props | 2026-03-24 | New supported properties for comment-thread structure |
| Education Q&A (Quiz / eduQuestionType=Flashcard) | 2026 | Active rich result; carousel expanded to more languages |
| Review snippet guideline: fake or undisclosed incentivized reviews | 2026-07-24 | New eligibility guideline in the review snippet docs |
| Book actions (ReadAction / BorrowAction on Book) | Still supported | A phase-out banner added 2025-06-12 was removed 2025-11-05 because a Search feature still uses the markup |

## E-commerce Requirements (Updated)

| Requirement | Status | Since |
|-------------|--------|-------|
| `returnPolicyCountry` in MerchantReturnPolicy | **Recommended** (finite or unlimited return windows; destination country for returns, distinct from `applicableCountry`) | March 2025 |
| Required organization-level MerchantReturnPolicy properties | Option A (inline): `applicableCountry` and `returnPolicyCategory` (plus `merchantReturnDays` when `returnPolicyCategory` is `MerchantReturnFiniteReturnWindow`). Option B: `merchantReturnLink`. See [Google merchant return policy documentation](https://developers.google.com/search/docs/appearance/structured-data/return-policy) | Current |
| Product variant structured data | Expanded | 2025, includes apparel, cosmetics, electronics |

> **Note:** Content API for Shopping was sunset on August 18, 2026; since September 1, 2026 its requests progressively fail. Use the Merchant API.

---

## Validation Checklist

For any schema block, verify:

1. ✅ `@context` is `"https://schema.org"` (not http)
2. ✅ `@type` is a valid, non-deprecated type
3. ✅ All required properties are present
4. ✅ Property values match expected data types
5. ✅ No placeholder text (e.g., "[Business Name]")
6. ✅ URLs are absolute, not relative
7. ✅ Dates are in ISO 8601 format
8. ✅ Images have valid URLs

## Testing Tools

- [Google Rich Results Test](https://search.google.com/test/rich-results)
- [Schema.org Validator](https://validator.schema.org/)
