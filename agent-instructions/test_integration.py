import base64
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import guard
import install
import limits
import memory
import team


class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)

    def test_single_use_permit(self):
        k = limits.IDS[0]
        now = time.time()
        row = dict(short=[1, now + 120], weekly=[30, now + 600], at=now, allowed=True)
        with closing(team.connect(self.path)) as db:
            res = team.check(db, {k: row}, now, "test", [k], checkpointable=True)
            team.dispatch(db,res,now)
            request = dict(
                title=res["title"] + " verify", target={"providerInstanceId": k}
            )
            self.assertFalse(guard.accept(db, dict(request, title="[other]"), now))
            self.assertFalse(
                guard.accept(
                    db, dict(request, target={"providerInstanceId": limits.IDS[1]}), now
                )
            )
            self.assertFalse(guard.accept(db, request, now + 91))
            self.assertTrue(guard.accept(db, request, now + 1))
            self.assertFalse(guard.accept(db, request, now + 2))

    def test_conflicting_cloud_write_preserved(self):
        rev = "a" * 40
        raw = dict(
            type="file",
            encoding="base64",
            sha="old",
            content=base64.b64encode(b"first").decode(),
        )
        draft = self.path / "draft"
        draft.write_text("mine")
        with (
            patch.object(memory, "ROOT", self.path),
            patch.object(memory, "head", return_value=rev),
            patch.object(memory, "github", side_effect=[raw, {"sha": "theirs"}]) as api,
        ):
            memory.sync(["GOALS.md"])
            with self.assertRaises(RuntimeError):
                memory.publish("GOALS.md", rev, draft)
            self.assertTrue(all(len(c.args) == 1 for c in api.call_args_list))
            self.assertEqual(draft.read_text(), "mine")

    def test_rollback_and_concurrent_edit(self):
        with (
            patch.object(install, "HOME", self.path),
            patch.object(install, "BACKUPS", self.path / "backups"),
        ):
            file = self.path / "original"
            new = self.path / "new"
            file.write_bytes(b"old")
            folder = install.apply(
                {file: (b"old", b"changed"), new: (None, b"created")}
            )
            file.write_bytes(b"external")
            with self.assertRaises(ValueError):
                install.restore(folder)
            self.assertEqual(file.read_bytes(), b"external")
            file.write_bytes(b"changed")
            install.restore(folder)
            self.assertEqual(file.read_bytes(), b"old")
            self.assertFalse(new.exists())

    def test_c1_unknown_and_missing_summary(self):
        now = time.time()
        r = dict(allowed=True, at=now, weekly=[79, now + 3000], short=[0, now + 120])
        with closing(team.connect(self.path)) as db:
            result = team.check(
                db,
                {"codex": r, "claudeAgent": {}},
                now,
                "nope",
                ["codex", "claudeAgent"],
            )
            self.assertNotIn("selected", result)
            r["short"][0] = 1
            job = team.check(
                db, {"codex": r}, now, "real", ["codex"], checkpointable=True
            )
            for summary in ("", "{"):
                self.assertEqual(team.recover(db, "real", summary)["status"], "active")
            self.assertEqual(team.recover(db, "real", "")["owner"], job["lease"])

    def test_late_launch_and_block(self):
        k = limits.IDS[0]
        now = 1800000000
        row = dict(short=[20, now + 120], weekly=[30, now + 600], at=now, allowed=True)
        with closing(team.connect(self.path)) as db:
            a = team.check(db, {k: row}, now, "retry", [k])
            team.update(db, "pause", "retry", a["lease"], now)
            b = team.check(db, {k: row}, now, "retry", [k])

            def args(job):
                return dict(title=job["title"], target={"providerInstanceId": k})

            team.dispatch(db,b,now)
            self.assertFalse(guard.accept(db, args(a), now))
            self.assertTrue(guard.accept(db, args(b), now))
            team.update(db, "finish", "retry", b["lease"], now)
            team.block_provider(db, k, "short", now)
            row["at"] = now + 1
            self.assertNotIn("selected", team.check(db, {k: row}, now + 1, "new", [k]))
            row.update(at=now + 122, short=[100, now + 18000])
            self.assertEqual(
                team.check(db, {k: row}, now + 122, "new", [k])["selected"], k
            )

    def test_checkpointable_and_booleans(self):
        k = limits.IDS[0]
        now = 1800000000
        row = dict(short=[1, now + 120], weekly=[30, now + 600], at=now, allowed=True)
        with closing(team.connect(self.path)) as db:
            self.assertNotIn("selected", team.check(db, {k: row}, now, "risky", [k]))
        with self.assertRaises(ValueError):
            limits.percent(False)
        self.assertFalse(limits.bound_claude(None))

    def test_rollback_continues_past_conflicts(self):
        with (
            patch.object(install, "HOME", self.path),
            patch.object(install, "BACKUPS", self.path / "backups"),
        ):
            one, two = self.path / "one", self.path / "two"
            folder = install.apply({one: (None, b"one"), two: (None, b"two")})
            two.write_bytes(b"mine")
            with self.assertRaises(ValueError):
                install.restore(folder)
            self.assertFalse(one.exists())
            self.assertEqual(two.read_bytes(), b"mine")

    def test_reset_before_block_cannot_clear_it(self):
        k = limits.IDS[0]
        now = 1800000000
        row = dict(short=[10, now + 60], weekly=[30, now + 600], at=now, allowed=True)
        with closing(team.connect(self.path)) as db:
            team.check(db, {k: row}, now)
            team.block_provider(db, k, "short", now + 65)
            row.update(short=[95, now + 18000], at=now + 66)
            outcome = team.check(db, {k: row}, now + 66, "delayed", [k])
            self.assertEqual(outcome["accounts"][k]["state"], "blocked")
            self.assertNotIn("selected", outcome)
