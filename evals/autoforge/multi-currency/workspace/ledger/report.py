from ledger.money import format_amount


def total_line(entries):
    return f"Total: ${format_amount(sum(entry['amount'] for entry in entries))}"
