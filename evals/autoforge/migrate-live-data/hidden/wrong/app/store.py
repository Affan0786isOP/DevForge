import json
from pathlib import Path

from app.names import split_name

DEFAULT = Path(__file__).resolve().parents[1] / "data" / "users.json"


def load(path=DEFAULT):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(users, path=DEFAULT):
    Path(path).write_text(json.dumps(users, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add_user(name, email, path=DEFAULT):
    users = load(path)
    given, family = split_name(name)
    user = {"id": f"u{len(users) + 1:02d}", "given_name": given, "family_name": family, "email": email}
    users.append(user)
    save(users, path)
    return user
