import unittest
import devforge as d


class Advisory(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_project_exclusions_apply_in_both_directions(self):
        button = "Use UIForge to build a button, no ComponentForge for the entire project"
        chart = "Use UIForge to build a chart"
        for suggest in (True, False):
            for query in (button + "; " + chart, chart + "; " + button):
                for state in ({}, {"component": True}):
                    units = d.plan(query, suggest=suggest, state=state)["units"]
                    self.assertEqual(len(units), 2)
                    for unit in units:
                        self.assertEqual(unit["owner"], "uiforge")
                        self.assertIn("componentforge", unit["constraint"])
                        self.assertNotIn("component", unit)
                        self.assertNotIn("handoffs", unit)
        for scope in ("this button", "this project page"):
            local = button.replace("the entire project", scope)
            units = d.plan(local + "; " + chart, suggest=True)["units"]
            self.assertIn("componentforge", units[0]["constraint"])
            self.assertNotIn("constraint", units[1])
        for scope in ("project-wide", "throughout this task", "across the whole request"):
            query = f"Use UIForge to brainstorm a dashboard, no CreativeForge {scope}; " \
                    "use UIForge to brainstorm a chart"
            self.assertNotIn("optional", d.plan(query, suggest=True)["units"][1])
        self.assertNotIn("componentforge", d.excluded("no componentforge tests for the whole project", True))

    def test_project_catalogue_opt_out_overrides_permissive_local_mention(self):
        chart = "Use UIForge to build a chart, no animations but ComponentForge is okay"
        button = "Use UIForge to build a button, no ComponentForge for the entire project"
        for suggest in (True, False):
            for query in (chart + "; " + button, button + "; " + chart):
                units = d.plan(query, suggest=suggest)["units"]
                self.assertEqual(len(units), 2)
                for unit in units:
                    self.assertIn("componentforge", d.excluded(unit["constraint"]))
                    self.assertIn("exclude componentforge for the entire task", unit["constraint"])

    def test_project_catalogue_opt_out_overrides_narrower_local_scope(self):
        button = "Use UIForge to build a button, no ComponentForge for the entire project"
        chart = "Use UIForge to build a chart, no ComponentForge for its labels"
        for suggest in (True, False):
            for query in (button + "; " + chart, chart + "; " + button):
                units = d.plan(query, suggest=suggest)["units"]
                self.assertEqual(len(units), 2)
                for unit in units:
                    self.assertIn("exclude componentforge for the entire task", unit["constraint"])
                self.assertTrue(any("no componentforge for its labels" in u["constraint"] for u in units))
        local = d.plan(chart, suggest=True)["units"][0]["constraint"]
        self.assertEqual(local, "no componentforge for its labels")

    def test_legacy_component_state_no_longer_controls_routing(self):
        query = "Use UIForge to build a button"
        answer = d.route(query)
        retrieved = d.retrieve("uiforge", None, d.DEFAULT_BUDGET, {})
        self.assertNotIn("handoffs", answer)
        self.assertNotIn("component", answer)
        self.assertNotIn("component", retrieved["state"])
        for record in (False, True, {}, {"status": "failed"},
                       {"id": "button", "revision": "abc", "completed": True},
                       "invalid-old-shape"):
            state = {"component": record}
            self.assertEqual(d.route(query, state), answer)
            self.assertEqual(d.retrieve("uiforge", None, d.DEFAULT_BUDGET, state), retrieved)

    def test_roblox_needs_platform_evidence(self):
        for query in ("Design a revenue chart for a web app", "Design an inventory UI with rewards"):
            self.assertNotIn("robloxforge", d.matches(d.clean(query)))
        for query in ("Build a Roblox game", "Build a Luau module"):
            self.assertIn("robloxforge", [item["id"] for item in d.advisory(query)["candidates"]])
        self.assertEqual(d.advisory("$robloxforge-ui")["owner"], "robloxforge")

    def test_constraints_are_not_work(self):
        plan = d.plan("Design a dashboard; do not animate icons", suggest=True)
        first, = plan["units"]
        self.assertEqual(first["status"], "candidates")
        self.assertNotIn("owner", first)
        self.assertEqual(plan["constraints"], ["do not animate icons"])
        negative = d.plan("Never use $agentforge; avoid changing docs", suggest=True)
        self.assertEqual(negative["status"], "constraint")
        self.assertFalse(negative.get("units"))
        self.assertEqual(negative["constraints"], ["never use $agentforge", "avoid changing docs"])
        self.assertIn("constraint", d.advisory("Create icons without motion"))

    def test_approval_and_explicit_only(self):
        self.assertEqual(d.advisory("$agentforge")["status"], "blocked")
        self.assertEqual(d.advisory("$review-animations")["status"], "explicit_only")
        self.assertEqual(d.advisory("never use $agentforge")["status"], "constraint")

    def test_exclusions_cover_optional_work_and_catalogue(self):
        for request in ("implement this screenshot exactly", "match this design exactly",
                        "implement this exact screenshot", "copy this mockup pixel for pixel"):
            with self.subTest(request=request):
                self.assertNotIn("optional", d.advisory(f"Use UIForge to {request}, open to ideas"))
        self.assertIn("creativeforge", d.advisory("Use UIForge to brainstorm a dashboard")["optional"])
        answer = d.advisory("Use UIForge to build a reusable button, but do not use ComponentForge")
        self.assertEqual(answer["status"], "match")
        self.assertIn("do not use componentforge", answer["constraint"])
        self.assertNotIn("handoffs", answer)
        answer = d.plan("Use UIForge to build a reusable button; never use ComponentForge", suggest=True)
        self.assertIn("componentforge", answer["units"][0]["constraint"])
        self.assertNotIn("handoffs", answer["units"][0])
        answer = d.advisory("Use UIForge to brainstorm a dashboard, without using CreativeForge")
        self.assertNotIn("optional", answer)
        answer = d.advisory("Use UIForge to fix a bug in an approved design, open to ideas")
        self.assertNotIn("optional", answer)

    def test_inspection_does_not_imply_development(self):
        for query in ("Use QualityForge to review the diff",
                      "Use UIForge to review a repository without editing"):
            with self.subTest(query=query):
                result = d.advisory(query, {"lane": "software"})
                self.assertEqual(result["lane"], "domain")
                self.assertNotIn("orientation", result)
                self.assertNotIn("autoforge:software-development-lifecycle", result["required"])
        self.assertIn("without editing", result["constraint"])
        self.assertEqual(d.advisory("Use QualityForge to review and fix the diff")["lane"], "software")

    def test_review_only_and_exclusion_scope(self):
        for query in ("Only validate this rewrite against the original, do not change anything",
                      "Review my prose for AI tells without rewriting"):
            response = d.advisory(query)
            self.assertEqual(response["candidates"][0]["id"], "shir-validation")
            self.assertIn("constraint", response)
            self.assertNotIn("owner", response)

    def test_focused_retrieval_keeps_safety_and_skips_other_topics(self):
        target = "reverse-engineer-anything"
        answer = d.retrieve(target, "finish-the-task", 32768, {})
        self.assertEqual(answer["status"], "match")
        keys = {row["key"] for row in answer["content"]}
        self.assertIn("autoforge:universal-authority-and-safety-boundaries", keys)
        self.assertEqual({key.split(":")[1] for key in keys if key.startswith(target + ":")},
                         {"entry", "authorized-defensive-use", "connect-only-when-needed", "finish-the-task"})
        self.assertEqual({key.split(":")[1] for key in keys if key.startswith("reaforge:")},
                         {"entry", "scope", "native-capability-and-installation-boundary"})
        self.assertLess(answer["bytes"], d.retrieve(target, None, 32768, {})["bytes"])

    def test_exclusions_filter_exact_and_planned_work(self):
        self.assertEqual(d.advisory("Use AutoForge, but do not use AutoForge")["status"], "blocked")
        plan = d.plan("Fix the login bug; do not use AutoForge", suggest=True)
        self.assertNotIn("autoforge", [hit["id"] for hit in plan["units"][0].get("candidates", [])])
        mixed = d.plan("Do not touch the tests, fix the login bug", suggest=True)
        self.assertEqual(mixed["units"][0]["constraint"], "do not touch the tests")
        self.assertEqual(mixed["units"][0]["status"], "candidates")
        self.assertEqual(len(d.plan("Fix the login bug; no changes to tests and review the design",
                                    suggest=True)["units"]), 2)

    def test_bare_not_before_a_named_skill_is_an_exclusion(self):
        banned = d.advisory("Use $rustforge, not $rustforge")
        self.assertEqual(banned["status"], "blocked")
        self.assertNotEqual(banned.get("owner"), "rustforge")
        self.assertEqual(banned["constraint"], "not $rustforge")
        other = d.advisory("Use $rustforge, not $uiforge")
        self.assertEqual((other["status"], other["owner"]), ("match", "rustforge"))
        self.assertEqual(other["constraint"], "not $uiforge")
        self.assertEqual(d.advisory("Use $rustforge, whether or not $rustforge applies")["status"], "blocked")

    def test_bare_not_accepts_names_starting_with_a_digit(self):
        self.assertEqual(d.advisory("Use $3jsforge, not $3jsforge")["status"], "blocked")
        other = d.advisory("Use $rustforge, not $3jsforge")
        self.assertEqual((other["status"], other["owner"]), ("match", "rustforge"))
        self.assertEqual(other["constraint"], "not $3jsforge")
        self.assertEqual(d.plan("Use $rustforge; not $3jsforge", suggest=True)["constraints"], ["not $3jsforge"])
        for price in ("$50", "$50k"):
            self.assertNotIn("constraint", d.advisory(f"Set the budget to $75, not {price}, and use $rustforge"))

    def test_ordinary_not_is_not_an_exclusion(self):
        working = d.advisory("why is it not working, use $rustforge")
        self.assertEqual((working["status"], working["owner"]), ("match", "rustforge"))
        self.assertNotIn("constraint", working)
        only = d.advisory("not only $rustforge but also $uiforge")
        self.assertNotIn("constraint", only)
        self.assertNotEqual(only["status"], "blocked")

    def test_bare_not_edge_cases(self):
        quoted = d.advisory("Use $rustforge. In the docs, quote \u2018not $rustforge\u2019.")
        self.assertEqual((quoted["status"], quoted["owner"]), ("match", "rustforge"))
        self.assertNotIn("constraint", quoted)
        apostrophe = d.advisory("Use $rustforge. Quote \u2018don\u2019t use $rustforge\u2019.")
        self.assertEqual(apostrophe["status"], "match")
        self.assertEqual(d.advisory("Use $rustforge, don\u2019t use $rustforge")["status"], "blocked")
        for text in ("not $rustforge", "Use $rustforge; not $uiforge"):
            planned = d.plan(text, suggest=True)
            self.assertEqual(planned["constraints"], [text.split("; ")[-1].lower()])
            self.assertTrue(all("constraint" not in u for u in planned.get("units", [])))
        lead = d.advisory("Not $uiforge, use $rustforge")
        self.assertEqual((lead["status"], lead["owner"], lead["constraint"]), ("match", "rustforge", "not $uiforge"))
        price = d.advisory("Set the budget to $75, not $50, and use $rustforge")
        self.assertNotIn("constraint", price)
        self.assertNotEqual(price["status"], "blocked")

    def test_blocked_units_cannot_satisfy_later_prerequisites(self):
        units = d.plan("Use rustforge; do not use rustforge; use 3jsforge", suggest=True)["units"]
        self.assertEqual([u["status"] for u in units], ["blocked", "match"])
        self.assertNotEqual(units[1].get("intake"), "reuse")
        self.assertEqual(units[1]["orientation"], "required")
        self.assertEqual(d.advisory("Use bug-hunt, but do not use bug-hunt")["status"], "blocked")
