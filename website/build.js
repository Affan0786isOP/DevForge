import { cpSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { load, tabs } from './data.js'

const { skills, percent } = load()
const repo = 'https://github.com/Affan0786isOP/DevForge'
const source = repo + '/blob/main/'
const groups = Object.groupBy(skills, (s) => s.group)
const columns = [
  ['RankForge', 'VoiceForge'],
  ['UIForge', '3JSForge'],
  ['AnimForge', 'QualityForge', 'AutoForge'],
  ['Standalone', 'REAForge', 'AgentForge'],
]
const escape = (s) =>
  s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;')
function link(s) {
  return `<a translate="no" data-skill="${s.id}" data-mode="${s.mode}" data-description="${escape(s.description)}" href="${source}.agent/skills/${s.path}">${s.name}</a>`
}
function section(group) {
  const list = groups[group]
  const lead = list.find((s) => s.lead)
  const rows = list
    .filter((s) => !s.lead)
    .map(link)
    .join('\n')
  return `<section id="group-${group}" data-group="${group}">
  <h2>${lead ? link(lead) + `<b hidden>${group}</b>` : group}<span>${list.length}</span></h2>
  ${rows}</section>`
}
const title = `DevForge — ${skills.length} skills for coding agents in one catalogue`
const meta =
  'Find a skill for your coding agent by name, family or task. Copy a single instruction to use it directly or let AutoForge guide your agent to the right skill.'
const html = `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${title}</title>
<meta name="description" content="${meta}">
<meta name="theme-color" content="#FFC90A">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${meta}">
<meta property="og:type" content="website">
<meta property="og:image" content="${escape(process.env.SITE_URL || (process.env.VERCEL_URL ? 'https://' + process.env.VERCEL_URL : ''))}/share.png">
<link rel="stylesheet" href="style.css"><script defer src="app.js"></script>
</head><body>
<a class="skip" href="#index">Skip to skills</a>
<main>
<div class="spread">
<div class="cover">
<header><strong translate="no">DevForge</strong><a href="#order">How to order</a><a href="${repo}">GitHub</a></header>
<button id="back" hidden>Back to cover</button>
<div id="page">
<h1 tabindex="-1"><span>${skills.length}</span> skills <span>for</span> coding <span>agents</span></h1>
<p id="summary">Look one up, or give your agent this line and let it choose with AutoForge’s guide.</p>
<dl hidden>
<dt>Family</dt><dd id="family"></dd>
<dt>Called</dt><dd id="call"></dd>
<dt>File</dt><dd><a id="file"></a></dd>
</dl>
<div translate="no" id="line" tabindex="0">Read github.com/Affan0786isOP/DevForge and start with AutoForge.</div>
<button hidden id="copy" aria-live="polite">Copy starting line</button>
</div></div>
<nav aria-label="Skill families">${Object.entries(tabs)
  .map(
    ([group, label]) =>
      `<a href="#group-${group}" data-tab="${group}">${label}</a>`,
  )
  .join('')}</nav>
<div id="index" tabindex="-1">
<div class="search" hidden>
<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>
<input aria-label="Search skills" type="search" autocomplete="off" spellcheck="false" placeholder="Search ${skills.length} skills…">
<button hidden id="clear">Clear</button></div>
<div role="status" class="sr"></div>
<div hidden id="empty">No skills found. <button>Reset search</button></div>
<div class="columns">${columns.map((col) => `<div>${col.map(section).join('')}</div>`).join('')}</div>
</div></div>
<section id="order" class="band">
<h2>How to order</h2>
<div><div class="steps">
<article><b>1</b><h3>Ask once</h3>Your agent reads AutoForge first. It keeps your request, limits and approvals intact.</article>
<article><b>2</b><h3>One family takes it</h3>AutoForge hands your request to the family that fits. That family opens the skill it needs.</article>
<article><b>3</b><h3>Checked before delivery</h3>Your agent runs the skill’s checks and tells you what it couldn’t verify.</article>
</div>
<table><thead><tr><th>You ask</th><th>Family</th><th>Skill</th></tr></thead><tbody>
${[
  ['Fix phone safe areas', 'mobile-native'],
  ['Audit this repo for security holes', 'security-audit'],
  ['Make this draft sound natural', 'blader-rewrite'],
  ['My animation drops frames', 'animation-performance'],
]
  .map(([task, id]) => {
    const s = skills.find((s) => s.id === id)
    return `<tr><td>${task}</td><td>${s.group}</td><td><a href="${source}.agent/skills/${s.path}" data-example="${id}">${id}</a></td></tr>`
  })
  .join('')}
</tbody></table></div></section>
<section class="band"><h2>Before you order</h2><div class="notes">
<article><h3>Automatic lookup is a preview</h3>The offline lookup tool picked the right family first for ${percent}% of eligible requests in its <a href="${source}evaluation/README.md">blind test</a>. The target is 95%, so it stays advisory.</article>
<article><h3>A skill is not permission</h3>Choosing a skill doesn’t let an agent publish, install or delete anything. Those actions still need your approval.</article>
</div></section></main>
<footer class="band"><h2>Credits</h2><div class="notes"><article><h3>Sources and licences</h3>
<a href="${source}SOURCES.md">Upstream sources</a> · <a href="${source}docs/third-party-notices.md">Third-party notices</a><br>
<a href="fonts/sofia-sans.txt">Sofia Sans</a> and <a href="fonts/sofia-sans-extra-condensed.txt">Sofia Sans Extra Condensed</a> under the SIL Open Font License.</article>
<article><h3>Behind the catalogue</h3>AutoForge coordinated the work. UIForge guided the layout and mobile controls, AnimForge the entry transition, VoiceForge the copy, RankForge the metadata and QualityForge the review.</article></div></footer>
</body></html>`
rmSync('dist', { recursive: true, force: true })
mkdirSync('dist')
for (const file of ['style.css', 'app.js', 'fonts', 'share.png'])
  cpSync(file, 'dist/' + file, { recursive: true })
writeFileSync('dist/index.html', html)
