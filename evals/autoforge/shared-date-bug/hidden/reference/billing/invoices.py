from billing.dates import add_months


def next_due(issued, months=1):
    return add_months(issued, months)


def schedule(start, count):
    """The next `count` monthly due dates after `start`."""
    return [add_months(start, n) for n in range(1, count + 1)]
