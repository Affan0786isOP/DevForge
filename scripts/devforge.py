"""Offline, advisory DevForge lookup. No skill scripts are executed."""

import argparse, json, re, sys, hashlib
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__" and sys.flags.isolated:
    sys.path.insert(0, str(ROOT / "scripts"))
INDEX = ROOT / "routing/index"
DEFAULT_BUDGET = 32768
MAX_UNITS = 64
_sources = ContextVar("request_sources", default=None)


@contextmanager
def request_scope():
    """Share verified sources within one synchronous lookup request."""
    if _sources.get() is not None:
        yield
        return
    token = _sources.set({})
    try:
        yield
    finally:
        _sources.reset(token)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_cached(path):
    cache = _sources.get()
    if cache is None:
        return read(path)
    key = C["revision"], path
    if key not in cache:
        cache[key] = read(path)
    return cache[key]


_CLEAN_BASE = (
    r'(?ms)^[^\S\n]*>[^\n]*|~~~.*?(?:~~~|\Z)|\x60{3}.*?(?:\x60{3}|\Z)'
    r'|\x60[^\x60]*\x60|"[^"]*"|(?<!\w)\x27[^\x27]*\x27'
)
_CLEAN_TOKENS = {
    (True, True): re.compile(_CLEAN_BASE + r"|\u201c|\u2018"),
    (True, False): re.compile(_CLEAN_BASE + r"|\u201c"),
    (False, True): re.compile(_CLEAN_BASE + r"|\u2018"),
    (False, False): re.compile(_CLEAN_BASE),
}
_CLOSE_SQ = re.compile(r"\u2019(?!\w)")


def clean(query):
    # Track remaining closing curly quotes so unclosed openers never rescan the tail.
    out = []
    pos = 0
    last_dq = query.rfind("\u201d") if "\u201c" in query else -1
    last_sq = query.rfind("\u2019") if "\u2018" in query else -1
    has_sq_boundary = last_sq >= 0
    scan = _CLEAN_TOKENS[(last_dq >= 0, last_sq >= 0)]
    while m := scan.search(query, pos):
        start = m.start()
        ch = m.group()
        if ch == "\u201c":
            if m.end() <= last_dq:
                out.append(query[pos:start])
                out.append(" ")
                pos = query.find("\u201d", m.end()) + 1
            else:
                out.append(query[pos : m.end()])
                pos = m.end()
                last_dq = -1
                scan = _CLEAN_TOKENS[(False, last_sq >= 0)]
        elif ch == "\u2018":
            if m.end() <= last_sq:
                close_m = _CLOSE_SQ.search(query, m.end()) if has_sq_boundary else None
                if close_m:
                    end = close_m.end()
                else:
                    has_sq_boundary = False
                    end = last_sq + 1
                out.append(query[pos:start])
                out.append(" ")
                pos = end
            else:
                out.append(query[pos : m.end()])
                pos = m.end()
                last_sq = -1
                scan = _CLEAN_TOKENS[(last_dq >= 0, False)]
        else:
            out.append(query[pos:start])
            out.append(" ")
            pos = m.end()
    out.append(query[pos:])
    # Whitespace is collapsed so no later pattern rescans long runs of it.
    return " ".join(
        "".join(out)
        .replace("\u2019", "'")  # after quote stripping, so no new quoted spans appear
        .casefold()
        .split()
    )


def _has_pair(left, right, text):
    # Match A.*B sequentially so repeated A without B stays linear.
    pos = 0
    while m := left.search(text, pos):
        end = text.find("\n", m.end())
        if right.search(text, m.end(), len(text) if end < 0 else end):
            return True
        if end < 0:
            return False
        pos = end + 1
    return False


def _split_top_level(pattern):
    parts, start, depth, in_class, escaped = [], 0, 0, False, False
    for i, ch in enumerate(pattern):
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif in_class:
            if ch == "]":
                in_class = False
        elif ch == "[":
            in_class = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "|" and depth == 0:
            parts.append(pattern[start:i])
            start = i + 1
    parts.append(pattern[start:])
    return parts


