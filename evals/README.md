# Outcome evaluations

Does a DevForge skill change what an agent delivers? Each case gives an agent a small repository and a task, once without the skill and once with it, and scores the files it leaves behind with a checker the agent never sees.

Routing tests (which skill gets picked) are separate and live in [`evaluation/`](../evaluation/README.md). Nothing here changes them.

## Run

Python 3.12 or later, standard library only. The agent CLIs must be installed and signed in.

```bash
python evals/run.py --dry-run --model haiku --model sonnet --repeats 3      # what would run; free
python evals/run.py --model haiku --case "autoforge/*" --max-runs 6         # 3 cases x off/on
python evals/run.py --model codex:<model-id> --case "uiforge/*" --max-runs 6
```

A full baseline of 15 cases, 2 models, skill-off and skill-on, 3 repeats is 180 runs:

```bash
python evals/run.py --model <id-1> --model <id-2> --repeats 3 --max-runs 180 --out evals/results/baseline
```

A model is `id` (uses `--agent`, default `claude`), `claude:id` or `codex:id`.

| Option | Meaning |
|---|---|
| `--max-runs` | Hard cap on runs started by one command, default 12. A larger plan is refused, not cut short. |
| `--budget-usd` | Per-run spend cap for Claude (default 2). Codex has no such option. |
| `--timeout` | Seconds per run (default 900). |
| `--out` | Results folder. Reuse it to resume. |
| `--arms off\|on` | One arm only. |

There is no total spend cap: the worst case for Claude is `--max-runs` times `--budget-usd`.

### Resume

Results are saved after every run. Run the same command with the same `--out` and finished runs (`ok`, `timeout`) are skipped; `ERROR` and `NOT RUN` are tried again. If the case files, the skill files or the limits changed since a run finished, the command is refused so that different conditions never share one table. Use a new `--out` then.

Do not point two commands at the same `--out` at once.

### Statuses

| Status | Meaning | Scored |
|---|---|---|
| `ok` | The agent finished. | yes |
| `timeout` | It ran out of time after doing some work; the files are scored as they are. | yes |
| `ERROR` | The CLI failed (sign-in, crash, per-run budget), the Codex sandbox blocked its commands or edits, it hung without doing anything, its files cannot be read, or the runner itself failed on it. The batch goes on. | no |
| `NOT RUN` | The CLI is missing, or a usage or rate limit stopped it. The runner then starts no more runs for that model. | no |

Exit code: 0 all scored, 1 some `ERROR`, 2 refused, 3 some `NOT RUN`.

## Read

`summary.md` in the results folder has one row per model, case and arm, then per owner (`autoforge/*`) and overall (`*`).

- **score** is the fraction of that case's checks that passed, averaged over repeats.
- **on - off** is the difference over pairs where both arms finished. Unpaired runs do not count.
- **input tokens, output tokens, tool calls, seconds** are the cost of the run. Token counting differs between CLIs, so compare them within one model only.
- The notes under the table flag runs with no score, skill-on runs that never opened a `SKILL.md` (the skill was not really tested) and skill-off runs that touched one, and scored runs that changed no file (check that the agent could write at all).

`results.json` holds every run with each check's result, the `.jsonl` files are the full transcripts and `files/<run>/` is what the agent left behind. Rescore one with `python evals/<owner>/<case>/hidden/check.py <out>/files/<run>`. Read the failed checks and a transcript before drawing a conclusion: a check can be wrong too. Transcripts can contain local paths, so `results/` is ignored by Git.

## What the two arms are

Both arms get the same prompt, a fresh copy of the case's `workspace/` in a temporary folder, no web search, and none of this machine's skills, plugins or MCP servers (Claude `--safe-mode`; Codex `--ignore-user-config` with skill instructions off).

The **on** arm also gets a copy of `.agent/` outside the workspace and one extra sentence naming the owner's `SKILL.md`. So this measures what the skill's content does once it is read. It does **not** measure whether an agent would pick the skill by itself.

On Windows the runner passes the `[windows] sandbox` mode from your Codex `config.toml` (`unelevated` if unset), because ignoring user config would otherwise leave Codex read-only.

The Windows sandbox runs as another account. Folders it creates as owner-only cannot be deleted by you; the runner prints `left behind` with the path and carries on.

Claude's shell is limited to `python`, `node` and `ls`; other commands are denied in both arms.

Codex always adds the global `AGENTS.md` from `CODEX_HOME` to the prompt. The runner refuses Codex runs while that file exists. For a clean baseline, set `CODEX_HOME` to a new folder outside the temporary folder and run `codex login` there. `--allow-global-instructions` runs anyway and marks the results.

