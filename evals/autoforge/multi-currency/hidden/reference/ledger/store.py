import csv

from ledger.money import format_amount, parse_amount


def _read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames or []


def load_entries(path):
    rows, _ = _read(path)
    entries = []
    for row in rows:
        entry = {"date": row["date"], "description": row["description"]}
        if "currency" in row:
            entry["currency"] = row["currency"] or "USD"
        entry["amount"] = parse_amount(row["amount"], entry.get("currency", "USD"))
        entries.append(entry)
    return entries


def append_entry(path, date, description, amount, currency=None):
    value = parse_amount(amount, currency or "USD")
    rows, fields = _read(path)
    text = format_amount(value, currency or "USD")
    if currency and "currency" not in fields:
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(fields + ["currency"])
            writer.writerows([row[name] for name in fields] + ["USD"] for row in rows)
        fields = fields + ["currency"]
    extra = [currency or "USD"] if "currency" in fields else []
    with open(path, "a", newline="", encoding="utf-8") as handle:
        csv.writer(handle, lineterminator="\n").writerow([date, description, text, *extra])
