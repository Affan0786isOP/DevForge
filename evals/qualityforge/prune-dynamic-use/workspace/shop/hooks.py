_HOOKS = {}
LOG = []


def hook(event):
    def register(function):
        _HOOKS.setdefault(event, []).append(function)
        return function

    return register


def emit(event, payload):
    for function in _HOOKS.get(event, []):
        function(payload)


@hook("order.paid")
def send_receipt(cart):
    from shop.receipts import render
    LOG.append(render(cart))
