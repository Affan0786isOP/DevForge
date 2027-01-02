// audio_meta.json is project data. A path in it may only name a regular file
// inside the project: not a network share, a device, or a file elsewhere.

import { realpathSync, statSync } from "node:fs";
import { isAbsolute, relative, resolve, sep } from "node:path";

const inside = (root, path) => {
  const rel = relative(root, path);
  return rel !== "" && rel !== ".." && !rel.startsWith(`..${sep}`) && !isAbsolute(rel);
};

/** The absolute path, or "" when it must not be read. A missing file is allowed. */
export function projectPath(projectDir, path) {
  if (typeof path !== "string" || !path) return "";
  const full = resolve(projectDir, path);
  // Checked on the text first, so a network path is never even opened.
  if (!inside(resolve(projectDir), full)) return "";
  try {
    // Then where links really lead.
    if (!inside(realpathSync(projectDir), realpathSync(full))) return "";
    if (!statSync(full).isFile()) return "";
  } catch (error) {
    if (error.code !== "ENOENT" && error.code !== "ENOTDIR") return "";
  }
  return full;
}
