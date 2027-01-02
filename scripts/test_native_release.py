import json, os, subprocess, sys, unittest
from unittest.mock import patch
import devforge as d
from evaluate_routing import data, score, public_score, benchmark, BASE

TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
KEYWORDS = {"$schema", "$ref", "type", "required", "properties", "additionalProperties", "items",
            "enum", "const", "minimum", "if", "else"}


def violations(value, rule, root, path="$"):
    """Validate the draft 2020-12 keywords the response schema uses, without a third-party package."""
    unsupported = set(rule) - KEYWORDS
    assert not unsupported, f"teach violations() about {unsupported}"
    if "$ref" in rule:
        assert rule["$ref"] == "#"
        return violations(value, root, root, path)
    found = []
    kind = rule.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or (kind == "integer" and isinstance(value, bool))):
        return [f"{path}: not {kind}"]
    if "enum" in rule and value not in rule["enum"]:
        found.append(f"{path}: not in enum")
    if "const" in rule and (type(value) is not type(rule["const"]) or value != rule["const"]):
        found.append(f"{path}: not {rule['const']!r}")
    if "minimum" in rule and value < rule["minimum"]:
        found.append(f"{path}: below minimum")
    if isinstance(value, dict):
        properties = rule.get("properties", {})
        found += [f"{path}: missing {key}" for key in rule.get("required", []) if key not in value]
        if rule.get("additionalProperties") is False:
            found += [f"{path}: unexpected {key}" for key in value if key not in properties]
        for key in properties.keys() & value.keys():
            found += violations(value[key], properties[key], root, f"{path}.{key}")
        if "if" in rule and violations(value, rule["if"], root, path):
            found += violations(value, rule.get("else", {}), root, path)
    if isinstance(value, list) and "items" in rule:
        for i, item in enumerate(value):
            found += violations(item, rule["items"], root, f"{path}[{i}]")
    return found


def cli(*args):
    run = subprocess.run([sys.executable, "-I", "-S", str(d.ROOT / "scripts/devforge.py"), *args],
                         capture_output=True, text=True, encoding="utf-8")
    return run.returncode, json.loads(run.stdout)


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

    def test_public_metrics_detect_optional_workflow_leaks(self):
        d.C = d.read(d.INDEX / "catalog.json")
        leaked = {"status": "match", "owner": "uiforge", "optional": ["creativeforge"]}
        with patch.object(d, "plan", return_value={"units": [leaked]}):
            query = "Use UIForge, do not use CreativeForge"
            self.assertEqual(public_score([("a", "uiforge", query)])["excluded_leaks"], 1)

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

    def test_cli_output_matches_the_schema(self):
        schema = d.read(d.ROOT / "routing/response-v1.schema.json")
        self.assertIn("2020-12", schema["$schema"])
        cases = [
            (("route", "$rustforge"), "match"),
            (("route", "Audit technical SEO"), "candidates"),
            (("route", "Do not use uiforge"), "constraint"),
            (("route", "$rustforge $uiforge"), "ambiguous"),
            (("route", "$bug-hunt"), "explicit_only"),
            (("route", "$agentforge"), "blocked"),
            (("search", "color-expert"), "match"),
            (("search", "zxqv"), "unavailable"),
            (("get", "uiforge", "--state", '{"lane": "software"}'), "match"),
            (("get", "uiforge", "--section", "no-such-section"), "unavailable"),
            (("plan", "$seo-technical; then $rustforge"), "match"),
            (("plan", "Design a dashboard; do not redesign and implement $rustforge"), "ambiguous"),
            (("route", "x", "--limit", "0"), "blocked"),
        ]
        outputs = {}
        for args, status in cases:
            with self.subTest(args=args):
                code, output = cli(*args)
                self.assertEqual((output["status"], code), (status, 2 if args[-1] == "0" else 0))
                self.assertEqual(violations(output, schema, schema), [])
                outputs[args[0], status] = output
        # The check must be able to fail: break a required nested field in real output.
        nested = outputs["plan", "match"]
        nested["units"][1]["required"] = [1]
        self.assertEqual(violations(nested, schema, schema), ["$.units[1].required[0]: not string"])
        results = outputs["search", "match"]
        del results["results"][0]["summary"]
        self.assertEqual(violations(results, schema, schema), ["$.results[0]: missing summary"])

    def test_cli_rejects_blank_queries_and_negative_budgets(self):
        for args, reason in (
            (("search", "   "), "Provide a query"),
            (("route", "\t\n"), "Provide a query"),
            (("plan", ""), "Provide a query"),
            (("get", "uiforge", "--budget", "-1"), "budget"),
            (("get", "uiforge", "--state", "[]"), "expected object"),
        ):
            with self.subTest(args=args):
                code, output = cli(*args)
                self.assertEqual((code, output["status"]), (2, "blocked"))
                self.assertIn(reason, output["reason"])
        self.assertEqual(cli("get", "uiforge", "--budget", "0")[1]["status"], "match")
        # The compatibility flags stay accepted and change nothing.
        self.assertEqual(cli("route", "$rustforge", "--json", "--catalog"), cli("route", "$rustforge"))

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
        ui = d.route("Add a button", {"component": True})
        self.assertEqual(ui["owner"], "uiforge")
        self.assertNotIn("component", ui)
        self.assertNotIn("handoffs", ui)
        self.assertEqual(
            d.route("Add a button", {"oriented": True})["orientation"], "reuse"
        )
