// Read-only bridge to a trusted ComponentForge checkout.
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
export function handoff(checkout, host, query, selection) {
  if (!checkout || !host || !query)
    throw Error("Expected checkout, host, request and optional ID");
  const cli = resolve(checkout, "tooling/cli.mjs");
  const cf = (cmd, term, ...options) =>
    JSON.parse(
      execFileSync(
        process.execPath,
        [cli, cmd, "--json", ...options, "--", term],
        { encoding: "utf8", maxBuffer: 1024 * 1024 },
      ),
    );
  const target = ["--dir", resolve(host)];
  if (selection === "--plan") return cf("plan", query, ...target);
  const result = cf("route", query, "--compact", ...target);
  if (!selection)
    return {
      ...result,
      providers: [
        ...new Set(
          result.matches.map((m) =>
            m.id.includes("/") ? m.id.split("/")[0] : "original",
          ),
        ),
      ],
      total: result.matches.length,
    };
  const selected = result.matches.find((m) => m.id === selection);
  if (!selected) throw Error("Select an ID returned for this host and request");
  const meta = cf("get", selection, "--metadata");
  const plan = cf(
    "add",
    selection,
    ...target,
    "--framework",
    selected.framework,
    "--dry-run",
  );
  const external = selection.includes("/");
  return {
    id: selection,
    version: meta.version,
    revision: meta.revision ?? meta.version,
    repository: meta.repository ?? plan.repository ?? null,
    sourceLocator: meta.locator ?? plan.locator ?? null,
    sourceMode: plan.sourceMode ?? (external ? "legacy-bundled" : "original"),
    sourceVerified: plan.sourceVerified === true,
    catalogStatus: meta.status ?? null,
    docs: meta.docs ?? meta.guide,
    dependencies: plan.required ?? plan.dependencies,
    install: plan.install ?? [],
    conflicts:
      plan.conflicts ??
      (plan.changes ?? []).filter((c) => c.status === "modified").map((c) => c.file),
    files: (plan.changes ?? []).length,
    setup: plan.setup,
  };
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    console.log(JSON.stringify(handoff(...process.argv.slice(2))));
  } catch (e) {
    console.error(JSON.stringify({ error: e.message }));
    process.exitCode = 2;
  }
}
