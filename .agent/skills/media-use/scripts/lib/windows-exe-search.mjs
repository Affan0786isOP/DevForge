// Windows looks in the current folder before PATH, so a project holding a
// planted ffmpeg.exe would get it run. Import this (side effect only) in every
// module that starts a program. Child processes inherit both settings.
// POSIX never searches the current folder, so nothing changes there.

import { win32 } from "node:path";

export function protectProgramSearch(env = process.env, platform = process.platform) {
  if (platform !== "win32") return;
  env.NoDefaultCurrentDirectoryInExePath = "1";
  // A relative PATH entry (".", "bin") points back into the project folder.
  for (const key of Object.keys(env).filter((k) => k.toUpperCase() === "PATH")) {
    env[key] = env[key]
      .split(";")
      .filter((dir) => win32.isAbsolute(dir.replaceAll('"', "")))
      .join(";");
  }
}

protectProgramSearch();
