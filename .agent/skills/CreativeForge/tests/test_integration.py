from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[4]
SKILLS = ROOT/".agent"/"skills"
CANONICAL = SKILLS/"CreativeForge"

class Integration(unittest.TestCase):
    def test_package(self):
        text = (CANONICAL/"SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: creativeforge",text)
        for link in re.findall(r"\]\((references/[^)]+)\)",text):
            self.assertTrue((CANONICAL/link).is_file(),link)
        self.assertIn("Copyright (c) 2026 mankidev",(CANONICAL/"LICENSE").read_text())

    def test_route(self):
        auto = (SKILLS/"AutoForge"/"SKILL.md").read_text()
        self.assertIn("CreativeForge",auto)
        self.assertIn("Selective creative-direction companion",auto)
        self.assertIn("Do not recurse",auto)
        for owner in ("UIForge","VoiceForge","AnimForge","DemoForge","3JSForge","RankForge","brandkit-gen","imagegen-frontend"):
            self.assertIn("CreativeForge",(SKILLS/owner/"SKILL.md").read_text(encoding="utf-8"),owner)
        self.assertIn("Blader is the sole rewrite engine",(SKILLS/"VoiceForge"/"SKILL.md").read_text(encoding="utf-8"))
