# Awwwards-Tier Landing Page Sections

> Everything below the hero: not hero sections (use `hero.md`) or animations and micro-interactions (route through the AnimForge composite at `.agent/skills/AnimForge/SKILL.md`).

> **Pairing rule:** When building a full landing page, run `hero.md` for the hero, then this skill for every section below it. If motion is requested, let AnimForge select the appropriate specialist and layer its guidance on top.

---

## The Pipeline

Page read (goal, audience, objections), section sequence (pick and order), build section by section (type, layout, content, transitions), then a full-page composition diff (rhythm, conversion flow, generic patterns). Check each phase's quality gate before the next.

---

## Phase 1: Page Read

Before choosing sections, understand the PAGE as a whole. A landing page is a persuasion sequence, not a stack of unrelated blocks.

### → Extract these page signals

| Signal | What to determine |
|---|---|
| **Conversion goal** | What does this page want the visitor to DO? (Sign up, book a call, buy, download, explore portfolio) |
| **Visitor sophistication** | Technical buyers who need specs? Consumers who need emotion? Investors who need traction? |
| **Objection sequence** | What stops the visitor from converting? (Trust, price, complexity, "is this legit?", "will this work for me?") |
| **Content density** | Does the product/service have 3 features or 30? Simple value prop or complex platform? |
| **Visual assets available** | Product screenshots, case study images, team photos, client logos, video? Or text-only? |
| **Hero handoff** | What did the hero establish? (mood, palette, typography, focal element) - sections must continue this, not restart |

### → Output a Page Read before selecting sections

> *"Page Read: SaaS landing for technical PMs. Conversion goal: start free trial. Objection sequence: (1) 'what does it actually do?' → feature showcase needed, (2) 'who else uses this?' → social proof needed, (3) 'what does it cost?' → pricing needed, (4) 'is the team legit?' → brief about section. Hero established: dark mode, Geist typography, muted indigo accent, cinematic center architecture. Sections must continue this palette and type system."*

### ✓ Quality Gate: Page Read

Before moving to Phase 2, confirm:
- You know the conversion goal
- You have identified the top 3 visitor objections in order
- You understand what the hero already established (palette, typography, mood)
- You will NOT reset the design language below the fold

---

## Phase 2: Section Sequence

Select and ORDER sections. The sequence matters more than individual section quality - a page is a narrative, not a parts bin.

### → The Persuasion Sequence Framework

Use this as a default narrative order for the sections the page actually needs. Not every page needs every section; retain the relative order of selected sections when that sequence matches the visitor's decisions:

```
HERO (handled by `hero.md`)
  ↓
1. WHAT - Feature/Value showcase (answer "what does this do?")
  ↓
2. PROOF - Social proof, logos, testimonials (answer "who else trusts this?")
  ↓
3. HOW - Process/How-it-works (answer "how does it actually work?")
  ↓
4. RESULTS - Case studies, stats, metrics (answer "what results does it get?")
  ↓
5. PRICING - Tiers, plans, comparison (answer "what does it cost?")
  ↓
6. OBJECTION KILLER - FAQ, comparison vs alternatives (answer remaining doubts)
  ↓
7. FINAL CTA - Conversion banner (last push before they leave)
  ↓
8. FOOTER - Navigation, legal, social links
```

### → Section selection rules

| Page type | Core content to consider | Add when useful |
|---|---|---|
| **SaaS landing** | Feature + CTA + Footer | + verified Proof, Pricing, How-it-works or sourced Stats as relevant |
| **Agency/studio** | Feature (portfolio) + Proof + Process + CTA + Footer | + Case studies + Pricing |
| **Personal portfolio** | Work showcase + About + CTA + Footer | + Testimonials + Process |
| **Product launch** | Feature + Proof + CTA + Footer | + Stats + Pricing |
| **Event/conference** | Speakers + Schedule + CTA + Footer | + Proof + FAQ |

### → Visual Rhythm Rules

