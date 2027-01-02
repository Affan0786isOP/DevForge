// Modified by DevForge from heygen-com/hyperframes.
import { execFileSync } from "node:child_process";
import "./windows-exe-search.mjs";
import { removeScratchDir } from "./freeze.mjs";
import { copyFileSync, existsSync, mkdtempSync, readdirSync, statSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { join } from "node:path";

// Image generation via the OpenAI Codex CLI's built-in image tool (gpt-image-2)
// on the user's ChatGPT subscription: the codex CLI owns auth, media-use holds
// no key (CLI-only). The image UPSELL behind local mflux; skipped by --local-only.
//
// Retrieval mirrors illo-skill rather than trusting the model to save a file:
// `--enable image_generation` makes the built-in tool drop the rendered artifact
// into $CODEX_HOME/generated_images/<thread id>/. We take only this run's thread,
// named by `codex exec --json`, never "the newest file". The save-to-path
// instruction is only a best-effort
// verify-first.
//
// The flag was called `imagegenext` until Codex CLI ~0.145, which renamed it to
// `image_generation` and dropped the old row from `codex features list`. Both
// the gate below and the --enable arg track the new name, with a fallback to
// the old one so older CLIs keep working.

const TIMEOUT_MS = 600000; // codex exec round-trips the sub; first-run tool spin-up is slow

function codexGeneratedDir() {
  // Codex relocates CODEX_HOME on some hosts, so resolve it at run time.
  return join(process.env.CODEX_HOME || join(homedir(), ".codex"), "generated_images");
}

// The image this run made, found by identity and never by time: `codex exec
// --json` reports its thread id, and Codex saves that thread's images under
// generated_images/<thread id>/. Another session's output is in another folder.
export function threadImage(jsonl) {
  let id;
  for (const line of String(jsonl).split("\n")) {
    try {
      const event = JSON.parse(line);
      if (event.type === "thread.started") id = event.thread_id;
    } catch {
      /* not an event line */
    }
  }
  if (!/^[\w-]+$/.test(id ?? "")) return null;
  const dir = join(codexGeneratedDir(), id);
  if (!existsSync(dir)) return null;
  const images = readdirSync(dir)
    .map((name) => join(dir, name))
    .filter((path) => statSync(path).isFile() && statSync(path).size > 0)
    .sort((a, b) => statSync(b).mtimeMs - statSync(a).mtimeMs);
  return images[0] ?? null;
}

// Short `codex` subcommand → combined stdout+stderr, or null if it can't run.
function codexRun(args) {
  try {
    return execFileSync("codex", args, {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
      timeout: 10000,
    });
  } catch (err) {
    return `${err.stdout?.toString() ?? ""}${err.stderr?.toString() ?? ""}` || null;
  }
}

// Name of the feature flag this CLI uses for the extended image tool, or null if
// it exposes neither. Newer CLIs list only `image_generation`; older ones list
// `imagegenext` alongside it and reject the new name on --enable.
export function imageGenFlag(feats) {
  if (/\bimagegenext\b/.test(feats)) return "imagegenext";
  if (/\bimage_generation\b/.test(feats)) return "image_generation";
  return null;
}

// Fail-fast host check (mirrors illo): don't burn a minutes-long exec when Codex
// isn't usable. Returns { flag } when ready, else { reason }. The flag ships
// default-disabled, so we check the ROW is present (the capability signal) — the
// exec enables it per-render with --enable.
function codexUnavailableReason() {
  try {
    const which = process.platform === "win32" ? "where" : "which";
    execFileSync(which, ["codex"], { stdio: ["ignore", "ignore", "ignore"], timeout: 5000 });
  } catch {
    // A shell alias (e.g. `codex → /Applications/Codex.app/...`) is NOT enough:
    // aliases live only in the interactive shell, so a spawned subprocess's PATH
    // lookup can't see them. Symlink the real binary onto PATH.
    return {
      reason:
        'codex CLI not reachable on PATH (a shell alias won\'t work — spawned processes can\'t see aliases; symlink the real binary onto PATH, e.g. ln -s "$(readlink -f "$(command -v codex)")" ~/.local/bin/codex)',
    };
  }
  // Auth marker: presence of the credentials file, NOT `codex login status`.
  // That command prints "Logged in using ChatGPT" only to a human stream
  // (stderr / TTY) and exits 0, so its piped stdout — how media-use spawns it —
  // is empty, and the gate falsely reported "not logged in", blocking codex
  // image gen in every headless / CI / agent run even when fully authed.
  // auth.json is the durable, TTY-independent signal; token validity is proven
  // by the exec itself, which fails cleanly if the login is stale.
  const authPath = join(process.env.CODEX_HOME || join(homedir(), ".codex"), "auth.json");
  if (!existsSync(authPath)) return { reason: "codex not logged in (run: codex login)" };
  const feats = codexRun(["features", "list"]);
  if (feats == null) return { reason: "could not read `codex features list`" };
  const flag = imageGenFlag(feats);
  if (!flag) return { reason: "codex image generation feature unavailable (upgrade Codex CLI)" };
  return { flag };
}

export async function codexImageGenerate(intent) {
  const { reason, flag } = codexUnavailableReason();
  if (reason) {
    console.error(`media-use: codex image upsell unavailable: ${reason}`);
    return null;
  }
  // Private to this run: concurrent runs cannot see or overwrite each other.
  const workDir = mkdtempSync(join(tmpdir(), "media-use-codex-"));
  let result;
  try {
    result = generateInDirectory(intent, flag, workDir);
    return result;
  } finally {
    // On success the resolver owns cleanup until the image is frozen.
    if (!result) removeScratchDir(workDir);
  }
}

function generateInDirectory(intent, flag, workDir) {
  const outPath = join(workDir, "image.png");
  const prompt =
    `${intent}\n\n` +
    `Use your built-in image generation tool to render this, then save the image ` +
    `to ${outPath} (overwrite if it exists). Do not ask for confirmation. ` +
    `If you have no built-in image tool, do nothing (no PIL/matplotlib/SVG substitute).`;
  let events;
  try {
    events = execFileSync(
      "codex",
      [
        "exec",
        "--json",
        "--cd",
        workDir,
        "-s",
        "workspace-write",
        "--skip-git-repo-check",
        "--enable",
        flag,
        "-",
      ],
      {
        input: prompt,
        encoding: "utf8",
        timeout: TIMEOUT_MS,
        maxBuffer: 64 * 1024 * 1024,
        stdio: ["pipe", "pipe", "pipe"],
      },
    );
  } catch (err) {
    console.error(
      `media-use: \`codex exec\` image generation failed: ${err.stderr?.toString().trim().slice(-200) || err.message}`,
    );
    return null;
  }
  // Verify-first (save-to-path may have worked), else fetch this thread's artifact.
  const produced =
    existsSync(outPath) && statSync(outPath).size > 0 ? outPath : threadImage(events);
  if (!produced) return null;
  if (produced !== outPath) {
    try {
      copyFileSync(produced, outPath);
    } catch {
      return null;
    }
  }
  return {
    localPath: outPath,
    cleanupDir: workDir,
    ext: ".png",
    source: "generated",
    metadata: { description: intent, provider: "codex.image_gen", provenance: { prompt: intent } },
  };
}
