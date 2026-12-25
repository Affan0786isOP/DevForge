"""Quota readers. The provider CLIs manage their own logins. Never log their raw replies."""

import concurrent.futures as futures
import datetime as dt
import hashlib
import json
import math
import os
import re
import sqlite3
import subprocess
import time
from contextlib import closing
from pathlib import Path

from provider import codex

HOME = Path.home()
ROOT = HOME / ".forge/team-state"
T3 = HOME / ".t3/userdata"
IDS = ("codex", "codex_codex_2", "codex_codex_3", "claudeAgent", "antigravity")
HOMES = (".codex", ".codex_second", ".codex_third")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
FRESH = 120


def stamp(value):
    return dt.datetime.fromtimestamp(value, IST).strftime("%d %b %H:%M:%S IST")


def percent(value):
    if type(value) not in (float, int) or not 0 <= value <= 100:
        raise ValueError("invalid percent")
    return float(value)


def window(remaining, reset):
    if isinstance(remaining, bool) or isinstance(reset, bool):
        raise ValueError("invalid window")
    pct = float(remaining)
    if not 0 <= pct <= 100 or not 0 < int(reset) < 32503680000:
        raise ValueError("invalid window")
    return [pct, int(reset)]


def read_codex(i):
    result = codex(HOME / HOMES[i])
    limits = result[2]
    account = result[3]["account"]
    if not account.get("email") or not limits.get("accountId"):
        raise ValueError("no seat")
    # Neither the login nor the workspace alone uniquely identifies a seat.
    key = hashlib.sha256(
        (account["email"].casefold() + "\0" + limits["accountId"]).encode()
    ).hexdigest()
    data = limits["rateLimits"]
    if data["limitId"] != "codex":
        raise ValueError("unrecognized pool")

    def parse(w):
        return window(100 - percent(w["usedPercent"]), w["resetsAt"])

    windows = {
        w["windowDurationMins"]: parse(w) for w in (data["primary"], data["secondary"])
    }
    return dict(
        short=windows[300],
        weekly=windows[10080],
        seat=key,
        allowed=limits.get("ordinaryUsageAllowed") is True,
        separate=sorted(set((limits.get("rateLimitsByLimitId") or {})) - {"codex"}),
    )


def parse_agy(response):
    rows = {}
    for line in response.splitlines():
        parts = line.strip().split("\t")
        if len(parts) != 4 or parts[0] != "Gemini Models":
            continue
        _, label, percent, iso = parts
        if not re.fullmatch(r"\d+(\.\d+)?%", percent):
            raise ValueError("percentage")
        date = dt.datetime.fromisoformat(iso)
        if not date.tzinfo or label in rows:
            raise ValueError("ambiguous reading")
        rows[label] = window(percent[:-1], date.timestamp())
    return dict(
        short=rows["Five Hour Limit Remaining"],
        weekly=rows["Weekly Limit Remaining"],
        allowed=True,
    )


def agy_seat(binary, profile, env):
    status = subprocess.run(
        [binary, "login", "--status"], capture_output=True, timeout=15,
        check=True, env=env, cwd=profile,
    )
    match = re.fullmatch(
        r"Signed in as ([^@\s<>]+@[^@\s<>]+)(?: \([^()\r\n]*\)\.?)?",
        status.stdout.decode("utf8").strip(),
    )
    if not match:
        raise ValueError("unverified Antigravity account")
    return hashlib.sha256(match[1].casefold().encode()).hexdigest()


def create_pins(pending):
    ROOT.mkdir(parents=True, exist_ok=True)
    for path, value in pending.items():
        with path.open("x") as f:
            f.write(value)


def read_agy(enroll=False, *, pending=None):
    # Use T3's own isolated quota profile, never the unrelated default CLI login.
    profile = (
        T3
        / "providers/antigravity"
        / hashlib.sha256(IDS[4].encode()).hexdigest()
        / "usage-home"
    )
    if (
        not (profile / ".gemini/antigravity-cli").is_dir()
        or profile.resolve() != profile
    ):
        raise ValueError("Missing T3 usage profile")
    env = dict(os.environ, HOME=str(profile), USERPROFILE=str(profile))
    for key in (
        "GEMINI_CLI_HOME",
        "GEMINI_HOME",
        "ANTIGRAVITY_HOME",
        "AGY_HOME",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
    ):
        env.pop(key, None)
    binary = HOME / "AppData/Local/agy/bin/agy.exe"
    pin = ROOT / "agy-seat"
    seat = agy_seat(binary, profile, env)
    enrolling = enroll and not pin.exists()
    if not enrolling:
        if not pin.is_file() or pin.read_text().strip() != seat:
            raise ValueError("unverified Antigravity account")
    out = subprocess.run(
        [binary, "usage", "--json"],
        capture_output=True,
        timeout=40,
        check=True,
        env=env,
        cwd=profile,
    )
    observed = time.time()
    d = json.loads(out.stdout)
    if d["status"] != "SUCCESS":
        raise ValueError("no Gemini usage")
    result = parse_agy(d["response"])
    result["at"] = observed
    if agy_seat(binary, profile, env) != seat:
        raise ValueError("unverified Antigravity account")
    if enrolling:
        if pending is None:
            create_pins({pin: seat})
        else:
            pending[pin] = seat
    return result


def bound_claude(thread):
    if not thread:
        return False
    uri = (T3 / "statev2.sqlite").as_uri() + "?mode=ro"
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=1)) as db:
            bindings = db.execute(
                "SELECT DISTINCT provider_instance_id FROM orchestration_v2_projection_provider_threads WHERE thread_id=?",
                (thread,),
            ).fetchall()
            return bindings == [(IDS[3],)]
    except sqlite3.Error:
        return False


