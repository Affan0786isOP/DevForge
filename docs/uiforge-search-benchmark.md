# UIForge search performance and instruction cost

Baseline [4ebd0b9](https://github.com/Affan0786isOP/DevForge/tree/4ebd0b9be07b9bcaa9d3af3764df907d7ea15ecc), Python 3.12.16, Linux. These are local search measurements. They cannot establish whether an agent produces better code.

## Reproduce the search benchmark

Run in the repository root with a trusted baseline. The benchmark imports both Python modules against the same checked-out CSVs. Use the baseline data revision for the closest comparison.

```sh
skill=.agent/skills/UIForge/ui-ux-pro-max
base=$(mktemp -d)
git show "4ebd0b9:$skill/scripts/core.py" > "$base/core.py"
python "$skill/scripts/test_search_performance.py"
python "$skill/scripts/bench_search.py" "$base/core.py"
python "$skill/scripts/search.py" "keyboard focus" --stack react --compact
```

The benchmark compared 12 queries across 12 domains and 23 stacks. All 420 results matched, including diagnostics. After warming caches, it alternated implementation order across six rounds, each comprising three repetitions of a ten-query batch. Times show the median per batch.

| Domain | Baseline | Candidate | Speedup |
|---|---:|---:|---:|
| Style | 65.46 ms | 27.31 ms | 2.40× |
| Google Fonts | 212.57 ms | 62.63 ms | 3.39× |
| UX | 36.61 ms | 11.60 ms | 3.15× |

The corpus and query mix matter. Misses that trigger fuzzy matching especially benefit from skipping impossible candidates. Single-process cold CLI startup showed little consistent improvement. The inverted index trades a different memory layout for faster repeated queries. Peak memory remains unmeasured.

### Output cost

The optional `--compact` flag emits single-line JSON with the same fields. Twelve CLI comparisons produced byte-identical default text and formatted JSON. Parsed compact JSON also matched. Combined output fell from 4,974 to 3,981 tokens with tiktoken o200k_base, including trailing line breaks. This measures output formatting alone.

Inputs for that sample, one per line, ran once with --json and once with --compact.

```text
dashboard -d style
"mobile touch" --domain ux
"keyboard focus" --stack react
"mobile dashboard" --design-system
responsive --stack astro
payments -d product --rtl
analytics -d chart
minimal -d typography
"dark navy" -d color
slide -d gsap
navigation -d icons
unknownzzzz -d web
```

## Skill audit at the baseline

The import manifest lists 117 paths. Of these, 114 resolved. Removed paths are diagnosing-superpowers, fleet-auditor and using-superpowers. This audit concerns main at the pinned revision. Recheck the pending routing work before making inventory repairs.

Static checks found the mandatory handoff heading in 112 files. Every one also contains a no-reentry instruction. This establishes textual coverage only. A runtime trace is required to detect repeated dispatch. The top-level AutoForge owner and vendored FFmpeg snapshot are the two exceptions.

| Finding | Proposed response |
|---|---|
| [AutoForge](../.agent/skills/AutoForge/SKILL.md#L31) routes transcript diagnosis to a removed skill. | Verify target existence and report unavailable until a replacement is reviewed. |
| [Bug hunt](../.agent/skills/QualityForge/bug-hunt/SKILL.md#L48) assumes an agent tool and ask_question. Its continuous mode instructs a push, while [AutoForge](../.agent/skills/AutoForge/SKILL.md#L190) requires authorization. | Check capabilities before starting. If independent review is unavailable, disclose it. Separate writing local reports from an explicitly authorized push. |
| QualityForge and AnimForge recommend bug-hunt and review-animations despite disable-model-invocation metadata. | Distinguish suggesting a user command from automatically running it. Gate a nested activation too. |
| PyYAML safe_load rejects the brandkit-gen description. | Use a YAML block scalar and validate parsed metadata in the inventory workflow. |

### Full-file context scenarios

Measured with o200k_base on the checked-in text, including front matter. These are sums of separate files. A host that caches or retrieves sections may use less, and mandatory references can add more.

| Task | Specialist alone | Composite | AutoForge | Full path |
|---|---:|---:|---:|---:|
| Color expert | 823 | 991 | 5,467 | 7,281 |
| Mobile native | 1,988 | 991 | 5,467 | 8,446 |
| Prune dependencies | 2,397 | 1,180 | 5,467 | 9,044 |
| Technical SEO | 4,738 | 1,299 | 5,467 | 11,504 |

The gap warrants measuring conditional section retrieval first. The 2,646-token software lifecycle should load only when applicable. Preserve the required authority, approval and verification rules. A direct-specialist cost estimate does not authorize bypassing intake.

For a real agent comparison, freeze tasks and acceptance tests before trials. Compare a host-native baseline, the current workflow and selective retrieval on identical repository revisions. Include a delegated variant only on supported hosts with authorized independent tasks. Record agent and model versions, task success, wall time, tool calls, total tokens, repeat reads and user interventions. Report unsupported and untested capabilities explicitly. No live multi-host results are claimed here.
