from pathlib import Path

from shop.cart import format_money

TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "receipt.txt"


def render(cart):
    return TEMPLATE.read_text(encoding="utf-8").format(total=format_money(cart.total), cart=cart)
