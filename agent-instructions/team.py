"""Local quota check, exclusive reservations and restart-safe continuations."""

import argparse
import json
import os
import secrets
import sqlite3
import sys
import time

from limits import FRESH, IDS, ROOT, EnrollmentError, bound_claude, claude_status, read_all, summarize

LEASE = 900


def connect(root=ROOT):
    root.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(root / "team.db", timeout=8, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS jobs(
            task TEXT PRIMARY KEY, owner TEXT, provider TEXT, pool TEXT, until REAL,
            status TEXT, checkpoint TEXT, checkpointable INTEGER NOT NULL DEFAULT 0);
        CREATE UNIQUE INDEX IF NOT EXISTS one_account ON jobs(provider) WHERE status='active';
        CREATE UNIQUE INDEX IF NOT EXISTS one_pool ON jobs(pool) WHERE status='active';
        CREATE TABLE IF NOT EXISTS tickets(task TEXT PRIMARY KEY, provider TEXT, owner TEXT,
            valid_until REAL, consumed INTEGER);
        CREATE TABLE IF NOT EXISTS eligibility(provider TEXT PRIMARY KEY, state TEXT,
            observed REAL, valid_until REAL);
        CREATE TABLE IF NOT EXISTS launches(task TEXT PRIMARY KEY, nonce TEXT);
        CREATE TABLE IF NOT EXISTS last_reading(provider TEXT PRIMARY KEY, short_end REAL, weekly_end REAL);
        CREATE TABLE IF NOT EXISTS holds(provider TEXT PRIMARY KEY, window TEXT, reset REAL);
        CREATE TABLE IF NOT EXISTS blocked(provider TEXT PRIMARY KEY, observed REAL);
    """)

    def migrate():
        if not any(c["name"] == "checkpointable" for c in db.execute("PRAGMA table_info(jobs)")):
            db.execute("ALTER TABLE jobs ADD COLUMN checkpointable INTEGER NOT NULL DEFAULT 0")
        old_holds = any(c["name"] == "source" and not c["pk"]
                        for c in db.execute("PRAGMA table_info(pool_holds)"))
        if old_holds:
            db.execute("ALTER TABLE pool_holds RENAME TO old_pool_holds")
        db.execute("""CREATE TABLE IF NOT EXISTS pool_holds(pool TEXT, window TEXT, source TEXT,
            observed REAL, reset REAL, PRIMARY KEY(pool, window, source))""")
        if old_holds:
            db.execute("""INSERT INTO pool_holds
                SELECT pool,window,source,observed,reset FROM old_pool_holds""")
            db.execute("DROP TABLE old_pool_holds")

        columns = db.execute("PRAGMA table_info(admissions)").fetchall()
        legacy = any(c["name"] == "task" and c["pk"] for c in columns)
        if legacy:
            db.execute("ALTER TABLE admissions RENAME TO old_admissions")
        db.execute("""CREATE TABLE IF NOT EXISTS admissions(
            task TEXT, provider TEXT, owner TEXT, nonce TEXT PRIMARY KEY,
            issued REAL, hooked INTEGER, receipt TEXT, revoked INTEGER DEFAULT 0)""")
        if legacy:
            db.execute("""INSERT INTO admissions(task,provider,owner,nonce,issued,hooked,receipt)
                SELECT task,provider,owner,nonce,issued,hooked,receipt FROM old_admissions""")
            db.execute("DROP TABLE old_admissions")
            # No durable eligibility accompanied legacy permits.
            db.execute("DELETE FROM tickets")
            db.execute("UPDATE admissions SET revoked=1 WHERE hooked=0 AND receipt IS NULL")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS one_receipt ON admissions(receipt)")

    atomic(db, migrate)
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


def revoke(db, provider):
    db.execute("DELETE FROM tickets WHERE provider=?", (provider,))
    db.execute("""UPDATE admissions SET revoked=1 WHERE provider=?
        AND hooked=0 AND receipt IS NULL AND revoked=0""", (provider,))


def members(pools, provider):
    pool = pools.get(provider, provider)
    return {k for k in set(IDS) | set(pools) | {provider} if pools.get(k, k) == pool}


def hold_pool(db, pools, provider, window, observed, reset):
    pool = pools.get(provider, provider)
    db.execute("""INSERT INTO pool_holds VALUES (?,?,?,?,?)
        ON CONFLICT(pool,window,source) DO UPDATE SET
        observed=excluded.observed, reset=excluded.reset
        WHERE excluded.observed >= pool_holds.observed""",
        (pool, window, provider, observed, reset))
    for member in members(pools, provider):
        revoke(db, member)


def migrate_holds(db, pools):
    # Upgrade old window blocks only once the pool mapping is available.
    for block in db.execute("""SELECT * FROM blocked JOIN holds USING(provider)
            WHERE window IN ('short','weekly')""").fetchall():
        k = block["provider"]
        hold_pool(db, pools, k, block["window"], block["observed"], block["reset"])
        db.execute("DELETE FROM blocked WHERE provider=?", (k,))
        db.execute("DELETE FROM holds WHERE provider=?", (k,))


def record_eligibility(db, rows, info, pools, current):
    """Apply observations and holds before occupancy masks a provider's state."""
    migrate_holds(db, pools)
    for k, r in rows.items():
        state = info[k]["state"]
        observed = r.get("at", current) if state not in ("stale", "unknown") else current
        previous = db.execute("SELECT * FROM eligibility WHERE provider=?", (k,)).fetchone()
        reading = "short" in r and "weekly" in r and state not in ("stale", "unknown")
        # A newer failed or delayed probe supersedes eligibility, but cannot drop exhaustion.
        if (
            "short" in r
            and "weekly" in r
            and isinstance(r.get("at"), (int, float))
            and not isinstance(r.get("at"), bool)
            and state != "unknown"
            and len(members(pools, k)) > 1
        ):
            at = r["at"]
            for window in ("short", "weekly"):
                pct, reset = r[window]
                if pct == 0 and reset > at:
                    if (previous and previous["state"] == "ready"
                            and reset <= previous["observed"] <= current < previous["valid_until"]):
                        continue
                    hold_pool(db, pools, k, window, at, reset)
        if previous and observed < previous["observed"]:
            info[k]["state"] = "stale"
            continue
        valid = current
        if state == "ready":
            valid = min(observed + FRESH, r["short"][1], r["weekly"][1])
            if min(r["short"][0], r["weekly"][0]) <= 1 and db.execute(
                "SELECT 1 FROM jobs WHERE provider=? AND status='active' AND checkpointable=0",
                (k,),
            ).fetchone():
                revoke(db, k)
        else:
            revoke(db, k)
        db.execute("INSERT OR REPLACE INTO eligibility VALUES (?,?,?,?)",
                   (k, state, observed, valid))
        if reading:
            db.execute("INSERT OR REPLACE INTO last_reading VALUES (?,?,?)",
                       (k, r["short"][1], r["weekly"][1]))

    for hold in db.execute("SELECT * FROM pool_holds").fetchall():
        k, reset, window = hold["source"], hold["reset"], hold["window"]
        if (reset and current >= reset > hold["observed"] and k in info
                and pools.get(k, k) == hold["pool"] and info[k]["state"] == "ready"
                and rows[k]["at"] >= reset and rows[k][window][1] > reset):
            db.execute("DELETE FROM pool_holds WHERE pool=? AND window=? AND source=?",
                       (hold["pool"], window, k))

    blocked = {row[0] for row in db.execute("SELECT provider FROM blocked")}
    held = {row[0] for row in db.execute("SELECT pool FROM pool_holds")}
    for k in info:
        if k in blocked or pools.get(k, k) in held:
            revoke(db, k)
            if info[k]["state"] == "ready":
                info[k]["state"] = "blocked"


def check(db, rows, now=None, task=None, candidates=(), pools=None, checkpointable=False,
          *, clock=time.time):
    pools = pools or {}

    def run():
        current = clock() if now is None else now
        info = summarize(rows, current)
        record_eligibility(db, rows, info, pools, current)

        # Occupancy is a scheduling constraint, never a quota observation.
        for row in db.execute("SELECT * FROM jobs WHERE status='active'"):
            for k in info:
                if info[k]["state"] == "ready" and (
                    k == row["provider"] or pools.get(k, k) == row["pool"]
                ):
                    info[k].update(
                        state="busy" if row["until"] > current else "expired - reconcile"
                    )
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
            return ValueError("Task already active or finished")
        k = max(ready, key=lambda a: info[a]["priority"])
        owner = secrets.token_hex(12)
        db.execute(
            "INSERT OR REPLACE INTO jobs VALUES (?,?,?,?,?,?,?,?)",
            (
                task,
                owner,
                k,
                pools.get(k, k),
                current + LEASE,
                "active",
                job["checkpoint"] if job else "",
                checkpointable,
            ),
        )
        limit = min(
            current + 90, rows[k]["at"] + FRESH, rows[k]["short"][1], rows[k]["weekly"][1]
        )
        db.execute(
            "INSERT OR REPLACE INTO tickets VALUES (?,?,?,?,0)", (task, k, owner, limit)
        )
        nonce = secrets.token_hex(8)
        db.execute("INSERT OR REPLACE INTO launches VALUES (?,?)", (task, nonce))
        result.update(selected=k, lease=owner, task=task, title=f"[{task}:{nonce}]")
        return result

    result = atomic(db, run)
    if isinstance(result, ValueError):
        # A reservation conflict must not roll back the fresh observations.
        raise result
    return result


def block_provider(db, provider, window, now=None, pools=None, *, clock=time.time):
    def run():
        migrate_holds(db, pools or {})
        observed = clock() if now is None else now
        if window in ("short", "weekly"):
            last = db.execute(
                "SELECT * FROM last_reading WHERE provider=?", (provider,)
            ).fetchone()
            hold_pool(db, pools or {}, provider, window, observed,
                      last[window + "_end"] if last else None)
        else:
            db.execute("DELETE FROM holds WHERE provider=?", (provider,))
            db.execute("INSERT OR REPLACE INTO blocked VALUES (?,?)", (provider, observed))
            revoke(db, provider)

    atomic(db, run)


def clear_confirmed(db, provider, pools=None, *, pool=False):
    def run():
        migrate_holds(db, pools or {})
        if pool:
            name = (pools or {}).get(provider, provider)
            db.execute("DELETE FROM pool_holds WHERE pool=?", (name,))
            return {"reconciled_pool": name}
        db.execute("DELETE FROM blocked WHERE provider=?", (provider,))
        db.execute("DELETE FROM holds WHERE provider=?", (provider,))
        if len(members(pools or {}, provider)) == 1:
            db.execute("DELETE FROM pool_holds WHERE pool=? AND source=?",
                       ((pools or {}).get(provider, provider), provider))
        return {"reconciled": provider}
    return atomic(db, run)


def update(db, action, task, owner, now=None, checkpoint=None, confirmed=False, *, clock=time.time):
    def run():
        current = clock() if now is None else now
        row = db.execute(
            "SELECT * FROM jobs WHERE task=? AND status='active' AND owner=?",
            (task, owner),
        ).fetchone()
        if not row:
            raise ValueError("No matching active owner")
        if action == "reconcile":
            if row["until"] > current or not confirmed:
                raise ValueError("Reconcile only expired, confirmed stopped work")
            action_status = "paused"
        else:
            if current >= row["until"]:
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
            (action_status, current + LEASE, note, task),
        )
        return dict(task=task, status=action_status)

    return atomic(db, run)


