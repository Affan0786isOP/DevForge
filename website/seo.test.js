import test from 'node:test'
import assert from 'node:assert/strict'
import { cpSync, mkdtempSync, readFileSync, existsSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'

const source = fileURLToPath(new URL('.', import.meta.url))
const root = 'https://devforge.affan.co.in/'
function build(t, options, validate) {
  const dir = mkdtempSync(join(tmpdir(), 'catalogue-seo-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  for (const name of ['style.css', 'app.js', 'favicon.svg', 'fonts', 'share.png'])
    cpSync(join(source, name), join(dir, name), { recursive: true })
  const run = (settings = options) => {
    const env = { ...process.env }
    for (const name of ['SITE_URL', 'VERCEL_URL', 'CATALOGUE_INDEXABLE']) delete env[name]
    Object.assign(env, settings)
    execFileSync(process.execPath, [join(source, 'build.js')], { cwd: dir, env, stdio: 'pipe' })
    const dist = join(dir, 'dist')
    return [dist, readFileSync(join(dist, 'index.html'), 'utf8')]
  }
  validate(...run(), run)
}
function common(dist, html, image) {
  assert.equal((html.match(/rel="canonical"/g) || []).length, 1)
  assert.ok(html.includes(`<link rel="canonical" href="${root}">`))
  assert.ok(html.includes(`<meta property="og:url" content="${root}">`))
  assert.ok(html.includes(`<meta property="og:image" content="${image}">`))
  assert.ok(html.includes(`<meta name="twitter:image" content="${image}">`))
  assert.ok(html.includes('Human validation remains open.'))
  assert.ok(existsSync(join(dist, 'share.png')))
  assert.equal((html.match(/<h1>/g) || []).length, 1)
}
test('unset environment remains a noindex preview', (t) => {
  build(t, {}, (dist, html) => {
    common(dist, html, 'https://affan0786isop.github.io/DevForge/share.png')
    assert.ok(html.includes('content="noindex, follow"'))
    assert.ok(!existsSync(join(dist, 'robots.txt')))
    assert.ok(!existsSync(join(dist, 'sitemap.xml')))
  })
})
test('preview preserves legacy path, no indexation assets', (t) => {
  build(t, { SITE_URL: 'https://affan0786isop.github.io/DevForge' }, (dist, html) => {
    common(dist, html, 'https://affan0786isop.github.io/DevForge/share.png')
    assert.ok(html.includes('content="noindex, follow"'))
    assert.ok(!existsSync(join(dist, 'robots.txt')))
    assert.ok(!existsSync(join(dist, 'sitemap.xml')))
  })
})
test('preview Vercel image points to the preview host', (t) => {
  build(t, { VERCEL_URL: 'example-preview.vercel.app' }, (dist, html) => {
    common(dist, html, 'https://example-preview.vercel.app/share.png')
    assert.ok(html.includes('content="noindex, follow"'))
    assert.ok(!existsSync(join(dist, 'sitemap.xml')))
  })
})
test('explicit canonical launch emits one sitemap URL and robots', (t) => {
  build(t, { SITE_URL: root, CATALOGUE_INDEXABLE: '1' }, (dist, html, run) => {
    common(dist, html, root + 'share.png')
    assert.ok(!html.includes('name="robots"'))
    assert.equal(readFileSync(join(dist, 'robots.txt'), 'utf8'),
      'User-agent: *\nAllow: /\nSitemap: ' + root + 'sitemap.xml\n')
    const sitemap = readFileSync(join(dist, 'sitemap.xml'), 'utf8')
    assert.deepEqual([...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1]), [root])
    assert.ok(sitemap.includes('xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'))
    const [same, preview] = run({})
    assert.equal(same, dist)
    assert.ok(preview.includes('content="noindex, follow"'))
    assert.ok(!existsSync(join(dist, 'robots.txt')))
    assert.ok(!existsSync(join(dist, 'sitemap.xml')))
  })
})
test('launch gate rejects other hosts, paths, invalid URLs and flags', (t) => {
  for (const options of [
    { CATALOGUE_INDEXABLE: '1' },
    { CATALOGUE_INDEXABLE: '1', SITE_URL: 'https://example-preview.vercel.app/' },
    { CATALOGUE_INDEXABLE: '1', SITE_URL: root + 'other/' },
    { SITE_URL: root + '?query=1' },
    { SITE_URL: root + '?' },
    { CATALOGUE_INDEXABLE: '1', SITE_URL: root + 'other/../' },
    { SITE_URL: root + '#anchor' },
    { SITE_URL: 'http://devforge.affan.co.in/' },
    { SITE_URL: 'https://user:password@devforge.affan.co.in/' },
    { CATALOGUE_INDEXABLE: 'yes' },
  ]) assert.throws(() => build(t, options, () => {}),
    error => error.status === 1 && /SITE_URL|CATALOGUE_INDEXABLE/.test(error.stderr.toString()))
})
