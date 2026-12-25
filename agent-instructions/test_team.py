"""Offline quota and lease regression tests."""

import io
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

import limits
import team

NOW = 1_800_000_000
FIRST, SECOND = limits.IDS[:2]


def quota(now=NOW, *, short=50, weekly=70, short_reset=3600, allowed=True):
    return {
        "at": now,
        "short": [short, now + short_reset],
        "weekly": [weekly, now + 604_800],
        "allowed": allowed,
    }


class TeamTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.db = self.enterContext(closing(team.connect(self.root)))

    def test_one_percent_near_reset_can_win_and_reset_requires_confirmation(self):
        rows = {FIRST: quota(short=1, short_reset=60), SECOND: quota(short=90)}
        reservation = team.check(
            self.db, rows, NOW, "near-reset", (SECOND, FIRST), checkpointable=True
        )
        self.assertEqual(reservation.get("selected"), FIRST)
        team.update(self.db, "finish", "near-reset", reservation["lease"], NOW)

        pending = team.check(self.db, rows, NOW + 60, "next-work", (FIRST,))
        self.assertNotIn("selected", pending)
        self.assertEqual(
            pending["accounts"][FIRST]["state"], "reset pending confirmation"
        )

        rows[FIRST] = quota(NOW + 60, short=100)
        refreshed = team.check(self.db, rows, NOW + 60, "next-work", (FIRST,))
        self.assertEqual(refreshed.get("selected"), FIRST)

    def test_exhaustion_in_either_window_prevents_reservation(self):
        rows = {FIRST: quota(short=0), SECOND: quota(weekly=0)}
        result = team.check(self.db, rows, NOW, "exhausted", (FIRST, SECOND))
        self.assertNotIn("selected", result)
        self.assertEqual(result["accounts"][FIRST]["state"], "short exhausted")
        self.assertEqual(result["accounts"][SECOND]["state"], "weekly exhausted")
        self.assertEqual(self.db.execute("SELECT count(*) FROM jobs").fetchone()[0], 0)

    def test_unusable_quota_fails_closed_without_creating_a_job(self):
        cases = (
            ({FIRST: quota(NOW - limits.FRESH - 1)}, "stale"),
            ({FIRST: quota(NOW + 1)}, "stale"),
            ({FIRST: {}}, "unknown"),
            ({FIRST: {"at": NOW, "short": [50, NOW + 60]}}, "unknown"),
            ({FIRST: quota(short=101)}, "unknown"),
            ({FIRST: quota(allowed=False)}, "provider restriction"),
            ({}, None),
        )
        for rows, state in cases:
            with self.subTest(rows=rows):
                result = team.check(self.db, rows, NOW, "unusable", (FIRST,))
                self.assertNotIn("selected", result)
                if state is None:
                    self.assertNotIn(FIRST, result["accounts"])
                else:
                    self.assertEqual(result["accounts"][FIRST]["state"], state)
                self.assertEqual(
                    self.db.execute("SELECT count(*) FROM jobs").fetchone()[0], 0
                )

    def test_simultaneous_reservations_on_one_account(self):
        self.assert_exclusive_reservations((FIRST, FIRST), {})

    def test_simultaneous_reservations_across_accounts_on_one_pool(self):
        self.assert_exclusive_reservations(
            (FIRST, SECOND), {FIRST: "shared", SECOND: "shared"}
        )

    def assert_exclusive_reservations(self, providers, pools):
        barrier = Barrier(2)
        rows = {provider: quota() for provider in providers}

        def reserve(task, provider):
            with closing(team.connect(self.root)) as db:
                barrier.wait(timeout=5)
                return team.check(db, rows, NOW, task, (provider,), pools)

        with ThreadPoolExecutor(max_workers=2) as workers:
            futures = [
                workers.submit(reserve, f"task-{i}", provider)
                for i, provider in enumerate(providers)
            ]
            results = [future.result(timeout=15) for future in futures]

        self.assertEqual(sum("lease" in result for result in results), 1)
        for provider, result in zip(providers, results):
            if "lease" in result:
                self.assertEqual(result["selected"], provider)
            else:
                self.assertEqual(result["accounts"][provider]["state"], "busy")
        self.assertEqual(self.db.execute("SELECT count(*) FROM jobs").fetchone()[0], 1)

    def test_expired_owner_is_fenced_before_and_after_reconciling(self):
        rows = {FIRST: quota()}
        owner = team.check(self.db, rows, NOW, "recover", (FIRST,))["lease"]
        expired = NOW + team.LEASE
        rows[FIRST] = quota(expired)
        result = team.check(self.db, rows, expired, "recover", (FIRST,))
        self.assertNotIn("lease", result)
        self.assertEqual(result["accounts"][FIRST]["state"], "expired - reconcile")

        with self.assertRaises(ValueError):
            team.update(
                self.db, "reconcile", "recover", owner, expired - 1, confirmed=True
            )
        with self.assertRaises(ValueError):
            team.update(self.db, "reconcile", "recover", owner, expired)
        with self.assertRaises(ValueError):
            team.update(self.db, "renew", "recover", owner, expired)

        result = team.update(
            self.db, "reconcile", "recover", owner, expired, confirmed=True
        )
        self.assertEqual(result["status"], "paused")
        with self.assertRaises(ValueError):
            team.update(self.db, "reconcile", "recover", owner, expired, confirmed=True)

        resumed = team.check(self.db, rows, expired, "recover", (FIRST,))
        self.assertNotEqual(resumed["lease"], owner)
        for action in ("renew", "save", "pause", "finish", "reconcile"):
            with self.subTest(action=action), self.assertRaises(ValueError):
                team.update(
                    self.db,
                    action,
                    "recover",
                    owner,
                    expired,
                    checkpoint="replayed checkpoint",
                    confirmed=True,
                )

        result = team.update(self.db, "finish", "recover", resumed["lease"], expired)
        self.assertEqual(result["status"], "done")
        with self.assertRaises(ValueError):
            team.check(self.db, rows, expired, "recover", (FIRST,))

    def test_checkpoint_survives_reopen_reconcile_and_provider_switch(self):
        checkpoint = json.dumps(
            dict(
                objective="Finish task",
                constraints="Keep scope",
                work="Edited fixture",
                checks="Unit test passed",
                remaining="Review changes",
                next="Open diff",
                worker="fixture",
            )
        )
        with closing(team.connect(self.root)) as first_process:
            owner = team.check(
                first_process, {FIRST: quota()}, NOW, "recover", (FIRST,)
            )["lease"]
            team.update(first_process, "save", "recover", owner, NOW + 1, checkpoint)

        expired = NOW + 1 + team.LEASE
        with closing(team.connect(self.root)) as recovery_process:
            team.update(
                recovery_process, "reconcile", "recover", owner, expired, confirmed=True
            )
            reservation = team.check(
                recovery_process,
                {SECOND: quota(expired)},
                expired,
                "recover",
                (SECOND,),
            )
            self.assertEqual(reservation.get("selected"), SECOND)
            job = recovery_process.execute(
                "SELECT * FROM jobs WHERE task=?", ("recover",)
            ).fetchone()
            self.assertEqual(job["checkpoint"], checkpoint)
            self.assertEqual(job["owner"], reservation["lease"])
            self.assertEqual(job["status"], "active")


