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
  assert.deepEqual((await readdir(new URL('../dist/', import.meta.url))).sort(), ['font-licenses.txt', 'index.html', 'robots.txt']);
  assert.ok(!/\.agent\/|SKILL\.md|SOURCES\.md|PRODUCT\.md|DESIGN\.md|github\.com\/Affan0786isOP|PRIVATE KEY|sourceMappingURL|\{\{[A-Z_]+\}\}/.test(html));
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

test('logo-derived palette uses accessible semantic color roles', () => {
  const style = html.match(/<style>([\s\S]*?)<\/style>/)[1];
  const tokens = Object.fromEntries([...style.matchAll(/--([a-z-]+):(#(?:[0-9a-f]{6}))(?=;)/gi)].map(([,name,value]) => [name,value]));
  assert.equal(tokens.ink, '#041d3c');
  assert.equal(tokens.navy, '#0a2b4c');
  assert.equal(tokens.muted, '#425264');
  assert.equal(tokens.accent, '#ff6b0b');
  assert.equal(tokens['accent-hover'], '#ff8919');
  assert.ok(html.includes('name="theme-color" content="' + tokens.paper + '"'));
  assert.doesNotMatch(style, /#244fa3|#f5f3ed|--blue:/i);
  const lum = hex => {
    const rgb = hex.slice(1).match(/../g).map(part => parseInt(part,16)/255).map(c => c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4);
    return rgb[0]*.2126 + rgb[1]*.7152 + rgb[2]*.0722;
  };
  const contrast = (a,b) => (Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
  for (const [fg,bg,min] of [['ink','paper',4.5],['muted','paper',4.5],['muted','white',4.5],['muted','diagram-bg',4.5],['ink','accent',4.5],['ink','accent-hover',4.5],['accent-ink','paper',4.5],['accent-ink','white',4.5],['accent-ink','accent-soft',4.5],['accent-ink','diagram-bg',4.5],['on-dark','navy',4.5],['muted-on-dark','navy',4.5],['muted-on-dark','ink',4.5],['accent','ink',4.5],['accent-hover','navy',4.5],['line-strong','white',3],['line-strong','paper',3]]) {
    assert.ok(contrast(tokens[fg],tokens[bg]) >= min, fg + ' on ' + bg);
  }
});

test('exactly two licensed, pinned font families govern the site', async () => {
  const style = html.match(/<style>([\s\S]*?)<\/style>/)[1];
  const faces = [...style.matchAll(/@font-face\{([^}]+)\}/g)].map(m => m[1]);
  assert.equal(faces.length, 2);
  const expected = [
    ['Space Grotesk', 'space-grotesk', '0f3474ee8af2f8253225f3b41bf79be986a1ae13', '300 700'],
    ['DM Sans', 'dm-sans', '01383d7e5c4340847b8fe4570ad0458e6582989d', '100 1000'],
  ];
  const notices = await readFile(new URL('../dist/font-licenses.txt', import.meta.url), 'utf8');
  for (const [family, slug, sha, weights] of expected) {
    const face = faces.find(f => f.includes('font-family:"' + family + '"'));
    assert.ok(face, family);
    assert.ok(face.includes('font-display:swap') && face.includes('font-weight:' + weights));
    const bytes = Buffer.from(face.match(/data:font\/woff2;base64,([A-Za-z0-9+/=]+)/)[1], 'base64');
    assert.equal(bytes.subarray(0,4).toString(), 'wOF2');
    assert.equal(createHash('sha1').update('blob ' + bytes.length + '\0').update(bytes).digest('hex'), sha);
    assert.deepEqual(bytes, await readFile(new URL('../src/assets/fonts/' + slug + '-latin.woff2', import.meta.url)));
    const license = await readFile(new URL('../src/assets/fonts/' + slug + '-OFL.txt', import.meta.url), 'utf8');
    assert.ok(license.includes('SIL OPEN FONT LICENSE Version 1.1'));
    assert.ok(notices.includes(license));
  }
  assert.match(style, /--font-display:'Space Grotesk',sans-serif/);
  assert.match(style, /--font-body:'DM Sans',sans-serif/);
  const declarations = [...style.matchAll(/(?:^|[;{])font-family:([^;}]+)/g)].map(m => m[1]);
  assert.ok(declarations.every(v => ['"Space Grotesk"', '"DM Sans"', 'var(--font-body)', 'var(--font-display)'].includes(v)), declarations.join(', '));
  assert.doesNotMatch(style, /Arial|Helvetica|Georgia|Times New Roman|monospace|Consolas/);
  assert.doesNotMatch(html, /font-family="/);
  assert.match(html, /font-src data:/);
});

test('native scrollbar uses the brand palette and preserves accessibility preferences', () => {
  const style = html.match(/<style>([\s\S]*?)<\/style>/)[1];
  assert.match(style, /@media \(pointer: fine\)\s*\{\s*:root\s*\{\s*scrollbar-color: var\(--accent-ink\) var\(--diagram-bg\);\s*scrollbar-width: auto;/);
  assert.match(style, /@supports not \(scrollbar-color: auto\)\s*\{\s*::-webkit-scrollbar/);
  assert.match(style, /@media \(forced-colors: active\)\s*\{\s*:root\s*\{\s*scrollbar-color: auto;\s*scrollbar-width: auto;/);
  assert.doesNotMatch(style, /scrollbar-width:\s*none/);
});
