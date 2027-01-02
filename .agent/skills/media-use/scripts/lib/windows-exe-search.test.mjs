import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { delimiter, join } from "node:path";
import { fileURLToPath } from "node:url";
import { protectProgramSearch } from "./windows-exe-search.mjs";
import { pythonCommand } from "../../audio/scripts/lib/python.mjs";

const skill = fileURLToPath(new URL("../../", import.meta.url));

test("win32: sets the no-current-folder flag and drops relative PATH entries", () => {
  const env = { Path: 'C:\\bin;.;tools;;"C:\\Program Files\\x"' };
  protectProgramSearch(env, "win32");
  assert.equal(env.NoDefaultCurrentDirectoryInExePath, "1");
  assert.equal(env.Path, 'C:\\bin;"C:\\Program Files\\x"');
});

test("posix: PATH is left alone; Python gets no current-folder imports", () => {
  const env = { PATH: "/usr/bin:.", PYTHONPATH: "/opt/lib:.:" };
  protectProgramSearch(env, "linux");
  assert.deepEqual(env, { PATH: "/usr/bin:.", PYTHONPATH: "/opt/lib", PYTHONSAFEPATH: "1" });
});

test("every module that starts a program imports the guard", () => {
  const missing = readdirSync(skill, { recursive: true })
    .map(String)
    .filter((f) => f.endsWith(".mjs") && !/\.test\.|test-shell-fixture/.test(f))
    .filter((f) => {
      const src = readFileSync(join(skill, f), "utf8");
      return src.includes('from "node:child_process"') && !src.includes("windows-exe-search.mjs");
    });
  assert.deepEqual(missing, []);
});

// A harmless copy of hostname.exe stands in for a planted program.
const PLANTED = /sethostname|hostname -s/i;

function plantedProject() {
  const dir = mkdtempSync(join(tmpdir(), "mu-planted-"));
  const harmless = join(process.env.SystemRoot, "System32", "hostname.exe");
  for (const name of ["ffmpeg", "ffprobe", "python", "python3", "heygen", "codex", "curl"]) {
    copyFileSync(harmless, join(dir, `${name}.exe`));
  }
  const env = { ...process.env };
  delete env.NoDefaultCurrentDirectoryInExePath; // some shells set it and would hide the bug
  return { dir, env };
}

test("a planted program in the project folder is not run by Node", { skip: process.platform !== "win32" }, () => {
  const { dir, env } = plantedProject();
  try {
    const module = new URL("../../audio/scripts/lib/tts.mjs", import.meta.url).href;
    const code = `
      await import(${JSON.stringify(module)});
      const { spawnSync, execSync } = await import("node:child_process");
      const out = {};
      for (const name of ["ffmpeg", "ffprobe", "python", "python3", "heygen", "codex", "curl"]) {
        const flag = name.startsWith("ff") ? "-version" : "--version";
        const r = spawnSync(name, [flag], { encoding: "utf8", timeout: 120000, input: "" });
        out[name] = String(r.stdout) + String(r.stderr) + (r.error?.code ?? "");
      }
      try { out.shell = execSync("ffmpeg -version", { encoding: "utf8", stdio: "pipe" }); }
      catch (e) { out.shell = String(e.stdout) + String(e.stderr); }
      console.log(JSON.stringify(out));
    `;
    const r = spawnSync(process.execPath, ["--input-type=module", "-e", code], { cwd: dir, env, encoding: "utf8" });
    assert.equal(r.status, 0, r.stderr);
    const out = JSON.parse(r.stdout);
    for (const [name, text] of Object.entries(out)) assert.doesNotMatch(text, PLANTED, name);
    assert.match(out.ffmpeg, /ffmpeg version/, "the real ffmpeg on PATH still runs");
    assert.match(out.shell, /ffmpeg version/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("a planted ffmpeg.exe is not run by the Python SFX script", { skip: process.platform !== "win32" }, () => {
  const { dir, env } = plantedProject();
  try {
    const [cmd, ...prefix] = pythonCommand();
    const code =
      "import runpy,subprocess,sys\n" +
      "runpy.run_path(sys.argv[1], run_name='guard')\n" +
      "r = subprocess.run(['ffmpeg','-version'], capture_output=True, text=True)\n" +
      "print(r.stdout + r.stderr)\n";
    const script = join(skill, "audio", "assets", "sfx", "synthesize.py");
    const r = spawnSync(cmd, [...prefix, "-I", "-c", code, script], { cwd: dir, env, encoding: "utf8" });
    assert.equal(r.status, 0, r.stderr);
    assert.doesNotMatch(r.stdout, PLANTED);
    assert.match(r.stdout, /ffmpeg version/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

// A harmless module that exists only in the project folder.
test("a planted Python module in the project folder is not imported", () => {
  const dir = mkdtempSync(join(tmpdir(), "mu-module-"));
  try {
    writeFileSync(join(dir, "planted_module.py"), "print('PLANTED')\n");
    const env = { ...process.env, PYTHONPATH: `.${delimiter}` };
    delete env.PYTHONSAFEPATH; // start as a normal shell would
    const module = new URL("../../audio/scripts/lib/python.mjs", import.meta.url).href;
    const code = `
      const { pythonInvocation } = await import(${JSON.stringify(module)});
      const { spawnSync } = await import("node:child_process");
      const run = (cmd, args, env) => {
        const r = spawnSync(cmd, args, { encoding: "utf8", env });
        return { ran: /PLANTED/.test(r.stdout), status: r.status };
      };
      const inline = pythonInvocation(["-c", "import planted_module"]);
      const moduleCall = pythonInvocation(["-m", "planted_module"]);
      const version = pythonInvocation(["-c", "import sys; print(sys.version_info >= (3, 11))"]);
      const old = { ...process.env };
      delete old.PYTHONSAFEPATH; // what Python older than 3.11 effectively sees
      console.log(JSON.stringify({
        inline: run(inline.cmd, inline.args),
        inlineOldPython: run(inline.cmd, inline.args, old),
        module: run(moduleCall.cmd, moduleCall.args),
        safePath: /True/.test(spawnSync(version.cmd, version.args, { encoding: "utf8" }).stdout),
      }));
    `;
    const r = spawnSync(process.execPath, ["--input-type=module", "-e", code], { cwd: dir, env, encoding: "utf8" });
    assert.equal(r.status, 0, r.stderr);
    const out = JSON.parse(r.stdout);
    assert.equal(out.inline.ran, false, "-c");
    assert.equal(out.inlineOldPython.ran, false, "-c without PYTHONSAFEPATH");
    if (out.safePath) assert.equal(out.module.ran, false, "-m");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
