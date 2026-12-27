import test from 'node:test'
import assert from 'node:assert/strict'
import { cpSync, mkdtempSync, readFileSync, existsSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'
import { load, families } from './data.js'
import { guides } from './guides.js'

const source = fileURLToPath(new URL('.', import.meta.url))
const { skills } = load()
const featured = ['UIForge', 'AnimForge', 'QualityForge']
const pages = [...featured, ...Object.keys(families).filter((name) => !featured.includes(name))]
  .filter((name) => guides[name]).map((name) => [name, guides[name]])
const root = 'https://devforge.affan.co.in/'
function build(t, options, validate) {
  const dir = mkdtempSync(join(tmpdir(), 'catalogue-seo-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  for (const name of ['style.css', 'app.js', 'favicon.svg', 'favicon.png', 'fonts', 'share.png'])
    cpSync(join(source, name), join(dir, name), { recursive: true })
  const run = (settings = options) => {
    const env = { ...process.env }
    for (const name of ['SITE_URL', 'VERCEL_URL', 'VERCEL_ENV', 'CATALOGUE_INDEXABLE']) delete env[name]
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
  const ld = [...html.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/gs)]
  assert.equal(ld.length, 1)
  const graph = JSON.parse(ld[0][1])['@graph']
  const kind = (type) => graph.find((node) => node['@type'] === type)
  assert.deepEqual(graph.map((node) => node['@type']), ['WebSite', 'Person', 'SoftwareSourceCode', 'CollectionPage'])
  assert.equal(kind('WebSite').url, root)
  // Every reference resolves, and the list matches the skills on the page.
  const known = new Set(graph.map((node) => node['@id']))
  for (const [, ref] of JSON.stringify(graph).matchAll(/\{"@id":"([^"]+)"\}/g)) assert.ok(known.has(ref), ref)
  const listed = kind('CollectionPage').mainEntity
  const cards = [...html.matchAll(/data-skill="([^"]+)"/g)].map((m) => m[1])
  assert.equal(listed.numberOfItems, cards.length)
  assert.deepEqual(listed.itemListElement.map((item) => item.url), cards.map((card) => root + '#' + card))
  assert.ok(html.includes('<meta property="og:site_name" content="DevForge">'))
  assert.ok(html.includes(`<meta property="og:url" content="${root}">`))
  assert.ok(html.includes(`<meta property="og:image" content="${image}">`))
  assert.ok(html.includes(`<meta name="twitter:image" content="${image}">`))
  const count = html.match(/<title>DevForge — (\d+) skills for AI coding agents<\/title>/)[1]
  const title = `DevForge — ${count} skills for AI coding agents`
  assert.ok(html.includes(`<title>${title}</title>`))
  const intro = 'DevForge is a free, open-source library of skills for AI coding agents.'
  const meta = `${intro} Browse ${count} skills for Claude Code, Codex and Gemini CLI by name, family or task.`
  assert.ok(html.includes(`<meta name="description" content="${meta}">`))
  assert.ok(html.includes(`<meta property="og:description" content="${meta}">`))
  assert.ok(html.includes(`<meta name="twitter:description" content="${meta}">`))
  const hero = `${intro} Design interfaces, write tests and review code with Claude Code, Codex or Gemini CLI.`
  assert.ok(html.includes(`<p>${hero}</p>`))
  const readme = readFileSync(join(source, '..', 'README.md'), 'utf8')
  const readmeOpening = readme.match(/^# DevForge\r?\n\r?\n([^\r\n]+)/)[1]
  assert.ok(readmeOpening.startsWith(intro))
  assert.ok(hero.startsWith(intro))
  const imageAlt = `DevForge: ${count} skills for coding agents`
  assert.ok(html.includes(`<meta property="og:image:alt" content="${imageAlt}">`))
  assert.ok(html.includes(`<meta name="twitter:image:alt" content="${imageAlt}">`))
  assert.ok(html.includes('<link rel="icon" type="image/png" sizes="96x96" href="favicon.png">'))
  const png = readFileSync(join(dist, 'favicon.png'))
  assert.deepEqual(png.subarray(0, 8), Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]))
  assert.equal(png.toString('ascii', 12, 16), 'IHDR')
  assert.equal(png.readUInt32BE(16), 96)
  assert.equal(png.readUInt32BE(20), 96)
  const setup = html.match(/<section id="setup">([\s\S]*?)<\/section>/)[1]
  assert.ok(setup.includes('href="https://github.com/Affan0786isOP/DevForge/blob/main/README.md#project-installation"'))
  assert.ok(setup.includes(`<code translate="no">${root}mcp</code>`))
  assert.ok(setup.includes(`href="${root}mcp"`))
  assert.ok(setup.includes('receives your request text. Use local lookup for private work.'))
  // The commands and folders on the page match the README's installer table.
  assert.ok(readme.includes(`claude mcp add --transport http devforge ${root}mcp`))
  const hosts = [...setup.matchAll(/value="(\w+)" data-dest="([^"]+)"/g)]
  assert.equal(hosts.length, 4)
  for (const [, host, dest] of hosts)
    assert.ok(readme.includes(`--host ${host} --project ../my-project\` | \`${dest}\``), host)
  for (const name of ['animated-icons', 'animated-beam'])
    assert.match(readFileSync(join(dist, 'licenses', name + '.txt'), 'utf8'), /^MIT License/)
  const base = new URL(image).pathname.replace('share.png', '')
  // Recovery pages must work when nothing else can be fetched.
  for (const name of ['404', '500', 'offline', 'connection']) {
    const lost = readFileSync(join(dist, name + '.html'), 'utf8')
    assert.ok(lost.includes('content="noindex"') && lost.includes('<style>'), name)
    assert.ok(!/<link rel="stylesheet"|<script src/.test(lost), name)
    assert.ok(lost.includes(`<a class="brand" translate="no" href="${base}">`), name)
  }
  // The offline worker only lists files that exist.
  const worker = readFileSync(join(dist, 'sw.js'), 'utf8')
  assert.ok(!worker.includes('__'))
  for (const file of JSON.parse(worker.match(/const FILES = (.*)/)[1]))
    assert.ok(existsSync(join(dist, file.split('?')[0] || 'index.html')), file)
  const manifest = JSON.parse(readFileSync(join(dist, 'manifest.webmanifest'), 'utf8'))
  for (const icon of manifest.icons) assert.ok(existsSync(join(dist, icon.src)), icon.src)
  assert.ok(html.includes('DevForge is a project by <a href="https://github.com/Affan0786isOP" translate="no">Affan0786isOP</a>. The <a href="https://github.com/Affan0786isOP/DevForge/blob/main/LICENSE">MIT License</a> covers only DevForge’s own work. Third-party material keeps its own licences. Four <a href="https://github.com/Affan0786isOP/DevForge/blob/main/.agent/skills/project-intelligence/PROVENANCE.md">Repowise guides</a> use AGPL-3.0-only.'))
  assert.ok(html.includes('Human validation remains open.'))
  assert.ok(existsSync(join(dist, 'share.png')))
  assert.equal((html.match(/<h1>/g) || []).length, 1)
}
test('each family has one accurate, linked guide', (t) => {
  assert.deepEqual(Object.keys(guides).sort(), Object.keys(families).filter((name) => name !== 'Standalone').sort())
  build(t, {}, (dist, html) => {
    for (const [name, it] of pages) {
      const page = readFileSync(join(dist, 'skills', it.slug, 'index.html'), 'utf8')
      const url = root + 'skills/' + it.slug
      const mine = skills.filter((s) => s.group === name).map((s) => s.id)
      assert.ok(it.title.length <= 60 && it.meta.length >= 90 && it.meta.length <= 160, name)
      assert.ok(html.includes(`href="skills/${it.slug}"`), name)
      assert.ok(page.includes(`<link rel="canonical" href="${url}">`) && page.includes('content="noindex, follow"'), name)
      assert.equal((page.match(/<h1>/g) || []).length, 1)
      for (const [, skill] of it.asks) assert.ok(mine.includes(skill), skill)
      const [list, crumbs] = JSON.parse(page.match(/ld\+json">(.*?)<\/script>/s)[1])['@graph']
      assert.deepEqual(list.mainEntity.itemListElement.map((i) => i.url).sort(), mine.map((id) => url + '#' + id).sort())
      assert.deepEqual([...page.matchAll(/<li id="([^"]+)"/g)].map((m) => m[1]).sort(), [...mine].sort())
      assert.equal(crumbs.itemListElement.at(-1).item, url)
    }
    const llms = readFileSync(join(dist, 'llms.txt'), 'utf8')
    for (const [, path] of llms.matchAll(/DevForge\/main\/([^)]+)\)/g)) assert.ok(existsSync(join(source, '..', path)), path)
  })
})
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
  build(t, { VERCEL_ENV: 'preview', VERCEL_URL: 'example-preview.vercel.app' }, (dist, html) => {
    common(dist, html, 'https://example-preview.vercel.app/share.png')
    assert.ok(html.includes('content="noindex, follow"'))
    assert.ok(!existsSync(join(dist, 'sitemap.xml')))
  })
})
test('production Vercel build uses canonical share image and stays noindex', (t) => {
  build(t, { VERCEL_ENV: 'production', VERCEL_URL: 'temporary.vercel.app' }, (dist, html) => {
    common(dist, html, root + 'share.png')
    assert.ok(html.includes('content="noindex, follow"'))
    assert.ok(!existsSync(join(dist, 'robots.txt')))
    assert.ok(!existsSync(join(dist, 'sitemap.xml')))
  })
})
test('explicit canonical launch emits the sitemap and robots', (t) => {
  build(t, { SITE_URL: root, CATALOGUE_INDEXABLE: '1' }, (dist, html, run) => {
    common(dist, html, root + 'share.png')
    assert.ok(!html.includes('name="robots"'))
    assert.equal(readFileSync(join(dist, 'robots.txt'), 'utf8'),
      'User-agent: *\nAllow: /\nSitemap: ' + root + 'sitemap.xml\n')
    const sitemap = readFileSync(join(dist, 'sitemap.xml'), 'utf8')
    assert.deepEqual([...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1]), [root, root + 'mcp', ...pages.map(([, { slug }]) => root + 'skills/' + slug)])
    assert.equal(new Set(pages.map(([, it]) => it.title)).size, pages.length)
    for (const [, { slug }] of pages)
      assert.ok(!readFileSync(join(dist, 'skills', slug, 'index.html'), 'utf8').includes('name="robots"'), slug)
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
    { CATALOGUE_INDEXABLE: '1', VERCEL_ENV: 'production' },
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
test('vercel.json configures redirects and headers safely', () => {
  const config = JSON.parse(readFileSync(join(source, '..', 'vercel.json'), 'utf8'))
  assert.deepEqual(config.redirects, [
    { source: '/index.html', destination: '/', permanent: true },
    { source: '/index.html/', destination: '/', permanent: true },
    { source: '/mcp/', destination: '/mcp', permanent: true },
    { source: '/skills/:slug/', destination: '/skills/:slug', permanent: true },
    { source: '/skills/:slug/index.html', destination: '/skills/:slug', permanent: true },
    { source: '/skills/:slug/index.html/', destination: '/skills/:slug', permanent: true },
  ])
  assert.ok(!config.redirects.some(r => r.source === '/'))
  const all = config.headers.find(rule => rule.source === '/(.*)')
  assert.ok(all)
  const map = Object.fromEntries(all.headers.map(h => [h.key, h.value]))
  assert.equal(map['X-Content-Type-Options'], 'nosniff')
  assert.equal(map['Referrer-Policy'], 'strict-origin-when-cross-origin')
  const cacheRules = config.headers.filter(rule => rule.headers.some(h => h.key.toLowerCase() === 'cache-control'))
  assert.equal(cacheRules.length, 1)
  assert.equal(cacheRules[0].source, '/fonts/:name.woff2')
  assert.deepEqual(cacheRules[0].headers, [
    { key: 'Cache-Control', value: 'public, max-age=604800' },
  ])
})
