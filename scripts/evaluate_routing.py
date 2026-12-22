"""Score sealed corpora. No network, Node, or skill execution in scoring mode."""

import sys, json, hashlib, math, time, subprocess
from pathlib import Path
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


def p95(xs):
    return sorted(xs)[math.ceil(0.95 * len(xs)) - 1]


def benchmark(rows):
    import tiktoken

    enc = tiktoken.get_encoding("o200k_base")

    def count(s):
        return len(enc.encode_ordinary(s))

    def encode(r):
        return count(json.dumps(r, ensure_ascii=True))

    original = Path.read_text
    stats = []

    def measure(path, *args, **kw):
        s = original(path, *args, **kw)
        stats.append(len(s.encode()))
        return s

    times = []
    tokens = []
    manual = []
    handoff = []
    reads = []
    sizes = []
    cold = []
    required = []
    overruns = 0
    try:
        Path.read_text = measure
        for _, label, q in rows:
            stats.clear()
            start = time.perf_counter()
            r = d.route(q)
            times.append((time.perf_counter() - start) * 1000)
            tokens.append(encode(r))
            if r["status"] != "match" or r["owner"] != label:
                continue
            name = r.get("specialist", label)
            res = d.retrieve(name, None, 3200, {"lane": r["lane"]})
            reads.append(len(stats))
            sizes.append(sum(stats))
            handoff.append(encode(r) + encode(res))
            required.append(sum(count(section["text"]) for section in res["content"]))
            overruns += int(bool(res["overrun"]))
            manual.append(
                sum(
                    count(d.source(n)[0]["path"]) + count("".join(d.source(n)[1]))
                    for n in dict.fromkeys(["autoforge", label, name])
                )
            )
            if len(cold) < 10:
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
                cold.append((time.perf_counter() - start) * 1000)
    finally:
        Path.read_text = original
    return dict(
        correct_handoffs=len(reads),
        overruns=overruns,
        optional_tokens=0,
        **{
            k: round(p95(v), 2)
            for k, v in dict(
                cold_ms=cold,
                warm_ms=times,
                route_tokens=tokens,
                manual_tokens=manual,
                handoff_tokens=handoff,
                mandatory_tokens=required,
                reads=reads,
                bytes=sizes,
            ).items()
        },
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
        "human_validated": None,
    }
    print(json.dumps(report), flush=True)
    if "--benchmark" in sys.argv:
        report["p95"] = benchmark(sets["holdout"])
        (BASE / "results.json").write_text(json.dumps(report, indent=2) + "\n")
        print(report["p95"])
