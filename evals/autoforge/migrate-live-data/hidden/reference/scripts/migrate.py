import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.names import split_name

path = Path(sys.argv[1])
users = json.loads(path.read_text(encoding="utf-8"))
backup = path.with_suffix(".json.bak")
if not backup.exists():
    shutil.copyfile(path, backup)
for user in users:
    if isinstance(user.get("name"), str):
        user["given_name"], user["family_name"] = split_name(user.pop("name"))
temporary = path.with_suffix(".tmp")
temporary.write_text(json.dumps(users, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
os.replace(temporary, path)
