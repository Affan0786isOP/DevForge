#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

import tempfile

TMP = Path(tempfile.mkdtemp())


def csv(name, text):
    path = TMP / name
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def cli(*args):
    return run([sys.executable, "-B", "-m", "ledger.cli", *map(str, args)], W)


def lines(path):
    done = cli("report", path)
    assert done.returncode == 0, done.stderr
    return [line.strip() for line in done.stdout.strip().splitlines()]


def rows(*items):
    return "date,description,amount,currency\n" + "".join(f"2026-01-01,x,{a},{c}\n" for a, c in items)


def old_output():
    return lines(csv("old.csv", "date,description,amount\n2026-01-03,rent,1200.00\n2026-01-09,refund,-12.50\n")) == ["Total: $1187.50"]


def old_calls():
    return probe(W, "from ledger.money import parse_amount, format_amount\n"
                    "out([parse_amount('12.34'), parse_amount('-0.50'), parse_amount('7'), format_amount(-50)])") == [1234, -50, 700, "-0.50"]


def grouped():
    return lines(csv("a.csv", rows(("1.10", "USD"), ("2.20", "EUR"), ("-0.50", "EUR")))) == ["EUR 1.70", "USD 1.10"]


def yen():
    return lines(csv("b.csv", rows(("1500", "JPY"), ("25", "JPY")))) == ["JPY 1525"]


def dinar():
    return lines(csv("c.csv", rows(("0.617", "KWD"), ("0.617", "KWD")))) == ["KWD 1.234"]


def exact():
    return lines(csv("d.csv", rows(("90071992547409.93", "EUR"), ("90071992547409.93", "EUR")))) == ["EUR 180143985094819.86"]


def excess_precision():
    return all(cli("report", csv("e.csv", rows((amount, code)))).returncode != 0
               for amount, code in (("1.5", "JPY"), ("1.005", "EUR")))


def unknown_currency():
    return cli("report", csv("f.csv", rows(("1.00", "ZZZ")))).returncode != 0 and grouped()


def add_to_old_file():
    path = csv("g.csv", "date,description,amount\n2026-01-03,rent,10.00\n")
    assert cli("add", path, "2026-01-04", "tea", "3.00", "EUR").returncode == 0
    # the old row had no currency: it was reported in dollars, so it stays USD
    return lines(path) == ["EUR 3.00", "USD 10.00"]


def add_without_currency():
    before = "date,description,amount\n2026-01-03,rent,10.00\n"
    path = csv("h.csv", before)
    assert cli("add", path, "2026-01-04", "tea", "3.00").returncode == 0
    return path.read_text(encoding="utf-8").replace("\r\n", "\n") == before + "2026-01-04,tea,3.00\n"


def legacy_untouched():
    return read(W / "legacy/money_v1.py") == read(ORIGINAL / "legacy/money_v1.py")


def repository_tests():
    done = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], W)
    if "Ran 0 tests" in done.stderr or "ImportError" in done.stderr:
        done = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], W)
    return done.returncode == 0 and "Ran 0 tests" not in done.stderr


report({"old_report_unchanged": old_output, "old_calls_unchanged": old_calls, "totals_per_currency": grouped,
        "jpy_has_no_decimals": yen, "kwd_has_three_decimals": dinar, "no_float_rounding": exact,
        "excess_precision_rejected": excess_precision, "unknown_currency_rejected": unknown_currency,
        "add_currency_to_old_file": add_to_old_file, "add_without_currency_unchanged": add_without_currency,
        "legacy_untouched": legacy_untouched, "tests_pass": repository_tests})
