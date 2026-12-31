#!/usr/bin/env bash
# Check-only by default. No automatic downloads, no global install.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
case "${1:---check}" in
  --help) printf '%s\n' 'setup.sh [--check|--install|--install-browser]' 'Requires Node 24+ or Bun, system ffmpeg and ffprobe. --install uses Bun frozen lock (Bun 1.5.0 verified); --install-browser separately downloads Chromium.'; exit 0 ;;
  --check) ;;
  --install) command -v bun >/dev/null || { echo 'Bun required for locked install' >&2; exit 1; }; bun install --frozen-lockfile --ignore-scripts ;;
  --install-browser) test -f node_modules/playwright/cli.js || { echo 'Install locked dependencies first' >&2; exit 1; }; node node_modules/playwright/cli.js install chromium; exit 0 ;;
  *) echo 'Unknown setup option' >&2; exit 1;;
esac
if command -v node >/dev/null && node -e 'process.exit(+process.versions.node.split(".")[0] >= 24 ? 0 : 1)'; then runtime=node
elif command -v bun >/dev/null; then runtime=bun
else echo 'Node 24+ or Bun required' >&2; exit 1; fi
"$runtime" -e 'const fs=require("node:fs"), path=require("node:path");for(const d of ["playwright","pixelmatch","pngjs"]) {try{const entry=require.resolve(d);let p=path.dirname(entry);while(!fs.existsSync(path.join(p,"package.json"))&&p!==path.dirname(p))p=path.dirname(p);const m=JSON.parse(fs.readFileSync(path.join(p,"package.json"),"utf8"));console.log(d,m.version,entry)}catch{console.log(d,"missing");process.exitCode=1}}'
command -v ffmpeg >/dev/null || { echo 'ffmpeg missing (required for media tools)' >&2; exit 1; }
command -v ffprobe >/dev/null || { echo 'ffprobe missing (required for media tools)' >&2; exit 1; }
echo 'Dependency check complete; browser launch is verified on first capture, not by this check.'