def dispatch(db, result, now=None, *, clock=time.time):
    """Consume the reservation before releasing a host-visible launch title."""
    from guard import accept
    if not result.get("selected"):
        return result
    args = {"title": result["title"], "target": {"providerInstanceId": result["selected"]}}
    if not accept(db, args, now, issue=True, clock=clock):
        raise ValueError("Launch denied. Reconcile reservation before any retry.")
    return result


def receipt(db, task, owner, provider, reference):
    if not reference or len(reference) > 512 or any(c.isspace() for c in reference):
        raise ValueError('Expected a host task ID')

    def record():
        if db.execute("""UPDATE admissions SET receipt=? WHERE task=? AND owner=? AND provider=?
             AND receipt IS NULL AND EXISTS (SELECT 1 FROM jobs WHERE jobs.task=admissions.task
             AND jobs.owner=admissions.owner AND jobs.status='active')""",
             (reference, task, owner, provider)).rowcount != 1:
            raise ValueError("Mismatched or duplicate launch. Stop and reconcile.")
        return {"task": task, "confirmed": True}

    return atomic(db, record)


def recover(db, task, summary):
    # The durable job always wins over an incomplete or stale summary.
    row = db.execute("""SELECT j.*, l.nonce, a.receipt, a.hooked, a.revoked FROM jobs j
        LEFT JOIN launches l ON j.task=l.task
        LEFT JOIN admissions a ON a.task=j.task AND a.owner=j.owner AND a.nonce=l.nonce
        WHERE j.task=?""", (task,)).fetchone()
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


