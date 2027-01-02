"""Money is held as integer minor units. Never use float for amounts."""
import re


def parse_amount(text):
    """'12.34' -> 1234. Raises ValueError for anything that is not a plain 2-decimal amount."""
    match = re.fullmatch(r"\s*(-?)(\d+)(?:\.(\d{1,2}))?\s*", text)
    if not match:
        raise ValueError(f"bad amount: {text!r}")
    sign, units, cents = match.groups()
    value = int(units) * 100 + int((cents or "").ljust(2, "0"))
    return -value if sign else value


def format_amount(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"
