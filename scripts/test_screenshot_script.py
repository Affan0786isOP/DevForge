"""Run the capture script in screenshot-driven-ui against a stand-in for Playwright."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".agent/skills/screenshot-driven-ui/SKILL.md"

# A page with two controls that share every name: using a locator that matches
# both throws, as Playwright's strict mode does.
STUB = """
import { writeFileSync } from 'node:fs';
const strict = async () => { throw new Error('strict mode violation: resolved to 2 elements'); };
const page = {
  on(event, fn) {
    if (event === 'console') fn({ type: () => 'error', text: () => 'boom' });
  },
  goto: async () => {},
  evaluate: async fn => /scrollWidth/.test(String(fn)),
  getByRole: () => ({ isVisible: strict, click: strict }),
  waitForTimeout: async () => {},
  screenshot: async options => writeFileSync(options.path, JSON.stringify(options)),
  close: async () => {},
};
export const chromium = { launch: async () => ({ newPage: async () => page, close: async () => {} }) };
"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class CaptureScript(unittest.TestCase):
    def test_controls_sharing_a_name_do_not_stop_the_capture(self):
        script = re.search(r"```javascript\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S).group(1)
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp, "node_modules/playwright")
            stub.mkdir(parents=True)
            stub.joinpath("package.json").write_text('{"type":"module","exports":"./index.js"}', encoding="utf-8")
            stub.joinpath("index.js").write_text(STUB, encoding="utf-8")
            Path(tmp, "verify-ui.mjs").write_text(script, encoding="utf-8")
            run = subprocess.run(["node", "verify-ui.mjs"], cwd=tmp, capture_output=True, text=True, timeout=60)
            self.assertEqual(run.returncode, 0, run.stderr)
            shots = sorted(Path(tmp, "scratch/ui-captures").glob("*.png"))
            self.assertEqual(len(shots), 5)
            self.assertTrue(all(json.loads(shot.read_text())["fullPage"] for shot in shots))
            reports = [json.loads(line) for line in run.stdout.splitlines()]
            self.assertTrue(all(r["overflow"] and r["errors"] == ["boom"] for r in reports))


if __name__ == "__main__":
    unittest.main()