def revoke_all(db, clock=time.time):
    """Revoke permits and mark eligibility unknown without migrating legacy holds."""
    def run():
        current = clock()
        for k in IDS:
            revoke(db, k)
            db.execute(
                "INSERT OR REPLACE INTO eligibility VALUES (?,?,?,?)",
                (k, "unknown", current, current),
            )
    atomic(db, run)


def load_pools(path=None):
    pools_file = path or (ROOT / "pools.json")
    if not pools_file.exists():
        return {}
    data = json.loads(pools_file.read_text())
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and k and v
        for k, v in data.items()
    ):
        raise ValueError("pools.json must map provider IDs to non-empty pool names")
    return data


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
    parser.add_argument("--pool", action="store_true", help="clear only the shared quota hold")
    a = parser.parse_args()
    if a.pool and a.action != "clear-confirmed":
        parser.error("--pool requires clear-confirmed")
    op = a.action
    if op == "statusline":
        statusline()
        return
    db = connect()
    if op in ("check", "reserve", "watch", "enroll", "block", "clear-confirmed"):
        try:
            pools = load_pools()
        except (OSError, ValueError, TypeError):
            if op in ("check", "reserve", "watch", "enroll"):
                revoke_all(db)
            raise
    if op in ("check", "reserve", "watch", "enroll"):
        if op == "reserve" and (len(a.args) < 2 or not set(a.args[1:]).issubset(IDS)):
            parser.error("reserve TASK ELIGIBLE_PROVIDER [OTHER_EQUAL_CANDIDATES...]")
        import re

        if op == "reserve" and not re.fullmatch("[A-Za-z0-9_.-]{1,96}", a.args[0]):
            parser.error("Use a short unique task slug")
        end = time.monotonic() + min(3600, int(a.args[0])) if op == "watch" else 0
        previous = None
        while True:
            try:
                rows = read_all(enroll=op == "enroll")
            except EnrollmentError as error:
                check(db, error.rows, pools=pools)
                raise
            result = check(
                db,
                rows,
                None,
                a.args[0] if op == "reserve" else None,
                a.args[1:],
                pools,
                a.checkpointable,
            )
            if op == "reserve":
                result = dispatch(db, result)
            if op != "watch":
                break
            states = {k: v["state"] for k, v in result["accounts"].items()}
            if states != previous:
                print(json.dumps(states), flush=True)
                previous = states
            remain = end - time.monotonic()
            if remain <= 0:
                return
            now = time.time()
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
        if len(a.args) != 4:
            parser.error("receipt TASK LEASE PROVIDER HOST_TASK_ID")
        result = receipt(db, *a.args)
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
        result = clear_confirmed(db, a.args[0], pools, pool=a.pool)
    elif op == "block":
        if len(a.args) != 1 or a.args[0] not in IDS:
            parser.error("block PROVIDER")
        block_provider(db, a.args[0], a.window, pools=pools)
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
        result = update(db, op, task, owner, checkpoint=note, confirmed=a.confirmed_stopped)
    print(json.dumps(result))
    if op == "reserve" and "selected" not in result:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
