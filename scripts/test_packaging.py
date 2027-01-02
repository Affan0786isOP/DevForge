import importlib.util
import os
import check_package
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("package_skills", Path(__file__).with_name("sync-claude-skills.py"))
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)


class Packaging(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.src = self.root / ".agent/skills"
        self.dest = self.root / "output"
        for folder, name in (("UIForge", "uiforge"), ("Other", "different-name")):
            path = self.src / folder
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: test skill\n---\n[link](../Other/SKILL.md#part)\n",
                encoding="utf8")
        self.policy = self.root / ".agent/rules/frontend-design-defaults.md"
        self.policy.parent.mkdir()
        self.policy.write_bytes(b"# Frontend design defaults\n")
        for page in (self.src / "UIForge/SKILL.md", self.src / "UIForge/nested/SKILL.md"):
            page.parent.mkdir(exist_ok=True)
            with page.open("ab") as file:
                file.write(b"Read `.agent/rules/frontend-design-defaults.md`.\n")
        docs = self.root / "docs"
        docs.mkdir()
        (docs / "evidence.md").touch()
        self.notices = docs / "third-party-notices.md"
        self.notices.write_bytes(
            b"Copyright, retained attribution.\r\n"
            b"[bundled](../.agent/skills/Other/SKILL.md#part)\r\n"
            b"[repository](evidence.md#record) [parent](../docs/evidence.md)\r\n"
            b"[upstream](https://example.org/license)\r\n"
        )
        (self.root / "LICENSE").write_bytes(b"Fixture licence\n")
        self.enterContext(patch.object(pkg, "ROOT", self.root))

    def test_case_and_aliases(self):
        for rename, ui, other in ((True, "uiforge", "different-name"), (False, "UIForge", "Other")):
            with self.subTest(rename=rename):
                dest = self.dest / ("renamed" if rename else "canonical")
                pkg.package(self.src, dest, rename)
                self.assertEqual((dest / "THIRD-PARTY-NOTICES.txt").read_bytes(), (
                    "Copyright, retained attribution.\r\n"
                    f"[bundled]({other}/SKILL.md#part)\r\n"
                    "[repository](https://github.com/Affan0786isOP/DevForge/blob/main/docs/evidence.md#record) "
                    "[parent](https://github.com/Affan0786isOP/DevForge/blob/main/docs/evidence.md)\r\n"
                    "[upstream](https://example.org/license)\r\n"
                ).encode())
                self.assertEqual((dest / "LICENSE").read_bytes(), (self.root / "LICENSE").read_bytes())
                self.assertEqual((dest / ui / "references/frontend-design-defaults.md").read_bytes(),
                                 self.policy.read_bytes())
                entrypoint = (dest / ui / "SKILL.md").read_text(encoding="utf8")
                self.assertIn(f"](../{other}/SKILL.md#part)", entrypoint)
                self.assertIn("](references/frontend-design-defaults.md)", entrypoint)
                nested = (dest / ui / "nested/SKILL.md").read_text(encoding="utf8")
                self.assertIn("](../references/frontend-design-defaults.md)", nested)
                check_package.check(self.src, dest, rename, root=self.root)

    def test_verifier_rejects_wrong_notice_destination(self):
        pkg.package(self.src, self.dest)
        notices = self.dest / "THIRD-PARTY-NOTICES.txt"
        notices.write_bytes(notices.read_bytes().replace(b"different-name/SKILL.md", b"uiforge/SKILL.md"))
        with self.assertRaisesRegex(ValueError, "THIRD-PARTY-NOTICES"):
            check_package.check(self.src, self.dest, root=self.root)

    def test_verifier_rejects_missing_or_changed_policy_and_pointer(self):
        pkg.package(self.src, self.dest)
        policy = self.dest / "uiforge/references/frontend-design-defaults.md"
        policy.unlink()
        with self.assertRaisesRegex(ValueError, "frontend-design-defaults.md"):
            check_package.check(self.src, self.dest, root=self.root)
        policy.write_bytes(b"Changed policy")
        with self.assertRaisesRegex(ValueError, "frontend-design-defaults.md"):
            check_package.check(self.src, self.dest, root=self.root)
        policy.write_bytes(self.policy.read_bytes())
        page = self.dest / "uiforge/SKILL.md"
        page.write_bytes(page.read_bytes().replace(b"references/frontend-design-defaults.md", b"SKILL.md"))
        with self.assertRaisesRegex(ValueError, "uiforge/SKILL.md"):
            check_package.check(self.src, self.dest, root=self.root)

    def test_missing_notice_target_fails_before_publish(self):
        self.dest.mkdir()
        marker = self.dest / "prior"
        marker.touch()
        (self.root / "docs/evidence.md").unlink()
        with patch.object(pkg, "SKILLS", self.src):
            with self.assertRaisesRegex(ValueError, "evidence.md"):
                pkg.publish(self.dest, True, False)
        self.assertTrue(marker.exists())

    def test_missing_packaged_notice_target_fails_build(self):
        with self.notices.open("ab") as file:
            file.write(b"[missing](../.agent/skills/Other/MISSING.md)\n")
        with self.assertRaisesRegex(ValueError, "THIRD-PARTY-NOTICES.txt: different-name/MISSING.md"):
            pkg.package(self.src, self.dest)

    def test_miss_never_replaces_previous_output(self):
        self.dest.mkdir()
        marker = self.dest / "prior"
        marker.touch()
        (self.src / "UIForge/BAD.md").write_text("[bad](../other/SKILL.md)")
        with patch.object(pkg, "SKILLS", self.src):
            with self.assertRaises(ValueError):
                pkg.publish(self.dest, True, False)
            with self.assertRaises(FileExistsError):
                pkg.publish(self.dest, False, True)
        self.assertTrue(marker.exists())

    def test_missing_target_at_or_below_the_document_fails(self):
        page = self.src / "UIForge/BAD.md"
        for link in ("references/missing.md", "./missing.md", "<a b.md>", "a%20b.md#part"):
            with self.subTest(link=link):
                page.write_text(f"[missing]({link})\n", encoding="utf8")
                with self.assertRaisesRegex(ValueError, "Missing relative target in uiforge/BAD.md"):
                    pkg.package(self.src, self.dest / str(len(link)))

    def test_present_targets_and_code_examples_pass(self):
        (self.src / "UIForge/a b.md").write_text("ok\n", encoding="utf8")
        (self.src / "UIForge/GOOD.md").write_text(
            "[nested](nested/SKILL.md) [space](<a b.md>) [encoded](a%20b.md#part)\n"
            "`[inline](nowhere.md)` [root](/docs/x) [anchor](#here)\n"
            "```md\n[fenced](nowhere.md)\n```\n"
            "  ~~~\n[tilde](nowhere.md)\n  ~~~\n", encoding="utf8")
        pkg.package(self.src, self.dest)
        check_package.check(self.src, self.dest, root=self.root)

    def test_linked_rules_and_guidelines_are_bundled(self):
        for source, folder, bundled in (
                (".agent/rules/minimal-robust-engineering.md", "RustForge",
                 "references/minimal-robust-engineering.md"),
                ("docs/skill-design-guidelines.md", "writing-skills",
                 "references/skill-design-guidelines.md")):
            (self.root / source).write_bytes(b"# Bundled\n")
            (self.src / folder).mkdir()
            (self.src / folder / "SKILL.md").write_text(
                f"---\nname: {folder.lower()}\ndescription: test\n---\n[read](../../../{source}#part)\n",
                encoding="utf8")
        pkg.package(self.src, self.dest)
        check_package.check(self.src, self.dest, root=self.root)
        for name, leaf in (("rustforge", "minimal-robust-engineering.md"),
                           ("writing-skills", "skill-design-guidelines.md")):
            self.assertIn(f"](references/{leaf}#part)", (self.dest / name / "SKILL.md").read_text(encoding="utf8"))
            self.assertEqual((self.dest / name / "references" / leaf).read_bytes(), b"# Bundled\n")

    @unittest.skipUnless(os.name == "posix", "requires POSIX execute bits")
    def test_stripped_execute_bits_are_detected(self):
        script = self.src / "UIForge/helper.sh"
        script.write_text("#!/bin/sh\\nexit 0\\n")
        script.chmod(0o755)
        pkg.package(self.src, self.dest)
        copy = self.dest / "uiforge/helper.sh"
        check_package.verify_mode(script, copy)
        copy.chmod(0o644)
        with self.assertRaisesRegex(ValueError, "Executable permissions"):
            check_package.verify_mode(script, copy)