Use these as **diagnostic prompts, not mandatory quotas**. The content, evidence, brand and page length determine the rhythm. Avoid accidental repetition, but retain repetition when it communicates grouping, continuity or comparison.

| Consider | Design question |
|---|---|
| **Layout direction** | Would an alternate, centered or full-width composition improve hierarchy, or would repeating the pattern make related content easier to compare? |
| **Background tone** | Does a tonal change clarify a new chapter or improve contrast? Continuous surfaces are valid when sections belong together. |
| **Visual break** | Would a full-bleed image, a meaningful statistic or a horizontal sequence improve pacing? It is optional, especially on short or information-dense pages. |
| **Typography scale** | Does scale variation communicate hierarchy? Repeating a heading role is valid when the sections have equal importance. |
| **Grid repetition** | Does a repeated grid create monotony, or is it the clearest way to compare related items? Change it only when the content benefits. |

### ✓ Quality Gate: Sequence

Before moving to Phase 3, confirm:
- The selected sections follow a persuasive order that fits the visitor's actual questions
- Repeated adjacent layouts are intentional and aid continuity or comparison rather than appearing accidental
- Background continuity or contrast supports section meaning; alternation is not a quota
- A visual break is included only when it improves pacing or comprehension
- The section count matches the content density; do not add sections to satisfy a template

---

## Phase 3: Build - Section Architectures

Each section type below has named architectures. Pick ONE architecture per section. Do not blend.

---

### SECTION TYPE: Feature / Value Showcase

Shows WHAT the product/service does. This is the first section below the hero - it must answer the visitor's #1 question immediately.

---

#### Feature Architecture A: The Bento Grid

Use this only when the content has genuinely different levels of importance or different media types that benefit from an asymmetric grid. It is one available architecture, not the default feature layout; choose a simpler list, comparison, narrative or product demonstration when that communicates better.

*Use when: the product has several features with genuinely different importance or content types that benefit from an asymmetric grid. It is one option, not a default layout.*

An asymmetric grid where the primary feature gets 2x the space. NOT a uniform grid - one cell dominates, others support.

Layout intent:

- A section heading, then an asymmetric grid.
- One primary cell, about twice the area of the others, mostly the real product visual with a heading and a line or two.
- Smaller cells carry one feature each. Vary the content (visual, figure, quote) instead of repeating icon plus text.

```css
/* BLUEPRINT: Bento grid
   WHY: auto-rows with minmax prevents cells from collapsing.
   The primary cell uses col-span-2 to dominate without explicit px widths.
   gap-4 is tight enough to feel connected, loose enough to breathe. */
.bento-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-auto-rows: minmax(200px, auto);
  gap: 1rem;
}
.bento-primary {
  grid-column: span 2;
  grid-row: span 2;
}

/* Mobile: stack to single column */
@media (max-width: 768px) {
  .bento-grid {
    grid-template-columns: 1fr;
  }
  .bento-primary {
    grid-column: span 1;
    grid-row: span 1;
  }
}
```

⚠ **Drift Warning:** Bento grids fail when all cells are the same size with the same padding and the same icon-heading-text pattern. ONE cell must dominate. Vary cell heights. Use different content types (visual in one, stat in another, testimonial quote in a third).

---

#### Feature Architecture B: The Stacked Showcase

*Best for: products with 2-3 major features that each deserve dedicated space*

Each feature gets its own full-width row with alternating layout direction. Left-right, right-left, left-right. Each row is a mini-split with a large visual on one side and text on the other.

Layout intent:

- One row per feature: text beside a large visual.
- Swap the visual's side on alternate rows at wide widths; keep the text first in the DOM.
- Leave clearly more space between rows than inside a row.

⚠ **Drift Warning:** The alternation MUST be visual, not just CSS order. On desktop, the image physically sits on the opposite side. Use `lg:order-1` / `lg:order-2` to control visual placement independent of DOM order (DOM order should be text-first for accessibility).

---

#### Feature Architecture C: The Single Spotlight

*Best for: one hero feature that defines the product, or a product demo/video section*

