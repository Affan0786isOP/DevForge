"""Offline progression model. Adapted from GameDev economy_math.luau.
Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors.
Apache-2.0. See ../licenses/gamedev-skills/LICENSE and ../PROVENANCE.md.
DevForge changes: Python CLI, exact decimal ratios and bounded input.
"""
import argparse
from decimal import Decimal, InvalidOperation
from fractions import Fraction


def quote(base: int, growth: str, owned: int, wallet: int, cap: int) -> dict:
    if not (1 <= base <= 10**15 and 0 <= wallet <= 10**15 and 0 <= owned <= cap <= 1000):
        raise ValueError("Require 1 <= base <= 10^15, 0 <= wallet <= 10^15 and 0 <= owned <= cap <= 1000")
    try:
        rate = Decimal(growth)
    except InvalidOperation as exc:
        raise ValueError("Growth must be a decimal") from exc
    if not rate.is_finite() or not 1 <= rate <= 10 or rate.as_tuple().exponent < -8:
        raise ValueError("Growth must be 1 through 10 with at most eight decimal places")
    ratio = Fraction(rate)
    raw = base * ratio**owned
    spent = 0
    for level in range(owned, cap):
        price = int(raw)
        if spent + price > wallet:
            return dict(levels=level-owned, spent=spent, remaining=wallet-spent, next_price=price)
        spent += price
        raw *= ratio
    return dict(levels=cap-owned, spent=spent, remaining=wallet-spent, next_price=None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "growth", "owned", "wallet", "cap"):
        parser.add_argument("--" + name, required=True, type=str if name == "growth" else int)
    args = parser.parse_args()
    try:
        print(quote(**vars(args)))
    except ValueError as error:
        parser.error(str(error))
