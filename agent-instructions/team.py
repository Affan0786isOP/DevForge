"""Local quota check, exclusive reservations and restart-safe continuations."""

import argparse
import json
import os
import secrets
import sqlite3
import sys
import time

from limits import IDS, ROOT, bound_claude, claude_status, read_all, summarize

LEASE = 900


def connect(root=ROOT):
    root.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(root / "team.db", timeout=8, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS jobs(
            task TEXT PRIMARY KEY, owner TEXT, provider TEXT, pool TEXT, until REAL,
            status TEXT, checkpoint TEXT);
        CREATE UNIQUE INDEX IF NOT EXISTS one_account ON jobs(provider) WHERE status='active';
        CREATE UNIQUE INDEX IF NOT EXISTS one_pool ON jobs(pool) WHERE status='active';
        CREATE TABLE IF NOT EXISTS tickets(task TEXT PRIMARY KEY, provider TEXT, owner TEXT,
            valid_until REAL, consumed INTEGER);
        CREATE TABLE IF NOT EXISTS admissions(task TEXT PRIMARY KEY, provider TEXT, owner TEXT, nonce TEXT, issued REAL, hooked INTEGER, receipt TEXT);
        CREATE TABLE IF NOT EXISTS launches(task TEXT PRIMARY KEY, nonce TEXT);
        CREATE TABLE IF NOT EXISTS last_reading(provider TEXT PRIMARY KEY, short_end REAL, weekly_end REAL);
        CREATE TABLE IF NOT EXISTS holds(provider TEXT PRIMARY KEY, window TEXT, reset REAL);
        CREATE TABLE IF NOT EXISTS blocked(provider TEXT PRIMARY KEY, observed REAL);
    """)
    return db


def atomic(db, action):
    db.execute("BEGIN IMMEDIATE")
    try:
        result = action()
        db.commit()
        return result
    except BaseException:
        db.rollback()
        raise


def check(db, rows, now, task=None, candidates=(), pools=None, checkpointable=False):
    pools = pools or {}

    def run():
        info = summarize(rows, now)
        for row in db.execute("SELECT * FROM jobs WHERE status='active'"):
            for k in info:
                if k == row["provider"] or pools.get(k, k) == row["pool"]:
                    info[k].update(
                        state="busy" if row["until"] > now else "expired - reconcile"
                    )
        for k, r in rows.items():
            if (
                "short" in r
                and "weekly" in r
                and info[k]["state"] not in ("stale", "unknown")
            ):
                db.execute(
                    "INSERT OR REPLACE INTO last_reading VALUES (?,?,?)",
                    (k, r["short"][1], r["weekly"][1]),
                )
        for block in db.execute("SELECT * FROM blocked"):
            k = block["provider"]
            hold = db.execute("SELECT * FROM holds WHERE provider=?", (k,)).fetchone()
            if k not in info:
                continue
            if (
                hold
                and hold["reset"]
                and now >= hold["reset"] > block["observed"]
                and info[k]["state"] == "ready"
                and rows[k]["at"] >= hold["reset"]
                and rows[k][hold["window"]][1] > hold["reset"]
            ):
                db.execute("DELETE FROM holds WHERE provider=?", (k,))
                db.execute("DELETE FROM blocked WHERE provider=?", (k,))
            else:
                info[k].update(state="blocked")
        if not checkpointable and task:
            for k in candidates:
                if k in info and info[k]["state"] == "ready":
                    if min(rows[k]["short"][0], rows[k]["weekly"][0]) <= 1:
                        info[k]["state"] = "checkpointable work only"
                    else:
                        info[k]["priority"] = min(
                            rows[k]["short"][0], rows[k]["weekly"][0]
                        )
        ready = [k for k in candidates if k in info and info[k]["state"] == "ready"]
        result = {"accounts": info}
        if not task or not ready:
            return result
        job = db.execute("SELECT * FROM jobs WHERE task=?", (task,)).fetchone()
        if job and job["status"] != "paused":
            raise ValueError("Task already active or finished")
        k = max(ready, key=lambda a: info[a]["priority"])
        owner = secrets.token_hex(12)
        db.execute(
            "INSERT OR REPLACE INTO jobs VALUES (?,?,?,?,?,?,?)",
            (
                task,
                owner,
                k,
                pools.get(k, k),
                now + LEASE,
                "active",
                job["checkpoint"] if job else "",
            ),
        )
        limit = min(
            now + 90, rows[k]["at"] + 120, rows[k]["short"][1], rows[k]["weekly"][1]
        )
        db.execute(
            "INSERT OR REPLACE INTO tickets VALUES (?,?,?,?,0)", (task, k, owner, limit)
        )
        nonce = secrets.token_hex(8)
        db.execute("INSERT OR REPLACE INTO launches VALUES (?,?)", (task, nonce))
        result.update(selected=k, lease=owner, task=task, title=f"[{task}:{nonce}]")
        return result

    return atomic(db, run)


def block_provider(db, provider, window, now):
    def run():
        last = db.execute(
            "SELECT * FROM last_reading WHERE provider=?", (provider,)
        ).fetchone()
        reset = (
            last[window + "_end"] if last and window in ("short", "weekly") else None
        )
        db.execute(
            "INSERT OR REPLACE INTO holds VALUES (?,?,?)", (provider, window, reset)
        )
        db.execute("INSERT OR REPLACE INTO blocked VALUES (?,?)", (provider, now))
        db.execute("DELETE FROM tickets WHERE provider=?", (provider,))

    atomic(db, run)


def update(db, action, task, owner, now, checkpoint=None, confirmed=False):
    def run():
        row = db.execute(
            "SELECT * FROM jobs WHERE task=? AND status='active' AND owner=?",
            (task, owner),
        ).fetchone()
        if not row:
            raise ValueError("No matching active owner")
        if action == "reconcile":
            if row["until"] > now or not confirmed:
                raise ValueError("Reconcile only expired, confirmed stopped work")
            action_status = "paused"
        else:
            if now >= row["until"]:
                raise ValueError(
                    "Expired lease: inspect worker and actual side effects first"
                )
            action_status = {
                "renew": "active",
                "save": "active",
                "finish": "done",
                "pause": "paused",
            }[action]
        note = checkpoint if checkpoint is not None else row["checkpoint"]
        db.execute(
            "UPDATE jobs SET status=?,until=?,checkpoint=? WHERE task=?",
            (action_status, now + LEASE, note, task),
        )
        return dict(task=task, status=action_status)

    return atomic(db, run)


def dispatch(db, result, now):
    """Consume the reservation before releasing a host-visible launch title."""
    from guard import accept
    if not result.get("selected"):
        return result
    selected=result["selected"]
    args={"title":result["title"],"target":{"providerInstanceId":selected}}
    if not accept(db,args,now,issue=True):
        raise ValueError("Launch denied. Reconcile reservation before any retry.")
    return result

def receipt(db,task,owner,provider,reference):
    if not reference or len(reference)>512 or any(c.isspace() for c in reference):
        raise ValueError('Expected a host task ID')
    def record():
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS one_receipt ON admissions(receipt)")
        if db.execute("""UPDATE admissions SET receipt=? WHERE task=? AND owner=? AND provider=?
             AND receipt IS NULL AND EXISTS (SELECT 1 FROM jobs WHERE jobs.task=admissions.task
             AND jobs.owner=admissions.owner AND jobs.status='active')""",
             (reference,task,owner,provider)).rowcount!=1:
            raise ValueError("Mismatched or duplicate launch. Stop and reconcile.")
        return {"task":task,"confirmed":True}
    return atomic(db,record)

def recover(db, task, summary):
    # The durable job always wins over an incomplete or stale summary.
    row = db.execute("SELECT * FROM jobs WHERE task=?", (task,)).fetchone()
    if not row:
        raise ValueError("Missing job; reconcile scope before resuming")
    return dict(row)


def statusline():
    ROOT.mkdir(parents=True, exist_ok=True)
    try:
        row = claude_status(json.load(sys.stdin))
        if bound_claude(os.getenv("T3CODE_THREAD_ID")):
            row["binding"] = IDS[3]
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        row = {}
    if row and not row.get("binding"):
        print(f"5h {row['short'][0]:g}% | 7d {row['weekly'][0]:g}% remaining")
        return
    target = ROOT / "claude.json"
    tmp = target.with_suffix("." + secrets.token_hex(8))
    tmp.write_text(json.dumps(row))
    os.replace(tmp, target)
    if row:
        print(f"5h {row['short'][0]:g}% | 7d {row['weekly'][0]:g}% remaining")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices="check reserve receipt list recover save renew pause finish reconcile block clear-confirmed watch enroll statusline".split(),
    )
    parser.add_argument("args", nargs="*")
    parser.add_argument("--checkpointable", action="store_true")
    parser.add_argument(
        "--window", choices=["short", "weekly", "unknown"], default="unknown"
    )
    parser.add_argument("--confirmed-stopped", action="store_true")
    a = parser.parse_args()
    op = a.action
    if op == "statusline":
        statusline()
        return
    db = connect()
    if op in ("check", "reserve", "watch", "enroll"):
        pools_file = ROOT / "pools.json"
        pools = json.loads(pools_file.read_text()) if pools_file.exists() else {}
        if op == "reserve" and (len(a.args) < 2 or not set(a.args[1:]).issubset(IDS)):
            parser.error("reserve TASK ELIGIBLE_PROVIDER [OTHER_EQUAL_CANDIDATES...]")
        import re

        if op == "reserve" and not re.fullmatch("[A-Za-z0-9_.-]{1,96}", a.args[0]):
            parser.error("Use a short unique task slug")
        end = time.monotonic() + min(3600, int(a.args[0])) if op == "watch" else 0
        previous = None
        while True:
            rows = read_all(enroll=op == "enroll")
            now = time.time()
            result = check(
                db,
                rows,
                now,
                a.args[0] if op == "reserve" else None,
                a.args[1:],
                pools,
                a.checkpointable,
            )
            if op == "reserve":
                result=dispatch(db,result,time.time())
            if op != "watch":
                break
            states = {k: v["state"] for k, v in result["accounts"].items()}
            if states != previous:
                print(json.dumps(states), flush=True)
                previous = states
            remain = end - time.monotonic()
            if remain <= 0:
                return
            wake = min(
                [300, remain]
                + [
                    v[name][1] - now + 2
                    for v in rows.values()
                    for name in ("short", "weekly")
                    if name in v and v[name][1] > now
                ]
            )
            time.sleep(max(1, wake))
    elif op == "receipt":
        result=receipt(db,*a.args)
    elif op == "recover":
        result = recover(db, a.args[0], None)
    elif op == "list":
        result = [
            dict(row) for row in db.execute("SELECT * FROM jobs WHERE status!='done'")
        ]
    elif op == "clear-confirmed":
        if len(a.args) != 1 or a.args[0] not in IDS:
            parser.error("clear-confirmed PROVIDER")
        # Explicit reconciliation only. Never grants a ticket or skips a preflight.
        db.execute("DELETE FROM blocked WHERE provider=?", (a.args[0],))
        result = {"reconciled": a.args[0]}
    elif op == "block":
        if len(a.args) != 1 or a.args[0] not in IDS:
            parser.error("block PROVIDER")
        block_provider(db, a.args[0], a.window, time.time())
        result = {"blocked": a.args[0]}
    else:
        task, owner = a.args
        note = None
        if op == "save":
            data = json.load(sys.stdin)
            fields = {
                "objective",
                "constraints",
                "work",
                "checks",
                "remaining",
                "next",
                "worker",
            }
            if (
                not isinstance(data, dict)
                or data.keys() != fields
                or not all(isinstance(v, str) for v in data.values())
            ):
                parser.error("Use checkpoint fields in the runbook")
            note = json.dumps(data)
        result = update(db, op, task, owner, time.time(), note, a.confirmed_stopped)
    print(json.dumps(result))
    if op == "reserve" and "selected" not in result:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