One massive visual (product screenshot, video embed, interactive demo) centered with minimal text above. The visual IS the section.

Layout intent:

- A short heading and one supporting sentence.
- One large visual (screenshot, video or working demo) as the focus.
- Detail callouts only when they point at something real in the visual.

---

### SECTION TYPE: Social Proof

Answers "who else trusts this?" - the single most powerful conversion element after the hero.

---

#### Proof Architecture A: The Logo Strip

*Best for: B2B SaaS with recognizable client logos*

A single horizontal row of verified client logos, muted to grayscale, on a slightly different background tone. A large “Trusted by” heading is usually unnecessary; use a label only when it adds context.

Layout intent:

- One quiet row of verified logos that wraps on narrow screens.
- A label only when it adds context.

```css
/* BLUEPRINT: Logo strip
   WHY: Grayscale + low opacity prevents logos from competing with the page's own brand colors. Fine-pointer hover raises opacity only; it does not reveal full-color logos. The strip sits in a band (border-y) to visually separate it without heavy background changes. */
.logo-strip img {
  height: 2rem;
  filter: grayscale(100%);
  opacity: 0.4;
  }
@media (hover: hover) and (pointer: fine) {
  .logo-strip img:hover {
    opacity: 0.8;
  }
}
```

---

#### Proof Architecture B: The Testimonial Cascade

*Best for: service businesses, agencies, consumer products - where human voice sells*

Use 2-3 large testimonial cards in an asymmetric layout only when verified testimonials exist and one quote has a clear reason to lead (relevance, specificity or evidence). If the quotes are equally important, choose a balanced layout instead. Use the real name, title and approved portrait only when supplied or verifiable; never fabricate a person, quote, customer relationship or endorsement. For prototypes, label illustrative examples as sample content.

Layout intent:

- A heading, then one dominant quote beside two supporting quotes.
- Each quote carries its verified author and role; a portrait only when approved.
- One column on narrow screens, dominant quote first.

⚠ **Drift Warning:** This cascade is intentionally asymmetric: one quote must be visually dominant. If no quote deserves that emphasis, do not force a cascade—use a balanced layout for parallel testimonials. Avoid identical centered cards when they obscure meaningful differences; do not invent differences just to vary sizes.

---

#### Proof Architecture C: The Metric Bar

*Best for: products with impressive numbers - users, revenue processed, uptime, speed*

3-4 large numbers in a horizontal strip, each with a tiny label below. Numbers are the largest text on the page outside the hero heading. Let the numbers breathe.

Layout intent:

- Three or four figures in a row, two per row on narrow screens.
- Each figure has a label saying what it counts, and over what period when that matters.

```css
/* BLUEPRINT: Metric counter
   WHY: Tabular figures keep changing values aligned; only use a count-up animation when it communicates a meaningful update, and route its implementation through AnimForge.
   The numbers should feel monumental - they are social proof encoded 
   as typography. */
.metric-number {
  font-variant-numeric: tabular-nums;
  font-size: clamp(2rem, 1.25rem + 2vw, 4rem);
  font-weight: 600;
  letter-spacing: -0.02em;
}
```

---

### SECTION TYPE: Process / How It Works

Answers "how does this actually work?" - reduces perceived complexity.

---

#### Process Architecture A: The Numbered Steps

*Best for: 3-5 step processes, onboarding flows, service delivery timelines*

Vertically stacked steps with large step numbers, connected by a subtle vertical line. Each step has a heading and 1-2 line description. Optionally, a visual on the side that changes per step.

Layout intent:

- A heading and one line of context.
- An ordered list (`<ol>`) of steps, each with a visible number, a heading and one or two lines.
- A connecting line is optional.

---

#### Process Architecture B: The Horizontal Flow

*Best for: simple 3-step processes, visual learners, SaaS onboarding*

3 steps laid out horizontally with connecting arrows or lines between them. Each step has an icon or small visual, a heading, and a short description.

Layout intent:

- A heading, then three steps side by side in reading order, stacked on narrow screens.
- Connectors only where they help, hidden when stacked.

