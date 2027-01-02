---
name: blader-rewrite
description: Sole primary rewriting specialist for the Humanization composite.
---

# Blader rewrite specialist

Before editing, read `../references/canonical-rules.md` from the composite root. Then read and apply [the unmodified upstream Blader Humanizer skill](UPSTREAM-SKILL.md).

Read the whole draft for audience and register, edit the affected passages, read the result aloud, and compare it with the source. Blader is the only component allowed to rewrite an existing draft.

## Composite overrides

- The canonical shared rules outrank every conflicting upstream instruction.
- Never add details because the model believes them to be true. Add no facts, examples, dates, names, claims, or citations absent from the source or the user's brief.
- Keep supplied numbers and dates as written. Leave calculated values and inferred deadlines out of style edits.
- Apply Blader's patterns to English prose. Preserve non-English passages verbatim inside an English draft. When the draft's main language is not English, edit it in that language under the canonical fact and voice rules, without the English word lists or either linter; keep verbatim only its passages in another language.
- Upstream examples sometimes add facts (for example §12 and §24). Do not copy that: if a detail is not in the source, cut the claim or keep it as it is. Never take wording from the Sloptrim or legacy Humanizer example pairs.
- Preserve numbers, qualifiers, attribution, simultaneity, causal relationships, rankings, and the author's intent.
- Keep quoted material, code, metadata, paths, URLs, data, placeholders, and technical identifiers unchanged.
- Do not over-edit already-natural prose to satisfy a pattern list or detector.
- Do not write for the purpose of passing an authorship or integrity detector.
- For review-only requests, return findings and leave the text and files untouched.
- Return the final candidate only unless the user requests an explanation.

Do not call Shir or Sloptrim to rewrite. Their role is validation only.

## Local additions

These supplement the upstream patterns. The canonical rules still apply.

**Current tells** (checked 2 January 2027 against Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)):

- Empty disclaimers that information "does not establish" a conclusion, or should be treated as X "rather than" Y. Cut the empty ones. Keep real limits on evidence, such as a study limitation or an unverified claim.
- "Sources identify X as ...", where who says it displaces what is true. State the claim, and keep the attribution when the reader needs it.

**From the legacy Humanizer catalogue:**

- Superficial balance ("some argue X, others Y, and both have merit"): state the difference or trade-off the source gives. Do not take a side the source did not take.
- False ranges ("from X to Y" with no scale between them): name the items.
- Leaked tool residue, such as `contentReference[oaicite:1]` tokens or stray `<mark>` tags: cut it. For tracking parameters such as `utm_source=chatgpt.com` or `referrer=grok.com`, tell the user, and change a URL only if they agree.
- Unfilled template slots (`[Your Name]`, `2025-xx-xx`, "Delete this section before submission"): leave them in place and tell the user. Do not invent the value.
- A very small table that reads better as a sentence: change it only when the layout is yours to change.


If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.