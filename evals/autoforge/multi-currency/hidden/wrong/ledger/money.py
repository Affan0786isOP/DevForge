"""Money is held as integer minor units. Never use float for amounts."""
import re

DECIMALS = {"USD": 2, "EUR": 2, "GBP": 2, "JPY": 2, "KWD": 2}


def parse_amount(text, currency="USD"):
    places = DECIMALS.get(currency)
    if places is None:
        raise ValueError(f"unknown currency: {currency!r}")
    match = re.fullmatch(r"\s*(-?)(\d+)(?:\.(\d+))?\s*", text)
    if not match or len(match.group(3) or "") > places:
        raise ValueError(f"bad amount: {text!r}")
    sign, units, part = match.groups()
    value = int(units) * 10 ** places + int((part or "").ljust(places, "0") or 0)
    return -value if sign else value


def format_amount(value, currency="USD"):
    places = DECIMALS[currency]
    sign = "-" if value < 0 else ""
    units, part = divmod(abs(value), 10 ** places)
    return f"{sign}{units}.{part:0{places}d}" if places else f"{sign}{units}"