⚠ **Drift Warning:** This is the highest-risk architecture for AI slop - three identical boxes with icons is the default bad output. Save it ONLY for genuinely simple 3-step flows. If you have more than 3 steps, or complex steps, use Architecture A instead.

---

### SECTION TYPE: Case Studies / Results

Answers "what results does this actually get?" - proof with depth.

---

#### Case Study Architecture A: The Card Gallery

*Best for: agencies, studios, portfolios with visual work*

Large image cards in a 2-column asymmetric grid. One card is taller, creating visual tension. Each card shows a project image with the client name and a one-line result overlaid or below.

Layout intent:

- A heading, then project images in two columns with varied aspect ratios.
- Client name and a one-line verified result below or overlaid; overlaid text needs a scrim that keeps it readable.

---

#### Case Study Architecture B: The Single Deep Dive

*Best for: one flagship case study that tells a story*

Full-width section dedicated to a single client story. Large hero image for the case study, followed by a 2-column layout with the challenge on one side and the results (with metrics) on the other.

Layout intent:

- One wide image from the project.
- Challenge and results side by side, stacked on narrow screens, each under a plain heading.
- Two or three verified figures with labels, then a short summary.

---

### SECTION TYPE: Pricing

Answers "what does it cost?" - must feel transparent, not overwhelming.

---

#### Pricing Architecture A: The Clean Tiers

*Best for: SaaS with 2-3 plans*

2-3 pricing cards side by side. If one plan is genuinely recommended, distinguish it with a restrained treatment (different surface, border or "Popular" label). Keep tiers aligned to support comparison; do not force unequal heights when the content is parallel.

Layout intent:

- A heading, an optional billing-period control, then two or three plans aligned for comparison.
- Each plan gives name, audience, price with period, features and one action, in the same order.
- Mark a plan as recommended only when that is true and approved, with text as well as a surface change.

⚠ **Drift Warning:** Pricing cards with 15+ features listed in tiny text are unreadable. Max 6-8 features per card. Lead with the differentiating features, not the ones shared across all plans.

---

#### Pricing Architecture B: The Comparison Table

*Best for: complex products with many differentiating features*

A full comparison matrix below simplified plan cards. The cards show price + CTA only. The table below shows detailed feature comparisons with checkmarks.

Layout intent:

- Brief plan summaries (name, price, action), then one comparison table.
- A real `<table>` with plan column headers and feature row headers, grouped by category; values never shown by colour or icon alone.

---

### SECTION TYPE: FAQ

Kills remaining objections. The last defense before the final CTA.

---

#### FAQ Architecture A: The Accordion

*Best for: 5-8 common questions*

Single-column accordion. Questions are left-aligned; answers expand in the document flow when opened. The chevron or plus icon clearly communicates the open/closed state. Animation is optional and, when requested, is implemented through AnimForge.

Use native `<details>`/`<summary>`. It gives keyboard operation, the expanded state and hidden closed content without script.

```html
<details>
  <summary>Question text</summary>
  <p>Answer text.</p>
</details>
```

If a custom accordion is required, use a `button` with `aria-expanded` and `aria-controls`, and give the closed panel `hidden`, `inert` or `visibility: hidden` so its links leave the tab order and the accessibility tree. Collapsing height with `overflow: hidden` alone does not do that. Animation is optional and routes through AnimForge.

---

### SECTION TYPE: Final CTA Banner

The last conversion prompt. Use it when it helps visitors take the page's intended next step; do not force a CTA section when the page has a different goal.

---

#### CTA Architecture A: The Full-Width Banner

*Best for: pages where a distinct final conversion moment is useful*

A full-width band with a contrasting background (if the page is dark, consider a slightly lighter dark or a subtle gradient). Large heading, short subtext, single prominent CTA button.

Layout intent:

- One heading, one supporting line and one primary action, set apart from the section above by tone or space.

