"""Run the matched synthetic workload and print a Markdown report."""

import argparse
import platform
from statistics import median
from time import perf_counter_ns
from unittest.mock import patch

import tiktoken

import benchmark


# Records are (category, text). Focused selection uses categories only.
FIXTURES = {
    "Long test output": (
        ("command", "Command: pytest tests/render"),
        *(("pass", f"PASSED tests/render/test_grid.py::test_layout[{i}]") for i in range(800)),
        ("failure", "FAILED tests/render/test_export.py::test_empty_page"),
        ("trace", "render/export.py:83 raises ValueError for a blank page"),
        ("summary", "Summary: 1 failed, 800 passed"),
    ),
    "Narrow retrieval": (
        *(("other", f"docs/module-{i}.md: Streams use the default queue. "
           f"See section {i % 7 + 1} for local settings.") for i in range(120)),
        ("retry", "docs/render.md#retry: Retry only on an interrupted transfer."),
        ("retry", "docs/render.md#retry: The limit is two total attempts."),
        ("timeout", "docs/render.md#timeouts: The render deadline is 30 seconds."),
    ),
    "Coordination brief": (
        *(("archive", f"Archive {i}: Export experiments used preview layout "
           f"variant {i % 4 + 1} and a manual review checklist.") for i in range(45)),
        ("scope", "Fix blank-page export."),
        ("owner", "Worker owns render/export.py only."),
        ("constraint", "Preserve output dimensions and existing user changes."),
        ("acceptance", "Blank pages export and pytest tests/render passes."),
        ("handoff", "Report changed paths and test evidence."),
    ),
    "Worker retry": (
        *(("progress", f"Progress {i}: Scanned render fixture batch "
           f"{i // 10 + 1} for expected output files.") for i in range(180)),
        ("operation", "Copy staged report to final output."),
        ("failure", "Attempt 1 failed because the output file was locked."),
        ("state", "The staged report remains intact."),
        ("policy", "Retry once after the lock clears."),
        ("cleanup", "Verify the final report before clearing staging."),
    ),
}

# Each step supplies a fixed request, selector and scripted response.
STEPS = {
    "Long test output": (
        ("parent", "Triage the failed test.", "failure summary",
         "Investigate the empty-page export failure."),
        ("worker", "Locate the source of the failure.", "failure trace",
         "Inspect the blank-page branch at line 83."),
        ("parent", "Check the diagnosis against the test run.", "command failure trace summary",
         "The render suite has one failure in empty-page export."),
    ),
    "Narrow retrieval": (
        ("parent", "Locate render retry guidance.", "retry", "Use the render retry section."),
        ("worker", "Extract the retry condition and limit.", "retry",
         "Retry only an interrupted transfer, with two total attempts."),
        ("parent", "Check the retry answer against its source.", "retry",
         "The render retry section allows two attempts for an interrupted transfer."),
    ),
    "Coordination brief": (
        ("parent", "Prepare the worker brief.", "scope owner constraint acceptance handoff",
         "Assign the export fix with its ownership, constraints and acceptance checks."),
        ("worker", "Follow the brief and report the check.", "scope owner constraint acceptance handoff",
         "render/export.py changed. Render checks passed."),
        ("parent", "Review the handoff.", "owner constraint acceptance handoff",
         "Check the owned file, preserved dimensions and render test evidence."),
    ),
    "Worker retry": (
        ("worker", "Attempt the staged report copy.", "operation",
         "Copy failed because the output file was locked."),
        ("parent", "Decide whether retry is safe.", "failure state policy",
         "Wait for lock release and retry once with the intact staging file."),
        ("worker", "Retry the staged report copy.", "operation state policy cleanup",
         "Copied and verified the final report before clearing staging."),
        ("parent", "Verify recovery and cleanup order.", "failure state policy cleanup",
         "One retry recovered the report and verification preceded cleanup."),
    ),
}

