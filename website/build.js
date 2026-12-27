import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { load, families, taglines } from './data.js'
import { scene } from './scenes.js'
import { anvil } from './mark.js'
import { names, page } from './pages.js'
import { guide, guides } from './guides.js'
import { createHash } from 'node:crypto'

const { skills, percent } = load()
const repo = 'https://github.com/Affan0786isOP/DevForge'
const canonical = 'https://devforge.affan.co.in/'
const legacy = 'https://affan0786isop.github.io/DevForge/'
const flag = process.env.CATALOGUE_INDEXABLE
if (flag !== undefined && flag !== '0' && flag !== '1')
  throw Error('CATALOGUE_INDEXABLE must be 0 or 1')
const indexable = flag === '1'
const rawSite = process.env.SITE_URL ?? (process.env.VERCEL_URL
  ? 'https://' + process.env.VERCEL_URL
  : legacy)
const site = new URL(rawSite)
// A preview may be served at a project subpath; publication is only at the canonical root.
if (!rawSite.startsWith('https://') || /[?#\s\\]/.test(rawSite) ||
    /\/(?:\.{1,2})(?:\/|$)/.test(rawSite) || site.protocol !== 'https:' || site.username || site.password || site.search ||
    site.hash || site.port || !/^\/(?:[A-Za-z0-9._~-]+\/)*[A-Za-z0-9._~-]*$/.test(site.pathname))
  throw Error('SITE_URL must be an HTTPS URL with a clean path and no credentials, query or fragment')
site.pathname = site.pathname.replace(/\/?$/, '/')
if (indexable && ![canonical, canonical.slice(0, -1)].includes(process.env.SITE_URL))
  throw Error('Indexable catalogue requires explicit SITE_URL at the canonical HTTPS root')
const share = new URL('share.png', process.env.VERCEL_ENV === 'production' ? canonical : site).href
const source = repo + '/blob/main/'
const groups = Object.groupBy(skills, (s) => s.group)
const featured = ['UIForge', 'AnimForge', 'QualityForge']
const order = [
  ...featured,
  ...Object.keys(families).filter((name) => !featured.includes(name)),
]
const start = 'Read github.com/Affan0786isOP/DevForge and start with AutoForge.'
const file = (s) => source + '.agent/skills/' + s.path
const escape = (s) =>
  s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;')
function link(s) {
  const text = escape(s.description.replaceAll('`', ''))
  return `<a class="card${s.lead ? ' lead' : ''}" data-skill="${s.id}" data-name="${s.name}" data-mode="${s.mode}" aria-describedby="about-${s.id}" href="${file(s)}"><strong translate="no">${s.name}</strong>${s.lead ? '<em>Start here</em>' : ''}<span aria-hidden="true" id="about-${s.id}">${text}</span></a>`
}
const leadFirst = (list) => [...list].sort((a, b) => Number(b.lead) - Number(a.lead))
const plural = (n) => `${n} skill${n === 1 ? '' : 's'}`
function section(name) {
  const list = groups[name]
  return `<section class="family" id="${name}" tabindex="-1" aria-labelledby="title-${name}">
<div class="head"><div><h3 id="title-${name}" translate="no">${name}</h3>
<p class="tagline">${taglines[name]}</p>
<p class="facts"><span class="label">${families[name]}</span> <span class="count">${plural(list.length)}</span></p>${guides[name] ? `<a class="guide" href="skills/${guides[name].slug}">${guides[name].link}</a>` : ''}</div>
<button type="button" class="view" data-view="${name}" data-tip="Enlarge drawing"><span class="unseen">Enlarge the ${name} drawing</span>${scene(name)}</button></div>
<div class="rows">${leadFirst(list)
    .map(link)
    .join('\n')}</div></section>`
}

// One real skill per family for the graph. A new family falls back to its first.
const picks = {
  RankForge: 'seo-audit',
  UIForge: 'mobile-native',
  '3JSForge': '3jsforge-shaders',
  AnimForge: 'animation-performance',
  QualityForge: 'security-audit',
  RobloxForge: 'robloxforge-studio',
  REAForge: 'rea-tool-design',
  VoiceForge: 'blader-rewrite',
  AgentForge: 'dispatching-parallel-agents',
  Standalone: 'brandkit-gen',
}
const routes = order
  .filter((name) => name !== 'AutoForge')
  .map((name) => {
    const list = groups[name]
    if (picks[name] && !list.some((s) => s.id === picks[name]))
      throw Error(`Choose another skill for ${name} in picks: ${picks[name]} is gone`)
    const skill =
      list.find((s) => s.id === picks[name]) ||
      list.find((s) => !s.lead) ||
      list[0]
    return { name, skill }
  })
const graph = `<div class="graph" role="group" aria-label="Choose a family to see the route to one of its skills">
<svg aria-hidden="true"><defs><linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="0%" x2="0%" y1="0%" y2="0%"><stop stop-color="#ffd9a8" stop-opacity="0"/><stop offset=".5" stop-color="#fff3e2"/><stop offset="1" stop-color="#ffd9a8" stop-opacity="0"/>${['x1', 'x2'].map((name) => `<animate attributeName="${name}" dur="2.6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".4 0 .4 1" values="${name === 'x1' ? '-14%;100%' : '0%;114%'}"/>`).join('')}</linearGradient></defs><path class="edges"/><path class="peek"/>${'<path class="live" pathLength="1"/>'.repeat(4)}<path class="beam" stroke="url(#beam)"/></svg>
<div class="node" id="ask">Your request</div>
<div class="node" id="hub" translate="no">AutoForge</div>
<div id="families">${routes
  .map(
    ({ name, skill }, i) =>
      `<button type="button" class="node" translate="no" aria-pressed="${!i}" data-id="${skill.id}" data-name="${skill.name}" data-file="${file(skill)}">${name}</button>`,
  )
  .join('')}</div>
<a class="node" id="pick" translate="no" data-open="${routes[0].skill.id}" href="${file(routes[0].skill)}">${routes[0].skill.name}</a>
<div class="node" id="done">Checked result</div></div>`
// Hosts and folders from the installer table in the README.
const hosts = [
  ['claude', 'Claude Code', '.claude/skills'],
  ['codex', 'Codex', '.agents/skills'],
  ['gemini', 'Gemini CLI', '.agents/skills'],
  ['antigravity', 'Antigravity (legacy)', '.agent/skills'],
]
const overlays = `<div id="progress" aria-hidden="true"></div>
<div id="scroll" aria-hidden="true" hidden><i id="thumb"></i></div>
<div id="pull" aria-hidden="true" hidden><i class="cf-state-icon"></i></div>
<button hidden type="button" id="top" aria-label="Back to top" data-tip="Back to top (T)" aria-keyshortcuts="t"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21V4M4 12l8-8l8 8"/></svg></button>
<div id="hint" aria-hidden="true" popover="manual"></div>
<div id="menu-context" role="menu" aria-label="Page actions" popover="manual"></div>
<div id="notice" role="status" popover="manual"></div>
<dialog id="share" class="sheet" aria-labelledby="share-title"><i class="grip" aria-hidden="true"></i><h2 id="share-title">Share</h2><p id="share-what"></p>
<div class="link"><input readonly aria-label="Link" id="share-link"><button type="button" class="copy" id="share-copy">Copy link</button></div>
<div class="places"></div><button type="button" class="done">Close</button></dialog>
<dialog id="keys" class="sheet" aria-labelledby="keys-title"><i class="grip" aria-hidden="true"></i><h2 id="keys-title">Keyboard shortcuts</h2><dl></dl>
<label class="check"><input type="checkbox" id="single" checked> Use single-key shortcuts</label>
<p>Right-click opens the DevForge menu. Hold Shift for your browser’s own menu.</p><button type="button" class="done">Close</button></dialog>
<dialog id="lightbox" aria-labelledby="art-title"><div class="bar"><h2 id="art-title" translate="no"></h2><span id="art-count"></span><button type="button" id="art-zoom" aria-pressed="false">Zoom</button><button type="button" class="done">Close</button></div>
<div id="art"></div><div class="bar"><button type="button" id="art-back">← Previous</button><p id="art-text"></p><button type="button" id="art-next">Next →</button></div></dialog>`
const arrow =
  '<svg class="external" aria-hidden="true" viewBox="0 0 16 16"><path d="M2 14L14 2M3 2H14V13"/></svg>'
const copyIcon =
  '<svg aria-hidden="true" viewBox="0 0 24 24"><rect x="8" y="8" width="13" height="14" rx="1"/><path d="M5 16H2V2H16V5"/></svg>'
const folder = `<svg class="folder" viewBox="0 0 530 490" aria-hidden="true" fill="#fff" stroke="var(--navy)" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">
<path fill="var(--ember)" d="M65 418L87 133Q90 108 116 108L499 132Q525 133 520 161L473 434Q470 466 437 466H97Z"/>
${['Quality', 'Motion', 'UI']
  .map(
    (
      name,
      i,
    ) => `<g transform="translate(${116 - 30 * i} ${9 + 62 * i}) rotate(${7 - i * 2})">
<g class="sheet${i}"><rect width="360" height="228" rx="20"/>
<text x="20" y="53" stroke="none" fill="var(--navy)" font-family="Display" font-weight="800" font-size="45">${name}</text>
<path stroke-width="4" d="M${i === 2 ? 95 : 158} 36H327 M${i === 2 ? 95 : 158} 59H310"/></g></g>`,
  )
  .join('')}
<path fill="var(--ember)" d="M11 237Q5 209 34 209H152Q168 209 180 225L194 246Q203 260 220 260H429Q455 260 457 285L476 437Q479 466 447 466H90Q66 466 61 442Z"/>
<rect x="172" y="284" width="146" height="146" rx="16" stroke-width="5"/>
<image href="favicon.svg" x="180" y="292" width="130" height="130"/>
</svg>`
const intro = 'DevForge is a free, open-source library of skills for AI coding agents.'
const title = `DevForge — ${skills.length} skills for AI coding agents`
const imageAlt = `DevForge: ${skills.length} skills for coding agents`
const meta = `${intro} Browse ${skills.length} skills for Claude Code, Codex and Gemini CLI by name, family or task.`
// Only facts that are visible on the page or in the repository.
const id = (name) => canonical + '#' + name
const author = { '@id': id('author') }
const graphData = {
  '@context': 'https://schema.org',
  '@graph': [
    { '@type': 'WebSite', '@id': id('website'), name: 'DevForge', url: canonical, description: intro, inLanguage: 'en', publisher: author },
    { '@type': 'Person', '@id': author['@id'], name: 'Affan0786isOP', url: 'https://github.com/Affan0786isOP', sameAs: ['https://github.com/Affan0786isOP'] },
    { '@type': 'SoftwareSourceCode', '@id': id('source'), name: 'DevForge', description: intro, codeRepository: repo, url: canonical, sameAs: [repo], author, isAccessibleForFree: true },
    {
      '@type': 'CollectionPage', '@id': id('page'), name: title, url: canonical, description: meta,
      isPartOf: { '@id': id('website') }, about: { '@id': id('source') },
      primaryImageOfPage: { '@type': 'ImageObject', url: canonical + 'share.png', width: 1200, height: 630 },
      mainEntity: {
        '@type': 'ItemList', name: 'DevForge skills', numberOfItems: skills.length,
        itemListElement: order.flatMap((name) => leadFirst(groups[name])).map((s, i) => ({ '@type': 'ListItem', position: i + 1, name: s.name, url: id(s.id) })),
      },
    },
  ],
}
const base = site.pathname
const robots = indexable ? '' : '<meta name="robots" content="noindex, follow">'
const familyCount = order.filter((name) => name !== 'Standalone').length
const questions = [
  ['What is DevForge?', `DevForge is a free library of ${skills.length} skills for AI coding agents, made by <a href="https://github.com/Affan0786isOP" translate="no">Affan0786isOP</a> and kept <a href="${repo}">on GitHub</a>. ${plural(skills.length - groups.Standalone.length)} belong to ${familyCount} families, such as UI design, code review and SEO. The other ${groups.Standalone.length} work alone.`],
  ['What is an agent skill?', 'An agent skill is a folder with a <code>SKILL.md</code> file of instructions, sometimes with references or scripts. A coding agent reads it when a task calls for it, so it works from written guidance for that job.'],
  ['Which coding agents does it work with?', 'There are installers for Claude Code, Codex and Gemini CLI, plus Antigravity’s older layout. Any client that supports Streamable HTTP can use the MCP server. Other agents can read the skills on GitHub.'],
  ['Do I have to install anything?', 'No. You can paste the starting line into an agent that reads GitHub, or connect the MCP server. Install the skills if you want them kept in your project.'],
  ['How does the right skill get chosen?', '<a href="skills/autoforge">AutoForge</a> reads your request and picks the smallest skill that fits. Its choice is a suggestion, and you can name a skill yourself.'],
  ['Is DevForge free?', 'Yes. DevForge’s own work is under the MIT License. Some skills come from other projects and keep their own licences.'],
]
const local = (path) => new URL(path, import.meta.url)
const css = readFileSync('style.css', 'utf8') + '\n/* ComponentForge Animated state icons, MIT: licenses/animated-icons.txt */\n' + readFileSync(local('components/animated-icons/icons.css'), 'utf8')
const code = { 'style.css': css, 'app.js': readFileSync('app.js', 'utf8'), 'extras.js': readFileSync(local('extras.js'), 'utf8') }
const hash = (text) => createHash('sha256').update(text).digest('hex').slice(0, 10)
// The address changes with the content, so a cached copy is never out of date.
const versioned = (name) => name + '?v=' + hash(code[name])
const html = `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${title}</title>
<meta name="description" content="${meta}">
<link rel="canonical" href="${canonical}">
<script type="application/ld+json">${JSON.stringify(graphData).replaceAll('<', '\\u003c')}</script>
${robots}
<meta name="theme-color" content="#020F21">
<meta property="og:site_name" content="DevForge">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${meta}">
<meta property="og:type" content="website">
<meta property="og:url" content="${canonical}">
<meta property="og:image" content="${escape(share)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${escape(imageAlt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${title}">
<meta name="twitter:description" content="${meta}">
<meta name="twitter:image" content="${escape(share)}">
<meta name="twitter:image:alt" content="${escape(imageAlt)}">
<link rel="icon" type="image/png" sizes="96x96" href="favicon.png">
${['sofia-sans', 'sofia-sans-extra-condensed'].map((name) => `<link rel="preload" href="fonts/${name}.woff2" as="font" type="font/woff2" crossorigin>`).join('\n')}
<link rel="apple-touch-icon" href="icons/icon-180.png"><link rel="manifest" href="manifest.webmanifest">
<link rel="stylesheet" href="${versioned('style.css')}"><script defer blocking="render" src="${versioned('app.js')}"></script><script defer fetchpriority="low" src="${versioned('extras.js')}"></script>
</head><body>
<div class="page-shell">
<a class="skip" href="#skills">Skip to skills</a>
<header><strong class="brand" translate="no"><img src="favicon.svg" width="40" height="40" alt="">DevForge</strong>
<nav id="links"><a href="#skills">Skills</a><a href="#how">How it works</a><a href="#setup">Set up</a><button type="button" data-share hidden aria-keyshortcuts="s">Share</button></nav>
<a href="${repo}">GitHub ${arrow}</a><button id="menu" hidden aria-label="Navigation" aria-expanded="false" aria-controls="links"><svg viewBox="0 0 32 24" aria-hidden="true"><path d="M2 3H30 M2 12H30 M2 21H30"/></svg></button></header>
<main>
<section class="hero">
<canvas id="sparks" aria-hidden="true"></canvas>
<h1>${skills.length} skills for<br> coding agents.</h1>
<p>${intro} Design interfaces, write tests and review code with Claude Code, Codex or Gemini CLI.</p>
<div class="actions"><button hidden class="copy" id="start" aria-controls="line">${copyIcon} Copy starting line</button>
<a class="explore" href="#skills">Explore skills ↓</a></div>
<p class="instruction" id="line" translate="no" tabindex="0">${start}</p>
<div class="forge"><button type="button" id="strike" aria-label="Strike the anvil">${anvil()}</button>
<div class="caption"><span>Every spark is a skill.</span><button hidden type="button" id="still">Pause sparks</button></div></div>
<div id="tip" aria-hidden="true" hidden></div></section>
<section id="how"><h2>How it works</h2><p>AutoForge helps your agent choose a skill. Your agent checks the result. Choose a family to follow its route.</p>
<button hidden id="play"></button>
${graph}</section>
<section id="skills" tabindex="-1">
<div class="find"><h2>What do you need <span>help with?</span></h2>
<p>Search ${skills.length} skills for coding agents, or scroll through every family.</p>
<form role="search" hidden><svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>
<input type="search" aria-label="Search skills" placeholder="Search ${skills.length} skills…" autocomplete="off" spellcheck="false"><kbd hidden></kbd>
<button hidden id="clear" type="button">Clear</button><button aria-label="Go to first result">→</button></form>
<div id="ideas" hidden><span>Try</span>${['Code review', 'Dark mode', 'Scroll animation', 'Write tests', 'Security audit'].map((idea) => `<button type="button">${idea}</button>`).join('')}</div>
<div role="status" id="results"></div>
<div hidden id="empty">No matching skills. <button>Reset search</button></div></div>
<nav id="rail" aria-label="Skill families">${order.map((name) => `<a translate="no" href="#${name}">${name}</a>`).join('')}</nav>
<div id="directory">${order.map(section).join('\n')}</div>
</section>
<section id="setup"><div class="intro"><h2>Set up DevForge</h2><p>Choose one setup per client.</p>${folder}</div>
<div class="ways"><div><h3>Look skills up over MCP</h3>
<p>Read-only, with no checkout or sign-in. In Claude Code, run:</p>
<pre id="mcp" translate="no" tabindex="0">claude mcp add --transport http devforge ${canonical}mcp</pre>
<button hidden class="copy" aria-controls="mcp">${copyIcon} Copy command</button>
<p>For another MCP client, use <code translate="no">${canonical}mcp</code>. The <a href="${canonical}mcp">hosted MCP server</a> receives your request text. Use local lookup for private work.</p></div>
<div><h3>Install skills in a project</h3>
<p>Run this from a trusted DevForge checkout, in a Python virtual environment.</p>
<fieldset hidden><legend>Your agent</legend>${hosts.map(([id, name, dest], i) => `<label><input type="radio" name="host" value="${id}" data-dest="${dest}"${i ? '' : ' checked'}><span>${name}</span></label>`).join('')}</fieldset>
<pre id="install" translate="no" tabindex="0">python -m pip install PyYAML==6.0.4
python scripts/sync-claude-skills.py --host <b id="host">claude</b> --project ../my-project</pre>
<button hidden class="copy" aria-controls="install">${copyIcon} Copy commands</button>
<p>Replace <code>../my-project</code> with your project. Skills go in <code id="dest">.claude/skills</code>, and an existing folder is never overwritten. <a href="${source}README.md#project-installation">Read the installation guide</a>.</p></div></div></section>
<section id="questions"><h2>Questions</h2><div>${questions.map(([q, a]) => `<div><h3>${q}</h3><p>${a}</p></div>`).join('\n')}</div></section>
</main>
<footer><div><h2>Lookup is a preview</h2><p>First choice correct on ${percent}% of eligible <a href="${source}evaluation/README.md">AI-generated blind test cases</a>. Target 95%. Human validation remains open.</p></div>
<div><h2>Permissions</h2><p>Skills never grant permission to publish, install or delete.</p></div>
<p>DevForge is a project by <a href="https://github.com/Affan0786isOP" translate="no">Affan0786isOP</a>. The <a href="${source}LICENSE">MIT License</a> covers only DevForge’s own work. Third-party material keeps its own licences. Four <a href="${source}.agent/skills/project-intelligence/PROVENANCE.md">Repowise guides</a> use AGPL-3.0-only.</p>
<div class="bottom"><strong class="brand" translate="no">DevForge</strong><a href="${source}docs/third-party-notices.md">Sources &amp; licences ${arrow}</a>
<details><summary>Credits</summary><p><a href="${source}SOURCES.md">Upstream sources</a> · <a href="fonts/sofia-sans.txt">Sofia Sans</a> · <a href="fonts/sofia-sans-extra-condensed.txt">Sofia Sans Extra Condensed</a> (SIL OFL) · <a href="licenses/animated-icons.txt">ComponentForge Animated state icons</a> · <a href="licenses/animated-beam.txt">Magic UI Animated beam</a> (MIT). Design guided by UIForge, CreativeForge and AnimForge. Workflow, copy and review guided by AutoForge, VoiceForge, RankForge and QualityForge.</p></details>
<button hidden type="button" id="shortcuts" aria-keyshortcuts="?">Shortcuts</button><a href="${repo}">GitHub ${arrow}</a></div></footer>
</div>
<dialog id="panel" aria-labelledby="name"><div class="bar"><button id="close">← Back</button><button type="button" data-share hidden>Share</button></div>
<h2 id="name" translate="no" tabindex="-1"></h2>
<p id="description"></p>
<dl><dt>Family</dt><dd id="family"></dd><dt>Called</dt><dd id="call"></dd><dt>File</dt><dd><a id="file"></a></dd></dl>
<div id="related"><h3></h3><div></div></div>
<div class="action"><p id="prompt" class="instruction" translate="no" tabindex="0"></p>
<button class="copy" aria-controls="prompt">${copyIcon} Copy line for this skill</button></div></dialog>
${overlays}
</body></html>`
rmSync('dist', { recursive: true, force: true })
mkdirSync('dist')
for (const file of ['favicon.svg', 'favicon.png', 'fonts', 'share.png'])
  cpSync(file, 'dist/' + file, { recursive: true })
for (const [name, text] of Object.entries(code)) writeFileSync('dist/' + name, text)
cpSync(local('icons'), 'dist/icons', { recursive: true })
// ComponentForge pieces ship with their notices.
mkdirSync('dist/licenses')
cpSync(local('components/animated-icons/LICENSE-MIT.txt'), 'dist/licenses/animated-icons.txt')
cpSync(local('components/animated-beam/LICENSE.txt'), 'dist/licenses/animated-beam.txt')
writeFileSync('dist/index.html', html)
writeFileSync('dist/manifest.webmanifest', JSON.stringify({
  name: 'DevForge', short_name: 'DevForge', description: intro, start_url: './', scope: './', display: 'standalone',
  background_color: '#020f21', theme_color: '#020f21',
  icons: [192, 512].map((size) => ({ src: `icons/icon-${size}.png`, sizes: `${size}x${size}`, type: 'image/png', purpose: 'any maskable' })),
}))
for (const [name, { slug }] of Object.entries(guides)) {
  mkdirSync('dist/skills/' + slug, { recursive: true })
  writeFileSync(`dist/skills/${slug}/index.html`, guide(name, {
    base, canonical, repo, file, skills: leadFirst(groups[name]), author, robots, share, total: skills.length,
  }))
}
// For agents reading the site. Google doesn't use this file, and it isn't here for ranking.
const raw = 'https://raw.githubusercontent.com/Affan0786isOP/DevForge/main/'
writeFileSync('dist/llms.txt', `# DevForge

> ${intro} It has ${skills.length} skills. Project by Affan0786isOP.

Start with AutoForge. It picks the smallest skill that fits a request. Read that skill before acting. A skill grants no permission to publish, install or delete.

## Start here

- [AutoForge](${raw}.agent/skills/AutoForge/SKILL.md): entry point and approval rules
- [Routing directory](${raw}.agent/skills/AutoForge/ROUTING.md): every skill and its owner
- [MCP server](${canonical}mcp): read-only lookup over Streamable HTTP, with no sign-in
- [Installation](${raw}README.md): installers for Claude Code, Codex and Gemini CLI

## Guides

${order.filter((name) => guides[name]).map((name) => `- [${name}](${canonical}skills/${guides[name].slug}): ${guides[name].meta}`).join('\n')}

## Optional

- [Source repository](${repo})
- [Sources and licences](${raw}docs/third-party-notices.md)
`)
const recovery = names.map((name) => [name + '.html', page(name, base, skills.map((s) => s.id))])
for (const [name, text] of recovery) writeFileSync('dist/' + name, text)
// Keep what the catalogue and its recovery pages need to work offline.
const keep = ['', '500.html', 'offline.html', 'connection.html', ...Object.keys(code).map(versioned),
  'fonts/sofia-sans.woff2', 'fonts/sofia-sans-extra-condensed.woff2', 'favicon.svg', 'favicon.png', 'manifest.webmanifest']
writeFileSync('dist/sw.js', readFileSync(local('sw.js'), 'utf8')
  .replace('__VERSION__', 'devforge-' + hash(html + recovery.map((r) => r[1]).join('')))
  .replace('__FILES__', JSON.stringify(keep)))

// The live teaser and legacy Pages host are not published by this build.
// Only an explicitly approved canonical catalogue release emits discovery files.
if (indexable) {
  writeFileSync('dist/robots.txt', 'User-agent: *\nAllow: /\nSitemap: ' + canonical + 'sitemap.xml\n')
  const urls = [canonical, canonical + 'mcp', ...order.filter((name) => guides[name]).map((name) => canonical + 'skills/' + guides[name].slug)]
  writeFileSync('dist/sitemap.xml',
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
    urls.map((url) => `<url><loc>${url}</loc></url>`).join('') + '</urlset>\n')
}
