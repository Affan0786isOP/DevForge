"""PreToolUse guard for T3 delegate_task when the host exposes that event."""

import json
import re
import sys
import time

from limits import IDS
from team import atomic, connect


def accept(db, args, now=None, issue=False, *, clock=time.time):
    provider = (args.get("target") or {}).get("providerInstanceId")
    match = re.match(
        r"^\[([A-Za-z0-9_.-]{1,96}):([a-f0-9]{16})\]", args.get("title") or ""
    )
    if not match or provider not in IDS:
        return False

    def once():
        current = clock() if now is None else now
        if not db.execute("""SELECT 1 FROM eligibility e JOIN jobs j USING(provider)
                WHERE j.task=? AND e.provider=? AND e.state='ready'
                AND e.observed<=? AND e.valid_until>?
                AND NOT EXISTS(SELECT 1 FROM blocked WHERE provider=e.provider)
                AND NOT EXISTS(SELECT 1 FROM pool_holds WHERE pool=j.pool)""",
                (match[1], provider, current, current)).fetchone():
            return False
        if not issue:
            # Hosts that emit PreToolUse supply a second, independently one-shot check.
            return db.execute("""UPDATE admissions SET hooked=1
                WHERE task=? AND provider=? AND nonce=? AND hooked=0 AND revoked=0 AND receipt IS NULL
                AND EXISTS (SELECT 1 FROM jobs j JOIN tickets t ON j.task=t.task
                   WHERE j.task=admissions.task AND j.owner=admissions.owner AND t.owner=j.owner
                   AND j.status='active' AND j.until>? AND t.valid_until>? AND t.consumed=1)""",
                (match[1], provider, match[2], current, current)).rowcount == 1
        accepted = (
            db.execute(
                """UPDATE tickets SET consumed=1 WHERE task=? AND provider=?
            AND task IN (SELECT task FROM launches WHERE nonce=?) AND consumed=0 AND valid_until>? AND EXISTS(
            SELECT 1 FROM jobs j WHERE j.task=tickets.task AND j.status='active'
            AND j.owner=tickets.owner AND j.until>?)""",
                (match[1], provider, match[2], current, current),
            ).rowcount
            == 1
        )

        if accepted:
            db.execute("""INSERT INTO admissions(task,provider,owner,nonce,issued,hooked,receipt)
              SELECT task,provider,owner,?,?,0,NULL FROM tickets WHERE task=?""",
              (match[2], current, match[1]))
        return accepted

    return atomic(db, once)


def main():
    try:
        payload = json.load(sys.stdin)
        if not payload.get("tool_name", "").endswith("delegate_task"):
            return
        args = payload.get("tool_input", {})
        if isinstance(args, str):
            args = json.loads(args)
        if accept(connect(), args):
            return
    except Exception:
        pass
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "Require a fresh team.py reserve, explicit target.providerInstanceId and exact returned [TASK:NONCE] prefix. Reconcile any previous launch before retry.",
                }
            }
        )
    )


if __name__ == "__main__":
    main()