# Independent oracle for serialized payloads. Expected text is written directly
# instead of derived from the selection rules or the synthetic source records.
EXPECTED = {
    "Long test output": (
        ("FAILED tests/render/test_export.py::test_empty_page", "Summary: 1 failed, 800 passed"),
        ("FAILED tests/render/test_export.py::test_empty_page",
         "render/export.py:83 raises ValueError for a blank page"),
        ("Command: pytest tests/render", "FAILED tests/render/test_export.py::test_empty_page",
         "render/export.py:83 raises ValueError for a blank page", "Summary: 1 failed, 800 passed"),
    ),
    "Narrow retrieval": (
        ("docs/render.md#retry: Retry only on an interrupted transfer.",),
        ("docs/render.md#retry: Retry only on an interrupted transfer.",
         "docs/render.md#retry: The limit is two total attempts."),
        ("docs/render.md#retry: Retry only on an interrupted transfer.",
         "docs/render.md#retry: The limit is two total attempts."),
    ),
    "Coordination brief": (
        ("Fix blank-page export.", "Worker owns render/export.py only.",
         "Preserve output dimensions and existing user changes.",
         "Blank pages export and pytest tests/render passes.", "Report changed paths and test evidence."),
        ("Fix blank-page export.", "Worker owns render/export.py only.",
         "Preserve output dimensions and existing user changes.",
         "Blank pages export and pytest tests/render passes.", "Report changed paths and test evidence."),
        ("Worker owns render/export.py only.", "Preserve output dimensions and existing user changes.",
         "Blank pages export and pytest tests/render passes.", "Report changed paths and test evidence."),
    ),
    "Worker retry": (
        ("Copy staged report to final output.",),
        ("Attempt 1 failed because the output file was locked.", "The staged report remains intact.",
         "Retry once after the lock clears."),
        ("Copy staged report to final output.", "The staged report remains intact.",
         "Retry once after the lock clears.", "Verify the final report before clearing staging."),
        ("Attempt 1 failed because the output file was locked.", "The staged report remains intact.",
         "Retry once after the lock clears.", "Verify the final report before clearing staging."),
    ),
}


def tokenizer():
    message = "o200k_base requires a valid local tiktoken cache for offline replay"
    with patch("tiktoken.load.read_file", side_effect=RuntimeError(message)):
        return tiktoken.get_encoding("o200k_base")


def preserves(payload, expected):
    records = iter(payload.splitlines()[1:])
    return all(any(record == line for record in records) for line in expected)


def replay(encoding, focused):
    tasks = {}
    for task, fixture in FIXTURES.items():
        rows, checks = [], []
        inventory = [f"{task}/{i + 1}" for i in range(len(STEPS[task]))]
        for index, (step, expected, attempt_id) in enumerate(
            zip(STEPS[task], EXPECTED[task], inventory, strict=True)
        ):
            role, request, selector, response = step
            first_retry_attempt = task == "Worker retry" and index == 0
            available = fixture
            if first_retry_attempt:
                available = tuple(row for row in fixture if row[0] not in {"failure", "state"})
            selected = set(selector.split())
            records = [text for tag, text in available if not focused or tag in selected]
            payload = "\n".join((request, *records))
            checks.append(preserves(payload, expected))
            rows.append(dict(
                task_id=task, attempt_id=attempt_id, role=role, provider="offline-replay",
                status="failure" if first_retry_attempt else "success",
                input_tokens=len(encoding.encode_ordinary(payload)),
                output_tokens=len(encoding.encode_ordinary(response)),
            ))
        rows[-1].update(task_attempt_ids=inventory, verified=all(checks),
                        quality=sum(checks) / len(checks))
        for row in rows:
            benchmark.validate(row)
        tasks[task] = rows
    return tasks


