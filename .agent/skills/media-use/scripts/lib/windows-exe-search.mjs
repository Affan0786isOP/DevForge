// A project folder must not supply the programs or Python modules we run.
// Import this (side effect only) in every module that starts a program. Child
// processes inherit the settings.
//
// Windows looks in the current folder before PATH, so a planted ffmpeg.exe would
// run. `python -c` and `-m` import from the current folder on every platform, so
// a planted torch.py would run. PYTHONSAFEPATH stops that on Python 3.11+; older
// Python ignores it (pythonInvocation covers our own -c calls there).

import { posix, win32 } from "node:path";

export function protectProgramSearch(env = process.env, platform = process.platform) {
  env.PYTHONSAFEPATH = "1";
  // "." or an empty entry (a trailing separator) is the current folder again.
  const windows = platform === "win32";
  if (env.PYTHONPATH !== undefined) {
    env.PYTHONPATH = env.PYTHONPATH.split(windows ? ";" : ":")
      .filter((dir) => (windows ? win32 : posix).isAbsolute(dir))
      .join(windows ? ";" : ":");
  }
  if (!windows) return;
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
