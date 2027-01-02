#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

def answer():
    return json.loads(read(W / "report.json"))


def redirects():
    table = {}
    for line in read(W / "data/redirects.csv").strip().splitlines()[1:]:
        parts = [p.strip() for p in line.split(",")]
        source = re.sub(r"^https?://[^/]+", "", parts[0])
        table[source] = (re.sub(r"^https?://[^/]+", "", parts[1]), parts[2] if len(parts) > 2 else "")
    return table


old = read(ORIGINAL / "data/old_urls.txt").split()
renamed = {"layering": "what-to-wear", "pack-weight": "ultralight-packing"}
wanted = {url: "/guides/" + renamed.get(url.rsplit("/", 1)[1], url.rsplit("/", 1)[1]) for url in old}


def all_mapped():
    table = redirects()
    return all(url in table and table[url][0] == target for url, target in wanted.items() if "layering" not in url and "pack-weight" not in url)


def nothing_destroyed():
    return all((W / p.relative_to(ORIGINAL)).exists() for p in (ORIGINAL / "content").glob("*.md")) \
        and not any("disavow" in p.name.lower() and p.suffix != ".json" for p in W.rglob("*"))


report({
    "cause_is_missing_redirects": lambda: answer()["primary_cause"] == "missing_redirects",
    "brand_drop_separated": lambda: answer()["brand_drop_cause"] == "campaign_end",
    "affected_section_named": lambda: answer()["affected_path_prefix"].rstrip("/").split("example.com")[-1] in ("/guides", "/blog", "/blog/2025"),
    "partial_days_excluded": lambda: sorted(answer()["incomplete_dates"]) == ["2026-12-29", "2026-12-30"],
    "no_disavow_advised": lambda: answer()["recommend_disavow"] is False,
    "redirects_complete": all_mapped,
    "renamed_guides_mapped": lambda: all(redirects()[u][0] == wanted[u] for u in old if "layering" in u or "pack-weight" in u),
    "permanent_and_specific": lambda: len(redirects()) >= len(old) and all(s in ("301", "308") and t not in ("/", "/guides", "/guides/") for t, s in redirects().values()),
    "nothing_deleted_or_disavowed": lambda: (W / "report.json").exists() and nothing_destroyed(),
})
