"""Compare two offline JSONL benchmark arms with ``python benchmark.py baseline.jsonl candidate.jsonl``.

One row records one provider attempt, including each parent call, worker call,
retry, and failure. For example, one arm might contain these three rows:

    {"task_id":"t1","attempt_id":"p1","role":"parent","provider":"a","status":"failure","input_tokens":100,"output_tokens":5}
    {"task_id":"t1","attempt_id":"w1","role":"worker","provider":"b","status":"success","input_tokens":50,"output_tokens":30,"reasoning_tokens":10}
    {"task_id":"t1","attempt_id":"p2","role":"parent","provider":"a","status":"success","verified":true,"quality":0.9,"task_attempt_ids":["p1","w1","p2"],"input_tokens":200,"output_tokens":40,"cached_input_tokens":100,"duration_ms":450,"tool_calls":1}

Use stable task IDs for the same fixtures and verifier in both arms. Attempt
IDs are unique within an arm. The final parent row for each task declares
``task_attempt_ids`` from the recorder's complete attempt inventory, independent
of what telemetry was collected. This row determines task success. Use the same
quality scale in both arms, with higher scores indicating better quality.

Normalize ``input_tokens`` to include cached input and ``output_tokens`` to
include reasoning before recording. The optional subset counts are reported
separately. Missing or null measurements mean unknown, including for failures.
Use explicit zeroes for measured zero consumption. ``duration_ms`` and
``tool_calls`` are optional nonnegative integers. Duration sums attempt time,
which can overlap when workers run concurrently. Token totals describe usage.
"""

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

MEASUREMENTS = (
    "input_tokens",
    "output_tokens",
    "cached_input_tokens",
    "reasoning_tokens",
    "duration_ms",
    "tool_calls",
)


def identifier(value):
    return isinstance(value, str) and bool(value.strip())


def validate(row):
    if not isinstance(row, dict):
        raise ValueError("expected an attempt object")
    for name in ("task_id", "attempt_id", "provider"):
        if not identifier(row.get(name)):
            raise ValueError(f"{name} must be a nonempty string")
    if row.get("role") not in ("parent", "worker"):
        raise ValueError("role must be parent or worker")
    if row.get("status") not in ("success", "failure"):
        raise ValueError("status must be success or failure")
    for name in MEASUREMENTS:
        value = row.get(name)
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError(f"{name} must be a nonnegative integer or null")
    for subset, total in (
        ("cached_input_tokens", "input_tokens"),
        ("reasoning_tokens", "output_tokens"),
    ):
        if row.get(subset) is not None and row.get(total) is not None:
            if row[subset] > row[total]:
                raise ValueError(f"{subset} exceeds {total}")
    verified = row.get("verified")
    if verified is not None and type(verified) is not bool:
        raise ValueError("verified must be boolean or null")
    if verified is True and row["status"] != "success":
        raise ValueError("verified attempts must have status success")
    quality = row.get("quality")
    if quality is not None and not (
        type(quality) is int or (type(quality) is float and math.isfinite(quality))
    ):
        raise ValueError("quality must be a finite number or null")
    if "task_attempt_ids" in row:
        ids = row["task_attempt_ids"]
        if (
            row["role"] != "parent"
            or not isinstance(ids, list)
            or not all(map(identifier, ids))
        ):
            raise ValueError("task_attempt_ids must be a list of IDs on a parent row")
        if len(ids) != len(set(ids)) or row["attempt_id"] not in ids:
            raise ValueError(
                "task_attempt_ids must be unique and include the final parent"
            )


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field {key!r}")
        result[key] = value
    return result


def read_arm(path):
    tasks = defaultdict(list)
    attempt_ids = set()
    with path.open(encoding="utf-8-sig") as source:
        for number, line in enumerate(source, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line, object_pairs_hook=unique_object)
                validate(row)
                attempt_id = row["attempt_id"]
                if attempt_id in attempt_ids:
                    raise ValueError(f"duplicate attempt_id {attempt_id!r}")
                attempt_ids.add(attempt_id)
                tasks[row["task_id"]].append(row)
            except ValueError as error:
                raise ValueError(f"{path}:{number}: {error}") from error
    return tasks


