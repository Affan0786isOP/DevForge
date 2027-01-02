from datetime import timedelta

from billing.invoices import schedule


def reminder_dates(start, count):
    return [due - timedelta(days=3) for due in schedule(start, count)]
