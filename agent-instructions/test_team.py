"""Offline quota and lease regression tests."""

import io
import json
import sqlite3
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier, Event
from unittest.mock import patch

import guard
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


    def reserve(self, provider=FIRST, pools=None):
        return team.check(self.db, {provider: quota()}, NOW, "worker", [provider], pools)

    @staticmethod
    def request(job):
        return dict(title=job["title"], target={"providerInstanceId": job["selected"]})

    def test_new_observation_revokes_before_and_after_dispatch(self):
        for issued in (False, True):
            for failure in (quota(NOW + 1, short=0), quota(NOW + 1, weekly=0),
                            {"reason": "seat changed or unverified"}, {}):
                with self.subTest(issued=issued, failure=failure):
                    job = self.reserve()
                    if issued:
                        team.dispatch(self.db, job, NOW)
                    team.check(self.db, {FIRST: failure}, NOW + 1)
                    self.assertFalse(guard.accept(self.db, self.request(job), NOW + 1,
                                                  issue=not issued))
                    # Recovery cannot resurrect a revoked title.
                    team.check(self.db, {FIRST: quota(NOW + 2)}, NOW + 2)
                    self.assertFalse(guard.accept(self.db, self.request(job), NOW + 2,
                                                  issue=not issued))
                    if issued:
                        self.assertEqual(team.recover(self.db, "worker", None)["revoked"], 1)
                    team.update(self.db, "pause", "worker", job["lease"], NOW + 2)
                    self.db.execute("DELETE FROM eligibility")

    def test_busy_does_not_mask_eligibility_and_guard_requires_it(self):
        job = self.reserve()
        info = team.check(self.db, {FIRST: quota(NOW + 1)}, NOW + 1)
        self.assertEqual(info["accounts"][FIRST]["state"], "busy")
        team.dispatch(self.db, job, NOW + 1)
        self.db.execute("DELETE FROM eligibility")
        self.assertFalse(guard.accept(self.db, self.request(job), NOW + 2))

    def test_shared_observed_exhaustion_revokes_sibling_until_confirmed_reset(self):
        pools = {FIRST: "shared", SECOND: "shared"}
        job = self.reserve(SECOND, pools)
        team.dispatch(self.db, job, NOW)
        rows = {FIRST: quota(NOW + 1, short=0, short_reset=50), SECOND: quota(NOW + 1)}
        team.check(self.db, rows, NOW + 1, pools=pools)
        self.assertFalse(guard.accept(self.db, self.request(job), NOW + 1))
        self.assertEqual(team.recover(self.db, "worker", None)["revoked"], 1)
        team.update(self.db, "pause", "worker", job["lease"], NOW + 1)
        self.assertNotIn("selected", team.check(
            self.db, {SECOND: quota(NOW + 60)}, NOW + 60, "worker", [SECOND], pools))
        rows = {FIRST: quota(NOW + 61), SECOND: quota(NOW + 61)}
        self.assertEqual(team.check(self.db, rows, NOW + 61, "worker", [SECOND], pools)
                         ["selected"], SECOND)

    def test_delayed_exhaustion_after_unknown_still_blocks_sibling(self):
        pools = {FIRST: "shared", SECOND: "shared"}
        job = self.reserve(SECOND, pools)
        team.dispatch(self.db, job, NOW)
        exhausted = {FIRST: quota(NOW + 1, short=0, short_reset=5)}
        team.check(self.db, {FIRST: {"reason": "unknown"}}, NOW + 2, pools=pools)
        team.check(self.db, exhausted, NOW + 3, pools=pools)
        self.assertEqual(self.db.execute("SELECT state FROM eligibility WHERE provider=?",
                                         (FIRST,)).fetchone()[0], "unknown")
        self.assertEqual(self.db.execute("SELECT reset FROM pool_holds").fetchone()[0], NOW + 6)
        self.assertFalse(guard.accept(self.db, self.request(job), NOW + 3))
        team.update(self.db, "pause", "worker", job["lease"], NOW + 3)
        self.assertNotIn("selected", team.check(
            self.db, {SECOND: quota(NOW + 7)}, NOW + 7, "worker", [SECOND], pools))
        team.check(self.db, {FIRST: quota(NOW + 8)}, NOW + 8, pools=pools)
        # A duplicate delayed result cannot undo confirmed replenishment.
        team.check(self.db, exhausted, NOW + 9, pools=pools)
        self.assertEqual(team.check(self.db, {SECOND: quota(NOW + 9)}, NOW + 9,
                                    "worker", [SECOND], pools)["selected"], SECOND)

    def test_shared_pool_requires_each_reporter_to_confirm_its_own_reset(self):
        pools = {FIRST: "shared", SECOND: "shared"}
        team.check(self.db, {FIRST: quota(short=0, short_reset=80)}, NOW, pools=pools)
        team.check(self.db, {SECOND: quota(NOW + 1, short=0, short_reset=10)},
                   NOW + 1, pools=pools)
        for elapsed in (12, 81):
            rows = {FIRST: {}, SECOND: quota(NOW + elapsed)}
            result = team.check(self.db, rows, NOW + elapsed, "worker", [SECOND], pools)
            self.assertEqual(result["accounts"][SECOND]["state"], "blocked")
            self.assertNotIn("selected", result)
        rows[FIRST] = quota(NOW + 82)
        self.assertEqual(team.check(self.db, rows, NOW + 82, "worker", [SECOND], pools)
                         ["selected"], SECOND)

    def test_reset_during_probe_still_revokes_shared_permit(self):
        pools = {FIRST: "shared", SECOND: "shared"}
        job = self.reserve(SECOND, pools)
        team.dispatch(self.db, job, NOW)
        rows = {FIRST: quota(NOW + 1, short=0, short_reset=2), SECOND: quota(NOW + 5)}
        result = team.check(self.db, rows, NOW + 5, pools=pools)
        self.assertEqual(result["accounts"][FIRST]["state"], "reset pending confirmation")
        self.assertEqual(result["accounts"][SECOND]["state"], "blocked")
        self.assertFalse(guard.accept(self.db, self.request(job), NOW + 5))
        team.update(self.db, "pause", "worker", job["lease"], NOW + 5)
        self.assertNotIn("selected", team.check(
            self.db, {SECOND: quota(NOW + 6)}, NOW + 6, "worker", [SECOND], pools))
        rows = {FIRST: quota(NOW + 7), SECOND: quota(NOW + 7)}
        self.assertEqual(team.check(self.db, rows, NOW + 7, "worker", [SECOND], pools)
                         ["selected"], SECOND)

    def test_one_percent_rechecks_reserved_work_before_and_after_dispatch(self):
        for provider, issued, checkpointable in (
            (FIRST, False, False), (SECOND, False, True),
            (limits.IDS[2], True, False), (limits.IDS[3], True, True),
        ):
            with self.subTest(issued=issued, checkpointable=checkpointable):
                job = team.check(self.db, {provider: quota()}, NOW, provider, [provider],
                                 checkpointable=checkpointable)
                if issued:
                    team.dispatch(self.db, job, NOW)
                drop = quota(NOW + 1, weekly=1) if issued else quota(NOW + 1, short=1)
                team.check(self.db, {provider: drop}, NOW + 1)
                self.assertEqual(guard.accept(self.db, self.request(job), NOW + 1,
                                              issue=not issued), checkpointable)
                if not checkpointable:
                    self.assertIsNone(self.db.execute(
                        "SELECT * FROM tickets WHERE provider=?", (provider,)).fetchone())
                    if issued:
                        self.assertEqual(team.recover(self.db, provider, None)["revoked"], 1)

    def test_manual_pool_and_independent_blocks_clear_separately(self):
        pools = {FIRST: "shared", SECOND: "shared"}
        job = self.reserve(SECOND, pools)
        team.block_provider(self.db, FIRST, "unknown", NOW, pools)
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 1)
        team.block_provider(self.db, FIRST, "weekly", NOW, pools)
        self.assertFalse(guard.accept(self.db, self.request(job), NOW, issue=True))
        team.update(self.db, "pause", "worker", job["lease"], NOW)
        self.assertNotIn("selected", self.reserve(SECOND, pools))
        team.clear_confirmed(self.db, SECOND, pools, pool=True)
        self.assertNotIn("selected", self.reserve(FIRST, pools))
        self.assertEqual(self.reserve(SECOND, pools)["selected"], SECOND)

    def test_clock_is_sampled_after_contended_begin(self):
        def contend(action, expired):
            waiting = Event()
            connected = Event()
            start = Event()
            now = NOW

            def worker():
                with closing(team.connect(self.root)) as db:
                    db.set_trace_callback(lambda sql: waiting.set() if sql == "BEGIN IMMEDIATE" else None)
                    connected.set()
                    self.assertTrue(start.wait(5))
                    return action(db, lambda: now)

            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(worker)
                # Establish the connection before taking the competing write lock.
                self.assertTrue(connected.wait(5))
                self.db.execute("BEGIN IMMEDIATE")
                try:
                    start.set()
                    self.assertTrue(waiting.wait(5))
                    now = expired
                finally:
                    self.db.commit()
                return future.result(timeout=5)

        result = contend(lambda db, clock: team.check(
            db, {FIRST: quota()}, task="worker", candidates=[FIRST], clock=clock),
            NOW + limits.FRESH + 1)
        self.assertNotIn("selected", result)
        self.db.execute("DELETE FROM eligibility")
        job = self.reserve()
        self.assertFalse(contend(lambda db, clock: guard.accept(
            db, self.request(job), issue=True, clock=clock), NOW + 90))
        team.dispatch(self.db, job, NOW)
        self.assertFalse(contend(lambda db, clock: guard.accept(
            db, self.request(job), clock=clock), NOW + 90))

    def test_resume_retains_receipts_and_recovers_only_current_launch(self):
        first = self.reserve()
        team.dispatch(self.db, first, NOW)
        team.receipt(self.db, "worker", first["lease"], FIRST, "host-1")
        team.update(self.db, "pause", "worker", first["lease"], NOW)
        second = self.reserve(SECOND)
        team.dispatch(self.db, second, NOW)
        self.assertIsNone(team.recover(self.db, "worker", None)["receipt"])
        with self.assertRaises(sqlite3.IntegrityError):
            team.receipt(self.db, "worker", second["lease"], SECOND, "host-1")
        team.receipt(self.db, "worker", second["lease"], SECOND, "host-2")
        latest = team.recover(self.db, "worker", None)
        self.assertEqual(latest["receipt"], "host-2")
        self.assertEqual(second["title"], f"[worker:{latest['nonce']}]")
        self.assertEqual([r[0] for r in self.db.execute(
            "SELECT receipt FROM admissions ORDER BY receipt")], ["host-1", "host-2"])

    def test_legacy_jobs_and_both_hold_formats_survive_upgrade(self):
        self.db.executescript("""
            DROP TABLE jobs;
            CREATE TABLE jobs(task TEXT PRIMARY KEY, owner TEXT, provider TEXT, pool TEXT,
                until REAL, status TEXT, checkpoint TEXT);
            INSERT INTO jobs VALUES ('worker','owner','codex','shared',0,'paused','note');
            DROP TABLE pool_holds;
            CREATE TABLE pool_holds(pool TEXT, window TEXT, source TEXT,
                observed REAL, reset REAL, PRIMARY KEY(pool, window));
            INSERT INTO pool_holds VALUES ('shared','short','codex',1,100);
            INSERT INTO blocked VALUES ('codex_codex_2',2);
            INSERT INTO holds VALUES ('codex_codex_2','short',50);
        """)
        with closing(team.connect(self.root)) as migrated:
            team.check(migrated, {}, 3, pools={FIRST: "shared", SECOND: "shared"})
        with closing(team.connect(self.root)) as reopened:
            job = team.recover(reopened, "worker", None)
            self.assertEqual((job["checkpointable"], job["checkpoint"]), (0, "note"))
            self.assertEqual(dict(reopened.execute("SELECT source,reset FROM pool_holds")),
                             {FIRST: 100, SECOND: 50})

    def test_legacy_admissions_migration_preserves_unique_receipts(self):
        self.db.executescript("""
            DROP TABLE admissions;
            CREATE TABLE admissions(task TEXT PRIMARY KEY, provider TEXT, owner TEXT,
                nonce TEXT, issued REAL, hooked INTEGER, receipt TEXT);
            CREATE UNIQUE INDEX one_receipt ON admissions(receipt);
            INSERT INTO admissions VALUES ('worker','codex','old','abc',0,1,'old-host');
        """)
        with closing(team.connect(self.root)) as migrated:
            self.assertEqual(migrated.execute("SELECT receipt FROM admissions").fetchone()[0],
                             "old-host")
            migrated.execute("INSERT INTO admissions(task,nonce) VALUES ('worker','next')")
            with self.assertRaises(sqlite3.IntegrityError):
                migrated.execute("UPDATE admissions SET receipt='old-host' WHERE nonce='next'")
        with closing(team.connect(self.root)) as reopened:
            self.assertEqual(reopened.execute("SELECT count(*) FROM admissions").fetchone()[0], 2)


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

    def test_stale_delayed_exhaustion_still_holds_shared_pool(self):
        with TemporaryDirectory() as tmp:
            db = team.connect(Path(tmp))
            try:
                pools = {FIRST: "shared", SECOND: "shared"}
                now = NOW
                # Newer unknown reading arrives before a 121s-delayed exhaustion reading.
                team.check(db, {FIRST: {"reason": "unknown"}, SECOND: quota(now)}, now=now, pools=pools)
                delayed = quota(now - 121, short=0, weekly=50, short_reset=3600)
                result = team.check(
                    db,
                    {FIRST: delayed, SECOND: quota(now + 1)},
                    now=now + 1,
                    task="sibling-after-stale",
                    candidates=[SECOND],
                    pools=pools,
                )
                self.assertNotIn("selected", result)
                self.assertEqual(result["accounts"][SECOND]["state"], "blocked")
                self.assertEqual(
                    [tuple(r) for r in db.execute("SELECT pool,window,source FROM pool_holds").fetchall()],
                    [("shared", "short", FIRST)],
                )
            finally:
                db.close()

    def test_malformed_pools_json_during_enroll_revokes_permits(self):
        for payload in ("{not-json", '["nonempty-array"]', '{"codex": 123}'):
            with self.subTest(payload=payload), TemporaryDirectory() as tmp:
                root = Path(tmp)
                db = team.connect(root)
                try:
                    now = int(team.time.time())
                    job = team.check(db, {FIRST: quota(now)}, now=now, task="permit", candidates=[FIRST])
                    req = {"title": job["title"], "target": {"providerInstanceId": FIRST}}
                    pools_file = root / "pools.json"
                    pools_file.write_text(payload)
                    with (
                        patch.object(team, "ROOT", root),
                        patch.object(team, "connect", return_value=db),
                        patch.object(team, "read_all") as read_all,
                        patch.object(sys, "argv", ["team.py", "enroll"]),
                    ):
                        with self.assertRaises(ValueError):
                            team.main()
                    read_all.assert_not_called()
                    self.assertFalse(guard.accept(db, req, now=now + 1, issue=True))
                finally:
                    db.close()

    def test_malformed_pools_json_preserves_legacy_holds_for_later_migration(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = team.connect(root)
            try:
                now = int(team.time.time())
                job = team.check(db, {FIRST: quota(now)}, now=now, task="permit", candidates=[FIRST])
                req = {"title": job["title"], "target": {"providerInstanceId": FIRST}}
                db.execute("INSERT OR REPLACE INTO blocked VALUES (?,?)", (FIRST, now))
                db.execute("INSERT OR REPLACE INTO holds VALUES (?,?,?)", (FIRST, "short", now + 3600))
                (root / "pools.json").write_text("{broken")
                with (
                    patch.object(team, "ROOT", root),
                    patch.object(team, "connect", return_value=db),
                    patch.object(team, "read_all") as read_all,
                    patch.object(sys, "argv", ["team.py", "enroll"]),
                ):
                    with self.assertRaises(ValueError):
                        team.main()
                read_all.assert_not_called()
                self.assertFalse(guard.accept(db, req, now=now + 1, issue=True))
                # Legacy hold must remain unmigrated until pools.json is valid again.
                self.assertEqual(
                    db.execute("SELECT COUNT(*) FROM blocked WHERE provider=?", (FIRST,)).fetchone()[0],
                    1,
                )
                self.assertEqual(db.execute("SELECT COUNT(*) FROM pool_holds").fetchone()[0], 0)
                # Once valid pools.json is restored, sibling is properly blocked.
                result = team.check(
                    db,
                    {SECOND: quota(now + 2)},
                    now=now + 2,
                    task="sibling",
                    candidates=[SECOND],
                    pools={FIRST: "shared", SECOND: "shared"},
                )
                self.assertNotIn("selected", result)
                self.assertEqual(result["accounts"][SECOND]["state"], "blocked")
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
