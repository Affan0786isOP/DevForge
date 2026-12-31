import json, os, subprocess, sys, unittest
from unittest.mock import patch
import devforge as d
from evaluate_routing import data, score, public_score, benchmark, BASE


class Release(unittest.TestCase):
    def test_public_metrics_keep_abstentions_and_exclusions(self):
        d.C = d.read(d.INDEX / "catalog.json")
        cases = [
            ("a", "rankforge", "Audit technical SEO"),
            ("b", "rankforge", "Audit technical SEO, do not use RankForge"),
            ("c", "rankforge", "$seo-technical"),
            ("d", "rankforge", "zxqv"),
            ("e", "rankforge+rustforge", "$seo-technical; then $rustforge"),
            ("f", "ambiguous", "$rustforge; do not use RustForge"),
            ("g", "ambiguous", "Do not use RustForge"),
        ]
        scores = public_score(cases)
        self.assertEqual(scores["candidate_owner_at_3"], {"hits": 1, "n": 4, "percent": 25.0})
        self.assertEqual(scores["exact_owner"]["hits"], 1)
        self.assertEqual(scores["exact_plan"]["hits"], 1)
        self.assertEqual(scores["constraints"], 3)
        self.assertEqual(sum(scores["statuses"].values()), len(cases))
        self.assertEqual(scores["excluded_leaks"], 0)

    def test_public_metrics_detect_optional_and_component_leaks(self):
        d.C = d.read(d.INDEX / "catalog.json")
        for name, field in (("CreativeForge", {"optional": ["creativeforge"]}),
                            ("ComponentForge", {"handoffs": [d.C["skills"]["uiforge"]["handoff"]]}),
                            ("ComponentForge", {"component": "reuse"})):
            leaked = {"status": "match", "owner": "uiforge", **field}
            with patch.object(d, "plan", return_value={"units": [leaked]}):
                query = f"Use UIForge, do not use {name}"
                self.assertEqual(public_score([("a", "uiforge", query)])["excluded_leaks"], 1, field)

    def test_benchmark_accounts_for_required_and_repeated_get(self):
        d.C = d.read(d.INDEX / "catalog.json")
        stats = benchmark([("fixture", "rustforge", "$rustforge")], count=len, cold_runs=0)
        self.assertEqual(stats["correct_handoffs"], 1)
        self.assertEqual(stats["budget_bytes"], 32768)
        self.assertEqual(stats["historical_overruns"], 1)
        self.assertGreater(stats["p95"]["handoff_tokens"], stats["p95"]["mandatory_tokens"])
        self.assertGreater(stats["median"]["repeat_tokens"], stats["median"]["state_tokens"])
        self.assertGreater(stats["total_reads"], 0)
        self.assertEqual(stats["duplicate_reads"], 0)
        self.assertNotIn("cold_ms", stats["p95"])

    def test_offline(self):
        # Deny all network access in a process without third-party packages, PATH or Node.
        snippet = """import sys, runpy
def audit(event,args):
 if event.startswith(('socket.','subprocess.','os.system','os.walk','os.scandir')): raise AssertionError(event)
sys.addaudithook(audit)
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
"""
        env = dict(os.environ, PATH="")
        args = [
            sys.executable,
            "-I",
            "-S",
            "-c",
            snippet,
            str(d.ROOT / "scripts/devforge.py"),
            "route",
            "Audit technical SEO",
            "--json",
        ]
        r = json.loads(subprocess.check_output(args, env=env))
        self.assertEqual(r["status"], "candidates")
        self.assertNotIn("owner", r)
        self.assertIn("seo-technical", [item["id"] for item in r["candidates"]])
        args[-2] = "$seo-technical"
        exact = json.loads(subprocess.check_output(args, env=env))
        self.assertEqual(exact["specialist"], "seo-technical")
        self.assertNotIn("handoffs", r)

    def test_advisory_contract(self):
        schema = d.read(d.ROOT / "routing/response-v1.schema.json")
        d.C = d.read(d.INDEX / "catalog.json")
        plan = d.plan("Design a dashboard; do not redesign and implement $rustforge", suggest=True)
        units = plan["units"]
        self.assertEqual([u["status"] for u in units], ["candidates"])
        for unit in units:
            self.assertIn(unit["status"], schema["properties"]["status"]["enum"])
            self.assertNotIn("owner", unit)
        self.assertIn("implement", plan["constraints"][0])
        post = d.advisory("Set up Three.js post-processing with TSL and EffectComposer")
        self.assertEqual(post["candidates"][0]["id"], "3jsforge-postprocessing")
        positive = d.advisory("Without changing the schema, use $rustforge")
        self.assertEqual(positive["owner"], "rustforge")
        self.assertIn("schema", positive["constraint"])
        retrieved = d.retrieve("uiforge", None, 32768, {"lane": "software"})
        self.assertIn("autoforge:software-lifecycle-reference", [x["key"] for x in retrieved["content"]])
        with self.assertRaises(ValueError):
            d.retrieve("uiforge", None, 32768, dict(retrieved["state"], seen=5))

    def test_frozen_scores(self):
        d.C = d.read(d.INDEX / "catalog.json")
        sets = data()
        results = json.loads((BASE / "results.json").read_text())
        # PR 49 measured this catalog. Documentation edits change the current
        # section hashes. Re-score the live router against both frozen suites below.
        self.assertEqual(results["revision"], "dba367acde2722a15550c32d765dbd191172df41308d6846c89bc70158964af6")
        self.assertEqual(len(set(q for _, _, q in sets["holdout"])), 315)
        # The combined GSAP and Reanimate routing changes improve the live
        # top-1 and top-3 aggregates. Keep the archived measurement immutable.
        historical = results["ai_holdout"]
        self.assertEqual(historical["top3"], {"hits": 151, "n": 241, "percent": 62.66})
        expected = dict(historical,
                        top1={"hits": 137, "n": 241, "percent": 56.85},
                        top3={"hits": 153, "n": 241, "percent": 63.49})
        self.assertEqual(expected, score(sets["holdout"]))
        self.assertEqual(results["synthetic"], score(sets["synthetic"]))
        self.assertIsNone(results["human_validated"])

    def test_policy(self):
        d.C = d.read(d.INDEX / "catalog.json")
        self.assertEqual(d.route("$agentforge")["status"], "blocked")
        self.assertEqual(
            d.route("Use bug-hunt on this change")["status"], "explicit_only"
        )
        self.assertNotIn("owner", d.route("> $bug-hunt"))
        self.assertEqual(
            d.route("use $review-animations on this diff")["status"], "explicit_only"
        )
        self.assertEqual(
            d.route("Add a button", {"component": True})["component"], "reuse"
        )
        self.assertEqual(
            d.route("Add a button", {"oriented": True})["orientation"], "reuse"
        )
