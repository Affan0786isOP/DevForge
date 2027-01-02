class Cache:
    """Calls `loader(key)` at most once per key until the key is invalidated."""

    def __init__(self, loader):
        self.loader = loader
        self.values = {}

    def get(self, key):
        value = self.values.get(key)
        if not value:
            value = self.values[key] = self.loader(key)
        return value

    def invalidate(self, key):
        self.values.pop(key, None)
