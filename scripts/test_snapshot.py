"""Windows snapshot containment checks without requiring symlink privileges."""
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(os.name == "nt", "Windows file handles")
class HandleTests(unittest.TestCase):
    def test_handle_must_match_expected_location(self):
        script = Path(__file__).resolve().parents[1] / ".agent/skills/QualityForge/security-audit/scripts/snapshot-source.py"
        matches = runpy.run_path(str(script))["windows_handle_matches"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            outside = root / "outside.txt"
            outside.write_text("fixture")
            with outside.open("rb") as source:
                self.assertTrue(matches(source.fileno(), outside))
                self.assertFalse(matches(source.fileno(), root / "target" / outside.name))


class ListingTests(unittest.TestCase):
    def test_listing_names_the_copied_files_and_nothing_else(self):
        script = Path(__file__).resolve().parents[1] / ".agent/skills/QualityForge/security-audit/scripts/snapshot-source.py"
        with tempfile.TemporaryDirectory() as tmp:
            root, copy, listing = Path(tmp) / "target", Path(tmp) / "copy", Path(tmp) / "list"
            for name in ("app/a file.py", "node_modules/x.js", "logo.png", "dist/app.js.map", "dist/app.js"):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text("fixture")
            copy.mkdir()
            subprocess.run([sys.executable, "-I", "-S", "-B", str(script), str(root), str(copy), str(listing)],
                           check=True, capture_output=True)
            self.assertEqual(listing.read_bytes(), b"./app/a file.py\0")
