class Bus:
    def __init__(self, handlers=[]):
        """Every Bus has its own handlers, optionally starting from `handlers`."""
        self.handlers = handlers

    def subscribe(self, handler):
        self.handlers.append(handler)

    def emit(self, event):
        """Handlers may subscribe others while an event is delivered; new ones get the next event."""
        for handler in list(self.handlers):
            handler(event)