def claude_status(payload):
    limits = payload.get("rate_limits") or {}

    def parse(name):
        r = limits[name]
        return window(100 - percent(r["used_percentage"]), r["resets_at"])

    return dict(
        short=parse("five_hour"),
        weekly=parse("seven_day"),
        at=time.time(),
        allowed=percent(limits.get("spend_limit", {}).get("used_percentage", 0)) < 100,
    )


def eligible(row, now):
    try:
        if not 0 <= now - row["at"] <= FRESH:
            return "stale"
        for key in ("short", "weekly"):
            pct, reset = window(*row[key])
            if reset <= now:
                return "reset pending confirmation"
            if pct <= 0:
                return key + " exhausted"
        if row["allowed"] is not True:
            return "provider restriction"
        if row.get("separate"):
            return "verify model-specific limits"
        return "ready"
    except (KeyError, TypeError, ValueError, OverflowError):
        return "unknown"


def priority(row, now):
    # Only compare already-qualified, equally suitable routes.
    short, s = row["short"]
    week, w = row["weekly"]
    pace = min(week / max(1, 100 * (w - now) / 604800), 2)
    near = (
        120
        if s - now <= 300
        else 65
        if s - now <= 900
        else 30
        if s - now <= 1800
        else 0
    )
    return round(
        (short + near) * min(1, pace) + 15 * pace + (50 if w - now <= 900 else 0), 2
    )


class EnrollmentError(ValueError):
    """Carry failed observations to the ledger before reporting the error."""

    def __init__(self, message, rows):
        super().__init__(message)
        self.rows = rows


def read_all(enroll=False):
    try:
        settings = json.loads((T3 / "settings.json").read_text(encoding="utf-8-sig"))
        providers = settings["providerInstances"]
        if not isinstance(providers, dict):
            raise ValueError("Invalid provider instances")
    except (KeyError, OSError, TypeError, ValueError) as error:
        if not enroll:
            raise
        failed = {k: {"reason": "unverified provider settings"} for k in IDS}
        raise EnrollmentError("unverified provider settings", failed) from error
    pins = ROOT / "seats.json"
    pinned = pins.exists()
    try:
        saved = json.loads(pins.read_text()) if pinned else {}
        if not isinstance(saved, dict):
            raise ValueError("Invalid Codex pins")
    except (OSError, ValueError) as error:
        if not enroll:
            raise
        failed = {k: {"reason": "unverified Codex seats"} for k in IDS[:3]}
        raise EnrollmentError("unverified Codex seats", failed) from error
    pending = {}

    def read(i):
        k = IDS[i]
        try:
            p = providers[k]
            if p.get("driver") != ("codex" if i < 3 else k):
                return {"reason": "unverified driver"}
            if p.get("enabled") is False or p.get("usageAccess") != "allowed":
                return {"reason": "disabled"}
            cfg = p.get("config", {})
            if i < 3:
                path = (
                    cfg.get("shadowHomePath") or cfg.get("homePath") or HOME / ".codex"
                )
                if Path(path).resolve() != (HOME / HOMES[i]).resolve():
                    return {"reason": "home changed"}
                result = read_codex(i)
                if not enroll and saved.get(k) != result["seat"]:
                    return {"reason": "seat changed or unverified"}
            elif cfg:
                return {"reason": "custom profile requires verification"}
            elif i == 3:
                from claude_usage import probe
                return probe()
            else:
                result = read_agy(enroll=enroll, pending=pending)
            if "at" not in result:
                result["at"] = time.time()
            return result
        except (
            OSError,
            subprocess.SubprocessError,
            KeyError,
            ValueError,
            TypeError,
            StopIteration,
            AttributeError,
            OverflowError,
        ):
            return {"reason": "unknown"}

    with futures.ThreadPoolExecutor(max_workers=5) as ex:
        rows = dict(zip(IDS, ex.map(read, range(5))))
    if enroll:
        keys = {k: rows[k].get("seat") for k in IDS[:3]}
        seats = list(keys.values())
        duplicates = {seat for seat in seats if seat and seats.count(seat) > 1}
        error = None
        if not all(seats):
            error = "unverified Codex seats"
        elif duplicates:
            error = "duplicate Codex seats"
        elif pinned and saved != keys:
            error = "Codex seats changed"
        elif "reason" in rows[IDS[4]]:
            error = "unverified Antigravity account"
        if error:
            for k, seat in keys.items():
                if not seat or seat in duplicates or saved.get(k) != seat:
                    rows[k] = {"reason": rows[k].get("reason", "seat changed or unverified")}
            if pending:
                rows[IDS[4]] = {"reason": "unverified Antigravity account"}
            raise EnrollmentError(error, rows)
        if not pinned:
            pending[pins] = json.dumps(keys)
        try:
            create_pins(pending)
        except OSError as error:
            if pins in pending:
                for k in keys:
                    rows[k] = {"reason": "unverified Codex seats"}
            if ROOT / "agy-seat" in pending:
                rows[IDS[4]] = {"reason": "unverified Antigravity account"}
            raise EnrollmentError("Could not save enrollment pins", rows) from error
    return rows


def summarize(rows, now):
    output = {}
    for k, r in rows.items():
        state = r.get("reason") or eligible(r, now)
        info = {"state": state}
        if state not in ("unknown", "stale") and "short" in r and "weekly" in r:
            for name in ("short", "weekly"):
                pct, ts = r[name]
                info[name] = (
                    f"{pct:g}% remaining, {stamp(ts)}, {max(0, math.ceil(ts - now))}s"
                )
        if state == "ready":
            info["priority"] = priority(r, now)
        output[k] = info
    return output
