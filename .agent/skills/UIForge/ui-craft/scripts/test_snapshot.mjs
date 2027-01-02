// Regression checks for snapshot.mjs. Needs Playwright with Chromium; skipped when absent.
import { execFile } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const script = fileURLToPath(new URL("snapshot.mjs", import.meta.url));
// The same two package names snapshot.mjs accepts, resolved from the working directory.
const playwright = ["playwright", "playwright-core"].some((name) => {
  try {
    createRequire(join(process.cwd(), "package.json")).resolve(name);
    return true;
  } catch {
    return false;
  }
});

const svg = '<svg xmlns="http://www.w3.org/2000/svg" id="icon" width="1" height="1"/>';
const files = {
  "/index.html": ["text/html", Buffer.from(`<!doctype html><html><head><meta charset="windows-1252"><base href="/assets/">
<link rel="stylesheet" href="site.css"></head><body><p class="a" style="background-image: URL('dot (1).svg')">caf\xe9</p>
<i class="b">i</i><a href="next.html">next</a></body></html>`, "latin1")],
  "/assets/site.css": ["text/css", '.a{background:url("dot (1).svg")}.b{mask:url(dot.svg#icon)}'],
  "/assets/dot.svg": ["image/svg+xml", svg],
  "/assets/dot%20(1).svg": ["image/svg+xml", svg],
};

test("snapshot keeps encoding, base URL, quoted CSS URLs and SVG fragments", { skip: !playwright }, async () => {
  const server = createServer((request, response) => {
    const file = files[request.url];
    response.writeHead(file ? 200 : 404, file ? { "content-type": file[0] } : {});
    response.end(file?.[1]);
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  const directory = mkdtempSync(join(tmpdir(), "snapshot-"));
  try {
    const origin = `http://127.0.0.1:${server.address().port}`;
    const out = join(directory, "out.html");
    await promisify(execFile)(process.execPath, [script, `${origin}/index.html`, out], { timeout: 60_000 });
    const html = readFileSync(out, "utf8");
    assert.match(html, /<meta charset="utf-8">/i);
    assert.doesNotMatch(html, /windows-1252/i);
    assert.match(html, /café/);
    assert.ok(html.includes(`${origin}/assets/next.html`), "link resolves from <base>");
    assert.doesNotMatch(html, /url\(["']?dot/i);
    assert.match(html, /url\("data:image\/svg\+xml;base64,[^"]+#icon"\)/);
    assert.match(html, /style="[^"]*data:image\/svg/);
  } finally {
    server.close();
    rmSync(directory, { recursive: true, force: true });
  }
});
