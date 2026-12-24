"""Offline, advisory DevForge lookup. No skill scripts are executed."""

import argparse, json, re, sys, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__" and sys.flags.isolated:
    sys.path.insert(0, str(ROOT / "scripts"))
INDEX = ROOT / "routing/index"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def clean(query):
    # Whitespace is collapsed so no later pattern rescans long runs of it.
    return " ".join(
        re.sub(
            r'(?ms)^\s*>[^\n]*|~~~.*?(?:~~~|\Z)|\x60{3}.*?(?:\x60{3}|\Z)|\x60[^\x60]*\x60|"[^"]*"|“[^”]*”|(?<!\w)\x27[^\x27]*\x27',
            " ",
            query,
        )
        .replace("\u2019", "'")  # after quote stripping, so no new quoted spans appear
        .casefold()
        .split()
    )


def related(q):
    from collections import Counter
    from vocabulary import words

    if "terms" not in C:
        C["terms"] = read(INDEX / "terms.json")
    votes = Counter()
    for word in sorted(set(words(q))):
        votes.update(C["terms"].get(word, {}))
    return votes.most_common(3)


def matches(q):
    scores = {}
    for name, pattern in C["rules"].items():
        if re.search(r"\b(?:" + pattern + r")\b", q):
            scores[name] = 10
    for names, boost in [
        ("3jsforge-postprocessing shir-validation", 12),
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
    for n, weight in (("media-use", 4), ("brandkit-gen", 3), ("demoforge", 1)):
        if n in scores:
            scores[n] += weight
    if (
        "qualityforge" in scores
        and re.search(r"\b(?:fix|implement|build|add)\b", q)
        and not re.search("review|audit|check", q)
    ):
        scores.pop("qualityforge")
    if "voiceforge" in scores and re.search(
        r"\b(?:copy|rewrite|prose|draft|email|writing)\b", q
    ):
        scores["voiceforge"] += 4
    if "uiforge" in scores and re.search("animated.*chart", q):
        scores["uiforge"] += 5
    if "creativeforge" in scores and re.search("concept|brainstorm|idea|creative", q):
        scores["creativeforge"] += 6
    if "voiceforge" in scores and re.search(
        "essay|headline|speech|editorial|letter|caption|writing|draft|article|language|intro|email|copy",
        q,
    ):
        scores["voiceforge"] += 4
    if "3jsforge" in scores:
        scores["3jsforge"] += 4
    if "3jsforge-shaders" in scores:
        scores["3jsforge-shaders"] += 4
    if "writing-skills" in scores:
        scores["writing-skills"] += 6
    if scores and not q.startswith("$"):
        for owner, evidence in related(q):
            if owner in scores:
                continue
            elif any(C["skills"][n]["owner"] == owner for n in scores):
                continue
            elif scores:
                scores[owner] = min(5, evidence / 2)
    for n in list(scores):
        owner = C["skills"][n]["owner"]
        if n != owner and owner in scores:
            scores[n] = max(scores[owner] + 0.1, scores[n])
    return sorted(scores, key=lambda n: (-scores[n], n))


def result(status, **kw):
    return dict(
        version=1,
        revision=C["revision"][:16],
        status=status,
        **{k: v for k, v in kw.items() if v},
    )


def select(query, state):
    q = clean(query)
    if re.search(
        r"\b(?:diagnos\w*|analy[sz]\w*|audit)\b.*(?:transcript|previous agent session|conversation log)",
        q,
    ):
        return result("unavailable", next="Keep the transcript read-only.")
    requested = re.match(r"^(?:use|invoke|run|apply|follow)\s+([a-z0-9-]+)\b", q)
    if requested and requested[1] in C["aliases"]:
        q = "$" + q[requested.start(1) :]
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
    if not name and re.search(
        r"\b(?:do not|don.t|never|without)\s+(?:invoke|use|run|call)\s+\$", q
    ):
        return result("ambiguous", next="Clarify exclusions")
    ranked = [name] if name else matches(q)
    if (
        not name
        and re.search(r"\b(?:what is|how many|translate|calculate|what does)\b", q)
        and not ranked
    ):
        return result("direct_answer", next="Answer directly")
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
    if not name and "review" in q and ("motion" in q or "animation" in q):
        target = "animforge"
    if (
        not name
        and re.search(
            r"\b(?:design|create|make|build|add)\b.*\b(?:chart|component|button)s?\b", q
        )
        and "animated" in q
    ):
        target = "uiforge"
    if name and re.search(
        r"\b(?:do not|don.t|never|without)\s+(?:invoke|use|run|call)\s+\$", q
    ):
        return result("ambiguous", next="Clarify exclusions")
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
    if owner == "agentforge" and not (
        state.get("dispatch_selected") is True
        and state.get("dispatch_authorized") is True
    ):
        return result(
            "blocked", owner=owner, next="Requires independently authorized dispatch"
        )
    alternatives = list(dict.fromkeys(C["skills"][n]["owner"] for n in ranked))
    return result(
        "match",
        owner=owner,
        specialist=target if target != owner else None,
        reason="exact" if name else "domain",
        choices=list(dict.fromkeys([owner] + alternatives))[:3]
        if len(alternatives) > 1
        else None,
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
                + (5 if names and n == names[0] else 0)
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


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def source(name):
    if name not in C["skills"]:
        raise ValueError("unknown skill")
    index = read(INDEX / "sections" / (name + ".json"))
    if (
        sha(
            json.dumps(index, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            + "\n"
        )
        != C["maps"][name]
    ):
        raise ValueError("stale map " + name)
    path = (ROOT / index["path"]).resolve()
    if not path.is_relative_to((ROOT / ".agent/skills").resolve()):
        raise ValueError("unsafe path")
    text = path.read_text(encoding="utf-8")
    if sha(text) != index["sha"]:
        raise ValueError("stale source " + name)
    return index, text.splitlines(keepends=True)


def requirements(owner, target, software):
    keys = [
        "universal-entry-contract",
        "adhd-aware-interaction-defaults-always-active",
        "universal-authority-and-safety-boundaries",
        "delegation-boundary",
        "task-size-policy",
    ]
    if software:
        keys += ["software-development-lifecycle"]
    required = ["autoforge:" + key for key in keys]
    for n in dict.fromkeys([owner, target]):
        if n and n != "autoforge":
            required.append(n + ":required")
    return required


def route(query, state=None):
    state = {} if state is None else state
    if state.get("seen") and not state.get("revision"):
        raise ValueError("missing state revision")
    if state.get("revision", C["revision"]) != C["revision"]:
        raise ValueError("stale task")
    r = select(query, state)
    if r["status"] != "match":
        return r
    q = clean(query)
    owner = r["owner"]
    target = r.get("specialist")
    software = owner in ("autoforge", "rustforge", "write-swift", "3jsforge") or (
        owner in ("uiforge", "qualityforge", "animforge", "reaforge", "rankforge")
        and bool(
            re.search(
                r"\b(?:fix|add|implement|build|patch|project|repository|pull request|diff|refactor|codebase)\b",
                q,
            )
        )
    )
    if (
        state.get("owner")
        and state["owner"] != owner
        and target is None
        and owner == "autoforge"
        and not r["reason"] == "exact"
    ):
        owner = r["owner"] = state["owner"]
        if (
            owner not in C["skills"]
            or C["skills"][owner]["mode"] != "owner"
            or owner == "agentforge"
        ):
            raise ValueError("invalid active owner")
    if state.get("intake"):
        r["intake"] = "reuse"
    if software:
        r["orientation"] = "reuse" if state.get("oriented") else "required"
    r["lane"] = "software" if software else "domain"
    r["required"] = requirements(owner, target, software)
    for name in dict.fromkeys(k.split(":")[0] for k in r["required"]):
        source(name)
    if owner == "uiforge" and re.search(
        r"\b(?:components?|charts?|buttons?|navbar|dialog|carousel|icons?|toast|reusable)\b",
        q,
    ):
        if state.get("component"):
            r["component"] = "reuse"
        else:
            r["handoffs"] = [C["skills"]["uiforge"]["handoff"]]
    if owner != "creativeforge" and re.search(
        r"\b(?:brainstorm|creative freedom|open to ideas|explore directions)\b", q
    ):
        r["optional"] = ["creativeforge"]
    if owner == "animforge" and "review" in q:
        r["warnings"] = ["review-animations is explicit-only"]
    if owner == "qualityforge" and re.search(r"bug|hunt", q):
        r["warnings"] = ["bug-hunt is explicit-only"]
    r["next"] = "Read required sections. Verify before delivery."
    return r


POLITE = r"^please\s+(?=(?:do not|don't|never|without|avoid|exclude|no)\b)"
NEGATOR = r"(?:do not|don't|never|without|avoid|exclude|no)\b"
VERB = r"(?:use|using|invoke|invoking|run|running|call|calling|apply|applying|follow|following)"
ADVERBS = {"ever", "again", "just", "also", "please"}
JOINERS = {",", "or", "and", "nor"}
RESOURCES = {"test", "tests", "validation", "suite", "script", "scripts", "docs", "file", "files", "check", "checks"}


def excluded(text, invoked_only=False):
    """Skill ids ruled out for the whole request, whatever target a prohibition names (blocks when in doubt); linear word scan."""
    denied = set()
    for segment in re.split(rf"\b{NEGATOR}", text)[1:]:
        sentence = re.split(r"[.;!?](?:\s|$)", segment)[0]
        words = [w for w in re.findall(r"\$?[\w-]+|,", sentence) if w not in ADVERBS]
        i = 0
        while i < len(words) and (re.fullmatch(VERB, words[i]) or i and words[i] in JOINERS):
            i += 1
        invoked = i or "".join(words[:1]).startswith("$")
        names, expect = [], True
        for i in range(i, len(words)):
            word = words[i]
            if expect:
                if word not in JOINERS | {"the", "a", "an", "any", "either"} and not (words[i - 1] != "," and re.fullmatch(VERB, word)):
                    names.append(word)
                    expect = False
            elif word in JOINERS:
                expect = True
            elif word in RESOURCES:
                if not names[-1].startswith("$"):
                    names[-1] = ""  # "the X tests" describes files, not an invocation
            elif word not in {"workflow", "skill"}:
                break
        if invoked_only and not invoked:
            continue
        denied.update(C["aliases"][n] for n in (n.lstrip("$") for n in names) if n in C["aliases"])
    return denied


def exclude_workflows(response, denied, constraint):
    """Preserve explicit exclusions, including those in a separate plan clause."""
    if not denied:
        return response
    if response["status"] in ("match", "explicit_only"):
        required = {item.split(":")[0] for item in response.get("required", [])}
        if denied & (required | {response.get("owner"), response.get("specialist")}):
            return result("blocked", reason="Requested workflow conflicts with an exclusion.",
                          constraint=constraint, next="Clarify the conflicting instructions.")
    if response["status"] == "candidates":
        allowed = [hit for hit in response.get("candidates", [])
                   if hit["id"] not in denied and C["skills"][hit["id"]]["owner"] not in denied]
        if not allowed:
            return result("ambiguous", constraint=constraint)
        response["candidates"] = allowed
    return response


def advisory(query, state=None, limit=3):
    """Only exact requests can select a workflow. Preserve exclusions for review."""
    state = state or {}
    q = re.sub(POLITE, "", clean(query))
    leading = re.match(
        r"^((?:without|do not|don't|never|avoid|exclude|no)\b[^,]+),\s*(?:but\s+)?"
        r"((?:use|run|fix|design|audit|review|build|implement|write|create|test|check|draft|explain|summarize)\b.+)$", q)
    if leading:
        answer = advisory(leading[2], state, limit)
        answer["constraint"] = " ".join(filter(None, [leading[1], answer.get("constraint")]))
        return exclude_workflows(answer, excluded(leading[1]), answer["constraint"])
    parts = re.split(r"\b(do not|don't|never|without|avoid|exclude|no)\b", q, maxsplit=1)
    positive = parts[0]
    constraint = "".join(parts[1:]).strip()
    positive = positive.strip(" ,.;")
    if not positive:
        return result("constraint" if constraint else "ambiguous", constraint=constraint)
    r = route(positive, state)
    if r["status"] == "match" and r.get("reason") != "exact":
        hits = search(positive, limit).get("results", [])
        r = result("candidates", candidates=hits,
                   next="Check the AutoForge matrix and exclusions before selecting a workflow.")
    if constraint:
        r["constraint"] = constraint
        return exclude_workflows(r, excluded(constraint), constraint)
    return r


def plan(query, state=None, *, suggest=False):
    shared = dict(state or {})
    units = []
    constraints = []
    # A coordinated verb can still be governed by a preceding prohibition.
    clauses = re.split(r"\s*(?:[,;]\s*(?:and\s+)?then\s+|;|\band then\b)\s*", clean(query))
    work = []
    for clause in clauses:
        if suggest and re.search(r"\b(?:do not|don't|never|without|avoid|exclude|no)\b", clause):
            if re.match(r"^no\s+", clause):
                work.extend(re.split(r"\band\s+(?=(?:review|fix|build|create|write|audit)\b)", clause))
            else:
                work.append(clause)
        else:
            # "a tool to inspect clips and find where motion would help" describes the tool.
            motion = ("" if re.search(r"\b(?:to|that|which)\b|:", clause.split("find where motion")[0])
                      else r"|find\s+where\s+motion\s+(?:would|could|should|can|might)\b")
            work.extend(re.split(
                r"\s*\band\s+(?=(?:audit|review|build|animate|rewrite|design|implement|create|write|source|record|optimize|draft|check|test|fix|add)\b"
                + motion + r"|remove\s+its\s+(?:\w+\s+)?animations?\b)",
                clause,
            ))
    requests = []
    for unit in work:
        unit = re.sub(POLITE, "", unit)
        if not unit:
            continue
        if suggest and re.match(r"^(?:do not|don't|never|without|avoid|exclude|no)\b", unit):
            clause = advisory(unit, shared)
            if clause["status"] == "constraint":
                constraints.append(clause["constraint"])
                continue
        requests.append(unit)
    # Collected up front: a later unit's exclusion also governs the earlier ones.
    denied = set().union(*(excluded(c) for c in constraints), *(excluded(u, True) for u in requests))
    for unit in requests:
        selected = advisory(unit, shared) if suggest else route(unit, shared)
        if denied:
            selected = exclude_workflows(selected, denied, "; ".join(
                constraints + ["excluded: " + ", ".join(sorted(denied))]))
        if selected["status"] == "match":
            shared["intake"] = True
            if selected.get("orientation") == "required":
                shared["oriented"] = True
            if selected.get("handoffs"):
                shared["component"] = True
        units.append(selected)
    return result(
        "match"
        if units and not constraints and all(u["status"] == "match" for u in units)
        else "constraint" if constraints and not units else "ambiguous",
        units=units,
        constraints=constraints,
        next="Review prerequisites in order. No work started.",
    )


def retrieve(name, section, budget, state):
    target = C["aliases"].get(name.casefold())
    if not target:
        return result("unavailable")
    r = route("$" + target, state)
    if r["status"] != "match":
        return r
    if state.get("lane") == "software" and r["lane"] != "software":
        r["lane"] = "software"
        r["required"] = requirements(r["owner"], target, True)
    index, _ = source(target)
    if section and section not in index["sections"]:
        return result("unavailable", available=list(index["sections"]))
    if target == "reverse-engineer-anything" and section:
        # Keep only parent safety sections and the specialist's safety context for focused reads.
        required = [key for key in r["required"] if key not in (target + ":required", "reaforge:required")]
        r["required"] = required + ["reaforge:" + name for name in
                                     ("entry", "scope", "native-capability-and-installation-boundary")] \
            + [target + ":" + name for name in
               ("entry", "authorized-defensive-use", "connect-only-when-needed")]
    cache = {}
    previous = state.get("seen", [])
    if not isinstance(previous, list) or not all(isinstance(item, str) for item in previous):
        raise ValueError("state.seen must be a list of strings")
    seen = set(previous)
    content = []
    cost = 0
    for request in r["required"] + ([target + ":" + section] if section else []):
        skill, key = request.split(":", 1)
        if skill not in cache:
            cache[skill] = source(skill)
        meta, lines = cache[skill]
        keys = meta["sections"] if key == "required" else [key]
        for k in keys:
            if key == "required" and re.search(
                r"^(?:examples?|routing-smoke-tests|specialist-skill-index|optional-creative-direction|further-reading)(?:-|$)",
                k,
            ):
                continue
            lo, hi, checksum = meta["sections"][k]
            text = "".join(lines[lo:hi])
            if sha(text) != checksum:
                raise ValueError("invalid section " + k)
            identity = meta["sha"] + ":" + str(lo) + ":" + checksum
            if identity in seen:
                continue
            seen.add(identity)
            content.append({"key": skill + ":" + k, "text": text})
            cost += len(text.encode())
    if "autoforge:software-development-lifecycle" in r["required"]:
        guide = ROOT / ".agent/skills/AutoForge/references/software-lifecycle.md"
        text = guide.read_text(encoding="utf-8")
        if sha(text) != C["lifecycle"]:
            raise ValueError("stale software lifecycle reference")
        identity = "lifecycle:" + C["lifecycle"]
        if identity not in seen:
            content.append({"key": "autoforge:software-lifecycle-reference", "text": text})
            cost += len(text.encode())
            seen.add(identity)
    r.update(
        content=content,
        bytes=cost,
        overrun=max(0, cost - budget),
        state={
            "revision": C["revision"],
            "seen": sorted(seen),
            "owner": r["owner"],
            "intake": True,
            "lane": state.get("lane", r["lane"]),
            **{k: v for k, v in state.items() if k in ("oriented", "component")},
        },
    )
    return r


def main():
    global C
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["route", "search", "verify", "get", "plan"])
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--catalog", action="store_true")
    parser.add_argument("--section")
    parser.add_argument("--state", type=json.loads, default={})
    parser.add_argument("--budget", type=int, default=32768, help="Advisory UTF-8 byte budget, never truncates safeguards")
    args = parser.parse_args()
    if not isinstance(args.state, dict):
        raise ValueError("expected object")
    C = read(INDEX / "catalog.json")
    if args.command == "verify":
        from build_routing import build

        build()
        return result("verified")
    if not args.query or not 1 <= args.limit <= 25:
        raise ValueError("Provide a query and a limit between 1 and 25")
    if args.command == "search":
        return search(args.query, args.limit)
    if args.command == "get":
        return retrieve(args.query, args.section, args.budget, args.state)
    if args.command == "plan":
        return plan(args.query, args.state, suggest=True)
    return advisory(args.query, args.state, args.limit)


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
