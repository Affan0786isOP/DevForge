// Find an already-installed HyperFrames CLI without npx, for --local-only: npx
// asks the registry about a package it does not have, which is a network call.

import { existsSync, readFileSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { delimiter, dirname, isAbsolute, join, resolve } from "node:path";

/** Path of the CLI script (run it with `node`), or null. */
export function installedHyperframes(from, env = process.env) {
  const packages = [];
  for (let dir = resolve(from); ; dir = dirname(dir)) {
    packages.push(join(dir, "node_modules", "hyperframes"));
    if (dirname(dir) === dir) break;
  }
  // Global installs sit beside the npm bin folder on PATH (Windows), or in
  // ../lib (POSIX).
  for (const dir of (env.PATH || env.Path || "").split(delimiter).filter(isAbsolute)) {
    packages.push(join(dir, "node_modules", "hyperframes"));
    packages.push(join(dir, "..", "lib", "node_modules", "hyperframes"));
  }
  for (const pkg of packages) {
    try {
      const { bin } = JSON.parse(readFileSync(join(pkg, "package.json"), "utf8"));
      const script = join(pkg, typeof bin === "string" ? bin : bin.hyperframes);
      if (existsSync(script)) return script;
    } catch {
      /* not installed here */
    }
  }
  return null;
}

// `hyperframes tts` downloads these on first use. Sizes are the pins in
// hyperframes 0.10.63; a different size makes the CLI download again.
const KOKORO_FILES = [
  ["models", "kokoro-v1.0.onnx", 325532387],
  ["voices", "voices-v1.0.bin", 28214398],
];

export function kokoroModelCached(env = process.env) {
  const root = env.HYPERFRAMES_CACHE_DIR || join(homedir(), ".cache", "hyperframes");
  return KOKORO_FILES.every(([dir, name, bytes]) => {
    const file = join(root, "tts", dir, name);
    return existsSync(file) && statSync(file).size === bytes;
  });
}
