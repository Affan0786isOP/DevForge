#!/usr/bin/env python3
"""Skill-off versus skill-on outcome runs for the cases in this folder (standard library only).

    python evals/run.py --dry-run --model haiku --model sonnet --repeats 3
    python evals/run.py --model haiku --model sonnet --repeats 3 --max-runs 180 --out evals/results/baseline
    python evals/run.py --model codex:<model-id> --case "autoforge/*" --max-runs 6
    python evals/run.py export --owner uiforge --out /tmp/uiforge-plugin   # for `claude plugin eval`

See evals/README.md for what the numbers mean and their limits.
"""
from __future__ import annotations

import argparse
import fnmatch
import functools
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
import uuid
from datetime import datetime, timezone
from pathlib import Path

EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parent
OWNERS = {"autoforge": "AutoForge", "qualityforge": "QualityForge", "uiforge": "UIForge",
          "rankforge": "RankForge", "demoforge": "DemoForge"}
ARMS = ("off", "on")
SCORED = ("ok", "timeout")  # finished: resume never repeats these
LIMIT = re.compile(r"usage limit|hit your [\w -]{0,30}limit|limit (will )?reset|rate[ _-]?limit|\b429\b|"
                   r"quota|credit balance|overloaded", re.I)
LIMIT_REPLY = re.compile(r"\s*(Claude AI usage limit reached|You.ve (hit|reached) your)", re.I)
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "node_modules", ".git")


def cases(pattern: str = "*") -> list[Path]:
    found = [path.parent for owner in OWNERS for path in sorted(EVALS.glob(f"{owner}/*/prompt.md"))]
    return [case for case in found if fnmatch.fnmatch(case_id(case), pattern)]


def case_id(case: Path) -> str:
    return f"{case.parent.name}/{case.name}"


