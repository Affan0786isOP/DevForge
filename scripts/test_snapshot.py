"""Windows snapshot containment checks without requiring symlink privileges."""
import os
from pathlib import Path
import runpy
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