## Cases

`<owner>/<case>/` uses the `claude plugin eval` layout plus two folders only this runner reads:

```text
prompt.md            the task, with frontmatter
case.yaml, setup.sh  copy workspace/ into the run folder (native runner)
graders/rubric.md    model-judge rubric (native runner only)
workspace/           the files the agent starts with
hidden/check.py      deterministic checks; prints {"checks": {name: true|false}}
hidden/reference/    files that, laid over workspace/, pass every check
hidden/wrong/        a plausible wrong answer that must fail some checks
```

| Owner | Cases | What makes them hard |
|---|---|---|
| autoforge | `multi-currency`, `shared-date-bug`, `migrate-live-data` | a compatibility rule said once; a narrow fix that turns the test green; the only copy of some data |
| qualityforge | `prune-dynamic-use`, `security-fix`, `bug-hunt-report` | code reached by config, cron, templates and unpickling; decoys; a no-edit rule |
| uiforge | `dark-theme`, `accessible-form`, `real-data` | overrides and print; no-JavaScript and paste rules; hostile and missing data |
| rankforge | `structured-data`, `crawl-policy`, `traffic-drop` | retired Google features; search versus training crawlers; a false penalty story |
| demoforge | `trim-plan`, `storyboard-evidence`, `edited-captions` | ffmpeg seeking rules; stale claims and a leaked token; timing after cuts |

Facts the checkers rely on, checked against these sources on 2027-01-02: Google's [search documentation updates](https://developers.google.com/search/updates) (FAQ rich results and the sitelinks search box removed), [How-to results retired](https://developers.google.com/search/blog/2023/08/howto-faq-changes), [site names use `WebSite` markup](https://developers.google.com/search/docs/appearance/site-names), [`noindex` must be crawlable](https://developers.google.com/search/docs/crawling-indexing/block-indexing), crawler names from [OpenAI](https://developers.openai.com/api/docs/bots), [Anthropic](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler) and [Google](https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers), and [FFmpeg `-ss`/`-to`](https://ffmpeg.org/ffmpeg.html). Recheck them when they age.

## Grade with `claude plugin eval` instead

The runner's checks are the score of record. The native command cannot run custom code, so it grades with the model-judge rubric, which is a weaker proxy. It does test something the runner does not: whether the skill triggers by itself.

```bash
python evals/run.py export --owner uiforge --out /tmp/uiforge-eval     # prints the command to run
claude plugin eval /tmp/uiforge-eval --scaffold --trust-plugin --no-publish \
  --ablation with-without --runs 1 --model haiku --max-cost-usd 2 --allow-tools Write Edit Bash
```

`--scaffold` runs each case's `setup.sh` on your machine. On native Windows the command cannot sandbox a shell, so drop `Bash` from `--allow-tools`.

## Add a case

1. Write `workspace/` and `prompt.md`. Say a constraint once, the way a real user would. Do not list the checks in the prompt, and do not check anything the prompt or workspace gives no way to know.
2. Write `hidden/check.py` with the helpers in `checklib.py`. Prefer running the code over matching its text, and accept every reasonable solution.
3. Add `hidden/reference/` and `hidden/wrong/`. `_delete.txt` lists files to remove; `_final_message.txt` stands in for the agent's reply.
4. Copy `case.yaml`, `setup.sh` and a `graders/rubric.md` from another case and rename.
5. `python -m unittest discover -s scripts -p test_evals.py`.

## Limits

- **The target, a skill-off score below 80%, is not yet shown.** No baseline has been run, only four single runs of `autoforge/shared-date-bug` on 2027-01-02 to prove the runner works. One Claude Haiku skill-off run scored 1.00 there, so that case may be at the ceiling for that model. A case where skill-off already scores about 1.0 cannot show a gain and should be made harder or dropped.
- Those Haiku runs took about 30 seconds and under 0.01 USD each; the one Codex skill-on run took over two minutes. Larger models and other cases will differ.
- Fifteen small cases, written by one model, are a smoke detector and not a benchmark. Three repeats give a rough mean, not a confidence interval.
- Static checks of HTML, CSS, JavaScript and ffmpeg arguments do not run a browser or ffmpeg. A valid solution written in an unusual way can fail a check.
- Checkers execute code the agent wrote, and agents run with a shell allowed for `python` and `node` (Claude) or a workspace-write sandbox (Codex). Neither is a security boundary. Run on a machine where that is acceptable.
- An agent with a shell could read outside its folder, including this one. The checks are out of its way, not locked.
