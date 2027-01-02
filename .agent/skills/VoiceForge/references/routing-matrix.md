# Routing matrix

| Task or signal | Primary route | Supporting material | Must not happen |
|---|---|---|---|
| Humanize, humanise, de-AI, or make supplied prose sound less robotic | Blader rewrite | Canonical rules | Shir or Sloptrim rewriting the draft |
| Rewrite technical, research, legal, or factual prose | Blader rewrite, conservative register | Shir patterns | Simplifying terms, removing necessary hedges, moving figures |
| Preserve a distinct author voice | Blader rewrite with supplied sample | Shir voice reference | Forcing a generic “human” voice or saving a profile without permission |
| Email, social post, marketing, or web copy | Blader rewrite in the requested register | Shir vocabulary/formatting references | Applying formal/academic defaults to casual copy |
| Review only, validation against the original, or a named Shir request | Shir validation | Source when available, canonical rules, and targeted linter findings | Loading Blader or writing changes |
| Named Sloptrim scan | Sloptrim diagnostics | Original for comparison when available | Rewriting or applying automatic cleanup |
| Validate a Blader candidate | Shir validation | Shir linter; Sloptrim detector when loading rule 5 applies | Rewriting during validation |
| Check character or markup residue, or Office, EPUB, or notebook input | Shir validation + Sloptrim diagnostic | Pattern catalogues and ethical-use note | Treating a score as authorship evidence |
| Draft mainly in a language other than English | Blader edit in that language | Canonical fact and voice rules; preservation check | English word lists or linters; translating; returning it unedited |
| Already-natural text | No rewrite | Optional validation only when requested | Editing just to change detector scores |
| New writing from a brief | Draft to brief and voice; validate if humanization requested | Canonical rules; Shir references | Rewriting non-existent source text or inventing “personal” details |
| File editing | Blader on prose only | Protected-material rules | Changing code, frontmatter, data, link targets, or layout |
| Character normalization | No automatic route | Sloptrim documentation only | Running `--clean` on the original or overwriting rich documents |

Use writing intent to interpret words such as “message” and “article.” A message queue, webhook payload, or article page layout is a software or design task. Apply VoiceForge only to a request about the actual wording.

## Loading order

1. Always load `references/canonical-rules.md`.
2. Load this matrix.
3. Load `blader-rewrite/SKILL.md` only for an actual rewrite of existing prose.
4. Load `shir-validation/SKILL.md` for validation or when checking the relevant pattern families.
5. Load `sloptrim-validation/SKILL.md` only for character or markup residue, for Office, EPUB, or notebook input, or when the user names Sloptrim. Shir is the default check after a rewrite.
6. For Shir, start with the canonical rules and linter results. Consult the matching pattern ID when a hit needs explanation. Other references are available for a specific voice or vocabulary question.

## One-pass feedback loop

Initial Blader rewrite → Shir semantic and lint validation (plus a Sloptrim scan when rule 5 applies) → at most one targeted Blader correction → the same checks rerun → final text or unresolved issue. No further automatic iterations.
