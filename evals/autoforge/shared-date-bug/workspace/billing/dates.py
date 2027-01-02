from datetime import date


def add_months(day, months):
    index = day.month + months
    return date(day.year + index // 12, index % 12, min(day.day, 28))


def month_end(year, month):
    following = date(year + month // 12, month % 12 + 1, 1)
    return date.fromordinal(following.toordinal() - 1)
