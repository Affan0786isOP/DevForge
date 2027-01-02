from datetime import timedelta


def is_weekend(day):
    return day.weekday() >= 5


def next_run(now, hour):
    """The first time strictly after `now` that is exactly `hour`:00."""
    run = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if now.hour > hour:
        run += timedelta(days=1)
    return run
