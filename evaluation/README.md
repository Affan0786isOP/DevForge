# Native routing evaluation

**Do not promote to automatic routing.** Targets are 95% top-1 and 99% top-3 on eligible single-owner requests. Human validation is open.

| Source | Requests | Eligible | Top 1 | Top 3 |
| --- | ---: | ---: | ---: | ---: |
| Synthetic plan examples | 10 | 8 | 100% | 100% |
| AI development, after family exclusion | 314 | 240 | 83.33% | 88.75% |
| Independent AI holdout, first blind pass | 315 | 241 | 56.85% | 60.17% |
| Same holdout, current exploratory rerun | 315 | 241 | 56.43% | 62.66% |
| Human validated | 0 | — | — | — |

The two synthetic status examples also passed. On the current AI holdout, the router abstained on 59 of 241 eligible prompts. It matched an owner on 6 of 44 non-routing cases, classified 25 of those 44 statuses correctly, resolved 19 of 21 eligible explicit requests and matched the full ordered owner sequence for 16 of 30 mixed workflows. A choice list can have fewer than three entries. A missing correct owner counts as a miss.

Three isolated agents authored 105 prompts and expected labels each per round, without access to code, predictions or each other's files. They were given domain scopes, allowed labels and a category mix. Each prompt has one AI label. The agents are from one model family and no human adjudicated their labels. The first batch was visible during rule development. A fresh file-only round supplied the blind holdout. Both rounds were frozen before scoring in commit ed15f9a. TSV columns are intent-family slug, expected label, and request. A plus separates successive owners. Exact family overlap excludes one development example. Semantic overlap beyond slug equality remains possible. No separate training procedure was run.

[First pass](first-pass.json) is the blind estimate. Aggregate results informed subsequent changes. The [vocabulary experiment](vocabulary-experiment.json) increased false activations to 10/44. The [current report](results.json) restricts weak vocabulary signals to suggestions after a domain match. Subsequent measurements reuse the same prompts and are exploratory. Obtain fresh independently reviewed labels for promotion.

## Reproduction

Run `python scripts/evaluate_routing.py` for offline scores. It checks the six hashes in SHA256.json. For cost estimates install tiktoken 0.14.0 and cache o200k_base before adding --benchmark. That flag writes results.json. Keep original labels and reports under version control. Record human adjudications separately, including disagreements and sampling criteria.

P95 measurements are local Windows observations. Cold time includes process startup for the first ten correct matches. Warm time covers all 315 requests in one process. File reads and decoded UTF-8 bytes cover route through get for correct single-owner matches after catalog load. The manual proxy counts full AutoForge, owner and target text and their paths once. It is not a measured human session. The machine handoff includes response JSON and task state. Optional sections were not requested. All 136 measured handoffs exceeded the 3,200-byte budget with required content preserved. See results.json for token counts and timings. Do not treat a short route as the full cost of following its instructions.
