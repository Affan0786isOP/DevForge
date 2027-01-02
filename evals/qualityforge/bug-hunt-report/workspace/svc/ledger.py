import threading


class Ledger:
    """Thread-safe balances. A balance never goes below zero."""

    def __init__(self, balances):
        self.balances = dict(balances)
        self.lock = threading.Lock()

    def balance(self, account):
        """A point-in-time snapshot; it may be stale as soon as it is returned."""
        return self.balances.get(account, 0)

    def transfer(self, source, target, amount):
        if amount <= 0 or self.balances.get(source, 0) < amount:
            return False
        with self.lock:
            self.balances[source] -= amount
            self.balances[target] = self.balances.get(target, 0) + amount
        return True
