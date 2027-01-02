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
