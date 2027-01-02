# Persona-Based Review Methodology

Review the target page from the perspective of each persona grounded in
**observed** SERP signals (from a real SERP source) or user-supplied audience
research. Do not assign uncalibrated numeric totals or invent personas when only
WebSearch is available.

---

## Persona Derivation

Derive 4-7 personas from SERP intent signals. Do not invent personas without
evidence -- every persona must trace back to a signal cluster.

### Sources for Persona Derivation

| Source | What It Reveals | Example Persona |
|--------|----------------|-----------------|
| PAA question cluster | Knowledge gaps by audience | Beginner, Technical Evaluator |
| Ad copy segments | Commercial audience targets | Budget Buyer, Enterprise Buyer |
| Related search themes | Journey stage groups | Researcher, Comparison Shopper |
| SERP result types | Content consumption preferences | Visual Learner, Data-Driven Analyst |
| Featured snippet format | Expected answer style | Quick-Answer Seeker |

### Persona Card Format

For each persona, document:

```
**[Persona Name]** -- [one-line description]
- Role: [job title or situation]
- Goal: [what they want to accomplish]
- Emotional state: [from user-story-framework.md]
- Journey stage: Awareness | Consideration | Decision
- Key questions: [2-3 questions this persona needs answered]
- SERP evidence: [specific signals that generated this persona]
```

---

## 4-Dimension Qualitative Rubric

Assess each persona across 4 dimensions using **Strong / Partial / Gap / Not observed**
with specific page evidence (no arbitrary 0-25 point sums or 0-100 totals):

### Dimension 1: Relevance
Does the page address this persona's specific need?
- **Strong:** directly addresses the persona's primary goal with specific content
- **Partial:** covers the topic but lacks persona-specific depth or framing
- **Gap:** tangentially relevant, serves a different audience, or omits the need

**Signals:** keyword alignment with persona goal, persona-relevant sections, coverage of persona-specific use cases.

### Dimension 2: Clarity
Can this persona find their answer quickly without hunting?
- **Strong:** answer is easy to find above the fold or in the first scroll
- **Partial:** answer is present but buried or requires scanning multiple sections
- **Gap:** answer is unclear or missing

**Signals:** heading clarity, scannable lists/tables, jump links, hierarchy matching persona priority.

### Dimension 3: Trust
Does the page provide verified trust signals relevant to this persona?
- **Strong:** multiple verified, persona-relevant trust signals
- **Partial:** only generic trust signals, missing concerns this persona cares about
- **Gap:** minimal or absent trust signals

**Signals:** verified client proof (with permission), real credentials/certifications, security evidence, relevant case studies, author expertise.

### Dimension 4: Action
Is there a clear, journey-stage-appropriate next step?
- **Strong:** clear, low-friction CTA matching the persona's readiness
- **Partial:** CTA exists but is generic or less prominent
- **Gap:** no clear next step or wrong stage CTA

**Signals:** stage fit (awareness vs decision), friction level, placement relative to relevant content.

---

## Prioritization

Sort improvement recommendations by:

1. **Personas with the clearest `Gap` ratings** tied to primary observed intent
2. **Dimensions showing `Gap` across multiple personas** (systemic issue)
3. **Page-type mismatches** (fix mismatch before tuning copy)

### Output Format

```
## Persona Review for [URL]

| Persona | Relevance | Clarity | Trust | Action | Top Evidence |
|---------|-----------|---------|-------|--------|--------------|
| [Name] | Strong/Partial/Gap | Strong/Partial/Gap | Strong/Partial/Gap | Strong/Partial/Gap | [specific finding] |

### Weakest Persona: [Name]
**Top issue:** [specific problem]
**Recommended fix:** [concrete action with page-level detail]

### Systemic Issues
- [dimension]: [pattern across personas]

### Priority Actions
1. [Action targeting weakest persona]
2. [Action targeting systemic issue]
3. [Action targeting next weakest persona]
```

## Validation Rules

- [ ] Every persona traces to observed SERP signals or user-supplied research (no invented personas)
- [ ] Every rating cites specific evidence from the page (no uncalibrated numeric scores)
- [ ] Recommendations are concrete (section names, CTA text, placement)
- [ ] Weakest persona / clearest mismatch is addressed first
