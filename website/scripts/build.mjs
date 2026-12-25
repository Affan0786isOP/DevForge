import { readFile, writeFile, mkdir, rm } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root = fileURLToPath(new URL('../', import.meta.url));
const dist = path.join(root, 'dist');
const [html, cssTemplate, js] = await Promise.all(['index.html', 'styles.css', 'main.js'].map(name => readFile(path.join(root, 'src', name), 'utf8')));
const [logo, icon] = await Promise.all(['devforge-logo.svg', 'devforge-icon.svg'].map(name => readFile(path.join(root, 'src', 'assets', name), 'utf8')));
const wordmark = logo.replace('viewBox="80 168 1100 922"', 'viewBox="110 838 1040 226"');
if (wordmark === logo) throw new Error('Unexpected logo viewBox; check the header crop');
const svgData = value => 'data:image/svg+xml;base64,' + Buffer.from(value).toString('base64');
const fontDir = path.join(root, 'src', 'assets', 'fonts');
const [space, dm, spaceLicense, dmLicense] = await Promise.all([
  readFile(path.join(fontDir, 'space-grotesk-latin.woff2')),
  readFile(path.join(fontDir, 'dm-sans-latin.woff2')),
  readFile(path.join(fontDir, 'space-grotesk-OFL.txt'), 'utf8'),
  readFile(path.join(fontDir, 'dm-sans-OFL.txt'), 'utf8'),
]);
for (const [name, bytes] of [['Space Grotesk', space], ['DM Sans', dm]]) {
  if (bytes.subarray(0, 4).toString() !== 'wOF2') throw new Error('Invalid WOFF2 asset: ' + name);
}
const fontData = bytes => 'data:font/woff2;base64,' + bytes.toString('base64');
const css = cssTemplate.replace('{{FONT_SPACE}}', fontData(space)).replace('{{FONT_DM}}', fontData(dm));
const notices = 'DevForge website font notices\n\nSpace Grotesk\n' + spaceLicense + '\n\nDM Sans\n' + dmLicense + '\n';
const hash = value => createHash('sha256').update(value).digest('base64');
const csp = `default-src 'none'; script-src 'sha256-${hash(js)}'; style-src 'sha256-${hash(css)}'; img-src data:; font-src data:; base-uri 'none'; form-action 'none'; connect-src 'none'; object-src 'none'`;
const output = html.replace('{{ROBOTS}}', 'noindex, follow').replace('{{CSP}}', csp).replaceAll('{{BRAND_ICON}}', svgData(icon)).replace('{{BRAND_WORDMARK}}', svgData(wordmark)).replace('{{BRAND_LOGO}}', svgData(logo)).replace('{{CSS}}', () => css).replace('{{JS}}', () => js);
if (/\{\{[A-Z_]+\}\}/.test(output)) throw new Error('Unresolved template marker');
await rm(dist, { recursive: true, force: true });
await mkdir(dist, { recursive: true });
await writeFile(path.join(dist, 'index.html'), output);
await writeFile(path.join(dist, 'font-licenses.txt'), notices);
await writeFile(path.join(dist, 'robots.txt'), 'User-agent: *\nAllow: /\n');
console.log(`Built only index.html, robots.txt and font-licenses.txt (${Buffer.byteLength(output)} HTML bytes). Preview noindex enabled.`);
