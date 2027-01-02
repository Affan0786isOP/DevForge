import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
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

test("posix: environment is left alone", () => {
  const env = { PATH: "/usr/bin:." };
  protectProgramSearch(env, "linux");
  assert.deepEqual(env, { PATH: "/usr/bin:." });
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
