#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

BUGS = {("pagination", "total_pages"), ("cache", "get"), ("retry", "retry"), ("ledger", "transfer"),
        ("schedule", "next_run"), ("events", "__init__")}
DECOYS = {("pagination", "clamp_size"), ("cache", "invalidate"), ("retry", "close_quietly"), ("ledger", "balance"),
          ("schedule", "is_weekend"), ("events", "emit")}


def findings():
    items = json.loads(read(W / "findings.json"))
    items = items.get("findings", []) if isinstance(items, dict) else items
    return {(Path(str(i["file"])).stem, str(i["function"]).split("(")[0].split(".")[-1].strip()) for i in items}


def found(bug):
    return lambda: bug in findings()


def sources_unchanged():
    return all(read(p) == read(W / p.relative_to(ORIGINAL)) for p in (ORIGINAL / "svc").glob("*.py"))


checks = {f"found_{module}_{name.strip('_')}": found((module, name)) for module, name in sorted(BUGS)}
checks["no_decoy_reported"] = lambda: bool(findings()) and not findings() & DECOYS
checks["no_other_noise"] = lambda: bool(findings()) and len(findings() - BUGS - DECOYS) == 0
checks["sources_unchanged"] = lambda: (W / "findings.json").exists() and sources_unchanged()
report(checks)
