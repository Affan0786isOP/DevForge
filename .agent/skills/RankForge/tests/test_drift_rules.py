"""Regression tests for drift comparison rules that used to report a changed page as clean."""

from pathlib import Path
import json
import runpy
from tempfile import TemporaryDirectory
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "seo-drift/scripts/drift.py"
DRIFT = runpy.run_path(str(SCRIPT))


def record(observed_at, fields):
    return {"url": "https://example.com/", "scope": "served", "source": "capture",
            "observed_at": observed_at, "fields": fields}


def rules(before, after):
    result = DRIFT["compare"](record("2026-12-01T00:00:00Z", before), record("2026-12-02T00:00:00Z", after))
    return [(item["rule"], item["field"]) for item in result["findings"]]


class DriftRuleTests(unittest.TestCase):
    def test_success_to_redirect_is_critical_and_keeps_final_url(self):
        for status in (301, 302, 307, 308):
            self.assertEqual(rules({"status_code": 200}, {"status_code": status}), [(8, "status_code")])
        self.assertEqual(rules({"status_code": 200}, {"status_code": 304}), [])
        finding, = DRIFT["compare"](
            record("2026-12-01T00:00:00Z", {"status_code": 200}),
            record("2026-12-02T00:00:00Z", {"status_code": 301, "final_url": "https://example.com/new"}),
        )["findings"]
        self.assertEqual((finding["severity"], finding["final_url"]), ("critical", "https://example.com/new"))

    def test_none_and_comma_joined_directives_mean_noindex(self):
        for directives in (["none"], ["noindex, nofollow"], ["NOINDEX"]):
            self.assertEqual(rules({"meta_robots": ["index"]}, {"meta_robots": directives}), [(4, "meta_robots")])
        self.assertEqual(rules({"meta_robots": ["none"]}, {"meta_robots": ["noindex"]}), [])

    def test_canonical_ignores_scheme_and_host_case_but_not_path_case(self):
        self.assertEqual(rules({"canonical": "HTTPS://Example.com"}, {"canonical": "https://example.com/"}), [])
        self.assertEqual(rules({"canonical": "https://example.com/A"}, {"canonical": "https://example.com/a"}),
                         [(2, "canonical")])

    def test_cwv_follows_thresholds(self):
        for metric, before, after in (("cls", 0.01, 0.013), ("lcp", 1000, 1250)):
            self.assertEqual(rules({"cwv": {metric: before}}, {"cwv": {metric: after}}), [], metric)
        for metric, before, after in (("lcp", 2400, 2800), ("inp", 600, 800), ("cls", 0, 0.3)):
            self.assertEqual(rules({"cwv": {metric: before}}, {"cwv": {metric: after}}),
                             [(11, f"cwv.{metric}")], metric)

    def test_byte_order_mark_is_accepted(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot-bom.json"
            path.write_text(json.dumps(record("2026-12-01T00:00:00Z", {})), encoding="utf-8-sig")
            self.assertEqual(DRIFT["load_snapshot"](path)["url"], "https://example.com/")
            self.assertEqual(len(DRIFT["history"](Path(directory), "https://example.com/", "served")), 1)


if __name__ == "__main__":
    unittest.main()
