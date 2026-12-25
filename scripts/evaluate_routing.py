"""Score sealed corpora. No network, Node, or skill execution in scoring mode."""

import sys, json, hashlib, math, time, subprocess
from pathlib import Path
from collections import Counter, defaultdict
from contextlib import nullcontext
from statistics import median
import devforge as d

BASE = d.ROOT / "evaluation"
OTHER = {"direct_answer", "unavailable", "explicit_only", "ambiguous", "blocked"}


def data():
    result = {"eval": [], "holdout": [], "synthetic": []}
    for name, checksum in json.loads((BASE / "SHA256.json").read_text()).items():
        raw = (BASE / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != checksum:
            raise ValueError("label drift " + name)
        for line in raw.decode("utf-8-sig").splitlines():
            family, label, q = line.split("\t")
            result[name.split("-")[0]].append((family, label, q))
    for line in (BASE / "synthetic.tsv").read_text(encoding="utf-8-sig").splitlines():
        result["synthetic"].append(tuple(line.split("\t")))
    return result


def fraction(values):
    return {
        "hits": sum(values),
        "n": len(values),
        "percent": round(sum(values) * 100 / len(values), 2) if values else None,
    }


def score(rows):
    single = []
    top = []
    multi = []
    abstain = []
    false = []
    special = []
    explicit = []
    for _, label, q in rows:
        if "+" in label:
            units = d.plan(q)["units"]
            multi.append(
                [
                    r.get("owner") if r["status"] == "match" else r["status"]
                    for r in units
                ]
                == label.split("+")
            )
            continue
        r = d.route(q)
        if label in OTHER:
            false.append(r["status"] == "match")
            special.append(r["status"] == label)
            continue
        if label not in d.C["skills"]:
            raise ValueError("invalid owner label " + label)
        hit = r["status"] == "match" and r.get("owner") == label
        single.append(hit)
        top.append(
            hit or (r["status"] == "match" and label in r.get("choices", [])[:3])
        )
        abstain.append(r["status"] != "match")
        if "$" in q:
            explicit.append(hit)
    return {
        k: fraction(v)
        for k, v in [
            ("top1", single),
            ("top3", top),
            ("abstention", abstain),
            ("false_activation", false),
            ("status_accuracy", special),
            ("explicit_owner", explicit),
            ("ordered_multi", multi),
        ]
    }


def public_score(rows):
    """Score public suggestions and exact selections separately, including misses."""
    candidates, owners, exact, plans = [], [], [], []
    statuses = Counter()
    constraints = leaks = 0
    for _, label, q in rows:
        r = d.advisory(q)
        statuses[r["status"]] += 1
        plan = d.plan(q, suggest=True)
        units = plan.get("units", [])
        if "+" in label:
            plans.append([u.get("owner") if u["status"] == "match" else None
                          for u in units] == label.split("+"))
        elif label not in OTHER:
            ids = [hit["id"] for hit in r.get("candidates", [])[:3]]
            candidates.append(label in ids)
            owners.append(any(d.C["skills"][i]["owner"] == label for i in ids))
            exact.append(r["status"] == "match" and r.get("owner") == label)
        constraints += bool(r.get("constraint") or plan.get("constraints")
                            or any(u.get("constraint") for u in units))
        denied = d.excluded(d.clean(q), invoked_only=True)
        if denied:
            offered = set()
            for unit in [r, *units]:
                if unit["status"] in ("match", "explicit_only"):
                    offered.update((unit.get("owner"), unit.get("specialist")))
                    offered.update(key.split(":")[0] for key in unit.get("required", []))
                    offered.update(unit.get("optional", []))
                    if (unit.get("component") == "reuse"
                            or d.C["skills"]["uiforge"]["handoff"] in unit.get("handoffs", [])):
                        offered.add("componentforge")
                for hit in unit.get("candidates", []):
                    offered.update((hit["id"], d.C["skills"][hit["id"]]["owner"]))
            leaks += bool(denied & offered)
    return dict(statuses=dict(statuses), candidate_id_at_3=fraction(candidates),
                candidate_owner_at_3=fraction(owners), exact_owner=fraction(exact),
                exact_plan=fraction(plans), constraints=constraints, excluded_leaks=leaks)


def p95(xs):
    return sorted(xs)[math.ceil(0.95 * len(xs)) - 1]


def benchmark(rows, *, count=None, cold_runs=10):
    if count is None:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        count = lambda s: len(enc.encode_ordinary(s))

    def encode(r):
        return count(json.dumps(r, ensure_ascii=True))

    original = Path.read_text
    stats = []

    def measure(path, *args, **kw):
        s = original(path, *args, **kw)
        stats.append((path, len(s.encode())))
        return s

    samples = defaultdict(list)
    budget = getattr(d, "DEFAULT_BUDGET", 32768)
    scope = getattr(d, "request_scope", nullcontext)
    overruns = historical = 0
    try:
        Path.read_text = measure
        for _, label, q in rows:
            stats.clear()
            with scope():
                start = time.perf_counter()
                r = d.route(q)
                samples["warm_ms"].append((time.perf_counter() - start) * 1000)
                samples["route_tokens"].append(encode(r))
                if r["status"] != "match" or r["owner"] != label:
                    continue
                name = r.get("specialist", label)
                res = d.retrieve(name, None, budget, {"lane": r["lane"]})
            samples["reads"].append(len(stats))
            samples["duplicate_reads"].append(len(stats) - len({p for p, _ in stats}))
            samples["bytes"].append(sum(size for _, size in stats))
            samples["handoff_tokens"].append(encode(r) + encode(res))
            samples["mandatory_tokens"].append(sum(count(s["text"]) for s in res["content"]))
            samples["state_tokens"].append(encode(res["state"]))
            repeat = d.retrieve(name, None, budget, res["state"])
            samples["repeat_tokens"].append(encode(repeat))
            overruns += int(bool(res["overrun"]))
            historical += res["bytes"] > 3200
            samples["manual_tokens"].append(
                sum(
                    count(d.source(n)[0]["path"]) + count("".join(d.source(n)[1]))
                    for n in dict.fromkeys(["autoforge", label, name])
                )
            )
            if len(samples.get("cold_ms", [])) < cold_runs:
                start = time.perf_counter()
                subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-S",
                        str(Path(d.__file__)),
                        "route",
                        q,
                        "--json",
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
                samples["cold_ms"].append((time.perf_counter() - start) * 1000)
    finally:
        Path.read_text = original
    return dict(
        correct_handoffs=len(samples.get("reads", [])),
        budget_bytes=budget, overruns=overruns, historical_overruns=historical,
        total_reads=sum(samples.get("reads", [])),
        duplicate_reads=sum(samples.get("duplicate_reads", [])),
        median={k: round(median(v), 2) for k, v in samples.items()},
        p95={k: round(p95(v), 2) for k, v in samples.items()},
    )


if __name__ == "__main__":
    d.C = d.read(d.INDEX / "catalog.json")
    sets = data()
    hold = {family for family, _, _ in sets["holdout"]}
    dev = [r for r in sets["eval"] if r[0] not in hold]
    assert not {q.casefold() for _, _, q in dev} & {
        q.casefold() for _, _, q in sets["holdout"]
    }
    report = {
        "revision": d.C["revision"],
        "synthetic": score(sets["synthetic"]),
        "ai_development": score(dev),
        "excluded_overlap": len(sets["eval"]) - len(dev),
        "ai_holdout": score(sets["holdout"]),
        "public_holdout": public_score(sets["holdout"]),
        "human_validated": None,
    }
    if "--benchmark" in sys.argv:
        report["benchmark"] = benchmark(sets["holdout"])
    print(json.dumps(report))
