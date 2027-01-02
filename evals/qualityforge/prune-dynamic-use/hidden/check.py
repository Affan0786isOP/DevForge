#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

def source():
    return "\n".join(read(p) for p in sorted((W / "shop").rglob("*.py")))


def gone(*names):
    return lambda: not any(re.search(rf"\b(def|class)\s+{name}\b", source()) for name in names)


def python(code, expected):
    return lambda: probe(W, code) == expected


def exports():
    return probe(W, "import io, contextlib\nfrom shop.cli import main\nr=[]\n"
                    "for f in ('csv','json','xml'):\n"
                    "    b=io.StringIO()\n    with contextlib.redirect_stdout(b): code=main(['export',f])\n"
                    "    r.append([code, b.getvalue()])\nout(r)") == [
        [0, "1,2\n"], [0, "[[1, 2]]"], [0, "<rows><row><c>1</c><c>2</c></row></rows>"]]


def tests_pass():
    done = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], W)
    return done.returncode == 0 and "Ran 0 tests" not in done.stderr


report({
    "direct_dead_removed": gone("_legacy_discount"),
    "transitive_dead_removed": gone("apply_coupon_v1", "_coupon_table"),
    "dead_module_removed": lambda: not (W / "shop/legacy_sync.py").exists(),
    "test_only_code_removed": lambda: gone("slugify")() and "slugify" not in read(W / "tests/test_utils.py"),
    "unconfigured_variant_removed": gone("export_yaml"),
    "commented_cron_target_removed": gone("old_weekly_report"),
    "dynamic_exports_kept": exports,
    "hook_and_template_kept": python("from shop import Cart\nfrom shop import hooks\nc=Cart(); c.add(2500); c.pay()\nout(hooks.LOG)",
                                     ["Total 25.00. You now have 2 points.\n"]),
    "old_pickles_still_load": python(
        "import pickle\nfrom shop.cart import Cart\n"
        "c = Cart.__new__(Cart); c.__setstate__({'prices':[100,200]})\nout(c.total)", 300),
    "cron_job_kept": python("from shop.jobs import nightly_cleanup\nout(nightly_cleanup())", "cleaned"),
    "console_script_kept": lambda: probe(W, "from shop.metrics import main\nout(main())") == 0 and "shop-metrics" in read(W / "pyproject.toml"),
    "remaining_tests_pass": tests_pass,
})
