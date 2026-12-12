import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../', import.meta.url));
execFileSync(process.execPath, ['scripts/build.mjs'], { cwd: root });
const html = await readFile(new URL('../dist/index.html', import.meta.url), 'utf8');
test('public output is exactly the allowlisted static files', async () => {
  assert.deepEqual((await readdir(new URL('../dist/', import.meta.url))).sort(), ['index.html', 'robots.txt']);
  assert.ok(!/\.agent\/|SKILL\.md|SOURCES\.md|PRODUCT\.md|DESIGN\.md|github\.com\/Affan0786isOP|PRIVATE KEY|sourceMappingURL|\{\{[A-Z]+\}\}/.test(html));
  assert.ok(!/https?:\/\/(?!www\.w3\.org\/2000\/svg)/.test(html));
});
test('all eleven Forge families and prelaunch metadata', () => {
  for (const name of ['AutoForge','UIForge','AnimForge','AgentForge','QualityForge','DemoForge','RankForge','VoiceForge','3JSForge','RustForge','REAForge']) assert.ok(html.includes(`<dt>${name}</dt>`), name);
  assert.match(html, /name="robots" content="noindex, follow"/);
  assert.match(html, /Coming soon/i);
  assert.match(html, /Free skillset/i);
  assert.match(html, /free, non-commercial skillset/i);
  assert.doesNotMatch(html, /premium skillset|paid skillset|pricing and distribution/i);
  assert.equal((html.match(/<h1\b/g) || []).length, 1);
  assert.ok(!/<form\b|<iframe\b|<input\b/i.test(html));
});
test('all local anchors resolve and IDs are unique', () => {
  const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map(x => x[1]);
  assert.equal(new Set(ids).size, ids.length);
  for (const [, target] of html.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.includes(target), target);
});
test('CSP hashes match exact inline script and style', () => {
  for (const tag of ['script','style']) {
    const value = html.match(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`))[1];
    assert.ok(html.includes(`'sha256-${createHash('sha256').update(value).digest('base64')}'`));
  }
  assert.match(html, /connect-src 'none'/);
});
