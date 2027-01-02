// Runs the trim command exactly as references/operations.md documents it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const noFfmpeg = spawnSync("ffmpeg", ["-version"]).status !== 0 && "ffmpeg not installed";
const here = (path) => fileURLToPath(new URL(path, import.meta.url));

const section = readFileSync(here("../references/operations.md"), "utf8").split("## Cut / trim")[1];
const command = section.split("\n").find((line) => line.startsWith("ffmpeg "));

const documentedTrim = (input, output, from, to) => {
  const argv = command
    .split("#")[0]
    .trim()
    .split(/\s+/)
    .slice(1)
    .map((a) => ({ "in.mp4": input, "out.mp4": output, "00:00:12": from, "00:00:20": to })[a] ?? a);
  return spawnSync("ffmpeg", ["-y", "-loglevel", "error", ...argv], { encoding: "utf8" });
};

// 12 s at 25 fps with one keyframe, at the very start.
function clip(dir) {
  const path = join(dir, "in.mp4");
  execFileSync("ffmpeg", [
    "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=320x240:r=25:d=12",
    "-f", "lavfi", "-i", "sine=d=12", "-c:v", "libx264", "-g", "1000", "-keyint_min", "1000",
    "-sc_threshold", "0", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", path,
  ]);
  return path;
}

const video = (file) => {
  const out = execFileSync("ffprobe", [
    "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
    "stream=nb_read_frames,start_time,duration", "-of", "json", file,
  ]);
  return JSON.parse(out).streams[0];
};

// PSNR of a clip's first frame against source frame n: highest for the true one.
const psnr = (source, cut, n) => {
  const filter = `[0:v]select=eq(n\\,${n}),setpts=0[a];[1:v]trim=end_frame=1,setpts=0[b];[a][b]psnr`;
  const r = spawnSync("ffmpeg", ["-i", source, "-i", cut, "-lavfi", filter, "-f", "null", "-"], {
    encoding: "utf8",
  });
  return Number(r.stderr.match(/average:([\d.]+|inf)/)[1].replace("inf", "1000"));
};

function assertThreeSecondCut(source, cut) {
  const v = video(cut);
  assert.ok(Math.abs(Number(v.nb_read_frames) - 75) <= 1, `frames: ${v.nb_read_frames}`);
  assert.ok(Math.abs(Number(v.start_time)) <= 0.04, `start: ${v.start_time}`);
  assert.ok(Math.abs(Number(v.duration) - 3) <= 0.04, `duration: ${v.duration}`);
  assert.ok(psnr(source, cut, 75) > psnr(source, cut, 73), "starts at 3.0 s, not earlier");
  assert.ok(psnr(source, cut, 75) > psnr(source, cut, 77), "starts at 3.0 s, not later");
}

test("documented trim: a 3 s cut keeps 75 frames from 3.0 s", { skip: noFfmpeg }, () => {
  const dir = mkdtempSync(join(tmpdir(), "mu-trim-"));
  try {
    const input = clip(dir);
    const out = join(dir, "out.mp4");
    const r = documentedTrim(input, out, "3", "6");
    assert.equal(r.status, 0, r.stderr);
    assertThreeSecondCut(input, out);
    const empty = documentedTrim(input, join(dir, "empty.mp4"), "20", "23");
    assert.notEqual(empty.status, 0, "an empty result must fail");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("transcript-cut makes the same frame-accurate cut", { skip: noFfmpeg }, () => {
  const dir = mkdtempSync(join(tmpdir(), "mu-trim-"));
  try {
    const input = clip(dir);
    const out = join(dir, "out.mp4");
    const words = join(dir, "words.json");
    writeFileSync(words, JSON.stringify([{ text: "a", start: 0, end: 12 }]));
    const args = ["--input", input, "--transcript", words, "--keep", "3-6", "--out", out];
    execFileSync(process.execPath, [here("./transcript-cut.mjs"), ...args]);
    assertThreeSecondCut(input, out);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
