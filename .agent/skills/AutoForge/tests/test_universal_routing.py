from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[4]
SKILLS_ROOT = ROOT / ".agent" / "skills"
AUTOFORGE_PATH = SKILLS_ROOT / "AutoForge" / "SKILL.md"

MIXED_ENDING_REPAIRS = (
    ".agent/skills/ask-sonner/SKILL.md",
    ".agent/skills/brandkit-gen/SKILL.md",
    ".agent/skills/gravitas/SKILL.md",
    ".agent/skills/imagegen-frontend/SKILL.md",
    ".agent/skills/project-intelligence/SKILL.md",
    ".agent/skills/write-swift/SKILL.md",
    ".agent/skills/writing-skills/SKILL.md",
)


class UniversalRoutingContractTests(unittest.TestCase):
    def setUp(self):
        self.autoforge = AUTOFORGE_PATH.read_text(encoding="utf-8")

    def test_all_skill_entrypoints_handoff_to_autoforge(self):
        entrypoints = sorted(SKILLS_ROOT.rglob("SKILL.md"))
        self.assertGreater(len(entrypoints), 0, "No skill entrypoints were found.")

        for path in entrypoints:
            if path == AUTOFORGE_PATH:
                continue
            with self.subTest(skill=path.relative_to(SKILLS_ROOT)):
                content = path.read_text(encoding="utf-8")
                self.assertIn("## DevForge Orchestration (Mandatory)", content)
                self.assertIn("invoke the `AutoForge` skill first", content)
                self.assertIn("do not re-enter AutoForge", content)
                self.assertIn("AgentForge", content)

    def test_autoforge_is_the_non_recursive_universal_entrypoint(self):
        self.assertIn("## Universal entry contract", self.autoforge)
        self.assertIn("## Universal routing matrix", self.autoforge)
        self.assertIn("Do not recurse", self.autoforge)
        self.assertIn("Every directly invoked DevForge skill", self.autoforge)
        self.assertNotIn("autonomous-development/precontext/SKILL.md", self.autoforge)

    def test_canonical_precontext_path_exists_and_is_used(self):
        canonical = ".agent/skills/AutoForge/precontext/SKILL.md"
        self.assertTrue((ROOT / canonical).is_file())
        self.assertIn(canonical, self.autoforge)

    def test_specialist_and_non_development_routes_are_explicit(self):
        for route in (
            "UIForge", "AnimForge", "DemoForge", "RankForge", "VoiceForge",
            "QualityForge", "writing-skills", "diagnosing-superpowers",
            "project-intelligence", "doc-audit-sync", "resume-checkpoint",
            "write-swift", "imagegen-frontend", "brandkit-gen", "media-use",
            "screenshot-driven-ui", "ask-sonner", "fleet-auditor",
            "token-coach", "token-dashboard", "token-optimizer", "AgentForge",
        ):
            with self.subTest(route=route):
                self.assertIn(route, self.autoforge)

    def test_skill_authoring_and_session_diagnosis_bypass_software_precontext(self):
        self.assertIn("do not run software precontext", self.autoforge)
        self.assertIn("strict read-only boundary", self.autoforge)
        self.assertIn("do not run it merely because AutoForge routed a pure writing", self.autoforge)

    def test_agentforge_is_conditional_on_actual_subagent_dispatch(self):
        self.assertIn("only after deciding that one or more subagents will actually be dispatched", self.autoforge)
        agentforge = (SKILLS_ROOT / "AgentForge" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("only after AutoForge has decided", agentforge)
        self.assertIn("one or more subagents will actually be dispatched", agentforge)

    def test_upstream_source_snapshots_do_not_receive_devforge_routing(self):
        snapshots = list(SKILLS_ROOT.rglob("*UPSTREAM-SKILL.md"))
        snapshots += list(SKILLS_ROOT.rglob("*SOURCE-SKILL.md"))
        for path in snapshots:
            with self.subTest(snapshot=path.relative_to(SKILLS_ROOT)):
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("## DevForge Orchestration (Mandatory)", content)

    def test_mixed_line_endings_are_removed_from_affected_skills(self):
        for relative in MIXED_ENDING_REPAIRS:
            path = ROOT / relative
            data = path.read_bytes()
            with self.subTest(path=relative):
                self.assertNotIn(b"\n", data.replace(b"\r\n", b""))

    def test_manifest_and_readme_document_universal_routing(self):
        manifest = (ROOT / "IMPORT_MANIFEST.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Universal AutoForge orchestration", manifest)
        self.assertIn("universal intake/dispatch", readme)


if __name__ == "__main__":
    unittest.main()
