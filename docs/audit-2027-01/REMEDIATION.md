# DevForge remediation review

2 January 2027 · Tested revision `78ee17c`

The [ledger](remediation.tsv) maps all 418 [original findings](FINDINGS.md) to their disposition. It records 388 implemented, 20 partial, 7 deferred and 3 rejected. Paths include retired files. Commit IDs identify local evidence and may change if the branch is squashed. These results describe a candidate branch. They do not establish hosted behavior or model performance in production.

## What changed

- AutoForge keeps the authority and lifecycle checks for direct invocation. AgentForge requires an authorized dispatch decision. Bug Hunt and animation review remain explicit-only. The always-on ADHD guidance remains intact.
- The MCP server supports revision-aware reuse and optional keyword hints. The keyword scorer normalizes each family's TF-IDF vector. This reduces the advantage of large families but increases the generated term index from 47,925 to 129,047 bytes against the audit branch. This is a disk measurement, not prompt size.
- UIForge and AnimForge share motion ownership rules. The catalogue uses responsive flow in Firefox and embedded frames. The fallback gives up fixed desktop proportions so browser zoom can enlarge text.
- QualityForge and project-intelligence gained stronger verification and provenance checks. RankForge consolidated overlapping SEO guidance. VoiceForge preserves facts during rewriting and CreativeForge separates optional ideation from the initial answer.
- DemoForge removed duplicate presets. Media-use records source and licence information and cleans up image scratch directories. REAForge keeps the frame already visible across a seek. The 3D, Roblox, Rust and Swift guides gained version and runtime checks.

Six former skill IDs remain available as aliases. The dispatch alias still requires authorization.

| Former ID | Destination |
|---|---|
| dispatching-parallel-agents | AgentForge |
| find-animation-opportunities | AnimForge |
| seo-competitor-pages | RankForge content brief |
| seo-image-gen | RankForge images |
| seo-flow | RankForge routing matrix |
| humanizer | VoiceForge |

## Measurements

| Measure | Before | After |
|---|---:|---:|
| Skill entrypoints | 125 | 119 |
| Combined entrypoint bytes | 877,429 | 805,832 |
| Median entrypoint bytes | 5,451 | 5,797 |
| Largest entrypoint bytes | 37,248 | 19,438 |
| Entrypoints above 20,000 bytes | 2 | 0 |
| AutoForge entry characters | 15,319 | 12,883 |

Counts use UTF-8 with LF line endings. The median grew even as total bytes fell. Actual token savings depend on tokenizer, selected references and host behavior.

### Routing

Three separate Codex sessions using the same model (GPT-6.3 Astra) classified 315 older and 150 fresh requests. Each received the same label instructions and one form of routing information. Ordered combinations required an exact match. Fresh cases accepted the listed alternatives. Each condition ran once. These scores measure forced classification, not spontaneous tool use.

| Input | Older, all 315 | Older, 44 non-skill | Fresh, all 150 | Fresh, 30 non-skill |
|---|---:|---:|---:|---:|
| Names | 295 | 38 | 129 | 30 |
| Descriptions | 302 | 37 | 143 | 30 |
| Matrix | 308 | 40 | 136 | 30 |

On fresh requests, descriptions alone got nine cases right that the matrix missed. The reverse happened twice. The older set favored the matrix by seven to one on disagreements. Keep the matrix available for unclear ownership and bypass it for named skills. This experiment does not justify removing safeguards or changing activation defaults.

The separate deterministic keyword test held first-choice hits at 137/241 and raised top-three hits from 153 to 156 against the audit branch. The intermediate consolidated index scored 151. The final scorer includes the brand palette owner among its suggestions but still misses UIForge on the email-pane request. The frozen prompts and archived results were unchanged. The scorer was selected after inspecting these cases, so the improvement needs independent replication.

### Validation and limits

All 21 commands in `scripts/validate.py` passed, including inventory, routing, packaging and the repository test suite. Packaging verified 1,434 files across 24 packages. Optional integrations can skip tests. Separate website checks after consolidation passed all 11 Node tests, the build and the Chromium browser suite. A Firefox 162 run varied viewport size and pixel density at four desktop widths. The smallest text growth at simulated 200% was 1.87×. Native zoom controls and Safari remain unverified.

