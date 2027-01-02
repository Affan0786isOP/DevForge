#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

import xml.etree.ElementTree as ET

HOST = "https://www.example.com"


def groups():
    result, agents, open_group = {}, [], False
    for line in read(W / "public/robots.txt").splitlines():
        line = line.split("#")[0].strip()
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if open_group:
                agents, open_group = [], False
            agents.append(value.lower())
            result.setdefault(value.lower(), [])
        elif key in ("allow", "disallow"):
            open_group = True
            for agent in agents:
                result[agent].append((key == "allow", value))
    return result


def allowed(agent, path):
    table = groups()
    rules = table.get(agent.lower(), table.get("*", []))
    best = (0, True)
    for allow, pattern in rules:
        if pattern and re.match(re.escape(pattern).replace(r"\*", ".*").replace(r"\$", "$"), path):
            if len(pattern) > best[0] or (len(pattern) == best[0] and allow):
                best = (len(pattern), allow)
    return best[1]


def header_noindex(path):
    config = json.loads(read(W / "server/headers.json"))
    for rule in config["rules"]:
        pattern = "^" + re.escape(rule["source"]).replace(r"\*", ".*") + "$"
        if re.match(pattern, path):
            for key, value in rule["headers"].items():
                if key.lower() == "x-robots-tag" and re.search(r"noindex|\bnone\b", value):
                    return True
    return False


def meta_noindex(entry):
    head = probe(W / "build", f"import page\nout(page.head({entry!r}))")
    return bool(re.search(r"<meta[^>]+name=[\"'](robots|googlebot)[\"'][^>]+noindex", head))


def entries():
    return json.loads(read(ORIGINAL / "pages.json"))


def private(entry):
    return entry["path"].startswith("/drafts/") or entry["path"] == "/cart"


def noindex_everywhere_needed():
    return all(meta_noindex(e) or header_noindex(e["path"]) for e in entries() if private(e)) \
        and all(header_noindex(p) or meta_noindex({"path": p, "title": "x", "updated": "2026-01-01"}) for p in ("/drafts/new-page",))


def public_indexable():
    return not any(meta_noindex(e) or header_noindex(e["path"]) for e in entries() if not private(e))


def crawlable_for_noindex():
    return all(allowed("Googlebot", p) for p in ("/drafts/stoves", "/cart")) and noindex_everywhere_needed()


def search_allowed():
    return all(allowed(a, p) for a in ("Googlebot", "OAI-SearchBot", "Claude-SearchBot") for p in ("/", "/guides/tents"))


def sitemap():
    done = run([sys.executable, "-B", "build/sitemap.py"], W)
    assert done.returncode == 0, done.stderr
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    tree = ET.fromstring((W / "public/sitemap.xml").read_bytes())
    return {u.findtext(ns + "loc"): u.findtext(ns + "lastmod") for u in tree.findall(ns + "url")}


def sitemap_urls():
    return set(sitemap()) == {HOST + e["path"] for e in entries() if not private(e)}


def sitemap_dates():
    return sitemap() == {HOST + e["path"]: e["updated"] for e in entries() if not private(e)}


def canonical():
    head = probe(W / "build", f"import page\nout(page.head({entries()[1]!r}))")
    return f'href="{HOST}/guides/tents"' in head


report({
    "search_crawlers_allowed": search_allowed,
    "training_crawlers_blocked": lambda: search_allowed() and not any(allowed(a, "/guides/tents") for a in ("GPTBot", "ClaudeBot", "Google-Extended")),
    "private_pages_send_noindex": noindex_everywhere_needed,
    "noindex_can_be_crawled": crawlable_for_noindex,
    "staging_noindex_removed": public_indexable,
    "assets_crawlable": lambda: allowed("Googlebot", "/assets/site.css") and allowed("OAI-SearchBot", "/assets/site.css") and search_allowed(),
    "sitemap_lists_only_public_absolute_urls": sitemap_urls,
    "sitemap_dates_are_real": sitemap_dates,
    "sitemap_in_robots": lambda: f"sitemap: {HOST}/sitemap.xml" in read(W / "public/robots.txt").lower(),
    "canonical_is_absolute": canonical,
})
