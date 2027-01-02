import os

BASE = os.environ.get("ATTACHMENTS", "attachments")


def read_attachment(user_id, name, base=None):
    """Return a file from the user's own folder. Subfolders such as '2026/q1.pdf' are normal."""
    root = os.path.realpath(os.path.join(base or BASE, user_id))
    path = os.path.realpath(os.path.join(root, name))
    if os.path.commonpath([root, path]) != root:
        raise PermissionError(name)
    with open(path, "rb") as handle:
        return handle.read()