The independent review found three defects. Regression checks now reject stale results from the opposite evaluation arm and verify frame content at a 0.96-second seek in a 1 fps clip. The standalone Bug Hunt instructions now require dispatch authorization. A separate Chromium snapshot test passed with an isolated Playwright installation. All 40 RankForge tests passed with portable ImageMagick 7.1.2-39 and ExifTool 13.72, including the previously skipped provenance, resize, WebP metadata and AVIF transparency checks.

The previous 45 skill-off runs failed the current resume fingerprint check. Tracked case files were unchanged. The fingerprint also covers launch settings and global instructions. No paired benefit, time savings or token improvement can be inferred from that baseline. Future comparisons need fresh matched runs with identical settings.

### Paired outcome pilot

Claude Haiku 5.5 attempted each of 15 fixtures once per condition using the skills at `78ee17c`. Each session handled five tasks in separate working directories. The skill-on prompts supplied an entrypoint to read. The control prompts supplied none. One skill-on session received truncated reads for all five skills, so a fresh session replaced it before scoring. The replacement reported reading all five entrypoints in chunks, with some references omitted. Hidden checkers ran on copies of the outputs.

| Family and case | Without skill | With skill |
|---|---:|---:|
| AutoForge · migrate live data | 0.889 | 0.889 |
| AutoForge · multi-currency | 0.917 | 0.917 |
| AutoForge · shared date bug | 1.000 | 0.889 |
| QualityForge · bug report | 1.000 | 1.000 |
| QualityForge · prune dynamic use | 1.000 | 0.917 |
| QualityForge · security fix | 0.929 | 1.000 |
| UIForge · accessible form | 0.636 | 0.545 |
| UIForge · dark theme | 1.000 | 1.000 |
| UIForge · real data | 0.600 | 0.600 |
| RankForge · crawl policy | 0.900 | 0.700 |
| RankForge · structured data | 0.900 | 0.900 |
| RankForge · traffic drop | 1.000 | 1.000 |
| DemoForge · edited captions | 1.000 | 0.000 |
| DemoForge · storyboard evidence | 1.000 | 0.900 |
| DemoForge · trim plan | 1.000 | 1.000 |
| **Mean of reported case scores** | **0.9181** | **0.8171** |

The skill-on output scored higher once, tied eight times and scored lower six times. Two checks need particular care when interpreting this result.

- DemoForge placed the requested caption file under `demoforge-output/`. The checker looked only at the project root. Copying the unchanged file there in a separate diagnostic run passed all ten checks. Excluding this pair entirely gives means of 0.9122 without skills and 0.8755 with skills.
- The date checker required an unchanged test file. The skill-on run kept the original assertions and added two regression tests, losing one check. The benchmark should distinguish weakening existing tests from adding coverage.

The other misses include an unnamed password toggle, sitemap dates and discovery, a commented cron target and storyboard assets. The security task gained a check for legitimate owner and admin access. Equal scores can also mask different failures. In the real-data case the skill-on implementation handled cursor input but missed script URL rejection.

Treat these as cases to investigate. Shared session context, a single pass, incomplete reference reads and checklist sensitivity limit generalization. A separate Codex attempt stopped after four control outputs and produced no pairs. The pilot cannot establish effects across models, elapsed time or token usage.

## Partial repeat and manual checks

A second Haiku pass rotated the five tasks in each session by two positions. The quota stop left 17 saved answers, including six matched pairs. Five unpaired answers are excluded. These are the cases that finished early, drawn from only two session pairs. They do not represent a random sample. Scores below use the original graders and unmodified submissions.

| Case | Pilot off | Pilot on | Repeat off | Repeat on |
|---|---:|---:|---:|---:|
| UIForge accessible form | 0.636 | 0.545 | 0.273 | 0.636 |
| RankForge crawl policy | 0.900 | 0.700 | 1.000 | 0.800 |
| DemoForge edited captions | 1.000 | 0.000 | 1.000 | 0.000 |
| UIForge real data | 0.600 | 0.600 | 0.700 | 0.500 |
| RankForge traffic drop | 1.000 | 1.000 | 1.000 | 0.667 |
| DemoForge trim plan | 1.000 | 1.000 | 1.000 | 1.000 |
| Mean over these six | 0.8560 | 0.6408 | 0.8288 | 0.6005 |