def prompt_text(case: Path) -> str:
    text = (case / "prompt.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    return text.strip() + "\n"


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def windows_sandbox() -> str:
    """--ignore-user-config also drops this setting, and Codex then blocks every command on Windows."""
    try:
        return tomllib.loads((codex_home() / "config.toml").read_text(encoding="utf-8"))["windows"]["sandbox"]
    except (OSError, KeyError, ValueError):
        return "unelevated"


def command(agent: str, exe: str, model: str, work: Path, skills: Path | None, budget: float) -> list[str]:
    """Headless command line with this machine's own skills, plugins and MCP servers switched off."""
    if agent == "claude":
        argv = [exe, "-p", "--safe-mode", "--no-session-persistence", "--output-format", "stream-json",
                "--verbose", "--model", model, "--max-budget-usd", str(budget),
                "--permission-mode", "dontAsk", "--tools", "Read,Write,Edit,Glob,Grep,Bash",
                "--allowedTools", "Read", "Write", "Edit", "Glob", "Grep",
                "Bash(python:*)", "Bash(python3:*)", "Bash(node:*)", "Bash(ls:*)"]
        if skills:
            argv += ["--add-dir", str(skills)]
        return argv
    sandbox = ["-c", f"windows.sandbox={windows_sandbox()}"] if os.name == "nt" else []
    return [exe, "exec", "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config",
            "--ignore-rules", "-s", "workspace-write", "-C", str(work), "-m", model,
            "-c", "skills.include_instructions=false", "-c", "project_doc_max_bytes=0",
            "--web-search", "disabled", "--disable", "plugins", "--disable", "apps",
            "--disable", "hooks", *sandbox, "-"]


def events(text: str):
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            yield event


def parse_claude(stdout: str) -> dict:
    seen = {"tool_calls": 0, "skill_read": False, "final": "", "ok": False, "tokens": {}, "cost_usd": None}
    for event in events(stdout):
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "api_retry":
            seen["throttled"] = seen.get("throttled") or event.get("error_status") in (429, 529)
        elif kind == "rate_limit_event":
            seen["throttled"] = seen.get("throttled") or (event.get("rate_limit_info") or {}).get("status") == "rejected"
        elif kind == "system" and event.get("subtype") == "init":
            seen["loaded"] = {key: event.get(key) for key in ("model", "mcp_servers", "plugins", "skills")}
        elif kind == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    seen["tool_calls"] += 1
                    seen["skill_read"] |= "SKILL.md" in json.dumps(block.get("input"))
        elif kind == "result":
            usage = event.get("usage") or {}
            seen["final"] = event.get("result") or ""
            seen["ok"] = not event.get("is_error")
            seen["error"] = None if seen["ok"] else (event.get("subtype"), seen["final"][:300])
            seen["cost_usd"] = event.get("total_cost_usd")
            seen["tokens"] = {
                "input": sum(usage.get(key) or 0 for key in
                             ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
                "cached_input": usage.get("cache_read_input_tokens") or 0,
                "output": usage.get("output_tokens") or 0,
            }
    return seen


def parse_codex(stdout: str) -> dict:
    seen = {"tool_calls": 0, "skill_read": False, "final": "", "ok": False, "tokens": {}, "cost_usd": None}
    tools = ("command_execution", "file_change", "mcp_tool_call", "web_search")
    tried, worked = set(), set()
    for event in events(stdout):
        kind = event.get("type")
        item = event.get("item") or {}
        if kind == "item.completed":
            if item.get("type") == "command_execution":
                tried.add("command")
                if item.get("exit_code") is not None:  # a rejected command never gets one
                    worked.add("command")
            elif item.get("type") == "file_change":
                tried.add("edit")
                if item.get("status") == "completed":
                    worked.add("edit")
            if item.get("type") in tools:
                seen["tool_calls"] += 1
                seen["skill_read"] |= "SKILL.md" in json.dumps(item)
            elif item.get("type") == "agent_message":
                seen["final"] = item.get("text") or ""
        elif kind == "turn.completed":
            usage = event.get("usage") or {}
            seen["ok"] = True
            seen["tokens"] = {"input": usage.get("input_tokens", 0),
                              "cached_input": usage.get("cached_input_tokens", 0),
                              "output": usage.get("output_tokens", 0)}
        elif kind in ("turn.failed", "error"):
            seen["error"] = json.dumps(event)[:300]
    # the sandbox stopped the agent: every edit failed, or nothing it ran or edited ever worked
    if ("edit" in tried and "edit" not in worked) or (tried and not worked):
        seen["blocked"], seen["error"] = True, "the sandbox blocked the agent's commands or edits"
    return seen


def child_env() -> dict[str, str]:
    """The caller's environment without the settings of an agent session this may be running inside."""
    return {key: value for key, value in os.environ.items()
            if not key.upper().startswith(("CLAUDECODE", "CLAUDE_CODE_", "CLAUDE_EFFORT", "CLAUDE_PID", "CLAUDE_AGENT_"))}


def outcome(seen: dict, stderr: str, code: int | None) -> str:
    """ok, timeout, ERROR or NOT RUN. A usage or rate limit is never an outcome of the task."""
    if seen.get("blocked"):
        return "ERROR"
    if seen["ok"] and code == 0:
        return "NOT RUN" if LIMIT_REPLY.match(seen["final"]) else "ok"
    if seen.get("throttled") or LIMIT.search(f"{seen.get('error') or ''} {stderr[-2000:]}"):
        return "NOT RUN"
    # out of time counts only if the agent actually worked; a silent hang measured nothing
    return "timeout" if code is None and seen["tool_calls"] else "ERROR"


def run_tree(argv: list[str], prompt: str, cwd: Path, timeout: int) -> tuple[str, str, int | None]:
    """Run with the prompt on stdin. On timeout or Ctrl-C stop the whole process tree."""
    proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                            start_new_session=os.name != "nt", env=child_env())

    def stop() -> None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
        else:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    try:
        out, err = proc.communicate(prompt, timeout=timeout)
        return out, err, proc.returncode
    except subprocess.TimeoutExpired:
        stop()
        out, err = proc.communicate()
        return out, err, None
    except BaseException:
        stop()
        raise


def overlay(source: Path, work: Path) -> str:
    """Apply a reference or wrong answer to a workspace copy; return its final message."""
    message = ""
    for path in sorted(source.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(source)
        if relative.name == "_final_message.txt":
            message = path.read_text(encoding="utf-8")
        elif relative.name == "_delete.txt":
            for line in path.read_text(encoding="utf-8").split():
                (work / line).unlink()
        else:
            (work / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, work / relative)
    return message


def score(case: Path, work: Path, message: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        note = Path(tmp) / "final.txt"
        note.write_text(message, encoding="utf-8")
        done = subprocess.run(
            [sys.executable, "-I", "-B", str(case / "hidden" / "check.py"), str(work), str(note)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
        )
    lines = done.stdout.strip().splitlines()
    if done.returncode or not lines:
        raise RuntimeError(f"checker failed for {case_id(case)}: {done.stderr[-600:]}")
    checks = json.loads(lines[-1])["checks"]
    return {"score": round(sum(checks.values()) / len(checks), 3), "checks": checks,
            "check_log": done.stderr[-2000:]}


def scratch() -> Path:
    """A new run folder. Not mkdtemp on Windows: its owner-only permissions hide from us every file that
    Codex's sandbox account creates, while a plain folder inherits this user's access from %TEMP%."""
    if os.name != "nt":
        return Path(tempfile.mkdtemp(prefix="eval-"))
    folder = Path(tempfile.gettempdir()) / f"eval-{uuid.uuid4().hex[:12]}"
    folder.mkdir()
    return folder


def discard(folder: Path) -> None:
    """Best effort: a sandbox account can leave folders that this user may not delete."""
    shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        print(f"  left behind (no permission to delete): {folder}", flush=True)


def unreadable(work: Path) -> list[str]:
    """Agent-made paths we may not read; a checker would see them as empty. __pycache__ is never scored."""
    found = []
    for folder, folders, files in os.walk(work, onerror=lambda error: found.append(str(error.filename))):
        folders[:] = [name for name in folders if name != "__pycache__"]
        for name in files:
            try:
                with open(os.path.join(folder, name), "rb"):
                    pass
            except PermissionError:
                found.append(os.path.join(folder, name))
    return [os.path.relpath(path, work) for path in found]


def one_run(tmp: Path, case: Path, agent: str, model: str, arm: str, args, exe: str, transcript: Path) -> dict:
    record = {"score": None}
    work, skills = tmp / "work", None
    shutil.copytree(case / "workspace", work, ignore=IGNORE)
    prompt = prompt_text(case)
    if arm == "on":
        # The skill library sits outside the workspace, away from this repository's checks.
        skills = tmp / "agent"
        shutil.copytree(ROOT / ".agent", skills, ignore=IGNORE)
        entry = skills / "skills" / OWNERS[case.parent.name] / "SKILL.md"
        prompt = (f"An agent skill is installed at {entry.as_posix()}. Read that file first and follow "
                  f"it, including the files it points to, while doing this task.\n\n{prompt}")
    argv = command(agent, exe, model, work, skills, args.budget_usd)
    started = time.monotonic()
    stdout, stderr, code = run_tree(argv, prompt, work, args.timeout)
    record["seconds"] = round(time.monotonic() - started, 1)
    transcript.write_text(stdout, encoding="utf-8")
    seen = (parse_claude if agent == "claude" else parse_codex)(stdout)
    for key in ("tool_calls", "tokens", "cost_usd", "skill_read", "loaded"):
        if key in seen:
            record[key] = seen[key]
    record["status"] = outcome(seen, stderr, code)
    hidden = unreadable(work)
    kept = transcript.parent / "files" / transcript.stem  # lets anyone rescore or inspect the run
    shutil.rmtree(kept, ignore_errors=True)
    try:
        shutil.copytree(work, kept, ignore=IGNORE)
    except OSError as error:  # shutil.Error included: the rest is still copied
        record["copy_error"] = str(error)[:300]
    if record["status"] in SCORED and hidden:
        record["status"] = "ERROR"
        seen["error"] = f"cannot read files the agent made, so no score: {hidden[:3]}"
    if record["status"] in SCORED:
        record["changed_files"] = tree_hash.__wrapped__(work) != tree_hash(case / "workspace")
        record.update(score(case, work, seen["final"]))
    else:
        record["error"] = str(seen.get("error") or seen["final"][:300] or stderr[-600:])
    return record


def mean(values: list) -> str:
    return f"{sum(values) / len(values):.2f}" if values else "-"


def summary(runs: list[dict]) -> str:
    lines = ["| model | case | arm | scored/planned | score | on - off | input tokens | output tokens | tool calls | seconds |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    notes = []
    for model in sorted({(row["agent"], row["model"]) for row in runs}):
        group = [row for row in runs if (row["agent"], row["model"]) == model]
        names = sorted({row["case"] for row in group})
        for name in names + sorted({case.split("/")[0] + "/*" for case in names}) + ["*"]:
            matching = [row for row in group if fnmatch.fnmatch(row["case"], name)]
            scores = {(row["case"], row["repeat"], row["arm"]): row["score"] for row in matching if row["score"] is not None}
            # compare only pairs where both arms finished, so a stopped batch cannot fake a difference
            deltas = [value - scores[case, n, "off"] for (case, n, arm), value in scores.items()
                      if arm == "on" and (case, n, "off") in scores]
            for arm in ARMS:
                rows = [row for row in matching if row["arm"] == arm]
                if not rows:
                    continue
                done = [row for row in rows if row["score"] is not None]
                states = "".join(f" {state}" for state in sorted({row["status"] for row in rows} - {"ok"}))
                lines.append(
                    f"| {model[0]}:{model[1]} | {name} | {arm} | {len(done)}/{len(rows)}{states} "
                    f"| {mean([row['score'] for row in done])} | {mean(deltas) if arm == 'on' else ''} "
                    f"| {mean([row.get('tokens', {}).get('input', 0) for row in done])} "
                    f"| {mean([row.get('tokens', {}).get('output', 0) for row in done])} "
                    f"| {mean([row.get('tool_calls', 0) for row in done])} | {mean([row.get('seconds', 0) for row in done])} |")
    unread = sum(row["arm"] == "on" and row["score"] is not None and not row.get("skill_read") for row in runs)
    leaked = sum(row["arm"] == "off" and bool(row.get("skill_read")) for row in runs)
    missing = sum(row["score"] is None for row in runs)
    if missing:
        notes.append(f"{missing} planned runs have no score. Resume with the same --out before comparing arms.")
    if unread:
        notes.append(f"{unread} skill-on runs never opened a SKILL.md: check their transcripts.")
    if any(row.get("global_instructions") for row in runs):
        notes.append("codex runs include the global AGENTS.md of the machine: not a clean baseline.")
    unchanged = sum(row["score"] is not None and row.get("changed_files") is False for row in runs)
    if unchanged:
        notes.append(f"{unchanged} scored runs changed no file: check that the agent was able to write.")
    if leaked:
        notes.append(f"{leaked} skill-off runs touched a SKILL.md: check their transcripts for leakage.")
    return "\n".join(lines + [""] + notes) + "\n"


@functools.lru_cache(maxsize=None)
def tree_hash(folder: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        if "__pycache__" not in path.parts and path.is_file():
            digest.update(path.relative_to(folder).as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def codex_instructions() -> str:
    """Codex always adds the global AGENTS.md of CODEX_HOME to the prompt; no flag turns it off."""
    home = codex_home()
    for name in ("AGENTS.override.md", "AGENTS.md"):
        path = home / name
        if path.is_file() and path.read_text(encoding="utf-8", errors="replace").strip():
            return path.read_text(encoding="utf-8", errors="replace")
    return ""


def fingerprint(agent: str, case: Path, arm: str, args) -> str:
    """Changes when anything that shapes a run changes: the case, the skills or the limits."""
    flags = command(agent, agent, "model", Path("work"), None, args.budget_usd)
    parts = [tree_hash(case), tree_hash(ROOT / ".agent") if arm == "on" else "", str(args.timeout), *flags,
             codex_instructions() if agent == "codex" else ""]
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]


def key(row: dict) -> tuple:
    return row["agent"], row["model"], row["case"], row["arm"], row["repeat"]


def save(out: Path, meta: dict, runs: list[dict]) -> None:
    temporary = out / "results.json.tmp"
    temporary.write_text(json.dumps({"meta": meta, "runs": runs}, indent=2), encoding="utf-8")
    os.replace(temporary, out / "results.json")


def git_revision() -> str:
    try:
        done = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
        return done.stdout.strip() or "unknown"
    except OSError:
        return "unknown"


def export(owner: str, out: Path) -> None:
    """Assemble a plugin (one owner skill plus its cases) that `claude plugin eval` can ablate."""
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} is not empty")
    (out / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (out / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": f"devforge-eval-{owner}", "version": "0.0.0"}, indent=2), encoding="utf-8")
    shutil.copytree(ROOT / ".agent" / "skills" / OWNERS[owner], out / "skills" / OWNERS[owner], ignore=IGNORE)
    for case in cases(f"{owner}/*"):
        shutil.copytree(case, out / "evals" / case.name, ignore=IGNORE)
    print(f"claude plugin eval {out} --scaffold --trust-plugin --no-publish --ablation with-without "
          "--model haiku --runs 1 --max-cost-usd 2 --allow-tools Write Edit Bash")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", nargs="?", choices=("run", "export"), default="run")
    parser.add_argument("--agent", choices=("claude", "codex"), default="claude", help="for --model without a prefix")
    parser.add_argument("--model", action="append", help="repeatable; `id`, `claude:id` or `codex:id`")
    parser.add_argument("--case", default="*", help="glob over owner/case")
    parser.add_argument("--arms", choices=("both", "off", "on"), default="both")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-runs", type=int, default=12,
                        help="hard cap on model runs started by this command; larger plans are refused")
    parser.add_argument("--budget-usd", type=float, default=2.0, help="per-run spend cap (claude only)")
    parser.add_argument("--timeout", type=int, default=900, help="seconds per run")
    parser.add_argument("--allow-global-instructions", action="store_true",
                        help="run codex although its global AGENTS.md reaches both arms")
    parser.add_argument("--out", type=Path, help="results folder (reuse it to resume), or plugin folder for export")
    parser.add_argument("--owner", choices=sorted(OWNERS), help="for export")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if args.action == "export":
        if not (args.owner and args.out):
            parser.error("export needs --owner and --out")
        export(args.owner, args.out.resolve())
        return 0

    models = []
    for spec in args.model or []:
        prefix, colon, rest = spec.partition(":")
        model = (prefix, rest) if colon and prefix in ("claude", "codex") else (args.agent, spec)
        if model not in models:
            models.append(model)
    selected = cases(args.case)
    arms = ARMS if args.arms == "both" else (args.arms,)
    # repeats outermost: a batch stopped half way still holds whole sets
    plan = [{"agent": agent, "model": model, "case": case_id(case), "arm": arm, "repeat": n}
            for n in range(1, args.repeats + 1) for agent, model in models or [(args.agent, "(unset)")]
            for case in selected for arm in arms]
    if not plan:
        parser.error("nothing to run: check --case and --repeats")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out = (args.out or EVALS / "results" / stamp).resolve()
    previous = {}
    if (out / "results.json").exists():
        previous = {key(row): row for row in json.loads((out / "results.json").read_text(encoding="utf-8"))["runs"]}
    folders = {case_id(case): case for case in selected}
    for row in plan:
        row["fingerprint"] = fingerprint(row["agent"], folders[row["case"]], row["arm"], args)
    done = [row for row in plan if previous.get(key(row), {}).get("status") in SCORED]
    # The summary pairs saved runs even when only one arm is requested.
    # Validate both arms and all repeats for each selected model and case.
    selected_groups = {(r["agent"], r["model"], r["case"]) for r in plan}
    stale = [
        row for row in previous.values()
        if row["status"] in SCORED
        and (row["agent"], row["model"], row["case"]) in selected_groups
        and row.get("fingerprint") != fingerprint(row["agent"], folders[row["case"]], row["arm"], args)
    ]
    pending = [row for row in plan if row not in done]

    print(f"{len(plan)} model runs: {len(selected)} cases x {len(arms)} arms x {max(len(models), 1)} models x "
          f"{args.repeats} repeats; {len(done)} already finished, {len(pending)} to run")
    if stale:
        print(f"Refused: {len(stale)} finished runs in {out} were made with different case files, skill files or "
              "limits. Use a new --out.", file=sys.stderr)
        return 2
    contaminated = any(row["agent"] == "codex" for row in pending) and bool(codex_instructions())
    if contaminated:
        print("Warning: codex adds the global AGENTS.md in CODEX_HOME to every run. For a clean baseline set "
              "CODEX_HOME to a new folder and `codex login` there.")
    if args.dry_run:
        for row in pending:
            print(f"  {row['agent']}:{row['model']} {row['case']} {row['arm']} #{row['repeat']}")
        if len(pending) > args.max_runs:
            print(f"A real run would be refused: over --max-runs {args.max_runs}.")
        return 0
    if len(pending) > args.max_runs:
        print(f"Refused: {len(pending)} runs exceed --max-runs {args.max_runs}. Raise it on purpose.", file=sys.stderr)
        return 2
    if not models:
        parser.error("--model is required, so results always name what was tested")
    if contaminated and not args.allow_global_instructions:
        print("Refused: pass --allow-global-instructions to run codex with them anyway.", file=sys.stderr)
        return 2

    out.mkdir(parents=True, exist_ok=True)
    print(f"Results: {out}  (after an interruption, run the same command with --out {out})", flush=True)
    clis = {}
    for agent in {agent for agent, _ in models}:
        exe = shutil.which(agent)
        version = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout.strip() if exe else None
        clis[agent] = (exe, version)
    meta = {"clis": {agent: version or "NOT RUN: CLI not found" for agent, (_, version) in clis.items()},
            "revision": git_revision(), "updated": stamp, "platform": sys.platform}
    results, limited = dict(previous), set()
    for number, row in enumerate(pending, 1):
        exe, version = clis[row["agent"]]
        model = (row["agent"], row["model"])
        folder = None
        try:
            if not exe:
                record = {"status": "NOT RUN", "score": None, "error": f"`{row['agent']}` is not on PATH"}
            elif model in limited:
                record = {"status": "NOT RUN", "score": None, "error": "not started after a usage limit"}
            else:
                name = re.sub(r"[^\w.-]+", "-", "-".join(map(str, key(row))))
                try:
                    folder = scratch()
                    record = one_run(folder, folders[row["case"]], *model, row["arm"], args, exe, out / f"{name}.jsonl")
                except Exception as error:  # one broken run must not end the batch
                    record = {"status": "ERROR", "score": None, "error": f"{type(error).__name__}: {error}"[:600]}
                record.update(cli=version, revision=meta["revision"])
                if contaminated and row["agent"] == "codex":
                    record["global_instructions"] = True
                print(f"  [{number}/{len(pending)}] {name}: {record['status']} score={record['score']}", flush=True)
                if record["status"] == "NOT RUN":
                    limited.add(model)
                    print(f"  usage limit on {row['agent']}:{row['model']}: its remaining runs are NOT RUN", flush=True)
            results[key(row)] = dict(row, **record)
            save(out, meta, list(results.values()))  # before cleanup, so a finished run is never lost
        finally:
            if folder:
                discard(folder)
    save(out, meta, list(results.values()))

    table = summary(list(results.values()))
    (out / "summary.md").write_text(table, encoding="utf-8")
    print(table + f"Results: {out}")
    statuses = {results[key(row)]["status"] for row in plan}
    if "NOT RUN" in statuses:
        print("NOT RUN: some runs did not happen (missing CLI or usage limit). Resume with the same --out.",
              file=sys.stderr)
        return 3
    return 1 if "ERROR" in statuses else 0


if __name__ == "__main__":
    sys.exit(main())
