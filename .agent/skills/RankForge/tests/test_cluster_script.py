"""The cluster overlap and map steps are computed by code, not by hand."""

from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "seo-cluster"


def run(directory, *args):
    return subprocess.run([sys.executable, str(SKILL / "scripts/cluster.py"), *args],
                          cwd=directory, capture_output=True, text=True, check=False)


def urls(*names):
    return [f"https://example.com/{name}" for name in names]


class ClusterScriptTests(unittest.TestCase):
    def overlap(self, serps):
        with TemporaryDirectory() as directory:
            Path(directory, "serps.json").write_text(json.dumps({"serps": serps}), encoding="utf-8-sig")
            done = run(directory, "overlap", "serps.json")
            self.assertEqual(0, done.returncode, done.stderr)
            return json.loads(done.stdout)

    def test_known_overlaps_ignore_only_tracking_noise(self):
        a = urls("1", "2", "3", "4", "5", "6", "7", "8", "9", "10")
        b = ["HTTPS://Example.com:443/1?utm_source=x#top", *urls("2", "3", "4", "5", "6", "7"), *urls("x", "y", "z")]
        c = urls("1/", "2?page=2", "k", "l", "m", "n", "o", "p", "q", "r")
        result = self.overlap([{"keyword": "a", "urls": a}, {"keyword": "b", "urls": b}, {"keyword": "c", "urls": c}])
        self.assertEqual(result["serp_matrix"]["scores"], [[10, 7, 0], [7, 10, 0], [0, 0, 10]])
        self.assertEqual(result["pairs"][0]["relationship"], "same_post")

    def test_short_serps_scale_and_unusable_serps_stay_null(self):
        nine = urls(*"abcdefghi")
        result = self.overlap([
            {"keyword": "a", "urls": nine}, {"keyword": "b", "urls": nine},
            {"keyword": "few", "urls": urls("a", "b")},
            {"keyword": "failed", "urls": nine, "error": "provider unavailable"},
        ])
        self.assertEqual(result["serp_matrix"]["scores"][0], [10, 10, None, None])
        self.assertIsNone(result["serp_matrix"]["scores"][2][2])
        self.assertEqual(result["pairs"][-1]["relationship"], "inconclusive")
        self.assertEqual([item["usable"] for item in result["coverage"]], [True, True, False, False])

    def test_ambiguous_pairs_are_flagged(self):
        five = urls(*"abcde")
        result = self.overlap([{"keyword": "short", "urls": five},
                               {"keyword": "long", "urls": urls(*"abcdefghij")}])
        pair, = result["pairs"]
        self.assertEqual((pair["score"], pair["needs_review"]), (5, True))

    def test_map_data_cannot_close_the_script_block(self):
        with TemporaryDirectory() as directory:
            data = {"pillar": {"title": "</script><b>", "keyword": "k"}, "clusters": [], "links": [], "meta": {}}
            Path(directory, "data.json").write_text(json.dumps(data), encoding="utf-8")
            done = run(directory, "map", "data.json", "--out", "map.html")
            self.assertEqual(0, done.returncode, done.stderr)
            html = Path(directory, "map.html").read_text(encoding="utf-8")
            self.assertIn("\\u003c/script>\\u003cb>", html)
            self.assertNotIn("</script><b>", html)
            self.assertIn("// === END CLUSTER DATA ===", html)


if __name__ == "__main__":
    unittest.main()
