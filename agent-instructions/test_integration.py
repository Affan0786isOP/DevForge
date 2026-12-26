import base64
import json
import os
import re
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


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.backups = self.home / "backups"
        self.enterContext(patch.multiple(
            install, HOME=self.home, DEST=self.home / "team", BACKUPS=self.backups))

    def prepare_home(self):
        for home in limits.HOMES:
            (self.home / home).mkdir()
        for home in (".codex", ".claude"):
            for skill in ("AutoForge", "AgentForge"):
                dest = self.home / home / "skills" / skill / "SKILL.md"
                dest.parent.mkdir(parents=True)
                dest.write_bytes((install.REPO / ".agent/skills" / skill / "SKILL.md").read_bytes())
        (self.home / ".claude/settings.json").write_text("{}")

    def test_applied_plan_is_idempotent(self):
        self.prepare_home()
        plan = install.changes()
        install.apply(plan)
        self.assertEqual(install.changes(), {})

    def test_guard_matches_t3_tool_and_upgrades_in_place(self):
        self.prepare_home()
        files = [self.home / ".claude/settings.json",
                 *(self.home / h / "hooks.json" for h in (".codex_second", ".codex_third"))]
        install.apply(install.changes())
        for path in files:
            settings = json.loads(path.read_text())
            settings["hooks"]["PreToolUse"][0]["matcher"] = "^(mcp__t3_code(_direct)?__)?delegate_task$"
            path.write_text(json.dumps(settings))
        install.apply(install.changes())
        for path in files:
            (hook,) = json.loads(path.read_text())["hooks"]["PreToolUse"]
            for tool in ("mcp__t3-code__delegate_task", "mcp__t3_code__delegate_task", "delegate_task"):
                self.assertRegex(tool, hook["matcher"])
            self.assertIsNone(re.search(hook["matcher"], "mcp__t3-code__task_status"))

    def test_plan_and_before_share_one_snapshot(self):
        self.prepare_home()
        target = self.home / ".codex/AGENTS.md"
        target.write_bytes(b"original")
        read = install.read
        reads = []

        def racing_read(path):
            result = read(path)
            if path == target:
                reads.append(result)
                path.write_bytes(b"concurrent")
            return result

        with patch.object(install, "read", side_effect=racing_read):
            plan = install.changes()
        self.assertEqual(reads, [b"original"])
        before, after = plan[target]
        self.assertEqual(before, b"original")
        self.assertTrue(after.startswith(before))
        with self.assertRaisesRegex(ValueError, "Changed since preview"):
            install.apply({target: plan[target]})
        self.assertEqual(target.read_bytes(), b"concurrent")

    def test_partial_rollback_never_touches_unapplied_matching_content(self):
        first, second, last = (self.home / name for name in ("first", "second", "last"))
        second.write_bytes(b"other")
        last.write_bytes(b"same")
        with self.assertRaisesRegex(ValueError, "Changed since preview"):
            install.apply({first: (None, b"created"), second: (None, b"planned"),
                           last: (None, b"same")})
        self.assertFalse(first.exists())
        self.assertEqual(second.read_bytes(), b"other")
        self.assertEqual(last.read_bytes(), b"same")
        manifest = next(self.backups.glob("*/manifest.json"))
        self.assertEqual([row["path"] for row in json.loads(manifest.read_text())], ["first"])
        install.restore(manifest.parent)
        self.assertTrue(last.exists())

    def test_concurrent_edit_during_pending_manifest_write_is_not_replaced(self):
        target = self.home / "managed"
        target.write_bytes(b"before")
        write = install.write

        def edit_during_journal(path, data, **kwargs):
            write(path, data, **kwargs)
            if path.name == "manifest.json" and b'"pending"' in data:
                target.write_bytes(b"concurrent")

        with (patch.object(install, "write", side_effect=edit_during_journal),
              self.assertRaisesRegex(ValueError, "Changed since preview")):
            install.apply({target: (b"before", b"after")})
        manifest = next(self.backups.glob("*/manifest.json"))
        self.assertEqual(json.loads(manifest.read_text()), [])
        self.assertEqual(target.read_bytes(), b"concurrent")

    def test_concurrent_edit_during_temp_staging_is_preserved_and_cleaned_up(self):
        target = self.home / "managed"
        temp_file = tempfile.NamedTemporaryFile

        def racing_temp(**kwargs):
            temp = temp_file(**kwargs)
            if kwargs["dir"] == target.parent:
                target.write_bytes(b"concurrent")
            return temp

        for action in ("apply", "restore"):
            with self.subTest(action=action):
                target.write_bytes(b"before")
                plan = {target: (b"before", b"after")}
                if action == "restore":
                    folder = install.apply(plan)
                with (patch.object(tempfile, "NamedTemporaryFile", side_effect=racing_temp),
                      self.assertRaises(ValueError)):
                    if action == "apply":
                        install.apply(plan)
                    else:
                        install.restore(folder)
                self.assertEqual(target.read_bytes(), b"concurrent")
                self.assertEqual(set(self.home.iterdir()), {target, self.backups})

    def test_restore_recovers_interrupted_replace_and_preserves_later_edits(self):
        target = self.home / "managed"
        target.write_bytes(b"before")
        replace = os.replace

        def interrupt_after_replace(src, dst):
            replace(src, dst)
            if dst == target:
                raise InterruptedError("interrupted after replace")

        # Simulate process loss before in-process rollback can run.
        with (patch.object(install.os, "replace", side_effect=interrupt_after_replace),
              patch.object(install, "rollback"),
              self.assertRaises(InterruptedError)):
            install.apply({target: (b"before", b"after")})
        manifest = next(self.backups.glob("*/manifest.json"))
        self.assertEqual(json.loads(manifest.read_text())[0]["status"], "pending")
        self.assertEqual(target.read_bytes(), b"after")
        install.restore(manifest.parent)
        self.assertEqual(target.read_bytes(), b"before")
        install.restore(manifest.parent)
        target.write_bytes(b"concurrent")
        with self.assertRaisesRegex(ValueError, "Concurrent edit preserved"):
            install.restore(manifest.parent)
        self.assertEqual(target.read_bytes(), b"concurrent")

    def test_automatic_rollback_preserves_concurrent_edit(self):
        target = self.home / "first"
        write = install.write

        def racing_write(path, data, **kwargs):
            write(path, data, **kwargs)
            if path == target:
                path.write_bytes(b"edited")

        with patch.object(install, "write", side_effect=racing_write):
            with self.assertRaisesRegex(ValueError, "Concurrent edit preserved"):
                install.apply({target: (None, b"new")})
        self.assertEqual(target.read_bytes(), b"edited")

    def test_install_and_restore_share_lock(self):
        with install.install_lock():
            with self.assertRaises(OSError):
                install.apply({self.home / "file": (None, b"created")})
            with self.assertRaises(OSError):
                install.restore(self.backups / "missing")
        self.assertFalse((self.home / "file").exists())
        install.restore(install.apply({self.home / "file": (None, b"created")}))


class MemoryTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(memory, "ROOT", root))
        self.revision = "a" * 40
        source = root / "memory" / self.revision / "ABOUT.md"
        source.parent.mkdir(parents=True)
        source.write_text("before")
        source.with_suffix(".sha").write_text("old")
        self.draft = root / "draft"
        self.draft.write_text("reviewed")
        self.private = dict(private=True, visibility="private",
                            full_name=memory.REPO.removeprefix("repos/"))

    def publish(self):
        memory.publish("ABOUT.md", self.revision, self.draft)

    def test_gh_hostname_is_explicit_for_reads_and_writes(self):
        with patch.dict(os.environ, GH_HOST="elsewhere.invalid"), \
                patch.object(memory.subprocess, "run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = b"{}"
            memory.github("")
            memory.github("/contents/ABOUT.md", {})
            for invocation in run.call_args_list:
                cmd = invocation.args[0]
                self.assertEqual(cmd[:4], ["gh", "api", "--hostname", "github.com"])
                self.assertTrue(cmd[4].startswith(memory.REPO))

    def test_private_repository_required_before_put(self):
        for metadata in ({}, dict(self.private, private=False),
                         dict(self.private, visibility="public"),
                         dict(self.private, full_name="other/repo")):
            with self.subTest(metadata=metadata), patch.object(memory, "head", return_value=self.revision), \
                    patch.object(memory, "github", side_effect=[{"sha": "old"}, metadata]) as api:
                with self.assertRaisesRegex(RuntimeError, "private MemoryForge"):
                    self.publish()
                self.assertTrue(all(len(c.args) == 1 for c in api.call_args_list))
        responses = [{"sha": "old"}, self.private,
                     {"content": {"sha": "new"}, "commit": {"sha": "commit"}}, {"sha": "new"}]
        with patch.object(memory, "head", return_value=self.revision), \
                patch.object(memory, "github", side_effect=responses) as api:
            self.publish()
            self.assertEqual(api.call_args_list[1].args, ("",))
            self.assertEqual(api.call_args_list[2].args[1]["sha"], "old")

    def test_secrets_refused_before_cloud_access(self):
        for text in ('api_key = "fixture"', "token: 'fixture'", "password=fixture",
                     '{"access_token": "fixture"}', '"client_secret": "fixture"',
                     "github_pat_fixture", "ghp_fixture", "sk-proj-" + "x" * 20,
                     "xoxb-fixture", "glpat-fixture", "AKIA" + "A" * 16,
                     "AIza" + "X" * 32, "Bearer fixture", "-----BEGIN RSA PRIVATE KEY-----"):
            with self.subTest(text=text), patch.object(memory, "github") as api:
                self.draft.write_text(text)
                with self.assertRaisesRegex(ValueError, "Possible secret"):
                    self.publish()
                api.assert_not_called()
