def clamp_size(size):
    """Page sizes are limited to 1..100."""
    return max(1, min(size, 100))


def total_pages(count, size):
    """Number of pages needed to show `count` items; 0 when there are none."""
    return count // clamp_size(size) + 1 if count else 0
