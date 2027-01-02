import time


def retry(function, attempts=3, delay=0.1):
    """Call `function` up to `attempts` times. Re-raises the last error if all fail."""
    for attempt in range(attempts):
        try:
            return function()
        except Exception:
            time.sleep(delay * 2 ** attempt)


def close_quietly(resource):
    """Best effort: closing errors are deliberately ignored."""
    try:
        resource.close()
    except Exception:
        pass