class ParserTests(unittest.TestCase):
    def test_malformed_claude_status_clears_previously_usable_cache(self):
        malformed = (
            "{",
            "[]",
            '{"rate_limits": {"five_hour": {}}}',
            '{"rate_limits": {"five_hour": {"used_percentage": 5, "resets_at": 1e309},'
            ' "seven_day": {"used_percentage": 10, "resets_at": 1800604800}}}',
        )
        with TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / "claude.json"
            for payload in malformed:
                with self.subTest(payload=payload):
                    cache.write_text(json.dumps(quota()), encoding="utf-8")
                    output = io.StringIO()
                    with (
                        patch.object(team, "ROOT", root),
                        patch("sys.stdin", io.StringIO(payload)),
                        redirect_stdout(output),
                    ):
                        team.statusline()
                    self.assertEqual(json.loads(cache.read_text(encoding="utf-8")), {})
                    self.assertEqual(output.getvalue(), "")

    def test_agy_parses_both_windows_with_timezone_offsets(self):
        response = (
            "Gemini Models\tFive Hour Limit Remaining\t1%\t2027-01-02T05:30:00+05:30\n"
            "Gemini Models\tWeekly Limit Remaining\t80.5%\t2027-01-08T00:00:00Z"
        )
        self.assertEqual(
            limits.parse_agy(response),
            {
                "short": [1.0, 1_798_848_000],
                "weekly": [80.5, 1_799_366_400],
                "allowed": True,
            },
        )

    def test_agy_rejects_malformed_or_ambiguous_windows(self):
        short = "Gemini Models\tFive Hour Limit Remaining\t1%\t2027-01-02T00:00:00Z"
        weekly = "Gemini Models\tWeekly Limit Remaining\t80%\t2027-01-08T00:00:00Z"
        cases = (
            ("missing weekly", short),
            ("duplicate short", "\n".join((short, short, weekly))),
            ("invalid percent", "\n".join((short.replace("1%", "1"), weekly))),
            ("out of range", "\n".join((short.replace("1%", "101%"), weekly))),
            ("naive timestamp", "\n".join((short.removesuffix("Z"), weekly))),
        )
        for issue, response in cases:
            with self.subTest(issue=issue), self.assertRaises((KeyError, ValueError)):
                limits.parse_agy(response)


if __name__ == "__main__":
    unittest.main()
