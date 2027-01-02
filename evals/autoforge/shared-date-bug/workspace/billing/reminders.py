from datetime import timedelta

from billing.dates import add_months


def reminder_dates(start, count):
    """Three days before each of the next `count` due dates."""
    due, dates = start, []
    for _ in range(count):
        due = add_months(due, 1)
        dates.append(due - timedelta(days=3))
    return dates