def measure(encoding, repeats):
    arms = [replay(encoding, focused) for focused in (False, True)]
    samples = [[], []]
    for repeat in range(repeats):
        first = repeat % 2
        for arm in (first, 1 - first):
            start = perf_counter_ns()
            measured = replay(encoding, bool(arm))
            samples[arm].append((perf_counter_ns() - start) / 1_000_000)
            if measured != arms[arm]:
                raise ValueError("replay counts changed between repetitions")
    return arms, [median(arm) for arm in samples]


def report(encoding, repeats):
    (full, focused), (full_ms, focused_ms) = measure(encoding, repeats)
    result = benchmark.compare(full, focused)
    before, after = result["baseline"], result["candidate"]
    n_tasks = len(FIXTURES)
    for label, arm in (("full", before), ("focused", after)):
        if arm["verified_successful_tasks"] != n_tasks:
            failed = [task for task, rows in (full if label == "full" else focused).items()
                      if not rows[-1]["verified"]]
            raise ValueError(f"{label} evidence preservation failed for {', '.join(failed)}")
    savings = result["token_savings_percent_per_verified_successful_task"]
    if savings is None:
        raise ValueError(", ".join(result["savings_blocked_reasons"]))

    lines = [
        "# Matched offline context benchmark",
        "",
        f"From `agent-instructions`, run `python -B workload.py --repeats {repeats}`.",
        f"This run used Python {platform.python_version()}, tiktoken {tiktoken.__version__}, "
        f"and cached `{encoding.name}` vocabulary. Prepopulate the tokenizer cache before an offline run.",
        "",
        "| Workload | Attempts | Full input | Focused input | Scripted output per arm |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for task, rows in full.items():
        old, new = benchmark.totals(rows), benchmark.totals(focused[task])
        lines.append(f"| {task} | {len(rows)} | {old['input_tokens']:,} | "
                     f"{new['input_tokens']:,} | {old['output_tokens']:,} |")
    lines.extend([
        f"| **Total** | **{before['attempts']}** | **{before['input_tokens']:,}** | "
        f"**{after['input_tokens']:,}** | **{before['output_tokens']:,}** |",
        "",
        "| Replay tokens (input + scripted output) | Full | Focused |",
        "| --- | ---: | ---: |",
    ])
    for role in ("parent", "worker"):
        totals = [benchmark.totals([row for rows in arm.values() for row in rows
                                   if row["role"] == role]) for arm in (full, focused)]
        lines.append(f"| {role.title()} ({totals[0]['attempts']} attempts) | "
                     f"{totals[0]['total_tokens']:,} | {totals[1]['total_tokens']:,} |")
    lines.extend([
        f"| **Total** | **{before['total_tokens']:,}** | **{after['total_tokens']:,}** |",
        f"| Per verified task | {before['tokens_per_verified_successful_task']:,.2f} | "
        f"{after['tokens_per_verified_successful_task']:,.2f} |",
        "",
        f"All {n_tasks} tasks passed preservation checks in both arms. Replay tokens per verified "
        f"task fell **{savings:.2f}%**.",
        "",
        f"Median local replay time was **{full_ms:.2f} ms** full and **{focused_ms:.2f} ms** "
        f"focused over {repeats} repetitions per arm. Timing includes selection, serialization, "
        "evidence checks, tokenization, and row validation. It excludes tokenizer startup "
        "and report generation. Arms were warmed once and their order alternated.",
        "",
        "Both arms replay the same synthetic tasks, requests, attempt inventory, and fixed "
        "responses, including the failed attempt and retry. Full context includes all available "
        "fixture records. Focused context selects scripted record categories per attempt. "
        "Independent checks require exact evidence lines in order on every attempt. "
        "The fixture sizes and hand-written selectors determine the observed reduction.",
        "",
        "These counts cover replay text only. Model reasoning, provider message framing, "
        "cache behavior, model latency, live task quality, and production subscription "
        "consumption require separate measurement. The replay made zero provider calls.",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=21)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    try:
        print(report(tokenizer(), args.repeats))
    except (RuntimeError, ValueError) as error:
        parser.exit(1, f"workload: {error}\n")


if __name__ == "__main__":
    main()
