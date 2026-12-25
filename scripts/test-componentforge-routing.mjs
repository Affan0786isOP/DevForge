import { handoff } from "./componentforge-plan.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import test from "node:test";
const checkout = process.argv[2];
if (!checkout) throw Error("Provide a trusted ComponentForge v2.2 checkout");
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
    const plan = run(id, id);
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

test("natural-language examples reach the current providers without a local inventory", (t) => {
  const run = fixture(t);
  const seen = new Set(queries.flatMap((query) => run(query).providers));
  for (const p of providers) assert(seen.has(p.id), p.id);
});

test("one GitHub handoff leads to reviewed source without running a CLI", () => {
  const md = (path) => fs.readFileSync(new URL("../" + path, import.meta.url), "utf8");
  const auto = ".agent/skills/AutoForge/";
  const contract = md(auto + "references/componentforge.md");
  assert(md(auto + "ROUTING.md").includes("](references/componentforge.md)"));
  const entry = "https://github.com/Affan0786isOP/ComponentForge/blob/main/ROUTING.md";
  assert.equal(contract.split(entry).length, 2);
  const read = (path) => fs.readFileSync(join(checkout, path), "utf8");
  assert(read("README.md").includes("](ROUTING.md)"));
  const routes = read("ROUTING.md");
  for (const category of ["charts", "controls", "animations", "accessibility", "tables"]) {
    const path = "navigation/categories/" + category + ".md";
    assert(routes.includes("](" + path + ")"));
    const matches = [...read(path).matchAll(/\]\(\.\.\/components\/([a-z0-9/-]+)\.md\)/g)];
    assert(matches.length, path);
    for (const [, id] of matches) {
      const guide = read("navigation/components/" + id + ".md");
      if (guide.includes("Pending review")) continue;
      const source = guide.match(/\]\((?:\.\.\/)+((?:distribution|components)\/[^)]+\.(?:tsx?|js|css))\)/);
      assert(source && read(source[1]).length, id);
    }
  }
});
