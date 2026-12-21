"""Offline, advisory DevForge lookup. No skill scripts are executed."""

import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "routing/index"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def clean(query):
    return (
        re.sub(
            r'(?ms)^\s*>[^\n]*|~~~.*?(?:~~~|\Z)|\x60{3}.*?(?:\x60{3}|\Z)|\x60[^\x60]*\x60|"[^"]*"|“[^”]*”|(?<!\w)\x27[^\x27]*\x27',
            " ",
            query,
        )
        .strip()
        .casefold()
    )


def matches(q):
    scores = {}
    for name, pattern in C["rules"].items():
        if re.search(r"\b(?:" + pattern + r")\b", q):
            scores[name] = 10
    for names, boost in [
        ("mobile-native color-expert dark-mode-engineering", 3),
        ("3jsforge-shaders seo-technical seo-schema seo-sitemap", 7),
        (
            "3jsforge demoforge brandkit-gen rankforge media-use rustforge write-swift reaforge writing-skills",
            5,
        ),
        ("code-review-workflow security-audit blader-rewrite", 4),
        ("animforge scroll-animations", 2),
        ("autoforge", -4),
    ]:
        for n in names.split():
            if n in scores:
                scores[n] += boost
    if (
        "uiforge" in scores
        and re.search(r"\b(?:chart|component|button)s?\b", q)
        and not re.search(r"\b(?:animate|motion|review|rewrite)\b", q)
    ):
        scores["uiforge"] += 4
    if "animforge" in scores and re.search(r"\b(?:motion|animate|animation)\b", q):
        scores["animforge"] += 2
    if "scroll-animations" in scores:
        scores["scroll-animations"] += 3
    if "code-review-workflow" in scores and re.search("motion|animation", q):
        scores.pop("code-review-workflow")
    if "creativeforge" in scores and len(scores) > 1:
        scores["creativeforge"] -= 3
    return sorted(scores, key=lambda n: (-scores[n], n))


def result(status, **kw):
    return dict(
        version=1,
        revision=C["revision"][:16],
        status=status,
        **{k: v for k, v in kw.items() if v},
    )


def route(query):
    q = clean(query)
    explicit = re.findall(r"(?<!\w)\$([a-z0-9-]+)", q)
    if len(set(explicit)) > 1:
        return result("ambiguous", choices=explicit)
    key = explicit[0] if explicit else q.removeprefix("use ").strip()
    name = C["aliases"].get(key)
    if not name and (
        explicit
        or key in ("using-superpowers", "fleet-auditor", "diagnosing-superpowers")
        or re.search(
            r"(diagnos|analy[sz]).*(transcript|agent session|conversation log)", q
        )
    ):
        return result(
            "unavailable", next="No reviewed workflow. Keep transcripts read-only."
        )
    ranked = [name] if name else matches(q)
    if not ranked:
        direct = bool(
            re.match(r"(what|why|how|when|where|translate|calculate|who)\b", q)
            or re.fullmatch(r"[0-9 +*/-]+", q)
        )
        return result(
            "direct_answer" if direct else "ambiguous",
            next="Answer directly" if direct else "Clarify the desired deliverable",
        )
    target = ranked[0]
    row = C["skills"][target]
    owner = row["owner"]
    mode = row["mode"]
    if mode in ("reference", "embedded"):
        return result("unavailable", owner=owner, reason=mode)
    if mode == "explicit_only":
        return result(
            "explicit_only",
            owner=owner,
            specialist=target,
            next="Follow explicit invocation policy",
        )
    if owner == "agentforge":
        return result(
            "blocked", owner=owner, next="Requires independently authorized dispatch"
        )
    alternatives = list(dict.fromkeys(C["skills"][n]["owner"] for n in ranked))
    return result(
        "match",
        owner=owner,
        specialist=target if target != owner else None,
        reason="exact" if name else "domain",
        choices=alternatives[:3] if len(alternatives) > 1 else None,
        next="Read required sections",
    )


def search(query, limit):
    q = clean(query)
    exact = C["aliases"].get(q)
    names = [exact] if exact else matches(q)
    owners = list(dict.fromkeys(C["skills"][n]["owner"] for n in names))[:2]
    words = set(re.findall(r"\w+", q))
    if not owners:
        descriptions = read(INDEX / "owners.json")
        owners = sorted(
            descriptions,
            key=lambda n: -len(words & set(descriptions[n].lower().split())),
        )[:2]
    hits = []
    for owner in owners:
        for n, row in read(INDEX / "families" / (owner + ".json")).items():
            score = (
                (100 if n == exact else 0)
                + (20 if n in names else 0)
                + len(words & set(re.findall(r"\w+", n + " " + row["summary"].lower())))
            )
            if score:
                hits.append((score, n, row))
    return result(
        "match" if hits else "unavailable",
        results=[
            dict(id=n, **row)
            for _, n, row in sorted(hits, key=lambda x: (-x[0], x[1]))[:limit]
        ],
    )


def main():
    global C
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["route", "search", "verify"])
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--catalog", action="store_true")
    args = parser.parse_args()
    C = read(INDEX / "catalog.json")
    if args.command == "verify":
        from build_routing import build

        build()
        return result("verified")
    if not args.query or not 1 <= args.limit <= 25:
        raise ValueError("Provide a query and a limit between 1 and 25")
    if args.command == "search":
        return search(args.query, args.limit)
    return route(args.query)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=True))
    except (ValueError, KeyError, OSError, ImportError) as e:
        print(
            json.dumps(
                dict(
                    version=1,
                    status="blocked",
                    reason=str(e),
                    next="Use manual AutoForge intake",
                )
            )
        )
        sys.exit(2)
