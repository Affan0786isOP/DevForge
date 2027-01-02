import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { assertLiteralMediaPath, literalInputArgs } from "./literal-media-input.mjs";
import { probe } from "./probe.mjs";

const noFfmpeg = spawnSync("ffmpeg", ["-version"]).status !== 0 && "ffmpeg not installed";

test("refuses paths ffmpeg reads as a pattern; keeps ordinary names", () => {
  for (const bad of ["a%d.png", "a%03d.png", "x/%%.jpg", "f%*.png"]) {
    assert.throws(() => assertLiteralMediaPath(bad), /refused media path/, bad);
  }
  for (const ok of ["C:\\a\\clip.mp4", "50% off.mp4", "/tmp/a.png"]) {
    assert.doesNotThrow(() => assertLiteralMediaPath(ok), ok);
  }
});

test("ordinary media still opens; a playlist dressed as media does not", { skip: noFfmpeg }, () => {
  const dir = mkdtempSync(join(tmpdir(), "mu-input-"));
  try {
    const make = (name, ...args) => {
      const out = join(dir, name);
      execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-f", "lavfi", ...args, out]);
      return out;
    };
    const video = ["-i", "testsrc=s=64x64:d=1:r=5", "-t", "1"];
    const audio = ["-i", "sine=d=1"];
    const files = [
      ...["a.mp4", "a.mov", "a.webm", "a.mkv", "a.gif", "a.ts"].map((n) => make(n, ...video)),
      ...["a.png", "a.jpg", "a.webp", "a.ico", "a.ppm"].map((n) => make(n, ...video, "-frames:v", "1")),
      ...["a.wav", "a.mp3", "a.m4a", "a.flac", "a.ogg", "a.au"].map((n) => make(n, ...audio)),
    ];
    const ffprobe = (file) =>
      spawnSync("ffprobe", ["-v", "error", "-show_format", ...literalInputArgs(file), "--", file]);
    for (const file of files) assert.equal(ffprobe(file).status, 0, file);

    make("segment.ts", ...video);
    const playlist = join(dir, "disguised.mp4");
    writeFileSync(playlist, "#EXTM3U\n#EXT-X-TARGETDURATION:1\n#EXTINF:1,\nsegment.ts\n#EXT-X-ENDLIST\n");
    assert.notEqual(ffprobe(playlist).status, 0);
    assert.equal(probe(playlist).duration, null);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