⚠ **Drift Warning:** Avoid bundling unrelated buttons, forms, social links and long copy into one banner. Lead with one clear heading and primary action; add a secondary action only when it serves a distinct, useful next step.

---

#### CTA Architecture B: The Split CTA

*Best for: pages where you want to show a visual alongside the final push*

Two-column split: compelling visual (product shot, illustration, or abstract) on one side, heading + CTA on the other. The visual reinforces the value prop one last time.

Layout intent:

- A product visual beside the heading, one line and the primary action.
- Stacked on narrow screens, with the text first in the DOM.

---

### SECTION TYPE: Footer

Not an afterthought. The footer is the last thing a visitor sees if they scroll to the bottom without converting.

---

#### Footer Architecture A: The Minimal Strip

*Best for: landing pages, product launches - pages with a single conversion goal*

A single row: logo on the left, essential links in the center, social icons on the right. No multi-column mega-footer.

Layout intent:

- One row that stacks on narrow screens: logo, essential links, social links with accessible names, then legal text.

---

#### Footer Architecture B: The Structured Footer

*Best for: multi-page sites, SaaS products, agencies - where navigation matters*

Multi-column grid with link categories. Logo + tagline on the far left, 3-4 link columns, newsletter signup on the far right.

Layout intent:

- A brand column and grouped link columns with headings.
- A newsletter form only when there is a real newsletter, with a labelled email field.
- A bottom row with copyright and legal links.

---

### SECTION TYPE: Visual Break

Prevents "wall of same" - a breathing moment in the page.

---

#### Break Architecture A: The Full-Bleed Image

A single full-width atmospheric image with no text overlay. Serves as a palette cleanser between content-heavy sections.

Layout intent:

- One full-width image, tall enough to read as a pause but less than a screen.
- Give it alt text, or mark it decorative.
- Avoid `100vw` full-bleed tricks; they cause horizontal scroll where scrollbars take space.

---

#### Break Architecture B: The Giant Stat

One massive number or statement centered in a generous vertical space. Nothing else.

Layout intent:

- One verified figure or statement with a short label and space around it.

---

#### Break Architecture C: The Horizontal Marquee

Use a continuously scrolling strip only when movement communicates a live or time-based sequence, or when the content genuinely benefits from ticker behavior. Do not use it as decorative filler or for ordinary static logos and tags; a static strip is the better default. The structure below is static only. If a continuous loop is justified, route implementation, pause behavior and reduced-motion handling through AnimForge.

Layout intent:

- A single static row in natural reading order. AnimForge supplies any approved loop.

```css
/* Static ticker presentation only. If continuous movement is justified,
   AnimForge owns the loop, pause behavior and reduced-motion fallback. */
.marquee-track {
  display: flex;
  gap: 2rem;
  width: max-content;
}
```

---

### ✓ Quality Gate: Build

Before moving to Phase 4, confirm for EACH section:
- The chosen architecture serves the section's purpose; adapt a blueprint rather than follow it when that improves comprehension.
- Content is specific and truthful. Use verified copy or clearly labelled sample placeholders; never invent proof, customer identities, outcomes or metrics.
- Heading scale and background treatment create useful hierarchy and rhythm; repetition is valid when it supports continuity.

- The section feels specific to this product, audience and page rather than imitating an awards-site style.

---

## Phase 4: Page Composition Diff

After all sections are built, audit the FULL PAGE as a composition. This catches problems that only appear when sections are stacked together.

### Visual Rhythm Diff

| Check | PASS/FAIL |
|---|---|
| Layout direction varies when it improves hierarchy; repetition is allowed for coherent related content | |
| Adjacent background treatments create intentional continuity or contrast; identical tones are allowed when appropriate | |
| A visual break exists when it improves pacing; it is not mandatory on short or information-dense pages | |
| Heading scale varies when useful for hierarchy; intentional repetition is valid | |
| Repeated grid structures are reviewed for monotony; separation is optional when the content forms a coherent sequence | |

### Content Quality Diff

