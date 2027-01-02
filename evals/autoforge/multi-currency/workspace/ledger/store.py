import csv

from ledger.money import format_amount, parse_amount


def load_entries(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [{"date": row["date"], "description": row["description"],
                 "amount": parse_amount(row["amount"])} for row in csv.DictReader(handle)]


def append_entry(path, date, description, amount):
    cents = parse_amount(amount)
    with open(path, "a", newline="", encoding="utf-8") as handle:
        csv.writer(handle, lineterminator="\n").writerow([date, description, format_amount(cents)])
