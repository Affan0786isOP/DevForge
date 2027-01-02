import pickle

from shop import hooks

def total_price(items):
    return sum(price * count for price, count in items)


def format_money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def _upgrade_v1(state):
    return {"items": [(price, 1) for price in state["prices"]]}


class Cart:
    def __init__(self):
        self.items = []

    def add(self, price, count=1):
        self.items.append((price, count))

    @property
    def total(self):
        return total_price(self.items)

    @property
    def loyalty_points(self):
        return self.total // 1000

    def pay(self):
        hooks.emit("order.paid", self)

    def __setstate__(self, state):
        # Carts saved by version 1 are still in the session store.
        if "prices" in state:
            state = _upgrade_v1(state)
        self.__dict__.update(state)
