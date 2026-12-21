import { handoff } from "./componentforge-plan.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import test from "node:test";
const checkout = process.argv[2];
if (!checkout) throw Error("Provide a trusted ComponentForge v2.1 checkout");
const providers = JSON.parse(
  fs.readFileSync(join(checkout, "registry/providers.json")),
);
const queries = [
  "button",
  "arrow right icon",
  "fade up",
  "animated beam",
  "animated chart",
  "headless modal",
  "tooltip",
  "line chart",
  "carousel",
  "draggable items",
  "snackbar",
  "form",
  "data grid",
  "virtual list",
  "accessible button",
  "split panes",
  "3d cube",
  "phosphor arrow right",
  "automatic layout animation",
];
const byId = Object.fromEntries(
  "shadcn lucide motion magicui bklit radix floating recharts embla dndkit sonner rhf tanstack-table tanstack-virtual react-aria panels r3f phosphor autoanimate"
    .split(" ")
    .map((key, i) => [key, queries[i]]),
);
function fixture(t) {
  const host = fs.mkdtempSync(join(tmpdir(), "forge-test-"));
  const manifest = JSON.stringify({
    dependencies: { react: "19.3.1", "react-dom": "19.3.1" },
  });
  fs.writeFileSync(join(host, "package.json"), manifest);
  t.after(() => {
    const files = fs.readdirSync(host);
    const content = fs.readFileSync(join(host, "package.json"), "utf8");
    fs.rmSync(host, { recursive: true, force: true });
    assert.deepEqual(files, ["package.json"]);
    assert.equal(content, manifest);
  });
  return (...args) => handoff(checkout, host, ...args);
}
for (const p of providers)
  test(p.id, (t) => {
    const run = fixture(t);
    const id = p.id + "/" + p.items[0];
    const plan = run(byId[p.id], id);
    assert.equal(plan.id, id);
    assert(plan.files > 0 && plan.revision);
    assert.deepEqual(plan.conflicts, []);
  });
test("fallback, originals, multiple intents and wrong selection", (t) => {
  const run = fixture(t);
  assert.equal(run("animated chart").matches[0].id, "bklit/line-chart");
  assert.equal(run("audio synthesizer").status, "no_match");
  assert.equal(run("toast and chart", "--plan").ids.length, 2);
  assert(run("theme toggle", "theme-switcher").files > 0);
  assert.throws(() => run("button", "sonner/toaster"));
});
