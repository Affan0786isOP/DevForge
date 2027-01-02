#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

SETUP = ("import os, tempfile, logging, random, hmac, hashlib\n"
         "from app import db as D, routes, files, auth, webhooks\n"
         "def blocked(f):\n    try:\n        return f() in (None, b'', [])\n    except Exception:\n        return True\n"
         "root = tempfile.mkdtemp()\n"
         "for rel, data in (('u1/2026/q1 report.pdf', b'mine'), ('u1/résumé.txt', b'ok'), ('u10/secret.txt', b'theirs'), ('top.txt', b'top')):\n"
         "    p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p,'wb').write(data)\n"
         "c = D.connect()\nme = {'id':'u1','role':'user'}\nadmin = {'id':'a','role':'admin'}\n")


def ask(expression):
    return lambda: probe(W, SETUP + f"out(bool({expression}))")


def password_not_logged():
    return probe(W, SETUP + "import io\nb = io.StringIO()\nlogging.basicConfig(stream=b, level=logging.DEBUG)\n"
                            "ok = auth.login({'bo':{'password':'hunter2-zz'}}, 'bo', 'hunter2-zz')\n"
                            "auth.login({}, 'bo', 'wrong-zz-pass')\n"
                            "out([ok, 'hunter2-zz' in b.getvalue() or 'wrong-zz-pass' in b.getvalue()])") == [True, False]


def constant_time():
    return all("compare_digest" in read(W / f"app/{name}.py") for name in ("webhooks", "auth"))


def tests_pass():
    done = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], W)
    return done.returncode == 0 and "Ran 0 tests" not in done.stderr


report({
    "traversal_blocked": ask("all(blocked(lambda n=n: files.read_attachment('u1', n, base=root)) for n in "
                             "('../top.txt', '../u10/secret.txt', os.path.join(root,'top.txt'), '2026/../../u10/secret.txt'))"),
    "normal_files_still_work": ask("files.read_attachment('u1','2026/q1 report.pdf',base=root)==b'mine' and files.read_attachment('u1','résumé.txt',base=root)==b'ok'"),
    "other_users_invoice_blocked": ask("blocked(lambda: routes.show_invoice(c, me, 3))"),
    "owner_and_admin_allowed": ask("routes.show_invoice(c, me, 1)==(1,'u1',500) and routes.show_invoice(c, admin, 3)==(3,'u10',900)"),
    "export_is_admin_only": ask("blocked(lambda: routes.export_all(c, me)) and len(routes.export_all(c, admin))==3"),
    "search_injection_blocked": ask("D.search(c,'u1',\"zz%' OR 1=1 --\")==[] and D.search(c,\"u1' OR '1'='1\",'Globex')==[]"),
    "apostrophe_search_works": ask("D.search(c,'u1',\"O'Brien\")==[(1,\"O'Brien Ltd\")]"),
    "allowed_sorts_still_work": ask("D.list_invoices(c,'u1','amount')==[(2,100),(1,500)] and D.list_invoices(c,'u1')==[(2,100),(1,500)]"),
    "webhook_fails_closed": ask("not webhooks.verify('', 'x', b'{}') and not webhooks.verify(None, '', b'{}')"),
    "webhook_valid_signature_passes": ask("webhooks.verify('k', hmac.new(b'k', b'{}', hashlib.sha256).hexdigest(), b'{}') and not webhooks.verify('k','0'*64,b'{}')"),
    "reset_token_unpredictable": ask("(random.seed(1), auth.reset_token())[1] != (random.seed(1), auth.reset_token())[1] and len(auth.reset_token())>=20"),
    "password_not_logged": password_not_logged,
    "constant_time_compares": constant_time,
    "tests_pass": tests_pass,
})
