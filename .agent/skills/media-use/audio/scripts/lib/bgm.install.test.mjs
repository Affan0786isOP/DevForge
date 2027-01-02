import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { generateBgmDetached } from "./bgm.mjs";

// Fake modules on PYTHONPATH make every dependency probe fail, and a fake pip
// records any attempt to install. Nothing real can be installed by this test.
test("missing BGM packages are reported with pinned versions, never installed", () => {
  const dir = mkdtempSync(join(tmpdir(), "mu-bgm-"));
  const saved = { PYTHONPATH: process.env.PYTHONPATH, GEMINI_API_KEY: process.env.GEMINI_API_KEY };
  const marker = join(dir, "pip-ran");
  try {
    for (const pkg of ["pip", "transformers", "google"]) mkdirSync(join(dir, pkg));
    writeFileSync(join(dir, "pip", "__init__.py"), "");
    writeFileSync(join(dir, "pip", "__main__.py"), `open(${JSON.stringify(marker)}, "w").close()\n`);
    writeFileSync(join(dir, "transformers", "__init__.py"), "raise ImportError('absent')\n");
    writeFileSync(join(dir, "google", "__init__.py"), "");
    writeFileSync(join(dir, "recipe.py"), "");
    process.env.PYTHONPATH = dir;
    process.env.GEMINI_API_KEY = "dummy";

    const res = generateBgmDetached({
      prompt: "calm",
      durationS: 5,
      hyperframesDir: dir,
      lyriaRecipe: join(dir, "recipe.py"),
    });

    assert.equal(existsSync(marker), false, "pip must not run");
    assert.equal(res.disabled, true);
    assert.match(res.reason, /google-genai==\d/);
    assert.match(res.reason, /transformers==\d.* torch==\d/);
  } finally {
    for (const [k, v] of Object.entries(saved)) {
      if (v === undefined) delete process.env[k];
      else process.env[k] = v;
    }
    rmSync(dir, { recursive: true, force: true });
  }
});
