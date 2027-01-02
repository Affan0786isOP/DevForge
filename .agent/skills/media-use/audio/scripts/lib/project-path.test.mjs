import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { projectPath } from "./project-path.mjs";

test("only regular files inside the project are readable", () => {
  const project = mkdtempSync(join(tmpdir(), "mu-path-"));
  try {
    mkdirSync(join(project, "assets"));
    writeFileSync(join(project, "assets", "a.log"), "x");
    assert.equal(projectPath(project, "assets/a.log"), join(project, "assets", "a.log"));
    assert.equal(projectPath(project, "assets/later.wav"), join(project, "assets", "later.wav"));
    for (const bad of ["../x", join(tmpdir(), "x"), "\\\\host\\share\\x", "\\\\.\\pipe\\x", "assets", "."]) {
      // A backslash is an ordinary filename character outside Windows.
      if (process.platform !== "win32" && bad.startsWith("\\")) continue;
      assert.equal(projectPath(project, bad), "", bad);
    }
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test("wait-bgm does not print a log outside the project", () => {
  const root = mkdtempSync(join(tmpdir(), "mu-wait-"));
  try {
    const project = join(root, "project");
    mkdirSync(project);
    writeFileSync(join(root, "private.log"), "Traceback: PRIVATE-CONTENT");
    writeFileSync(
      join(project, "audio_meta.json"),
      JSON.stringify({
        bgm_pending: true,
        bgm: { path: "bgm.wav" },
        bgm_log: join(root, "private.log"),
      }),
    );
    const script = fileURLToPath(new URL("../wait-bgm.mjs", import.meta.url));
    const r = spawnSync(
      process.execPath,
      [script, "--audio-meta", join(project, "audio_meta.json"), "--hyperframes", project,
        "--timeout-ms", "0"],
      { encoding: "utf8" },
    );
    const status = readFileSync(join(project, "bgm_status.json"), "utf8");
    assert.match(status, /"status"/);
    assert.doesNotMatch(r.stdout + r.stderr + status, /PRIVATE-CONTENT|private\.log/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
