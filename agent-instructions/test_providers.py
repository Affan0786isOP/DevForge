"""Offline provider fixtures. Never read a real login or invoke a CLI."""

import hashlib
import json
import os
import subprocess
import time
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

import claude_usage as claude
import guard
import limits
import provider
import team


class ClaudeTests(unittest.TestCase):
    def setUp(self):
        self.account = dict(email="Example@test.invalid", apiProvider="firstParty",
                            subscriptionType="Claude Pro")
        self.pin = claude.seat(self.account)
        self.usage = {
            "five_hour": dict(utilization=15, resets_at="2027-01-01T00:00:00Z"),
            "seven_day": dict(utilization=25, resets_at="2027-01-04T05:30:00+05:30"),
        }

    def reply(self, ids="01", available=True):
        answers = {"0": dict(account=self.account),
                   "1": dict(rate_limits_available=available, rate_limits=self.usage)}
        return b"\n".join(json.dumps(dict(
            type="control_response", response=dict(
                request_id=i, subtype="success", response=answers[i]
            ))).encode() for i in ids)

    def test_seat_and_reading(self):
        normalized = dict(self.account, subscriptionType="pro", email="example@test.invalid")
        self.assertEqual(claude.seat(normalized), self.pin)
        for change in (dict(apiProvider="other"), dict(subscriptionType="max"),
                       dict(email=""), dict(email=None)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                claude.seat(dict(self.account, **change))
        self.usage.update(spend=None, spend_limit=dict(utilization=20),
                          model_scoped={"model": dict(utilization=50)})
        row = claude.parse(self.reply("10"), self.pin)
        self.assertTrue(row["allowed"])
        self.assertEqual(row["short"], [85, 1798761600])
        self.assertEqual(row["weekly"], [75, 1799020800])

    def test_ambiguous_or_unavailable(self):
        for reply, pin in [(self.reply(), "wrong"), (self.reply(available=False), self.pin),
                           *((self.reply(ids), self.pin) for ids in ("001", "011", "1", "0"))]:
            with self.assertRaises(ValueError):
                claude.parse(reply, pin)
        self.usage["five_hour"]["resets_at"] = "2027-01-01T00:00:00"
        with self.assertRaises(ValueError):
            claude.parse(self.reply(), self.pin)

    def test_malformed_optional_limits_even_when_already_locked(self):
        self.usage["seven_day"]["locked_reason"] = "blocked"
        for key in ("spend", "spend_limit", "model_scoped"):
            cases = [False, "", 1, {"utilization": True}, {"utilization": -1},
                     {"utilization": "5"}, {"utilization": None}]
            if key == "model_scoped":
                cases += [[{}], [None], [{"utilization": False}], {"model": "bad"},
                          [{"utilization": 101}], [{"locked_reason": [], "utilization": 1}]]
            else:
                cases += [{}, []]
            for value in cases:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    self.usage[key] = value
                    claude.parse(self.reply(), self.pin)
            del self.usage[key]

    def test_locks_and_exhausted_budgets(self):
        for name in ("five_hour", "seven_day"):
            row = self.usage[name]
            row["locked_reason"] = "disabled"
            self.assertFalse(claude.parse(self.reply(), self.pin)["allowed"])
            for reason in (0, {}, [], True):
                row["locked_reason"] = reason
                with self.assertRaises(ValueError):
                    claude.parse(self.reply(), self.pin)
            del row["locked_reason"]
        for name, value in (("spend", dict(utilization=100)),
                            ("spend_limit", dict(utilization=100)),
                            ("model_scoped", [dict(locked_reason="disabled")]),
                            ("model_scoped", {"m": dict(utilization=100)})):
            self.usage[name] = value
            self.assertFalse(claude.parse(self.reply(), self.pin)["allowed"])
            del self.usage[name]

    def test_request_isolation_and_failure(self):
        keys = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN",
                "ANTHROPIC_BASE_URL", "CLAUDECODE", "CLAUDE_CONFIG_DIR", "T3CODE_THREAD_ID")
        with patch.dict(os.environ, dict.fromkeys(keys, "fixture")), patch.object(
                claude.subprocess, "run") as run:
            run.return_value.stdout = b"ok"
            self.assertEqual(claude.request(["auth"], b"input"), b"ok")
            options = run.call_args.kwargs
            self.assertTrue(options["check"])
            self.assertEqual(options["input"], b"input")
            self.assertFalse(set(keys) & options["env"].keys())
            run.side_effect = subprocess.CalledProcessError(1, "fixture")
            with self.assertRaises(subprocess.CalledProcessError):
                claude.request(["auth"])

    def test_probe_requires_pin_and_refuses_replacement(self):
        auth = json.dumps(dict(self.account, loggedIn=True, authMethod="claude.ai"))
        with TemporaryDirectory() as folder, patch.object(claude, "ROOT", Path(folder)), \
                patch.object(claude, "request") as request:
            with self.assertRaises(FileNotFoundError):
                claude.probe()
            request.side_effect = [auth, self.reply(), self.reply(), auth, self.reply()]
            self.assertTrue(claude.probe(enroll=True)["allowed"])
            self.assertEqual((Path(folder) / "claude-seat").read_text(), self.pin)
            self.assertTrue(claude.probe()["allowed"])
            with self.assertRaises(FileExistsError):
                claude.probe(enroll=True)


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.multiple(limits, ROOT=self.root, T3=self.root))
        self.profile = (self.root / "providers/antigravity" /
                        hashlib.sha256(b"antigravity").hexdigest() / "usage-home")
        (self.profile / ".gemini/antigravity-cli").mkdir(parents=True)
        self.login = Mock(stdout=b"Signed in as Worker@test.invalid (Test User).\n")
        self.other = Mock(stdout=b"Signed in as changed@test.invalid")
        self.report = Mock(stdout=json.dumps(dict(status="SUCCESS", response=(
            "Gemini Models\tFive Hour Limit Remaining\t10%\t2027-01-01T00:00:00Z\n"
            "Gemini Models\tWeekly Limit Remaining\t80%\t2027-01-04T00:00:00Z"))))

    def enrollment_settings(self):
        providers = {
            k: dict(driver="codex", usageAccess="allowed",
                    config=dict(homePath=str(self.root / limits.HOMES[i])))
            for i, k in enumerate(limits.IDS[:3])
        }
        providers[limits.IDS[4]] = dict(driver=limits.IDS[4], usageAccess="allowed")
        (self.root / "settings.json").write_text(json.dumps(dict(providerInstances=providers)))
        self.enterContext(patch.object(limits, "HOME", self.root))

    def test_failed_enrollment_revokes_permit_before_raising_and_defers_pins(self):
        self.enrollment_settings()
        first = limits.IDS[0]
        pins = self.root / "seats.json"
        saved = dict(zip(limits.IDS[:3], ("a", "b", "c")))
        pins.write_text(json.dumps(saved))
        with (closing(team.connect(self.root)) as db,
              patch.multiple(team, ROOT=self.root, connect=Mock(return_value=db)),
              patch("sys.argv", ["team.py", "enroll"]),
              patch.object(limits.subprocess, "run") as run,
              patch.object(limits, "read_codex") as codex):
            for seats, error in ((("changed", "b", "c"), "seats changed"),
                                 (("a", "a", "c"), "duplicate")):
                with self.subTest(error=error):
                    now = time.time()
                    row = dict(short=[50, now + 600], weekly=[70, now + 3600],
                               allowed=True, at=now)
                    job = team.check(db, {first: row}, now, "worker", [first])
                    team.dispatch(db, job, now)
                    codex.side_effect = lambda i: dict(row, seat=seats[i])
                    run.side_effect = [self.login, self.report, self.login]
                    with self.assertRaisesRegex(ValueError, error):
                        team.main()
                    request = dict(title=job["title"], target={"providerInstanceId": first})
                    self.assertFalse(guard.accept(db, request))
                    self.assertEqual(team.recover(db, "worker", None)["revoked"], 1)
                    self.assertEqual(db.execute("SELECT state FROM eligibility WHERE provider=?",
                                                (first,)).fetchone()[0], "seat changed or unverified")
                    self.assertEqual(json.loads(pins.read_text()), saved)
                    self.assertFalse((self.root / "agy-seat").exists())
                    team.update(db, "pause", "worker", job["lease"])

    def test_missing_provider_instances_revokes_permits_without_pinning(self):
        (self.root / "settings.json").write_text("{}")
        with (closing(team.connect(self.root)) as db,
              patch.multiple(team, ROOT=self.root, connect=Mock(return_value=db)),
              patch("sys.argv", ["team.py", "enroll"])):
            now = time.time()
            row = dict(short=[50, now + 600], weekly=[70, now + 3600], allowed=True, at=now)
            for k in limits.IDS:
                job = team.check(db, {k: row}, now, k, [k])
                team.dispatch(db, job, now)
            with self.assertRaises(limits.EnrollmentError):
                team.main()
            for k in limits.IDS:
                self.assertEqual(team.recover(db, k, None)["revoked"], 1)
            self.assertFalse((self.root / "seats.json").exists())
            self.assertFalse((self.root / "agy-seat").exists())

    def test_codex_pins_wait_for_verified_antigravity(self):
        self.enrollment_settings()
        with (patch.object(limits, "read_codex", side_effect=lambda i: dict(seat=str(i))),
              patch.object(limits.subprocess, "run") as run):
            run.side_effect = [self.login, self.report, self.other]
            with self.assertRaisesRegex(ValueError, "unverified Antigravity"):
                limits.read_all(enroll=True)
            self.assertFalse((self.root / "seats.json").exists())
            run.side_effect = [self.login, self.report, self.login]
            limits.read_all(enroll=True)
            self.assertTrue((self.root / "seats.json").exists())
            self.assertTrue((self.root / "agy-seat").exists())

    def test_agy_enrollment_and_account_switch(self):
        pin = self.root / "agy-seat"
        with patch.object(limits.subprocess, "run") as run:
            run.side_effect = [self.login, self.report, self.login] * 2
            self.assertTrue(limits.read_agy(enroll=True)["allowed"])
            expected = hashlib.sha256(b"worker@test.invalid").hexdigest()
            self.assertEqual(pin.read_text(), expected)
            self.assertTrue(limits.read_agy()["allowed"])
            self.assertTrue(all(c.kwargs["cwd"] == self.profile for c in run.call_args_list))
            self.assertEqual(run.call_args_list[0].args[0][1:], ["login", "--status"])
            for enroll, replies in [(False, [self.other]), (True, [self.other]),
                                    (False, [self.login, self.report, self.other])]:
                run.side_effect = replies
                with self.assertRaisesRegex(ValueError, "unverified Antigravity"):
                    limits.read_agy(enroll=enroll)
                self.assertEqual(pin.read_text(), expected)

    def test_agy_zero_before_reset_survives_late_identity_check(self):
        self.enrollment_settings()
        agy, sibling = limits.IDS[4], limits.IDS[0]
        pools = {agy: "shared", sibling: "shared"}
        (self.root / "agy-seat").write_text(hashlib.sha256(b"worker@test.invalid").hexdigest())
        self.report.stdout = self.report.stdout.replace("10%", "0%")
        reset = limits.parse_agy(json.loads(self.report.stdout)["response"])["short"][1]
        now = reset - 1

        replies = iter([(reset - 1, self.login), (reset - 1, self.report), (reset + 1, self.login)])

        def run(*args, **kwargs):
            nonlocal now
            now, reply = next(replies)
            return reply

        with (closing(team.connect(self.root)) as db,
              patch.object(limits, "read_codex", return_value={}),
              patch.object(limits.subprocess, "run", side_effect=run),
              patch.object(limits, "time") as clock):
            clock.time.side_effect = lambda: now
            row = dict(short=[50, now + 600], weekly=[70, now + 3600], allowed=True, at=now)
            job = team.check(db, {sibling: row}, now, "worker", [sibling], pools)
            team.dispatch(db, job, now)
            reading = limits.read_all()[agy]
            self.assertEqual(reading["at"], reset - 1)
            self.assertGreater(now, reset)
            team.check(db, {agy: reading}, now, pools=pools)
            self.assertEqual(db.execute("SELECT reset FROM pool_holds").fetchone()[0], reset)
            request = dict(title=job["title"], target={"providerInstanceId": sibling})
            self.assertFalse(guard.accept(db, request, now))

    def test_agy_missing_identity_pin_or_unstable_enrollment(self):
        with patch.object(limits.subprocess, "run") as run:
            for enroll, replies in [(False, [self.login]), (True, [Mock(stdout=b"Signed in")]),
                                    (True, [self.login, self.report, self.other])]:
                run.side_effect = replies
                with self.assertRaises(ValueError):
                    limits.read_agy(enroll=enroll)
                self.assertFalse((self.root / "agy-seat").exists())

    def test_close_failure_still_reaps_codex(self):
        with patch.dict(os.environ, APPDATA=str(self.root)), \
                patch.object(Path, "glob", return_value=iter(["fixture"])), \
                patch.object(provider.subprocess, "Popen") as popen, \
                patch.object(provider.threading, "Timer") as timer:
            process = popen.return_value
            process.stdout.__iter__.return_value = []
            process.stdin.close.side_effect = BrokenPipeError()
            process.wait.side_effect = [subprocess.TimeoutExpired("fixture", 2), 0]
            with self.assertRaises(BrokenPipeError):
                provider.codex(self.root)
            timer.return_value.cancel.assert_called_once()
            process.kill.assert_called_once()
            self.assertEqual(process.wait.call_args_list, [call(2), call()])
            process.stdout.close.assert_called_once()
