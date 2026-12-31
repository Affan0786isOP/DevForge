import time
import unittest
from collections import Counter
from pathlib import Path
import devforge as d
from unittest.mock import patch


class Plan(unittest.TestCase):
    def setUp(self):
        d.C = d.read(d.INDEX / "catalog.json")

    def test_examples(self):
        for q, name in [
            ("Fix mobile overscroll in TALLY", "mobile-native"),
            ("Compare dark palette contrast", "color-expert"),
            ("Audit technical SEO", "seo-technical"),
            ("Review this pull request", "code-review-workflow"),
            ("Rewrite this introduction", "blader-rewrite"),
            ("Create a native Three.js shader", "3jsforge-shaders"),
        ]:
            r = d.route(q)
            self.assertEqual(r.get("specialist"), name, q)
        self.assertEqual(
            d.route("Diagnose this prior agent transcript")["status"], "unavailable"
        )
        self.assertEqual(d.route("Review a motion diff")["owner"], "animforge")
        self.assertNotIn("orientation", d.route("Audit technical SEO"))

    def test_ai_sounding_review_selects_validation(self):
        # Read the source rule: the generated catalog lags until indexes are rebuilt.
        d.C["rules"]["shir-validation"] = d.read(
            d.ROOT / "routing/rules.json")["shir-validation"]
        for q, name in [
            ("Check whether this article sounds AI written, do not rewrite it", "shir-validation"),
            ("Review whether my email reads like AI, without changing it", "shir-validation"),
            ("Rewrite this article so it sounds less AI written", "blader-rewrite"),
        ]:
            self.assertEqual(d.advisory(q)["candidates"][0]["id"], name, q)
        self.assertNotIn("shir-validation", d.matches("run an seo audit of this article"))
        code = "Review the code that reads AI responses from the API"
        self.assertNotIn("shir-validation", d.matches(d.clean(code)), code)
        self.assertEqual(d.advisory(code)["candidates"][0]["id"], "code-review-workflow")

    def test_polite_and_request_wide_workflow_exclusions(self):
        for polite in ("please do not", "please don't"):
            r = d.plan(f"Fix this Rust compile error; {polite} use rustforge", suggest=True)
            unit, = r["units"]
            self.assertNotIn("rustforge", [h["id"] for h in unit.get("candidates", [])])
            self.assertEqual(len(r["constraints"]), 1)
        self.assertEqual(d.advisory("please do not use rustforge")["status"], "constraint")
        units = d.plan("Use rustforge; fix the docs, please don't use rustforge; use rustforge",
                       suggest=True)["units"]
        self.assertEqual([units[0]["status"], units[-1]["status"]], ["blocked", "blocked"])
        units = d.plan("Use rustforge; review the design without using rustforge; use 3jsforge",
                       suggest=True)["units"]
        self.assertEqual(units[0]["status"], "blocked")
        self.assertNotEqual(units[-1].get("intake"), "reuse")
        self.assertEqual(units[-1]["orientation"], "required")
        scoped = d.plan("Design a card without animations; then use animforge", suggest=True)
        self.assertEqual(scoped["units"][-1]["status"], "match")

    def test_mixed_domain_requests_split(self):
        for query in (
            "Redesign the pricing page and find where motion would genuinely help",
            "Fix keyboard accessibility of the dropdown and remove its open animation",
        ):
            units = d.plan(query, suggest=True)["units"]
            self.assertEqual(len(units), 2, query)
            self.assertIn("animforge", [h["id"] for h in units[1]["candidates"]], query)
        for query in (
            "Add find and replace to the editor",
            "Build the add and remove buttons",
        ):
            self.assertEqual(len(d.plan(query, suggest=True)["units"]), 1, query)

    def test_local_restrictions_do_not_block_other_units(self):
        for query, name in [
            ("Build a Three.js scene without shaders; then use $3jsforge-shaders to review the material",
             "3jsforge-shaders"),
            ("Audit the UI, no prototype yet; then use $prototype for the dashboard", "prototype"),
            ("Fix the header without UIForge; use UIForge for the footer", "uiforge"),
        ]:
            last = d.plan(query, suggest=True)["units"][-1]
            self.assertEqual(last["status"], "match", query)
            self.assertIn(name, (last.get("specialist"), last.get("owner")), query)

    def test_target_scoped_prohibition_blocks_the_selected_workflow(self):
        query = "Fix the header, don't use UIForge for the header; use UIForge for the footer"
        self.assertEqual(d.plan(query, suggest=True)["units"][-1]["status"], "blocked")

    def test_exclusion_allows_determiner(self):
        units = d.plan("Use rustforge; fix the docs, please avoid using the RustForge workflow",
                       suggest=True)["units"]
        self.assertEqual(units[0]["status"], "blocked")

    def test_repeated_exclusion_keeps_each_prohibition(self):
        for joiner in ("and", ", and", "or"):
            unit = d.plan("Use $review-animations; Fix the login bug without using RustForge "
                          f"{joiner} without using review-animations", suggest=True)["units"][0]
            self.assertEqual(unit["status"], "blocked", joiner)

    def test_targeted_restrictions_block(self):
        restriction = "do not use RustForge for the UI"
        first = d.plan(f"Run $rustforge; {restriction}", suggest=True)["units"][0]
        self.assertEqual(first["status"], "blocked")
        self.assertEqual(d.advisory(f"Run $rustforge, {restriction}")["status"], "blocked")

    def test_non_invocation_restrictions_do_not_block(self):
        for restriction in ("do not change RustForge",):
            first = d.plan(f"Run $rustforge; {restriction}", suggest=True)["units"][0]
            self.assertEqual((first["status"], first.get("owner")), ("match", "rustforge"), restriction)
            self.assertEqual(d.advisory(f"Run $rustforge, {restriction}")["status"], "match", restriction)
        for restriction in ("do not use RustForge for this task", "never use or invoke RustForge"):
            first = d.plan(f"Run $rustforge; {restriction}", suggest=True)["units"][0]
            self.assertEqual(first["status"], "blocked", restriction)

    def test_oxford_comma_list_keeps_every_name(self):
        for joiner in (", or", ", and", ", nor"):
            unit = d.plan("Use $review-animations; fix the login bug without using RustForge, "
                          f"UIForge{joiner} review-animations", suggest=True)["units"][0]
            self.assertEqual(unit["status"], "blocked", joiner)

    def test_exclusion_covering_the_job_or_the_selected_target_blocks(self):
        for scope in ("on this repository", "in the current project", "for the codebase",
                      "on this work"):
            first = d.plan(f"Use $rustforge; do not use RustForge {scope}", suggest=True)["units"][0]
            self.assertEqual(first["status"], "blocked", scope)
        query = "Use $rustforge for the Rust build{} do not use RustForge for the Rust build."
        self.assertEqual(d.plan(query.format(";"), suggest=True)["units"][0]["status"], "blocked")
        self.assertEqual(d.advisory(query.format(","))["status"], "blocked")

    def test_unspecified_selection_is_blocked_by_a_scoped_prohibition(self):
        query = "Use $rustforge{} do not use RustForge for the build"
        self.assertEqual(d.plan(query.format(";"), suggest=True)["units"][0]["status"], "blocked")
        self.assertEqual(d.advisory(query.format(","))["status"], "blocked")

    def test_alias_describing_a_resource_is_not_an_invocation(self):
        for resource in ("validation suite", "tests", "test suite", "scripts", "docs"):
            query = f"Use $rustforge; Fix docs without running the RustForge {resource}"
            first = d.plan(query, suggest=True)["units"][0]
            self.assertEqual((first["status"], first.get("owner")), ("match", "rustforge"), resource)
            answer = d.advisory(f"Use $rustforge, do not run the RustForge {resource}")
            self.assertEqual(answer["status"], "match", resource)

    def test_tool_capability_is_not_a_second_request(self):
        for ending in ("starts", "would help"):
            query = f"Build a tool to inspect clips and find where motion {ending}"
            self.assertEqual(len(d.plan(query, suggest=True)["units"]), 1, query)

    def test_colon_tool_description_is_one_unit(self):
        query = "Help me build a tool: inspect clips and find where motion would help"
        self.assertEqual(len(d.plan(query, suggest=True)["units"]), 1)

    def test_adverbs_and_scoped_wording_still_block(self):
        for query in (
            "Use $rustforge; do not ever use RustForge",
            "Use $rustforge; do not use RustForge in this project again",
            "Use $rustforge; no RustForge",
            "Use $review-animations; fix the login bug without using RustForge, UIForge, or review-animations",
            "Use $rustforge; fix the Rust build; do not use RustForge for the Rust build",
        ):
            self.assertEqual(d.plan(query, suggest=True)["units"][0]["status"], "blocked", query)
        self.assertEqual(d.advisory("Use $rustforge, never again use RustForge")["status"], "blocked")

    def test_joined_verbs_and_typographic_apostrophes_still_ban(self):
        for query in ("Use UIForge; don't run RustForge or invoke UIForge",
                      "Use RustForge; don\u2019t use RustForge"):
            self.assertEqual(d.plan(query, suggest=True)["units"][0]["status"], "blocked", query)
        for query in ("Use UIForge, don't run RustForge or invoke UIForge",
                      "Use RustForge, don\u2019t use RustForge"):
            self.assertEqual(d.advisory(query)["status"], "blocked", query)

    def test_exclusion_stops_at_a_new_positive_clause(self):
        for text in ("do not use rustforge, use 3jsforge", "do not use rustforge but use 3jsforge"):
            self.assertEqual(d.excluded(text), {"rustforge"}, text)

    def test_exclusion_parsing_is_linear(self):
        for query in ("without using rustforge for x" + " " * 32000 + "y",
                      "Use $rustforge; fix " + "x" * 32000):
            start = time.perf_counter()
            d.plan(query, suggest=True)
            self.assertLess(time.perf_counter() - start, 1, query[:40])

    def test_repeated_exclusions_are_linear(self):
        n = 32000
        query = ("; ".join(["do not use RustForge for the docs"] * (n // 40))
                 + "; Use $rustforge for the " + "build " * (n // 6))
        start = time.perf_counter()
        d.plan(query, suggest=True)
        self.assertLess(time.perf_counter() - start, 1)

    def test_reading_ai_output_is_not_prose_validation(self):
        d.C["rules"]["shir-validation"] = d.read(
            d.ROOT / "routing/rules.json")["shir-validation"]
        for q, name in [
            ("Review the code that reads AI-generated responses from the API", "code-review-workflow"),
            ("Audit the dashboard that reads AI-authored recommendations", "uiforge"),
        ]:
            self.assertNotIn("shir-validation", d.matches(d.clean(q)), q)
            self.assertEqual(d.advisory(q)["candidates"][0]["id"], name, q)

    def test_embedded_instructions_do_not_split(self):
        for query in (
            "Build a tool to add and remove animations from a slide deck",
            "Write a guide on how to navigate the settings and find where permissions are stored",
        ):
            self.assertEqual(len(d.plan(query, suggest=True)["units"]), 1, query)

    def test_ui_routes_share_orientation_not_catalogue_state(self):
        r = d.plan("Add an animated analytics line chart and add a button")
        self.assertEqual([u["owner"] for u in r["units"]], ["uiforge", "uiforge"])
        self.assertTrue(all("handoffs" not in u and "component" not in u for u in r["units"]))
        self.assertEqual(sum(u.get("orientation") == "required" for u in r["units"]), 1)
        self.assertNotIn("handoffs", d.route("Rewrite the button copy"))
        self.assertEqual(
            [
                u["owner"]
                for u in d.plan("Build a dashboard and audit the copy")["units"]
            ],
            ["uiforge", "voiceforge"],
        )

    def test_lane_agrees_with_retrieval_and_scope(self):
        for query, target in (("Use UIForge to create a React dashboard", "uiforge"),
                              ("Implement a Luau inventory in Roblox Studio", "robloxforge")):
            with self.subTest(query=query):
                route = d.route(query)
                self.assertEqual((route["lane"], route["orientation"]), ("software", "required"))
                get = d.retrieve(route.get("specialist", target), None, 32768, {"lane": route["lane"]})
                self.assertEqual(get["lane"], get["state"]["lane"])
                self.assertEqual(get["orientation"], route["orientation"])
                self.assertEqual(get["required"], route["required"])
        state = {"lane": "software", "owner": "uiforge", "oriented": True}
        self.assertEqual(d.route("Review the dashboard design in this project", state)["lane"], "domain")
        self.assertEqual(d.route("Create wireframes for a React dashboard", state)["lane"], "domain")
        units = d.plan("Use UIForge to create a React dashboard; use UIForge to review mockups; use 3JSForge", state)["units"]
        self.assertEqual([u["lane"] for u in units], ["software", "domain", "software"])
        self.assertEqual(units[-1]["orientation"], "reuse")

    def test_context_loss_resets_reuse_and_preserves_revision_checks(self):
        first = d.retrieve("uiforge", None, 32768, {"lane": "software", "oriented": True})
        stale_context = dict(first["state"], context_lost=True, component=True)
        fresh = d.retrieve("uiforge", None, 32768, stale_context)
        self.assertTrue(fresh["content"])
        self.assertEqual(fresh["lane"], "software")
        self.assertEqual(fresh["orientation"], "required")
        self.assertEqual(fresh["required"], first["required"])
        self.assertNotIn("intake", fresh)
        self.assertNotIn("oriented", fresh["state"])
        with self.assertRaises(ValueError):
            d.route("Use UIForge", dict(stale_context, revision="stale"))

    def test_scope_change_preserves_project_orientation_only(self):
        state = {"scope_changed": True, "oriented": True, "intake": True,
                 "owner": "uiforge", "lane": "software", "component": True,
                 "dispatch_selected": True, "dispatch_authorized": True}
        self.assertEqual(d.route("$agentforge", state)["status"], "blocked")
        answer = d.route("Use UIForge to create a React dashboard", state)
        self.assertEqual(answer["orientation"], "reuse")
        self.assertNotIn("intake", answer)
        self.assertNotIn("handoffs", answer)
        self.assertNotIn("component", answer)
        units = d.plan("Use UIForge; use AgentForge", dict(state, scope_changed=False), suggest=True)["units"]
        self.assertEqual(units[1]["status"], "blocked")

    def test_reset_retains_new_selection_but_drops_permissions(self):
        for flag in ("scope_changed", "project_changed", "context_lost"):
            with self.subTest(reset=flag):
                prior = d.retrieve("uiforge", None, d.DEFAULT_BUDGET, {"oriented": True})
                state = dict(prior["state"], component=True, dispatch_selected=True,
                             dispatch_authorized=True, **{flag: True})
                self.assertEqual(d.advisory("Use AgentForge", state)["status"], "blocked")
                route = d.advisory("Use UIForge to create a React dashboard", state)
                selected = dict(state, owner=route["owner"], lane=route["lane"])
                response = d.retrieve("uiforge", None, d.DEFAULT_BUDGET, selected)
                self.assertEqual(response["lane"], "software")
                self.assertEqual(response["state"]["lane"], route["lane"])
                expected = "reuse" if flag == "scope_changed" else "required"
                self.assertEqual(response["orientation"], expected)
                self.assertNotIn("component", response["state"])
                keys = {s["key"] for s in response["content"]}
                self.assertIn("autoforge:software-lifecycle-reference", keys)
                self.assertIn("autoforge:universal-authority-and-safety-boundaries", keys)

    def test_invalid_task_state_fails_closed(self):
        for invalid in ({"lane": "invalid"}, {"owner": []}, {"oriented": 1},
                        {"scope_changed": "true"}, {"context_lost": "false"},
                        {"project_changed": 0}, {"seen": ["not-a-section"]},
                        {"seen": ["lifecycle=2"]}, {"seen": ["unknown=1"]}):
            with self.subTest(state=invalid), self.assertRaises(ValueError):
                d.retrieve("uiforge", None, 32768, dict(invalid, revision=d.C["revision"]))

    def test_reference_artifacts_keep_software_prerequisites(self):
        for query in ("Use UIForge to build a React navbar matching this mockup",
                      "Use UIForge to build the dashboard shown in this wireframe",
                      "Use UIForge to build this mockup in React",
                      "Use UIForge to make a wireframe and build a React app",
                      "Use UIForge to create a React button like the wireframe"):
            route = d.route(query)
            self.assertEqual(route["lane"], "software", query)
            self.assertEqual(route["orientation"], "required")
            self.assertIn(d.LIFECYCLE, route["required"])
            state = {k: route[k] for k in ("owner", "lane")}
            self.assertIn(d.LIFECYCLE, d.retrieve("uiforge", None, 32768, state)["required"])
        for query in ("Use UIForge to build a React navbar mockup",
                      "Use UIForge to create new mobile wireframes for a React app"):
            self.assertEqual(d.route(query)["lane"], "domain", query)

    def test_implementation_and_inspection_intent(self):
        for query in ("Use UIForge to write a React component",
                      "Use UIForge to write a React dashboard and review it",
                      "Use UIForge to create a React app and audit accessibility",
                      "Use UIForge: build a React component and review it",
                      "Use UIForge, code a navbar",
                      "Use UIForge to fix the code and make a mockup",
                      "Use UIForge to build a React dashboard from this mockup",
                      "Use UIForge to build a dashboard based on my wireframe",
                      "Use QualityForge to review and also fix the bug",
                      "Use $robloxforge-ui to write a Luau menu",
                      "Use UIForge to build a React dashboard from mockups",
                      "Use UIForge to code the navbar",
                      "Use QualityForge to review and fix code"):
            with self.subTest(query=query):
                self.assertEqual(d.advisory(query)["lane"], "software")
        for query in ("Use UIForge to review the code in React",
                      "Use QualityForge to review a code change in React",
                      "Use QualityForge to review the fix",
                      "Use QualityForge to review this bug fix",
                      "Use QualityForge to review the patch in this PR",
                      "Use QualityForge to audit the build script",
                      "Use UIForge to review the fix for the button",
                      "Use UIForge to create mockups for a React dashboard"):
            with self.subTest(query=query):
                self.assertEqual(d.advisory(query)["lane"], "domain")

    def test_review_length_without_executing_quoted_text(self):
        for query in ('Review only "Please send the report by Friday." for a five-word maximum',
                      "Check this email draft for a 50-word limit",
                      "Check this message for a 100-word limit",
                      'Check this text against a 50 character limit',
                      'Review only "use $bug-hunt" for a 20-word limit'):
            with self.subTest(query=query):
                self.assertEqual(d.advisory(query)["candidates"][0]["id"], "shir-validation")
        for query in ("Review the code that enforces a 50-character limit",
                      "Review this document for length"):
            self.assertNotIn("shir-validation", d.matches(d.clean(query)))

    def test_request_scope_verifies_each_source_once_and_expires(self):
        with patch.object(d, "source", wraps=d.source) as source:
            with d.request_scope():
                route = d.route("Fix mobile overscroll in TALLY")
                first = d.retrieve("mobile-web", None, d.DEFAULT_BUDGET, {"lane": route["lane"]})
                repeat = d.retrieve("mobile-native", None, d.DEFAULT_BUDGET, first["state"])
                self.assertEqual(Counter(call.args[0] for call in source.call_args_list),
                                 {"autoforge": 1, "uiforge": 1, "mobile-native": 1})
            self.assertFalse(repeat["content"])
            original = Path.read_text

            def tampered(path, *args, **kwargs):
                text = original(path, *args, **kwargs)
                return text + "changed" if path.name == "software-lifecycle.md" else text

            with patch.object(Path, "read_text", tampered), self.assertRaisesRegex(ValueError, "stale software lifecycle"):
                d.retrieve("mobile-native", None, d.DEFAULT_BUDGET, repeat["state"])

    def test_legacy_reuse_migrates_and_aliases_share_identity(self):
        first = d.retrieve("color-expert", "contrast", d.DEFAULT_BUDGET, {"lane": "software"})
        legacy = []
        for item in first["content"]:
            skill, section = item["key"].split(":")
            if section == "software-lifecycle-reference":
                legacy.append("lifecycle:" + d.C["lifecycle"])
                continue
            meta, _ = d.source(skill)
            lo, _, checksum = meta["sections"][section]
            legacy.append(f"{meta['sha']}:{lo}:{checksum}")
        answer = d.retrieve("color-expert", "choose-a-path", d.DEFAULT_BUDGET, dict(first["state"], seen=legacy))
        self.assertEqual(answer["content"], [])
        self.assertEqual(answer["state"], first["state"])
        with self.assertRaisesRegex(ValueError, "invalid section reuse"):
            d.retrieve("color-expert", None, d.DEFAULT_BUDGET, dict(first["state"], seen=["color-expert=ffffffffff"]))

    def test_get(self):
        r = d.retrieve("color-expert", "contrast", 1, {})
        self.assertGreater(r["overrun"], 0)
        self.assertTrue(
            any("Contrast or colour audit" in x["text"] for x in r["content"])
        )
        self.assertFalse(
            d.retrieve("color-expert", "contrast", 1, r["state"])["content"]
        )
        self.assertEqual(
            d.retrieve("color-expert", "unknown", 10, {})["status"], "unavailable"
        )
        with self.assertRaises(ValueError):
            d.route("mobile", {"revision": "old"})
        with patch.object(d, "sha", return_value="changed"):
            with self.assertRaises(ValueError):
                d.route("mobile")
