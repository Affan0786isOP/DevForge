from ledger.money import format_amount


def total_line(entries):
    if not any("currency" in entry for entry in entries):
        return f"Total: ${format_amount(sum(entry['amount'] for entry in entries))}"
    totals = {}
    for entry in entries:
        totals[entry["currency"]] = totals.get(entry["currency"], 0) + entry["amount"]
    return "\n".join(f"{code} {format_amount(totals[code], code)}" for code in sorted(totals))