@lru_cache(maxsize=None)
def _compile_rule(pattern):
    plain, pairs = [], []
    for part in _split_top_level(pattern):
        if part.count(".*") == 1:
            left, right = part.split(".*", 1)
            pairs.append((re.compile(r"\b(?:" + left + ")"), re.compile("(?:" + right + r")\b")))
        else:
            plain.append(part)
    fast = re.compile(r"\b(?:" + "|".join(plain) + r")\b") if plain else None
    return fast, tuple(pairs)


_ANIMATED = re.compile("animated")
_CHART = re.compile("chart")
_DIAG1_LEFT = re.compile(r"\b(?:diagnos\w*|analy[sz]\w*|audit)\b")
_DIAG1_RIGHT = re.compile(r"(?:transcript|previous agent session|conversation log)")
_DIAG2_LEFT = re.compile(r"(?:diagnos|analy[sz])")
_DIAG2_RIGHT = re.compile(r"(?:transcript|agent session|conversation log)")
_DESIGN_LEFT = re.compile(r"\b(?:design|create|make|build|add)\b")
_DESIGN_RIGHT = re.compile(r"\b(?:chart|component|button)s?\b")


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
        fast, pairs = _compile_rule(pattern)
        candidate = q
        # A GSAP timeline alone describes playback. Preserve explicit video cues.
        if name == "demoforge" and re.search(r"\b(?:gsap|scrolltrigger)\b", q):
            candidate = re.sub(r"\b(?:timelines?|keyframes?)\b", "", q)
        if (fast and fast.search(candidate)) or any(_has_pair(left, right, candidate) for left, right in pairs):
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
    if "uiforge" in scores and _has_pair(_ANIMATED, _CHART, q):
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
    if _has_pair(_DIAG1_LEFT, _DIAG1_RIGHT, q):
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
        or _has_pair(_DIAG2_LEFT, _DIAG2_RIGHT, q)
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
        and _has_pair(_DESIGN_LEFT, _DESIGN_RIGHT, q)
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
        descriptions = read_cached(INDEX / "owners.json")
        owners = sorted(
            descriptions,
            key=lambda n: -len(words & set(descriptions[n].lower().split())),
        )[:2]
    hits = []
    for owner in owners:
        for n, row in read_cached(INDEX / "families" / (owner + ".json")).items():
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


def verified_source(name):
    cache = _sources.get()
    key = C["revision"], name
    if cache is None:
        return source(name)
    if key not in cache:
        cache[key] = source(name)
    return cache[key]


LIFECYCLE = "autoforge:software-development-lifecycle"
LIFECYCLE_REFERENCE = "autoforge:software-lifecycle-reference"
SOFTWARE_OWNERS = {"autoforge", "rustforge", "write-swift", "3jsforge"}


def requirements(owner, target, software):
    required = []
    for n in dict.fromkeys(["autoforge", owner, target]):
        if not n:
            continue
        meta, _ = verified_source(n)
        keys = C["skills"][n].get("required")
        if keys is None:
            required.append(n + ":required")
            continue
        for key in sorted(keys, key=lambda key: meta["sections"][key][0]):
            request = n + ":" + key
            if request != LIFECYCLE or software:
                required.append(request)
    return required


def task_state(state):
    if state is None:
        return {}
    if not isinstance(state, dict):
        raise ValueError("expected state object")
    for key in ("intake", "oriented", "dispatch_selected", "dispatch_authorized",
                "scope_changed", "context_lost", "project_changed"):
        if key in state and not isinstance(state[key], bool):
            raise ValueError(f"state.{key} must be boolean")
    if "lane" in state and state["lane"] not in ("domain", "software"):
        raise ValueError("invalid state lane")
    if "owner" in state and (not isinstance(state["owner"], str) or state["owner"] not in C["skills"]):
        raise ValueError("invalid state owner")
    if "component" in state and not isinstance(state["component"], (bool, dict)):
        raise ValueError("expected component record or boolean")
    component = state.get("component")
    if isinstance(component, dict):
        # A bridge dry run alone does not confirm that the host checks passed.
        if (component.get("completed") is not True
                or component.get("status", "selected") not in ("selected", "success", "completed")
                or not all(isinstance(component.get(k), str) and component[k].strip()
                           for k in ("id", "revision"))):
            state = dict(state, component=False)
    previous = state.get("seen", [])
    if not isinstance(previous, list) or not all(isinstance(item, str) for item in previous):
        raise ValueError("state.seen must be a list of strings")
    if previous and not state.get("revision"):
        raise ValueError("missing state revision")
    if state.get("revision", C["revision"]) != C["revision"]:
        raise ValueError("stale task")
    for token in previous:
        if token == "lifecycle=1" or re.fullmatch(r"(?:lifecycle|[a-f0-9]{64}:\d+):[a-f0-9]{64}", token):
            continue
        skill, _, mask = token.partition("=")
        if skill not in C["skills"] or not re.fullmatch(r"[a-f0-9]+", mask):
            raise ValueError("invalid section reuse")
    # The caller supplies the current selection to get. A reset revokes reuse
    # and dispatch decisions, without dropping that selection's software gate.
    if state.get("context_lost") or state.get("project_changed") or state.get("scope_changed"):
        current = {key: state[key] for key in ("owner", "lane") if key in state}
        if state.get("oriented") and not (state.get("context_lost") or state.get("project_changed")):
            current["oriented"] = True
        return current
    return state


