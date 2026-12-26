# Native routing evaluation

**Do not promote to automatic routing.** Targets are 95% top-1 and 99% top-3 on eligible single-owner requests. Human validation is open.

| Source | Requests | Eligible | Top 1 | Top 3 |
| --- | ---: | ---: | ---: | ---: |
| Synthetic plan examples | 10 | 8 | 100% | 100% |
| AI development, after family exclusion | 314 | 240 | 83.33% | 88.75% |
| Independent AI holdout, first blind pass | 315 | 241 | 56.85% | 60.17% |
| Same holdout, archived exploratory rerun | 315 | 241 | 56.43% | 62.66% |
| Human validated | 0 | — | — | — |

The two synthetic status examples also passed. In the archived rerun, the router abstained on 59 of 241 eligible prompts. It matched an owner on 6 of 44 non-routing cases, classified 25 of those 44 statuses correctly, resolved 19 of 21 eligible explicit requests and matched the full ordered owner sequence for 16 of 30 mixed workflows. A choice list can have fewer than three entries. A missing correct owner counts as a miss.

Three isolated agents authored 105 prompts and expected labels each per round, without access to code, predictions or each other's files. They were given domain scopes, allowed labels and a category mix. Each prompt has one AI label. The agents are from one model family and no human adjudicated their labels. The first batch was visible during rule development. A fresh file-only round supplied the blind holdout. Both rounds were frozen before scoring in commit ed15f9a. TSV columns are intent-family slug, expected label, and request. A plus separates successive owners. Exact family overlap excludes one development example. Semantic overlap beyond slug equality remains possible. No separate training procedure was run.

[First pass](first-pass.json) is the blind estimate. Aggregate results informed subsequent changes. The [vocabulary experiment](vocabulary-experiment.json) increased false activations to 10/44. The [archived report](results.json) restricts weak vocabulary signals to suggestions after a domain match. Subsequent measurements reuse the same prompts and are exploratory. Obtain fresh independently reviewed labels for promotion.

## Matrix selection check

The MCP `route` tool returns the AutoForge matrix so the calling model can choose the owner. On December 26, 2026, one model chose owners from the matrix for 40 holdout prompts before seeing their labels. It matched 35 exactly. On the other five it chose no skill, where the labels were `direct_answer` (2), `ambiguous` (2) and `unavailable` (1). The prompts were sampled with seed 20261226 after excluding three rows whose labels had been seen.

This is a small informal check, not promotion evidence. The model already knew the project, the labels are AI-written, and specialist choice within an owner was not scored. The picks are not archived, so the result cannot be re-scored from this repository.

## Reproduction

Run `python scripts/evaluate_routing.py` for live offline scores. The command verifies six dataset hashes and prints JSON to stdout. Adding `--benchmark` requires optional tiktoken 0.14.0 with o200k_base cached locally. Neither mode updates archived evidence. Record human adjudications separately, including disagreements and sampling criteria.

The table above records historical internal classifier scores. The live report separates two paths.

- `ai_holdout` scores internal route and plan predictions. Its top three include classifier choices.
- `public_holdout` exercises advisory route and plan. For all eligible single-owner requests it reports whether the first three suggestions contain the labeled ID or a skill owned by that label. Empty lists, including exact selections, count as misses here. Exact owner matches are counted separately. Exact plans require every unit to select the expected owner in order. Status totals cover all prompts. Constraints count requests returning at least one constraint. Exclusion leaks count requests where a detected invocation ban still leaves that skill or owner selected or suggested. Undetected bans require separate fixtures.

## Cost measurements

The benchmark reports medians and p95. Warm timing covers internal routing for all holdout requests. Cold timing includes CLI startup and advisory routing for the first ten correct internal matches. Compare like paths on the same machine.

For correct single-owner predictions, reads count `Path.read_text` calls from internal route through first get after catalog load. Duplicate reads count repeat paths within each pair. Bytes measure decoded text re-encoded as UTF-8. Two CLI processes cannot share in-memory data. Overruns compare required content against today's default byte budget and the historical 3,200 bytes. The original 136 handoffs all exceeded that historical budget.

Handoff tokens include route and get JSON. Mandatory tokens count returned section text alone. References that a skill directs the caller to open later, such as VoiceForge’s canonical rules, are outside this measurement. State and repeated get are measured separately. The repeat counts the response with the first state supplied as input. No optional section is requested. The manual proxy counts full AutoForge, owner and target sources and paths once each. These counts describe serialized text, without estimates of provider billing or real agent behavior.