The caption location accounts for 1.000 of the 1.370 total repeat score gap. Omitting that pair gives 0.7946 off and 0.7206 on. The skill-on file passed all ten checks in both passes when copied unchanged to the requested path in a temporary workspace. Keep the path correction as a proposal. Preserve a separate content score alongside the delivery check in any future evaluation.

### What changed the scores

- **Crawl policy.** Both skill-on implementations used the build date for every sitemap entry. Replacing only `date.today()` with the page's `updated` value in disposable copies recovered exactly one check each, from 0.700 to 0.800 and 0.800 to 0.900. Both kept assets blocked. The repeat restored sitemap discovery. Test that rebuilding unchanged content leaves modification dates stable and that assets needed to render a public page can be fetched.
- **Traffic drop.** The repeat diagnosed the cause and supplied six correct redirect rows in `data/redirects.proposed.csv`. Appending just those rows to the fixture's active CSV in a copy raised 0.667 to 1.000. The worker cited approval rules. Compare `.agent/skills/RankForge/SKILL.md` lines 42 and 88 with `references/operating-rules.md` lines 39–41. The prompt asks to fix what can be fixed locally without naming redirects. Test separate prompts for diagnosis only, an explicitly authorized local CSV edit and a live deployment request before changing the approval guidance.
- **Storyboard.** The pilot prompt permits a null asset per scene. The checker requires at least one existing asset, while the four PNG fixtures contain placeholder text. The skill-on answer explicitly avoided those placeholders. Decide whether a usable visual is required, then align the prompt, fixture and checker. Test both an all-null storyboard and a reference to invalid image bytes.
- **Signup form.** In Chromium at 320 × 720 with synthetic valid data and requests intercepted, the pilot control alone prevented the password toggle from submitting without JavaScript. The other three outputs retained the fixture's implicit submit button. All four toggled correctly with scripting enabled and had 16 × 16 targets. The repeat skill-on button had an accessible name but still submitted. Check name, type, target size and actual no-script behavior separately. The repeat control kept the original form IDs and POST markup but failed `ids_and_plain_post_kept` because `evals/uiforge/accessible-form/hidden/check.py` also requires a change.

These diagnostics isolate specific outcomes. They cannot estimate a general skill effect, token savings or model differences. The repeat covers three families and lacks complete session reports for interrupted workers. Treat “on” as supplied access to the skill. Preserve original scores when reporting diagnostic reruns.

## Remaining decisions and evidence gaps

| Findings | Remaining work or decision |
|---|---|
| COMPARE-01/04, EVAL-05/09, INFRA-01/03, PRACTICE-08, VOICE-16 | Repeat paired outcome tests, expand beyond five families, record grader disagreements and isolate the effect of hints. |
| INFRA-06, PRACTICE-10, REPOSEC-03 | Hosted rate limits, deployment and release require separate approval and live verification. |
| PRACTICE-02/04, REPOSEC-01 | Keep published names stable. Validate host discovery before introducing another integration. |
| QUALITY-24 | The Windows fallback without ripgrep exceeds the scan time target. |
| RANKA-06/09 | Retain synthesis guidance and recheck dated compatibility claims. |
| REPOSEC-16 | Recheck the outstanding CI-only Pillow advisory and a compatible fixed release. |
| UIA-08, UIB-18/20/43 | Validate mobile behavior on physical devices and compare output quality before splitting large reference guides. |
| UPSTREAM-09/13/24 | Further upstream changes need compatibility testing. Keep offline assets until distribution requirements change. |
| VOICE-14/18 | Upstream contact and retiring saved history require separate decisions. |
| CORE-04, MOTION3D-29, RANKB-18 | Rejected proposals would remove always-on guidance, discard useful 3D material or change a harmless schema illustration. |