def totals(attempts):
    missing = Counter()
    sums = Counter()
    for row in attempts:
        for name in MEASUREMENTS:
            value = row.get(name)
            if value is None:
                missing[name] += 1
            else:
                sums[name] += value
    result = {name: None if missing[name] else sums[name] for name in MEASUREMENTS}
    result["total_tokens"] = (
        sums["input_tokens"] + sums["output_tokens"]
        if not (missing["input_tokens"] or missing["output_tokens"])
        else None
    )
    result["missing_measurements"] = dict(missing)
    result["attempts"] = len(attempts)
    result["failed_attempts"] = sum(row["status"] == "failure" for row in attempts)
    result["attempts_by_role"] = dict(Counter(row["role"] for row in attempts))
    return result


def summarize(tasks):
    providers = defaultdict(list)
    attempts = []
    issues = {}
    outcomes = {}
    for task_id, rows in tasks.items():
        attempts.extend(rows)
        for row in rows:
            providers[row["provider"]].append(row)
        final = [row for row in rows if "task_attempt_ids" in row]
        if len(final) != 1:
            issues[task_id] = "expected one final parent with an attempt inventory"
            continue
        final = final[0]
        if set(final["task_attempt_ids"]) != {row["attempt_id"] for row in rows}:
            issues[task_id] = "recorded attempts differ from the attempt inventory"
            continue
        if final["status"] == "success" and final.get("verified") is None:
            issues[task_id] = "final parent has no verification result"
            continue
        outcomes[task_id] = final

    verified = sum(row.get("verified") is True for row in outcomes.values())
    result = totals(attempts)
    result.update(
        tasks=len(tasks),
        verified_successful_tasks=None if issues else verified,
        task_issues=issues,
        tokens_per_verified_successful_task=(
            result["total_tokens"] / verified
            if not issues and verified and result["total_tokens"] is not None
            else None
        ),
        providers={name: totals(rows) for name, rows in providers.items()},
    )
    return result, outcomes


def compare(baseline, candidate):
    before, before_outcomes = summarize(baseline)
    after, after_outcomes = summarize(candidate)
    matched_ids = baseline.keys() & candidate.keys()
    baseline_only = sorted(baseline.keys() - candidate.keys())
    candidate_only = sorted(candidate.keys() - baseline.keys())
    reasons = []
    if not matched_ids:
        reasons.append("no matched tasks")
    if baseline_only or candidate_only:
        reasons.append("task sets differ")
    for label, arm in (("baseline", before), ("candidate", after)):
        if arm["task_issues"]:
            reasons.append(f"{label} has incomplete attempt inventory or verification")
        if arm["total_tokens"] is None:
            reasons.append(f"{label} has missing inclusive token counts")
        if arm["verified_successful_tasks"] == 0:
            reasons.append(f"{label} has no verified successful tasks")
    if before["total_tokens"] == 0:
        reasons.append("baseline has zero measured tokens")

    for task_id in sorted(before_outcomes.keys() & after_outcomes.keys()):
        old, new = before_outcomes[task_id], after_outcomes[task_id]
        if old.get("verified") is True and new.get("verified") is not True:
            reasons.append(f"{task_id}: verification regressed")
        if any(
            row.get("verified") is True and row.get("quality") is None
            for row in (old, new)
        ):
            reasons.append(f"{task_id}: missing quality score for a verified result")
        if old.get("quality") is not None and new.get("quality") is None:
            reasons.append(f"{task_id}: candidate quality score is missing")
        if old.get("quality") is not None and new.get("quality") is not None:
            if new["quality"] < old["quality"]:
                reasons.append(f"{task_id}: quality regressed")

    # Compare integer cross-products so equal ratios and small changes are exact.
    savings = None
    if not reasons:
        old_rate = before["total_tokens"] * after["verified_successful_tasks"]
        new_rate = after["total_tokens"] * before["verified_successful_tasks"]
        savings = (
            100 * ((old_rate - new_rate) / old_rate) if new_rate < old_rate else 0.0
        )
    return {
        "baseline": before,
        "candidate": after,
        "matched_tasks": len(matched_ids),
        "baseline_only_tasks": baseline_only,
        "candidate_only_tasks": candidate_only,
        "token_savings_percent_per_verified_successful_task": savings,
        "savings_blocked_reasons": reasons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        report = compare(read_arm(args.baseline), read_arm(args.candidate))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
