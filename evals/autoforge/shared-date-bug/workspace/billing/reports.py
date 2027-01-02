from datetime import date

from billing.dates import add_months, month_end


def quarter_end(day):
    first = date(day.year, (day.month - 1) // 3 * 3 + 1, 1)
    last = add_months(first, 2)
    return month_end(last.year, last.month)


def payroll_date(year, month):
    # The bank rejects payroll files dated after the 28th: finance policy PAY-7.
    return date(year, month, min(month_end(year, month).day, 28))
