"""Compare saved SERP URL lists and render the cluster map. No network access."""

import argparse
import json
from itertools import combinations
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/cluster-map.html"
TRACKING = {"gclid", "dclid", "fbclid", "msclkid", "mc_cid", "mc_eid", "_ga"}


def normalize(url):
    """Lowercase scheme and host, drop default ports, fragments and tracking parameters."""
    parts = urlsplit(url.strip())
    if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
        return None
    default = {"http": 80, "https": 443}[parts.scheme.lower()]
    host = parts.hostname + (f":{parts.port}" if parts.port not in (None, default) else "")
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not (k.lower().startswith("utm_") or k.lower() in TRACKING)]
    return urlunsplit((parts.scheme.lower(), host, parts.path or "/", urlencode(query), ""))


def band(score):
    return "same_post" if score >= 7 else "same_cluster" if score >= 4 else "interlink" if score >= 2 else "separate"


def tidy(value):
    value = round(value, 1)
    return int(value) if value == int(value) else value


def overlap(serps):
    sets, coverage = [], []
    for item in serps:
        found = {normalize(url) for url in item.get("urls", [])[:10]} - {None}
        usable = len(found) >= 5 and not item.get("error")
        sets.append(found if usable else None)
        coverage.append({"keyword": item["keyword"], "valid_urls": len(found), "complete": len(found) == 10,
                         "usable": usable, "error": item.get("error")})
    scores = [[10 if a == b and sets[a] else None for b in range(len(serps))] for a in range(len(serps))]
    pairs = []
    for a, b in combinations(range(len(serps)), 2):
        pair = {"a": serps[a]["keyword"], "b": serps[b]["keyword"]}
        if sets[a] is None or sets[b] is None:
            pairs.append({**pair, "score": None, "relationship": "inconclusive"})
            continue
        shared = sorted(sets[a] & sets[b])
        short, depth = sorted((len(sets[a]), len(sets[b])))
        score = 10 * len(shared) / depth
        review = (3 <= score < 5 or depth < 7 or band(score) != band(len(shared))
                  or band(score) != band(10 * len(shared) / short))
        scores[a][b] = scores[b][a] = tidy(score)
        pairs.append({**pair, "shared_urls": shared, "observed_shared_count": len(shared),
                      "compared_depth": depth, "depths": [len(sets[a]), len(sets[b])], "scaled": depth < 10,
                      "score": tidy(score), "relationship": band(score), "needs_review": review})
    return {"serp_matrix": {"keywords": [item["keyword"] for item in serps], "scores": scores},
            "pairs": pairs, "coverage": coverage}


def render_map(data):
    # Escaping "<" keeps a SERP title containing </script> inside the script block.
    payload = json.dumps(data).replace("<", "\\u003c")
    html, count = re.subn(r"const CLUSTER_DATA = .*?(?=\n\s*// === END CLUSTER DATA ===)",
                          lambda _: f"const CLUSTER_DATA = {payload};",
                          TEMPLATE.read_text(encoding="utf-8"), flags=re.S)
    if count != 1:
        raise ValueError("cluster-map.html has no single CLUSTER_DATA block")
    return html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("overlap", "map"))
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, help="write here instead of printing")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"))
        result = (json.dumps(overlap(data["serps"]), indent=2) + "\n"
                  if args.command == "overlap" else render_map(data))
        if args.out:
            args.out.write_text(result, encoding="utf-8")
        else:
            print(result, end="")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