def software_work(owner, target, query):
    if owner not in ("uiforge", "qualityforge", "animforge", "reaforge", "rankforge", "robloxforge", "ask-sonner", "screenshot-driven-ui"):
        return False
    # In "review the patch" the patch is evidence. "Review and patch" requests work.
    action = r"(?:fix|add|implement|build|patch|refactor|integrate|code|edit|update|write|create|make)"
    requested = re.search(rf"(?:^|[:,] |\b(?:and|then|to) )(?:also )?({action})\b", query)
    if re.search(r"\b(?:review|audit|inspect)\b", query) and not requested:
        return False
    if requested and requested[1] in ("implement", "integrate", "patch", "refactor", "fix", "code", "edit", "update"):
        return True
    # Ignore only the design deliverable, preserving any separate implementation action.
    framework = r"(?:react|luau|vue|svelte|next\.js|angular|roblox studio)"
    query = re.sub(
        r"\b(?:create|make|build|add|write) (?:(?:a|an|the|this|some) )?"
        r"(?:(?!(?:from|using|matching|like|per)\b)[\w-]+ ){0,2}(?:mockups?|wireframes?)\b"
        rf"(?! (?:in|using|with) {framework}\b)", "", query)
    return bool(target == "robloxforge-studio" or re.search(
        r"\b(?:fix|add|build|implement|integrate|patch|refactor)\b"
        rf"|\b(?:create|make|write|set up)\b.{{0,80}}\b{framework}\b",
        query))


@request_scope()
def route(query, state=None):
    state = task_state(state)
    q = clean(query)
    parts = re.split(rf"\b({NEGATION})\b", q, maxsplit=1)
    constraint = "".join(parts[1:]).strip()
    denied = excluded(constraint)
    if not denied:
        return select_route(query, state)
    positive = parts[0].strip(" ,.;")
    if not positive:
        return result("constraint", constraint=constraint)
    answer = select_route(positive, state)
    answer["constraint"] = constraint
    return exclude_workflows(answer, denied, constraint)


def select_route(query, state, *, lane=None):
    r = select(query, state)
    if r["status"] != "match":
        return r
    q = clean(query)
    owner = r["owner"]
    target = r.get("specialist")
    software = (owner in SOFTWARE_OWNERS or lane == "software"
                or (lane != "domain" and software_work(owner, target, q)))
    if state.get("intake") is True:
        r["intake"] = "reuse"
    if software:
        r["orientation"] = "reuse" if state.get("oriented") is True else "required"
    r["lane"] = "software" if software else "domain"
    r["required"] = requirements(owner, target, software)
    if owner == "uiforge" and (software or target == "pick-ui-library") and re.search(
        r"\b(?:components?|charts?|buttons?|navbar|dialog|carousel|icons?|toast|reusable|dashboard)\b",
        q,
    ):
        if state.get("component"):
            r["component"] = "reuse"
        else:
            r["handoffs"] = [C["skills"]["uiforge"]["handoff"]]
    if owner != "creativeforge" and target not in ("pixel-perfect", "web-design-guidelines") and re.search(
        r"\b(?:brainstorm|creative freedom|open to ideas|explore directions)\b", q
    ) and not re.search(
        r"\b(?:fix|bug|security|accessibility|audit|review|approved|pixel-perfect|exact match|fixed reference|technical writing|rewrite)\b"
        r"|\b(?:screenshot|reference|mockup|design)\b.{0,80}\bexactly\b"
        r"|\b(?:exact (?:screenshot|reference|mockup|design)|pixel[ -]for[ -]pixel)\b", q
    ):
        r["optional"] = ["creativeforge"]
    if owner == "animforge" and "review" in q:
        r["warnings"] = ["review-animations is explicit-only"]
    if owner == "qualityforge" and re.search(r"bug|hunt", q):
        r["warnings"] = ["bug-hunt is explicit-only"]
    opt_ins = C["skills"][owner].get("specialist_opt_ins", [])
    for name in opt_ins:
        if target is None or target == name:
            r.setdefault("warnings", []).append(f"{name} requires an explicit request. {C['skills'][name]['opt_in']}")
    r["next"] = "Read required sections. Verify before delivery."
    return r


