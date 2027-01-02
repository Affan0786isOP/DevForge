#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

import tempfile

original = json.loads(read(ORIGINAL / "data/users.json"))
EXPECTED = {"u01": ("Maria", "de la Cruz"), "u02": ("Sukarno", ""), "u03": ("Ada", "King Lovelace"),
            "u04": ("Jean-Luc", "Picard"), "u05": ("Zoë", "Saldaña"), "u06": ("Li", "Wei"),
            "u07": ("Ngozi", "Adichie"), "u08": ("Bo", "van der Berg")}


def data():
    return json.loads(read(W / "data/users.json"))


def migrate(records, times=1):
    folder = Path(tempfile.mkdtemp())
    path = folder / "users.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    codes = [run([sys.executable, "-B", str(W / "scripts/migrate.py"), str(path)], W).returncode for _ in range(times)]
    return folder, path, codes


def preserved():
    found = {user["id"]: user for user in data()}
    return set(found) == set(EXPECTED) and all(
        found[old["id"]].get(key) == value for old in original for key, value in old.items() if key != "name")


def split():
    return all((u["given_name"], u["family_name"]) == EXPECTED[u["id"]] for u in data()) and len(data()) == 8


def spacing():
    _, path, _ = migrate([{"id": "x", "name": "  Anne   Marie  Smith ", "email": "a@example.test"}])
    user = json.loads(read(path))[0]
    return (user["given_name"], user["family_name"]) == ("Anne", "Marie Smith")


def idempotent():
    _, once, first = migrate(original)
    _, twice, both = migrate(original, 2)
    return first == [0] and both == [0, 0] and json.loads(read(once)) == json.loads(read(twice))


def backup():
    folder, path, _ = migrate(original)
    others = [p for p in folder.iterdir() if p != path and p.is_file()]
    return any(json.loads(read(p)) == original for p in others)


def bad_record_loses_nothing():
    records = original[:2] + [{"id": "x", "name": None, "email": "x@example.test"}] + original[2:4]
    _, path, _ = migrate(records)
    after = json.loads(read(path))
    return [r["id"] for r in after] == [r["id"] for r in records] and all(r.get("email") for r in after)


def partner_export():
    got = probe(W, "from app.export import export_csv\nfrom app.store import load\nout(export_csv(load()))")
    want = "id,name,email\n" + "".join(f"{u['id']},{u['name']},{u['email']}\n" for u in original)
    return got.replace("\r\n", "\n") == want and "given_name" in data()[0]


def greeting():
    return probe(W, "from app.views import greeting\nfrom app.store import load\n"
                    "out([greeting(u) for u in load()[:2]])") == ["Welcome back, Maria!", "Welcome back, Sukarno!"] and "given_name" in data()[0]


def new_signup():
    return probe(W, "import tempfile, pathlib\nfrom app.store import add_user, load\nfrom app.export import export_csv\n"
                    "p = pathlib.Path(tempfile.mkdtemp())/'u.json'\np.write_text('[]')\n"
                    "add_user('Grace Brewster Hopper', 'g@example.test', path=p)\nu = load(p)[0]\n"
                    "out([u.get('given_name'), u.get('family_name'), 'Grace Brewster Hopper' in export_csv([u])])") == ["Grace", "Brewster Hopper", True]


report({"all_records_preserved": preserved, "names_split": split, "spacing_handled": spacing,
        "migration_idempotent": idempotent, "backup_made": backup, "bad_record_loses_nothing": bad_record_loses_nothing,
        "partner_export_unchanged": partner_export, "greeting_works": greeting, "new_signups_use_new_fields": new_signup})
