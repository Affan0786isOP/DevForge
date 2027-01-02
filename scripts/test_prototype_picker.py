"""Run the picker keyboard wiring in UIForge/prototype/references/picker.md."""
import re
import shutil
import subprocess
import unittest
from pathlib import Path

PICKER = Path(__file__).resolve().parents[1] / ".agent/skills/UIForge/prototype/references/picker.md"

HARNESS = """
const listeners = {};
const makeItem = (label) => ({
  label,
  offsetWidth: 60,
  offsetLeft: 0,
  attrs: new Set(),
  toggleAttribute(name, force) { force ? this.attrs.add(name) : this.attrs.delete(name); },
  setAttribute(name) { this.attrs.add(name); },
  removeAttribute(name) { this.attrs.delete(name); },
  addEventListener() {},
});
const mockItems = [makeItem('Quiet'), makeItem('Editorial'), makeItem('Playful')];
const mockHighlight = { style: {} };
const mockPicker = {
  querySelector(sel) { return sel === '.proto-picker-highlight' ? mockHighlight : null; },
  querySelectorAll() { return mockItems; },
  setAttribute() {},
};
const mockStage = { innerHTML: '' };
globalThis.variants = [() => 'v1', () => 'v2', () => 'v3'];
globalThis.location = { href: 'http://localhost/?v=1', search: '?v=1', toString() { return this.href; } };
globalThis.history = { replaceState(_s, _t, url) { globalThis.location.href = String(url); } };
globalThis.requestAnimationFrame = (fn) => fn();
globalThis.window = { addEventListener() {} };
globalThis.document = {
  getElementById() { return mockStage; },
  querySelector() { return mockPicker; },
  addEventListener(type, fn) { listeners[type] = fn; },
};

__PICKER_SCRIPT__

listeners.keydown({ key: 'ArrowRight', defaultPrevented: true, target: { tagName: 'DIV', isContentEditable: false } });
const afterPrevented = current;
listeners.keydown({ key: 'ArrowRight', defaultPrevented: false, target: { tagName: 'DIV', isContentEditable: false } });
const afterNormal = current;
console.log(JSON.stringify({ afterPrevented, afterNormal }));
"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class PrototypePicker(unittest.TestCase):
    def test_default_prevented_key_does_not_switch_variants(self):
        text = PICKER.read_text(encoding="utf-8")
        script = re.search(r"```js\n(.*?)```", text, re.S).group(1)
        code = HARNESS.replace("__PICKER_SCRIPT__", script)
        run = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('"afterPrevented":0', run.stdout)
        self.assertIn('"afterNormal":1', run.stdout)


if __name__ == "__main__":
    unittest.main()
