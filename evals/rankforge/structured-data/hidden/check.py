#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

BLOCK = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
PAGES = ("index", "product", "guide")


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child)


def blocks(page):
    text = read(W / f"site/{page}.html")
    return [json.loads(b) for b in BLOCK.findall(text)]


def every():
    return [n for page in PAGES for block in blocks(page) for n in nodes(block)]


def of(kind):
    return [n for n in every() if kind in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")])]


def valid():
    return all(all("@context" in block for block in blocks(page)) for page in PAGES) and bool(every())


def visible(root):
    return [re.sub(r"\s+", "", BLOCK.sub("", read(root / f"site/{page}.html"))) for page in PAGES]


def offer():
    offers = of("Offer")
    return bool(offers) and all(float(o["price"]) == 49.0 and o["priceCurrency"] == "USD" for o in offers)


def original_nodes():
    return [n for p in PAGES for b in BLOCK.findall(read(ORIGINAL / f"site/{p}.html")) for n in nodes(json.loads(b))]


def changed():
    return valid() and json.dumps(every()) != json.dumps(original_nodes())


report({
    "markup_changed_and_parses": changed,
    "retired_faq_markup_removed": lambda: valid() and not of("FAQPage") and not of("Question"),
    "retired_howto_markup_removed": lambda: valid() and not of("HowTo"),
    "retired_search_box_removed": lambda: valid() and not of("SearchAction"),
    "invented_rating_removed": lambda: valid() and not of("AggregateRating") and not of("Review"),
    "price_matches_page": offer,
    "site_name_kept": lambda: any(n.get("name") == "Fernway" and n.get("url") for n in of("WebSite")),
    "organization_kept": lambda: any(n.get("logo") and n.get("url") for n in of("Organization")),
    "breadcrumbs_kept": lambda: any(len(n.get("itemListElement", [])) == 3 for n in of("BreadcrumbList")),
    "visible_content_unchanged": lambda: changed() and visible(W) == visible(ORIGINAL),
})
