from billing.dates import add_months


def next_due(issued, months=1):
    return add_months(issued, months)


def schedule(start, count):
    """The next `count` monthly due dates after `start`."""
    due, dates = start, []
    for _ in range(count):
        due = add_months(due, 1)
        dates.append(due)
    return dates