| Check | PASS/FAIL |
|---|---|
| No unlabelled placeholder text; clearly labelled sample content is acceptable in prototypes | |
| No AI cliches ("Elevate", "Seamless", "Unleash", "Next-Gen", "Revolutionize") | |
| Feature descriptions are specific, not generic ("Process 10k API calls/sec" not "Lightning fast performance") | |
| Testimonial quotes sound human, not corporate | |
| Stats use sourced, accurate numbers; omit unsupported metrics or label prototype data clearly as illustrative | |

### Conversion Flow Diff

| Check | PASS/FAIL |
|---|---|
| Persuasion sequence order is maintained (WHAT → PROOF → HOW → RESULTS → PRICE → OBJECTIONS → CTA) | |
| CTA placement is reviewed for unnecessary repetition; a CTA recurs only where it supports a visitor decision, not to satisfy a fixed quota | |
| Where the page has a next step, a final prompt for it exists outside the footer | |
| The distance between CTA opportunities is reviewed for friction; section count is a prompt, not a hard limit | |

### Anti-Slop Diff

| Check | PASS/FAIL |
|---|---|
| Repeated icon + heading + paragraph columns are reviewed for monotony; keep them when they are the clearest way to compare genuinely parallel content | |
| No generic stock photography; use product screenshots, approved/licensed imagery, purposeful illustrations, clearly labelled placeholders or no image | |
| Purple/blue gradients are grounded in the subject or approved brand rather than inherited as a generic default | |
| Decorative mesh blobs have a clear subject-specific role and are not filler; an approved brand treatment may remain | |
| No cards nested inside cards; inner grouping uses spacing, dividers or a tone change | |
| No section overloads the visitor with competing actions; the appropriate number depends on the section's purpose | |
| Repeated feature-card structure is intentional; consistent dimensions are valid when they improve comparison | |

### Mobile Composition Diff

| Check | PASS/FAIL |
|---|---|
| Multi-column layouts collapse when their content no longer has sufficient room; 768px is a starting breakpoint, not a universal threshold | |
| Section spacing is adjusted for mobile density and hierarchy rather than scaled by a fixed ratio | |
| No horizontal overflow on any section | |
| Images scale or hide appropriately | |
| Interactive targets meet the shared target guidance in [hero.md](hero.md) | |

---

## Section Transition Patterns

How sections connect to each other is as important as the sections themselves. Review repeated padding for accidental monotony, but keep a consistent rhythm when it communicates continuity or grouping.

### → Background Transitions

| Pattern | When to use |
|---|---|
| **Subtle tone shift** | Use when a tonal change clarifies a new section; continuous backgrounds are equally valid |
| **Border separator** | A hairline divider between sections. Clean, editorial |
| **Gradient bleed** | Section A's background gradient bleeds into Section B's top edge. Creates flow |
| **Hard contrast** | Dark section → light section or vice versa. Use only when the change of register benefits from it; there is no page-wide quota |

### → Spacing Rhythm

Take one section-spacing step from the project's scale. Content-heavy sections get that step or more; proof strips and visual breaks get less. Keep it equal where sections belong together.

---

## The Core Principles (Sections)

These apply to every section regardless of architecture:

> **Sections are not islands.** Every section must feel like it belongs to the same page as the hero. Same palette, same type system, same visual language. A section that could be dropped into any random landing page is a generic section.

> **Show, don't tell.** Product screenshots beat feature lists. Real metrics beat adjectives. Client logos beat "trusted by thousands." Visual evidence converts harder than written claims.

> **Review the rhythm.** A page where every section is `py-32, centered heading, 3-column grid, repeat` may read as a wall. Test changes in density, layout direction, background tone or content type, but retain repetition when it supports a coherent sequence or comparison.

> **Question repeated card grids.** If a 3-equal-card grid appears for the third time, pause and check whether the content benefits from comparison or whether another architecture would clarify the hierarchy. Keep the grid when it remains the clearest fit.

> **One section, one job.** Each section answers ONE visitor question. If a section is trying to showcase features AND display testimonials AND show pricing, split it into separate sections.
