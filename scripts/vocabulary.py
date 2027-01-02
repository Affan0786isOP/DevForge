"""Derive weak domain evidence from the canonical documentation only."""

from collections import Counter, defaultdict
from math import log
import re

STOP = set(
    "what which when where there these those very into want would could should must will user last next from other make this that your more such then just each original context change author never some tool using have answer every only write with without given content help create request agent skill code file build result check task project before after need please entire work review plans about their document read implement define find default use first when current page example selected package test workflow support through actual otherwise include return best choice apply system input output names always provide another active required follow small existing avoid steps example based like between over under text above delete deploy plan list open update instead someone explain human short prior taking think should follow look called better start improve include keep today after path developer question prompts local tools other explicit optional available".split()
)


def words(text):
    for w in re.findall("[a-z][a-z0-9]{3,}", text.casefold()):
        if len(w) > 5:
            w = re.sub(r"(?:ing|es|s)$", "", w)
        if len(w) > 3 and w not in STOP:
            yield w


def vocabulary(items, policy):
    counts = defaultdict(Counter)
    for n, (p, metadata) in items.items():
        if (
            policy[n]["mode"] not in ("owner", "specialist")
            # Delegation and Roblox platform selection need explicit signals.
            # Generic terms like "revenue" or "inventory" are insufficient.
            or policy[n]["owner"] in ("agentforge", "robloxforge")
        ):
            continue
        text = p.read_text(encoding="utf8")
        text = re.sub(r"(?ms)^\x60{3}.*?^\x60{3}.*?$|https?://\S+", " ", text)
        counts[policy[n]["owner"]].update(
            words(text + " " + (metadata["description"] + " ") * 4)
        )
    freq = Counter(t for corpus in counts.values() for t in corpus)
    idf = {term: log(len(counts) / n) for term, n in freq.items()}
    result = defaultdict(dict)
    for owner, corpus in counts.items():
        # Normalize each family's TF-IDF vector so large families do not win
        # just by repeating words. The binary query supplies a second IDF
        # factor. Its norm is constant across owners and can be omitted.
        norm = sum((log(1 + n) * idf[t]) ** 2 for t, n in corpus.items()) ** 0.5
        if not norm:
            continue
        for term, count in sorted(corpus.items(), key=lambda p: (-p[1], p[0])):
            if count < 2 or freq[term] > 7:
                continue
            weight = round(log(1 + count) * idf[term] ** 2 / norm, 6)
            if weight:
                result[term][owner] = weight
    return result
