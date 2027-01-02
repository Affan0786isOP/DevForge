// Modified by DevForge from heygen-com/hyperframes.
import { spawnSync } from "node:child_process";
import {
  mkdirSync,
  mkdtempSync,
  readdirSync,
  rmSync,
  truncateSync,
  writeFileSync,
} from "node:fs";
import { fileURLToPath } from "node:url";
import { tmpdir } from "node:os";
import { join } from "node:path";
// Modified by DevForge from heygen-com/hyperframes.
import { normalize } from "node:path";
import { test } from "node:test";
import assert from "node:assert/strict";
import { localTtsGenerate } from "./tts-local-provider.mjs";

// Regression: on Windows, a bare "npx" is npx.cmd, which execFileSync cannot
// exec — the Kokoro delegation failed with `spawnSync npx ENOENT` instead of
// synthesizing (or cleanly falling through to the next provider). The spawn
// must route through node + npx-cli.js on win32, same as the audio engine's
// TTS spawns (see ../../audio/scripts/lib/tts.spawn.test.mjs).

const envWithNpxCli = {
  npm_execpath: "C:/Program Files/nodejs/node_modules/npm/bin/npm-cli.js",
  npm_node_execpath: "C:/Program Files/nodejs/node.exe",
};
const npxCliPath = normalize("C:/Program Files/nodejs/node_modules/npm/bin/npx-cli.js");
const pathExists = (path) => path === npxCliPath;

test("win32: routes the hyperframes tts call through node + npx-cli, never bare npx", async () => {
  const captured = [];
  const fakeExec = (cmd, args, opts) => {
    captured.push({ cmd, args, opts });
    // Synthesize nothing — the provider then returns null via the
    // missing-output check, which is fine: we only assert the spawn shape.
  };

  await localTtsGenerate(
    "hello there",
    { voice: "am_michael" },
    "win32",
    fakeExec,
    envWithNpxCli,
    pathExists,
  );

  assert.equal(captured.length, 1);
  assert.equal(captured[0].cmd, envWithNpxCli.npm_node_execpath);
  assert.equal(captured[0].args[0], npxCliPath);
  assert.deepEqual(captured[0].args.slice(1, 5), [
    "--no-install",
    "hyperframes",
    "tts",
    "hello there",
  ]);
  assert.ok(captured[0].args.includes("--voice"));
  // execFileSync options survive the rerouting (pipes are what let the caller
  // read the "kokoro-onnx not installed" hint back out).
  assert.deepEqual(captured[0].opts.stdio, ["ignore", "pipe", "pipe"]);
});

test("win32 without a resolvable npx-cli: falls through to the next provider (null), no spawn", async () => {
  const captured = [];
  const fakeExec = (...call) => captured.push(call);

  const result = await localTtsGenerate(
    "hello",
    {},
    "win32",
    fakeExec,
    {}, // no npm_execpath, and pathExists finds nothing
    () => false,
  );

  assert.equal(result, null);
  assert.equal(captured.length, 0);
});

test("non-win32: spawns plain npx unchanged", async () => {
  const captured = [];
  const fakeExec = (cmd, args) => captured.push({ cmd, args });

  await localTtsGenerate("hola", { lang: "es" }, "darwin", fakeExec, {}, () => false);

  assert.equal(captured.length, 1);
  assert.equal(captured[0].cmd, "npx");
  assert.deepEqual(captured[0].args.slice(0, 4), ["--no-install", "hyperframes", "tts", "hola"]);
  assert.ok(captured[0].args.includes("--lang"));
});

// A sterile project, PATH and model cache.
function sterileProject({ installed, cached, cli = "" }) {
  const root = mkdtempSync(join(tmpdir(), "mu-offline-"));
  const pkg = join(root, "node_modules", "hyperframes");
  if (installed) {
    mkdirSync(join(pkg, "bin"), { recursive: true });
    writeFileSync(join(pkg, "package.json"), '{"bin":{"hyperframes":"bin/cli.mjs"}}');
    writeFileSync(join(pkg, "bin", "cli.mjs"), cli);
  }
  const env = { PATH: "", HYPERFRAMES_CACHE_DIR: join(root, "cache") };
  if (cached) {
    for (const [dir, name, bytes] of [
      ["models", "kokoro-v1.0.onnx", 325532387],
      ["voices", "voices-v1.0.bin", 28214398],
    ]) {
      mkdirSync(join(root, "cache", "tts", dir), { recursive: true });
      const file = join(root, "cache", "tts", dir, name);
      writeFileSync(file, "");
      truncateSync(file, bytes); // sparse where the filesystem supports it
    }
  }
  return { root, pkg, env };
}

// The fake runner records every spawn.
function localOnlyRun(state) {
  const { root, pkg, env } = sterileProject(state);
  const calls = [];
  const run = localTtsGenerate(
    "hello",
    { localOnly: true, projectDir: root },
    process.platform,
    (cmd, args, opts) => calls.push({ cmd, args, opts }),
    env,
  );
  return run.then((result) => {
    rmSync(root, { recursive: true, force: true });
    return { result, calls, cli: join(pkg, "bin", "cli.mjs") };
  });
}

test("local-only without an installed CLI or cached model spawns nothing", async (t) => {
  t.mock.method(console, "error", () => {});
  for (const state of [
    { installed: false, cached: true },
    { installed: true, cached: false },
  ]) {
    const { result, calls } = await localOnlyRun(state);
    assert.equal(result, null);
    assert.deepEqual(calls, []);
  }
});

test("local-only runs the installed CLI with node, without npx", async () => {
  const { calls, cli } = await localOnlyRun({ installed: true, cached: true });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].cmd, process.execPath);
  assert.deepEqual(calls[0].args.slice(0, 3), [cli, "tts", "hello"]);
  assert.equal(calls[0].opts.env.HYPERFRAMES_NO_UPDATE_CHECK, "1");
});

// The CLI writes the wav; `fail` makes it leave a partial file and exit non-zero.
const fakeCli = (fail) =>
  `import { writeFileSync } from "node:fs";
writeFileSync(process.argv[process.argv.indexOf("--output") + 1], "RIFFdata");
process.exit(${fail ? 1 : 0});`;

for (const fail of [false, true]) {
  test(`resolve leaves no scratch files after ${fail ? "a failed" : "a successful"} local voice run`, () => {
    const { root, env } = sterileProject({ installed: true, cached: true, cli: fakeCli(fail) });
    const scratch = join(root, "scratch");
    mkdirSync(scratch);
    const run = spawnSync(
      process.execPath,
      [
        fileURLToPath(new URL("../resolve.mjs", import.meta.url)),
        ...["--type", "voice", "--intent", "hello", "--project", root, "--local-only", "--json"],
      ],
      {
        encoding: "utf8",
        env: {
          ...env,
          SystemRoot: process.env.SystemRoot,
          HOME: join(root, "home"),
          USERPROFILE: join(root, "home"),
          TMPDIR: scratch,
          TMP: scratch,
          TEMP: scratch,
          DO_NOT_TRACK: "1",
        },
      },
    );
    try {
      assert.equal(run.status, fail ? 1 : 0, run.stdout + run.stderr);
      if (!fail) assert.equal(readdirSync(join(root, ".media", "audio", "voice")).length, 1);
      assert.deepEqual(readdirSync(scratch), []);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });
}
