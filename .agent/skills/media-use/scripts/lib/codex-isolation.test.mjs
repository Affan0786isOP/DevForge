import { test, mock } from "node:test";
import assert from "node:assert/strict";
import childProcess from "node:child_process";
import { syncBuiltinESMExports } from "node:module";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { removeScratchDir } from "./freeze.mjs";
import { tmpdir } from "node:os";
import { join } from "node:path";

test("two runs at once: the one with no output takes nothing from the other", async () => {
  const home = mkdtempSync(join(tmpdir(), "mu-codex-"));
  const saved = { CODEX_HOME: process.env.CODEX_HOME, PATH: process.env.PATH };
  // A fake codex. PATH is emptied so a real (paid) one cannot be started.
  process.env.CODEX_HOME = home;
  process.env.PATH = "";
  writeFileSync(join(home, "auth.json"), "{}");
  let scratch;
  mock.method(childProcess, "execFileSync", (cmd, args, opts) => {
    if (cmd !== "codex") return "";
    if (args[0] === "features") return "image_generation  stable  false";
    scratch = args[args.indexOf("--cd") + 1];
    const id = opts.input.startsWith("ok") ? "thread-ok" : "thread-missing";
    if (id === "thread-ok") {
      // Only the thread folder, as the image tool does.
      mkdirSync(join(home, "generated_images", id), { recursive: true });
      writeFileSync(join(home, "generated_images", id, "call.png"), "image of ok");
    } else {
      // Another session's output landing meanwhile: newest file, old flat layout.
      mkdirSync(join(home, "generated_images"), { recursive: true });
      writeFileSync(join(home, "generated_images", "newest.png"), "someone else's image");
    }
    return `{"type":"thread.started","thread_id":"${id}"}\n{"type":"turn.completed"}\n`;
  });
  syncBuiltinESMExports();
  try {
    const { codexImageGenerate } = await import("./codex-provider.mjs");
    const missing = await codexImageGenerate("missing");
    assert.equal(missing, null, "took another session's image");
    assert.ok(scratch && !existsSync(scratch));
    const ok = await codexImageGenerate("ok");
    assert.equal(readFileSync(ok.localPath, "utf8"), "image of ok");
    assert.equal(ok.cleanupDir, scratch);
    removeScratchDir(ok.cleanupDir);
    assert.ok(!existsSync(scratch));
  } finally {
    mock.restoreAll();
    syncBuiltinESMExports();
    for (const [k, v] of Object.entries(saved)) {
      if (v === undefined) delete process.env[k];
      else process.env[k] = v;
    }
    rmSync(home, { recursive: true, force: true });
  }
});
