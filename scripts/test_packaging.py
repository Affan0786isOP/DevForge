import importlib.util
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
        self.src = self.root / "src"
        self.dest = self.root / "output"
        for folder, name in (("One", "one"), ("Other", "different-name")):
            path = self.src / folder
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: test skill\n---\n[link](../Other/SKILL.md#part)\n",
                encoding="utf8")

    def test_case_and_aliases(self):
        pkg.package(self.src, self.dest)
        self.assertIn("](../different-name/SKILL.md#part)", (self.dest / "one/SKILL.md").read_text())

    def test_miss_never_replaces_previous_output(self):
        self.dest.mkdir()
        marker = self.dest / "prior"
        marker.touch()
        (self.src / "One/BAD.md").write_text("[bad](../other/SKILL.md)")
        with patch.object(pkg, "SKILLS", self.src):
            with self.assertRaises(ValueError):
                pkg.publish(self.dest, True, False)
            with self.assertRaises(FileExistsError):
                pkg.publish(self.dest, False, True)
        self.assertTrue(marker.exists())