NEGATION = r"(?:do not|don't|never|without|avoid|exclude|no|not(?=\s+\$\d*[a-z]{2}))"  # bare "not" only before an explicit $name, never a price
POLITE = rf"^please\s+(?={NEGATION}\b)"
NEGATOR = NEGATION + r"\b"
VERB = r"(?:use|using|invoke|invoking|run|running|call|calling|apply|applying|follow|following)"
ADVERBS = {"ever", "again", "just", "also", "please"}
JOINERS = {",", "or", "and", "nor"}
RESOURCES = {"test", "tests", "validation", "suite", "script", "scripts", "docs", "file", "files", "check", "checks"}
GLOBAL_SCOPE = re.compile(r"(?:(?:for|in|across|throughout) (?:the |this )?(?:entire |whole )?(?:project|task|request)"
                          r"|(?:project|task|request)[ -]wide)(?=$| ,| (?:and|but|or)\b)")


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
        # Bare names normally apply only to this unit, unless explicitly scoped globally.
        if invoked_only and not invoked and not GLOBAL_SCOPE.match(" ".join(words[i:i + 5])):
            continue
        for name in (n.lstrip("$") for n in names):
            if name == "componentforge":
                denied.add(name)
            elif name in C["aliases"]:
                denied.add(C["aliases"][name])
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
        if "componentforge" in denied:
            response.pop("handoffs", None)
            response.pop("component", None)
        if "optional" in response:
            response["optional"] = [name for name in response["optional"] if name not in denied]
            if not response["optional"]:
                del response["optional"]
    if response["status"] == "candidates":
        allowed = [hit for hit in response.get("candidates", [])
                   if hit["id"] not in denied and C["skills"][hit["id"]]["owner"] not in denied]
        if not allowed:
            return result("ambiguous", constraint=constraint)
        response["candidates"] = allowed
    return response


@request_scope()
def advisory(query, state=None, limit=3):
    """Only exact requests can select a workflow. Preserve exclusions for review."""
    state = task_state(state)
    q = re.sub(POLITE, "", clean(query))
    leading = re.match(
        rf"^({NEGATION}\b[^,]+),\s*(?:but\s+)?"
        r"((?:use|run|fix|design|audit|review|build|implement|write|create|test|check|draft|explain|summarize)\b.+)$", q)
    if leading:
        answer = advisory(leading[2], state, limit)
        answer["constraint"] = " ".join(filter(None, [leading[1], answer.get("constraint")]))
        return exclude_workflows(answer, excluded(leading[1]), answer["constraint"])
    parts = re.split(rf"\b({NEGATION})\b", q, maxsplit=1)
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


@request_scope()
def plan(query, state=None, *, suggest=False):
    shared = dict(task_state(state))
    units = []
    constraints = []
    # A coordinated verb can still be governed by a preceding prohibition.
    clauses = re.split(r"\s*(?:[,;]\s*(?:and\s+)?then\s+|;|\band then\b)\s*", clean(query))
    work = []
    for clause in clauses:
        if suggest and re.search(rf"\b{NEGATION}\b", clause):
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
        if re.match(rf"^{NEGATION}\b", unit) and (suggest or excluded(unit)):
            clause = advisory(unit, shared)
            if clause["status"] == "constraint":
                constraints.append(clause["constraint"])
                continue
        requests.append(unit)
        if len(requests) > MAX_UNITS:
            raise ValueError(
                f"Request splits into too many parts (at most {MAX_UNITS}). Split it into smaller requests."
            )
    # Collected up front: a later unit's exclusion also governs the earlier ones.
    denied = set().union(*(excluded(c) for c in constraints), *(excluded(u, True) for u in requests))
    for i, unit in enumerate(requests):
        if i:
            shared.pop("dispatch_selected", None)
            shared.pop("dispatch_authorized", None)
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


