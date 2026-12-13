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

test('supplied brand SVGs are embedded exactly and the header crop preserves artwork', async () => {
  const logo = await readFile(new URL('../src/assets/devforge-logo.svg', import.meta.url), 'utf8');
  const icon = await readFile(new URL('../src/assets/devforge-icon.svg', import.meta.url), 'utf8');
  const data = value => 'data:image/svg+xml;base64,' + Buffer.from(value).toString('base64');
  const wordmark = logo.replace('viewBox="80 168 1100 922"', 'viewBox="110 838 1040 226"');
  assert.ok(html.includes(`href="${data(icon)}"`));
  assert.ok(html.includes(`class="brand-icon" src="${data(icon)}"`));
  assert.ok(html.includes(`class="brand-wordmark" src="${data(wordmark)}"`));
  assert.ok(html.includes(`src="${data(logo)}"`));
  assert.equal((html.match(/aria-label="DevForge home"/g) || []).length, 2);
});
