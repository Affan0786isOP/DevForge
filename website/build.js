import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { load, families, taglines } from './data.js'
import { scene } from './scenes.js'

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
const plural = (n) => `${n} skill${n === 1 ? '' : 's'}`
function section(name) {
  const list = groups[name]
  return `<section class="family" id="${name}" tabindex="-1" aria-labelledby="title-${name}">
<div class="head"><div><h3 id="title-${name}" translate="no">${name}</h3>
<p class="tagline">${taglines[name]}</p>
<p class="facts"><span class="label">${families[name]}</span> <span class="count">${plural(list.length)}</span></p></div>
${scene(name)}</div>
<div class="rows">${[...list]
    .sort((a, b) => Number(b.lead) - Number(a.lead))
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
// The DevForge mark from favicon.svg, lit for a dark stage.
const mark = readFileSync(new URL('favicon.svg', import.meta.url), 'utf8')
const shape = (id) => mark.match(new RegExp(`d="([^"]+)" fill="url\\(#${id}\\)"`, 'g')).map((m) => m.slice(3, m.indexOf('"', 3)))
const anvil = `<svg viewBox="290 306 670 494" aria-hidden="true"><defs>
<linearGradient id="steel" x2="0" y2="1"><stop stop-color="#5d7c9b"/><stop offset=".3" stop-color="#2c4d70"/><stop offset="1" stop-color="#0d2745"/></linearGradient>
<linearGradient id="hot" x2="0" y2="1"><stop stop-color="#ffd08a"/><stop offset="1" stop-color="#ff6b0b"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#ff6b0b" stop-opacity=".75"/><stop offset="1" stop-color="#ff6b0b" stop-opacity="0"/></radialGradient>
<clipPath id="body"><path d="${shape('anvil')[0]}"/></clipPath></defs>
<path fill="url(#steel)" d="${shape('anvil')[0]}"/>
<g clip-path="url(#body)"><path fill="#86a0b8" opacity=".55" d="${shape('facet')[0]}"/><ellipse cx="620" cy="560" rx="300" ry="120" fill="url(#glow)"/><path fill="url(#hot)" d="${shape('ember')[0]}"/></g>
<g fill="#f4f6f8">${shape('bracket').map((d) => `<path d="${d}"/>`).join('')}</g><path fill="url(#hot)" d="${shape('slash')[0]}"/></svg>`
const intro = 'DevForge is a free, open-source library of skills for AI coding agents.'
const title = `DevForge — ${skills.length} skills for AI coding agents`
const imageAlt = `DevForge: ${skills.length} skills for coding agents`
const meta = `${intro} Browse ${skills.length} skills for Claude Code, Codex and Gemini CLI by name, family or task.`
const html = `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${title}</title>
<meta name="description" content="${meta}">
<link rel="canonical" href="${canonical}">
<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'WebSite', name: 'DevForge', url: canonical })}</script>
${indexable ? '' : '<meta name="robots" content="noindex, follow">'}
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
<link rel="stylesheet" href="style.css"><script defer blocking="render" src="app.js"></script>
</head><body>
<div class="page-shell">
<a class="skip" href="#skills">Skip to skills</a>
<header><strong class="brand" translate="no"><img src="favicon.svg" width="40" height="40" alt="">DevForge</strong>
<nav id="links"><a href="#skills">Skills</a><a href="#how">How it works</a><a href="#setup">Set up</a></nav>
<a href="${repo}">GitHub ${arrow}</a><button id="menu" hidden aria-label="Navigation" aria-expanded="false" aria-controls="links"><svg viewBox="0 0 32 24" aria-hidden="true"><path d="M2 3H30 M2 12H30 M2 21H30"/></svg></button></header>
<main>
<section class="hero">
<canvas id="sparks" aria-hidden="true"></canvas>
<h1>${skills.length} skills for<br> coding agents.</h1>
<p>${intro} Design interfaces, write tests and review code with Claude Code, Codex or Gemini CLI.</p>
<div class="actions"><button hidden class="copy" id="start" aria-controls="line">${copyIcon} Copy starting line</button>
<a class="explore" href="#skills">Explore skills ↓</a></div>
<p class="instruction" id="line" translate="no" tabindex="0">${start}</p>
<div class="forge"><button type="button" id="strike" aria-label="Strike the anvil">${anvil}</button>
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
</main>
<footer><div><h2>Lookup is a preview</h2><p>First choice correct on ${percent}% of eligible <a href="${source}evaluation/README.md">AI-generated blind test cases</a>. Target 95%. Human validation remains open.</p></div>
<div><h2>Permissions</h2><p>Skills never grant permission to publish, install or delete.</p></div>
<p>DevForge is a project by <a href="https://github.com/Affan0786isOP" translate="no">Affan0786isOP</a>. The <a href="${source}LICENSE">MIT License</a> covers only DevForge’s own work. Third-party material keeps its own licences. Four <a href="${source}.agent/skills/project-intelligence/PROVENANCE.md">Repowise guides</a> use AGPL-3.0-only.</p>
<div class="bottom"><strong class="brand" translate="no">DevForge</strong><a href="${source}docs/third-party-notices.md">Sources &amp; licences ${arrow}</a>
<details><summary>Credits</summary><p><a href="${source}SOURCES.md">Upstream sources</a> · <a href="fonts/sofia-sans.txt">Sofia Sans</a> · <a href="fonts/sofia-sans-extra-condensed.txt">Sofia Sans Extra Condensed</a> (SIL OFL) · <a href="licenses/animated-icons.txt">ComponentForge Animated state icons</a> · <a href="licenses/animated-beam.txt">Magic UI Animated beam</a> (MIT). Design guided by UIForge, CreativeForge and AnimForge. Workflow, copy and review guided by AutoForge, VoiceForge, RankForge and QualityForge.</p></details>
<a href="${repo}">GitHub ${arrow}</a></div></footer>
</div>
<dialog aria-labelledby="name"><button id="close">← Back</button>
<h2 id="name" translate="no" tabindex="-1"></h2>
<p id="description"></p>
<dl><dt>Family</dt><dd id="family"></dd><dt>Called</dt><dd id="call"></dd><dt>File</dt><dd><a id="file"></a></dd></dl>
<div id="related"><h3></h3><div></div></div>
<div class="action"><p id="prompt" class="instruction" translate="no" tabindex="0"></p>
<button class="copy" aria-controls="prompt">${copyIcon} Copy line for this skill</button></div></dialog>
</body></html>`
rmSync('dist', { recursive: true, force: true })
mkdirSync('dist')
for (const file of ['style.css', 'app.js', 'favicon.svg', 'favicon.png', 'fonts', 'share.png'])
  cpSync(file, 'dist/' + file, { recursive: true })
// ComponentForge pieces ship with their notices.
const part = (path) => new URL('components/' + path, import.meta.url)
writeFileSync('dist/style.css', readFileSync('style.css', 'utf8') + '\n/* ComponentForge Animated state icons, MIT: licenses/animated-icons.txt */\n' + readFileSync(part('animated-icons/icons.css'), 'utf8'))
mkdirSync('dist/licenses')
cpSync(part('animated-icons/LICENSE-MIT.txt'), 'dist/licenses/animated-icons.txt')
cpSync(part('animated-beam/LICENSE.txt'), 'dist/licenses/animated-beam.txt')
writeFileSync('dist/index.html', html)
writeFileSync('dist/404.html', `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page not found — DevForge</title><meta name="robots" content="noindex"><meta name="theme-color" content="#020F21"><link rel="icon" href="${site.pathname}favicon.png"><link rel="stylesheet" href="${site.pathname}style.css"></head>
<body class="lost"><main><h1>Nothing forged here.</h1><p>This page doesn’t exist.</p><a class="copy" href="${site.pathname}">Browse the skills</a></main></body></html>`)

// The live teaser and legacy Pages host are not published by this build.
// Only an explicitly approved canonical catalogue release emits discovery files.
if (indexable) {
  writeFileSync('dist/robots.txt', 'User-agent: *\nAllow: /\nSitemap: ' + canonical + 'sitemap.xml\n')
  writeFileSync('dist/sitemap.xml',
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>' +
    canonical + '</loc></url><url><loc>' + canonical + 'mcp</loc></url></urlset>\n')
}