@request_scope()
def retrieve(name, section, budget, state):
    state = task_state(state)
    target = C["aliases"].get(name.casefold())
    if not target:
        return result("unavailable")
    # A lane hint describes the selected owner for this get, never a new query.
    owner = C["skills"][target]["owner"]
    lane = state.get("lane") if state.get("owner", owner) == owner else None
    r = select_route("$" + target, state, lane=lane)
    if r["status"] != "match":
        return r
    index, _ = verified_source(target)
    if section and section not in index["sections"]:
        return result("unavailable", available=list(index["sections"]))
    if section:
        r["required"] = [
            selected
            for request in r["required"]
            for selected in focused_requirement(request, target)
        ]
    requested = {}
    for request in r["required"] + ([target + ":" + section] if section else []):
        skill, key = request.split(":", 1)
        requested.setdefault(skill, []).append(key)
    seen = set(state.get("seen", []))
    content = []
    for skill, keys in requested.items():
        meta, lines = verified_source(skill)
        offsets = sorted({entry[0] for entry in meta["sections"].values()})
        bits = {lo: 1 << i for i, lo in enumerate(offsets)}
        mask = 0
        for token in sorted(seen):
            if token.startswith(skill + "="):
                value = token.split("=", 1)[1]
                if len(value) > (len(offsets) + 3) // 4:
                    raise ValueError("invalid section reuse for " + skill)
                mask |= int(value, 16)
                seen.remove(token)
        if mask >= 1 << len(offsets):
            raise ValueError("invalid section reuse for " + skill)
        if "required" in keys:
            keys = [k for k in keys if k != "required"] + [
                k for k in meta["sections"]
                if k not in C["skills"][skill].get("sections", {}) and not re.search(
                    r"^(?:examples?|routing-smoke-tests|further-reading)(?:-|$)", k
                )
            ]
        for k in sorted(dict.fromkeys(keys), key=lambda key: meta["sections"][key][0]):
            lo, hi, checksum = meta["sections"][k]
            text = "".join(lines[lo:hi])
            if sha(text) != checksum:
                raise ValueError("invalid section " + k)
            identity = meta["sha"] + ":" + str(lo) + ":" + checksum
            key = skill + ":" + k
            if not (mask & bits[lo] or identity in seen):
                content.append({"key": key, "text": text})
            seen.discard(identity)
            mask |= bits[lo]
            if key == LIFECYCLE:
                append_lifecycle(seen, content)
        if mask:
            seen.add(f"{skill}={mask:x}")
    cost = sum(len(item["text"].encode()) for item in content)
    r.update(
        content=content,
        bytes=cost,
        overrun=max(0, cost - budget),
        state={
            "revision": C["revision"],
            "seen": sorted(seen),
            "owner": r["owner"],
            "intake": True,
            "lane": r["lane"],
            **{k: v for k, v in state.items() if k in ("oriented", "component")},
        },
    )
    return r


def focused_requirement(request, target):
    skill, key = request.split(":", 1)
    group = C["skills"][target].get("focused", {}).get(skill)
    return [skill + ":" + key for key in group] if key == "required" and group else [request]


@request_scope()
def append_lifecycle(seen, content):
    guide = ROOT / ".agent/skills/AutoForge/references/software-lifecycle.md"
    cache = _sources.get()
    key = C["revision"], guide
    if key not in cache:
        text = guide.read_text(encoding="utf-8")
        if sha(text) != C["lifecycle"]:
            raise ValueError("stale software lifecycle reference")
        cache[key] = text
    legacy = "lifecycle:" + C["lifecycle"]
    if "lifecycle=1" not in seen and legacy not in seen:
        content.append({"key": LIFECYCLE_REFERENCE, "text": cache[key]})
    seen.discard(legacy)
    seen.add("lifecycle=1")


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
    parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET, help="Advisory UTF-8 byte budget, never truncates safeguards")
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
