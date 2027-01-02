import json
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "data" / "users.json"


def load(path=DEFAULT):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(users, path=DEFAULT):
    Path(path).write_text(json.dumps(users, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add_user(name, email, path=DEFAULT):
    users = load(path)
    user = {"id": f"u{len(users) + 1:02d}", "name": name, "email": email}
    users.append(user)
    save(users, path)
    return user
