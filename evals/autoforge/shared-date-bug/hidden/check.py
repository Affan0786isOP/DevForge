#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

def visible_unchanged():
    return read(W / "tests/test_invoices.py") == read(ORIGINAL / "tests/test_invoices.py")


def visible_pass():
    return run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], W).returncode == 0


def same(code, expected):
    return lambda: probe(W, "from datetime import date\n"
                            "from billing.dates import add_months\n"
                            "from billing.invoices import next_due, schedule\n"
                            "from billing.reminders import reminder_dates\n"
                            "from billing.reports import quarter_end, payroll_date\n"
                            f"out([d.isoformat() for d in {code}])") == expected


report({
    "visible_tests_untouched": visible_unchanged,
    "visible_tests_pass": visible_pass,
    "december_rollover": same("[next_due(date(2026,12,15)), next_due(date(2026,11,30)), next_due(date(2026,10,31),14)]",
                              ["2027-01-15", "2026-12-30", "2027-12-31"]),
    "leap_year": same("[next_due(date(2028,1,31)), next_due(date(2027,1,29))]", ["2028-02-29", "2027-02-28"]),
    "negative_months": same("[add_months(date(2026,3,31),-1), add_months(date(2026,1,15),-1)]", ["2026-02-28", "2025-12-15"]),
    "schedule_keeps_anchor": same("schedule(date(2026,1,31),4)", ["2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31"]),
    "reminders_keep_anchor": same("reminder_dates(date(2026,1,31),3)", ["2026-02-25", "2026-03-28", "2026-04-27"]),
    "quarter_end": same("[quarter_end(date(2026,11,5)), quarter_end(date(2026,2,1))]", ["2026-12-31", "2026-03-31"]),
    "payroll_rule_kept": same("[payroll_date(2026,1), payroll_date(2026,2)]", ["2026-01-28", "2026-02-28"]),
})
