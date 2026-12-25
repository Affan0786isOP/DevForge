# Matched offline context benchmark

From `agent-instructions`, run `python -B workload.py --repeats 21`.
This run used Python 3.13.5, tiktoken 0.14.0, and cached `o200k_base` vocabulary. Prepopulate the tokenizer cache before an offline run.

| Workload | Attempts | Full input | Focused input | Scripted output per arm |
| --- | ---: | ---: | ---: | ---: |
| Long test output | 3 | 31,338 | 103 | 29 |
| Narrow retrieval | 3 | 7,340 | 98 | 29 |
| Coordination brief | 3 | 2,559 | 124 | 34 |
| Worker retry | 4 | 11,684 | 116 | 42 |
| **Total** | **13** | **52,921** | **441** | **134** |

| Replay tokens (input + scripted output) | Full | Focused |
| --- | ---: | ---: |
| Parent (8 attempts) | 33,425 | 371 |
| Worker (5 attempts) | 19,630 | 204 |
| **Total** | **53,055** | **575** |
| Per verified task | 13,263.75 | 143.75 |

All 4 tasks passed preservation checks in both arms. Replay tokens per verified task fell **98.92%**.

Median local replay time was **165.36 ms** full and **6.62 ms** focused over 21 repetitions per arm. Timing includes selection, serialization, evidence checks, tokenization, and row validation. It excludes tokenizer startup and report generation. Arms were warmed once and their order alternated.

Both arms replay the same synthetic tasks, requests, attempt inventory, and fixed responses, including the failed attempt and retry. Full context includes all available fixture records. Focused context selects scripted record categories per attempt. Independent checks require exact evidence lines in order on every attempt. The fixture sizes and hand-written selectors determine the observed reduction.

These counts cover replay text only. Model reasoning, provider message framing, cache behavior, model latency, live task quality, and production subscription consumption require separate measurement. The replay made zero provider calls.
