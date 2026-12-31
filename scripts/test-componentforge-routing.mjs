import { handoff } from "./componentforge-plan.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import test from "node:test";
import { pathToFileURL } from "node:url";
const checkout = process.argv[2];
if (!checkout) throw Error("Provide a trusted ComponentForge v3 checkout");
const providers = JSON.parse(
  fs.readFileSync(join(checkout, "registry/providers.json")),
);
let guardDir, previous;
test.before(() => {
  // Offline discovery and dry-run must not retrieve provider source or make network requests.
  guardDir = fs.mkdtempSync(join(tmpdir(), "forge-offline-"));
  const guard = join(guardDir, "guard.mjs");
  fs.writeFileSync(guard, `import net from "node:net";\nconst deny = () => { throw Error("Network access in offline ComponentForge bridge"); };\nglobalThis.fetch = deny;\nnet.Socket.prototype.connect = deny;\n`);
  previous = process.env.NODE_OPTIONS;
  process.env.NODE_OPTIONS = [previous, "--import=" + pathToFileURL(guard).href].filter(Boolean).join(" ");
});
test.after(() => {
  if (previous === undefined) delete process.env.NODE_OPTIONS;
  else process.env.NODE_OPTIONS = previous;
  if (guardDir) fs.rmSync(guardDir, { recursive: true, force: true });
});
const shadcnCommit = "b37b8de86abf8da35698ac8a0249118959330ed6";
const shadcnRoot = "https://raw.githubusercontent.com/shadcn-ui/ui/" + shadcnCommit + "/apps/v4/registry/new-york-v4/ui/";
const immutableRegistry = {
  "shadcn/button": { commit: shadcnCommit, url: shadcnRoot + "button.tsx", directFiles: ["button.tsx"] },
  "shadcn/dialog": { commit: shadcnCommit, url: shadcnRoot + "dialog.tsx", directFiles: ["button.tsx", "dialog.tsx"] },
  "bklit/line-chart": {
    commit: "2dbc18a08e57d273603d05591f86029f5e445078",
    url: "https://raw.githubusercontent.com/bklit/bklit-ui/2dbc18a08e57d273603d05591f86029f5e445078/apps/web/public/r/line-chart.json",
  },
  "magicui/animated-beam": {
    commit: "7b802517918514fc6b7778eb667b6fa1a219a207",
    url: "https://raw.githubusercontent.com/magicuidesign/magicui/7b802517918514fc6b7778eb667b6fa1a219a207/apps/www/public/r/animated-beam.json",
  },
};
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
assert.equal(providers.length, 19, "Keep all reviewed providers");
for (const p of providers)
  for (const item of p.items)
    test(p.id + "/" + item, (t) => {
      const run = fixture(t);
      const id = p.id + "/" + item;
      const plan = run(id, id);
      assert.equal(plan.id, id);
      assert(plan.files > 0 && plan.revision);
      assert.deepEqual(plan.conflicts, []);
      assert.equal(plan.repository, "https://github.com/" + p.repo);
      assert(plan.sourceLocator, id + " must expose a reviewed upstream locator");
      assert.equal(plan.sourceLocator.revision, plan.revision);
      assert.equal(plan.sourceLocator.repository, plan.repository);
      assert(["metadata", "local-wrapper"].includes(plan.sourceMode), plan.sourceMode);
      if (p.method === "registry") {
        assert.equal(plan.sourceLocator.kind, "registry");
        if (immutableRegistry[id]) {
          assert.equal(plan.sourceLocator.url, immutableRegistry[id].url);
          assert.equal(plan.sourceLocator.commit, immutableRegistry[id].commit);
          assert.equal(plan.sourceLocator.mutable, false);
          if (immutableRegistry[id].directFiles) {
            assert.equal(plan.sourceLocator.transport, "github-files");
            assert.deepEqual(plan.sourceLocator.upstreamFileUrls,
              Object.fromEntries(immutableRegistry[id].directFiles.map((file) => [file, shadcnRoot + file])));
            assert.deepEqual(Object.keys(plan.sourceLocator.upstreamFiles).sort(), immutableRegistry[id].directFiles);
          }
        } else {
          assert.equal(plan.sourceLocator.url, p.registry + item + ".json");
          assert.equal(plan.sourceLocator.mutable, true);
        }
        assert.equal(plan.sourceMode, "metadata");
        assert.equal(plan.sourceVerified, false);
      } else {
        assert.equal(plan.sourceLocator.kind, "package");
        assert.equal(plan.sourceLocator.url, "https://www.npmjs.com/package/" + p.pkg + "/v/" + plan.version);
        assert.equal(plan.sourceMode, "local-wrapper");
      }
    });
test("fallback, originals, multiple intents and wrong selection", (t) => {
  const run = fixture(t);
  assert.equal(run("animated chart").matches[0].id, "bklit/line-chart");
  assert.equal(run("audio synthesizer").status, "no_match");
  assert.equal(run("toast and chart", "--plan").ids.length, 2);
  const original = run("loading icon", "animated-icons");
  assert(original.files > 0 && original.revision);
  assert.equal(run("theme toggle").status, "no_match");
  assert.throws(() => run("theme toggle", "theme-switcher"));
  assert.equal(run("glass navbar").status, "no_match");
  assert.throws(() => run("glass navbar", "glass-navbar"));
  assert.throws(() => run("button", "sonner/toaster"));
});

test("natural-language examples reach the current providers without a local inventory", (t) => {
  const run = fixture(t);
  const seen = new Set(queries.flatMap((query) => run(query).providers));
  for (const p of providers) assert(seen.has(p.id), p.id);
});

test("one GitHub handoff leads to reviewed upstream locators without running a CLI", () => {
  const md = (path) => fs.readFileSync(new URL("../" + path, import.meta.url), "utf8");
  const auto = ".agent/skills/AutoForge/";
  const contract = md(auto + "references/componentforge.md");
  assert(md(auto + "ROUTING.md").includes("](references/componentforge.md)"));
  const entry = "https://github.com/Affan0786isOP/ComponentForge/blob/main/ROUTING.md";
  assert.equal(contract.split(entry).length, 2);
  const read = (path) => fs.readFileSync(join(checkout, path), "utf8");
  assert(read("README.md").includes("](ROUTING.md)"));
  const routes = read("ROUTING.md");
  for (const category of ["charts", "controls", "animations", "accessibility", "tables", "feedback", "originals"]) {
    const path = "navigation/categories/" + category + ".md";
    assert(routes.includes("](" + path + ")"));
    const matches = [...read(path).matchAll(/\]\(\.\.\/components\/([a-z0-9/-]+)\.md\)/g)];
    assert(matches.length, path);
    for (const [, id] of matches) {
      const guide = read("navigation/components/" + id + ".md");
      assert(!guide.includes("distribution/"), id + " links to a removed distribution");
      if (!id.includes("/")) {
        const source = guide.match(/\]\((?:\.\.\/)+(components\/[^)]+\.(?:tsx?|js|css))\)/);
        assert(source && read(source[1]).length, id);
        continue;
      }
      const provider = providers.find((p) => p.id === id.split("/")[0]);
      assert(provider, id);
      assert(guide.includes("https://github.com/" + provider.repo), id);
      if (guide.includes("Pending review")) continue;
      assert(guide.includes(immutableRegistry[id]?.url ?? provider.registry ?? provider.docs), id + " lacks upstream integration locator");
      for (const file of immutableRegistry[id]?.directFiles ?? [])
        assert(guide.includes(shadcnRoot + file), id + " lacks upstream helper locator: " + file);
    }
  }
});
