const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const menu = $('#menu')
const nav = $('#links')
const narrow = matchMedia('(width < 768px)')
const shell = $('.page-shell')
const header = $('header')
let baselineScale = 1

// Desktop uses a 1280 × 720 design space. Keep the physical viewport height
// in that space, and leave the native dialog and mobile document unscaled.
function measureHeader() {
  if (shell.hasAttribute('data-baseline'))
    shell.style.setProperty('--header-height', header.getBoundingClientRect().height / baselineScale + 'px')
}
function updateBaseline() {
  const desktop =
    !narrow.matches &&
    !shell.hasAttribute('data-disable-scaling') &&
    CSS.supports('zoom', '1.1')
  baselineScale = desktop ? Math.min(innerWidth / 1280, innerHeight / 720) : 1
  shell.toggleAttribute('data-baseline', desktop)
  shell.style.zoom = desktop && baselineScale !== 1 ? String(baselineScale) : ''
  if (desktop) {
    shell.style.setProperty('--stage-height', innerHeight / baselineScale + 'px')
    measureHeader()
  } else {
    shell.style.removeProperty('--stage-height')
    shell.style.removeProperty('--header-height')
  }
}
updateBaseline()
new ResizeObserver(measureHeader).observe(header)
function setMenu(open) {
  menu.hidden = !narrow.matches
  nav.hidden = narrow.matches && !open
  menu.setAttribute('aria-expanded', String(open))
}
menu.onclick = () => {
  setMenu(nav.hidden)
  if (!nav.hidden) nav.querySelector('a').focus()
}
narrow.onchange = () => setMenu(false)
setMenu(false)
document.addEventListener('click', (e) => {
  if (!menu.contains(e.target)) setMenu(false)
})
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && narrow.matches && !nav.hidden) {
    setMenu(false)
    menu.focus()
  }
})
$('header').addEventListener('focusout', (e) => {
  if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget))
    setMenu(false)
})

const graph = $('.graph')
const routes = all('#families button')
const pick = $('#pick')
const play = $('#play')
const live = all('.live')
const beam = $('.beam')
const peek = $('.peek')
const calm = matchMedia('(prefers-reduced-motion: reduce)')
const stacked = matchMedia('(width < 1000px)')
const DRAW = 1500
const HOLD = 2400
let current = 0
let playing = !calm.matches
let visible = false
let timer
let drawing = []
pick.href = '#' + pick.dataset.open

// Node edges in the graph's own pixels, so lines follow any layout.
function box(el) {
  const { left, top } = graph.getBoundingClientRect()
  const b = el.getBoundingClientRect()
  const x = (b.left - left) / baselineScale
  const y = (b.top - top) / baselineScale
  const width = b.width / baselineScale
  const height = b.height / baselineScale
  return {
    left: x,
    right: x + width,
    top: y,
    bottom: y + height,
    x: x + width / 2,
    y: y + height / 2,
  }
}
function curve(a, b) {
  const mid = (a.right + b.left) / 2
  return `M${a.right} ${a.y}C${mid} ${a.y} ${mid} ${b.y} ${b.left} ${b.y}`
}
function lines(button) {
  const [ask, hub, family, skill, done] = [
    $('#ask'),
    $('#hub'),
    button,
    pick,
    $('#done'),
  ].map(box)
  if (shell.hasAttribute('data-baseline') || !stacked.matches)
    return [
      curve(ask, hub),
      curve(hub, family),
      curve(family, skill),
      curve(skill, done),
    ]
  const side = family.x < hub.x ? family.right : family.left
  return [
    `M${hub.x} ${ask.bottom}V${hub.top}`,
    `M${hub.x} ${hub.bottom}V${family.y}H${side}`,
    `M${side} ${family.y}H${hub.x}V${skill.top}`,
    `M${hub.x} ${skill.bottom}V${done.top}`,
  ]
}
function setRoute(button) {
  const route = lines(button)
  route.forEach((d, i) => live[i].setAttribute('d', d))
  beam.setAttribute('d', route.join(''))
}
function drawEdges() {
  $('.edges').setAttribute('d', routes.flatMap(lines).join(''))
  setRoute(routes[current])
}
// Lights the chosen route from left to right, or top to bottom.
function show(index) {
  current = index
  const button = routes[index]
  routes.forEach((el) => el.setAttribute('aria-pressed', String(el === button)))
  pick.textContent = button.dataset.name
  pick.dataset.open = button.dataset.id
  pick.href = '#' + button.dataset.id
  setRoute(button)
  peek.removeAttribute('d')
  drawing.forEach((animation) => animation.cancel())
  const steps = [$('#ask'), $('#hub'), button, pick, $('#done')]
  graph.querySelectorAll('.on').forEach((el) => el.classList.remove('on'))
  graph.classList.toggle('still', calm.matches)
  void graph.offsetWidth // restart the node transitions
  steps.forEach((el, i) => {
    el.style.setProperty('--wait', (DRAW / 4) * i + 'ms')
    el.classList.add('on')
  })
  drawing = calm.matches
    ? []
    : live.map((path, i) =>
        path.animate(
          { strokeDashoffset: [1, 0] },
          { duration: DRAW / 4, delay: (DRAW / 4) * i, fill: 'backwards' },
        ),
      )
}
function schedule() {
  clearTimeout(timer)
  // The travelling light is adapted from Magic UI's Animated beam.
  const svg = beam.ownerSVGElement
  beam.toggleAttribute('hidden', !playing)
  if (playing && visible) svg.unpauseAnimations()
  else svg.pauseAnimations()
  if (playing && visible) timer = setTimeout(advance, DRAW + HOLD)
}
function advance() {
  // Never swap the link while someone is using the graph.
  if (!graph.matches(':focus-within') && !pick.matches(':hover'))
    show((current + 1) % routes.length)
  schedule()
}
function setPlaying(value) {
  playing = value
  play.textContent = playing ? 'Pause' : 'Play'
  play.setAttribute('aria-label', (playing ? 'Pause' : 'Play') + ' the graph')
  schedule()
}
play.hidden = calm.matches
play.onclick = () => {
  setPlaying(!playing)
  if (playing) show((current + 1) % routes.length)
}
calm.onchange = () => {
  play.hidden = calm.matches
  setPlaying(!calm.matches)
  show(current)
}
routes.forEach((button, i) => {
  button.onclick = () => {
    setPlaying(false)
    show(i)
  }
  // Preview a route before choosing it.
  button.onpointerenter = () => {
    if (i !== current) peek.setAttribute('d', lines(button).slice(1, 3).join(''))
  }
  button.onpointerleave = () => peek.removeAttribute('d')
})
window.addEventListener('resize', () => {
  updateBaseline()
  drawEdges()
})
new ResizeObserver(drawEdges).observe(graph)
document.fonts.ready.then(drawEdges)
new IntersectionObserver(
  ([entry]) => {
    const entered = entry.isIntersecting && !visible
    visible = entry.isIntersecting
    if (entered && playing) show(current)
    schedule()
  },
  { threshold: 0.35 },
).observe(graph)
setPlaying(playing)
if (calm.matches) show(0)

const groups = all('.family')
const directory = $('#directory')
const search = $('input[type=search]')
const clear = $('#clear')
const skills = new Map()
const files = new Map()
const index = []
const tokens = (s) =>
  s.toLowerCase().replace(/[-_/]/g, ' ').match(/[\p{L}\p{N}]+/gu) || []
for (const group of groups)
  for (const a of group.querySelectorAll('[data-skill]')) {
    const id = a.dataset.skill
    skills.set(id, a)
    files.set(id, a.href)
    a.href = '#' + id
    index.push({
      a,
      group,
      name: ' ' + tokens(a.dataset.name + ' ' + id).join(' '),
      family: ' ' + tokens(group.id + ' ' + group.querySelector('.label').textContent).join(' '),
      text: ' ' + tokens(a.querySelector('span').textContent).join(' '),
    })
  }

// People type sentences here, so drop filler and accept everyday words.
const filler = new Set(
  'a an and are be can do find for from help how i in is it me my need of on or our please some that the this to want we with write you your'.split(' '),
)
const synonyms = {
  a11y: 'accessibility',
  article: 'writing',
  blog: 'writing',
  essay: 'writing',
  fast: 'performance',
  faster: 'performance',
  slow: 'performance',
  speed: 'performance',
  google: 'seo',
  hack: 'security',
  hacked: 'security',
  pr: 'review',
  threejs: '3js',
}
const stem = (t) => (t.length > 4 ? t.replace(/(?:ing|ed|es|s)$/, '') : t)
// Short words match only at the start of a word, so "ui" doesn't find "build".
const has = (text, term) => text.includes(term.length < 4 ? ' ' + term : term)
const weigh = (entry, term) =>
  entry.name.startsWith(' ' + term) ? 9 : has(entry.name, term) ? 8 : has(entry.family, term) ? 4 : has(entry.text, term) ? 1 : 0
function find(query) {
  const words = tokens(query)
  const useful = words.filter((w) => !filler.has(w))
  const terms = [...new Set((useful.length ? useful : words).map((w) => stem(synonyms[w] || w)))]
  const rare = terms.map((term) =>
    Math.log(1 + index.length / (1 + index.filter((e) => weigh(e, term)).length)),
  )
  const scored = index
    .map((entry) => {
      const weights = terms.map((term) => weigh(entry, term))
      return {
        entry,
        every: weights.every(Boolean),
        score: weights.reduce((sum, w, i) => sum + w * rare[i], 0),
      }
    })
    .filter((r) => r.score)
    .sort((x, y) => y.score - x.score)
  const exact = scored.filter((r) => r.every)
  // One or two full matches can miss the point, so add the nearest others.
  const found = exact.length > 2 ? exact : [...exact, ...scored.filter((r) => !r.every)].slice(0, 6)
  return { matches: exact.length, found: found.sort((x, y) => y.score - x.score) }
}
const order = new Map(index.map(({ a }, i) => [a, i]))
let last = ''
function filter() {
  const querying = tokens(search.value).length > 0
  if (last === search.value && !querying) return
  last = search.value
  const { matches, found } = querying ? find(search.value) : { matches: 0, found: [] }
  const rank = new Map(found.map((r, i) => [r.entry.a, i]))
  $('#skills').toggleAttribute('data-query', querying)
  // Best match first, in the page and in the tab order. Clearing restores both.
  const best = (group) =>
    Math.min(...[...group.querySelectorAll('[data-skill]')].map((a) => rank.get(a) ?? Infinity))
  const sorted = querying ? groups.map((g) => [best(g), g]).sort((x, y) => (x[0] === y[0] ? 0 : x[0] - y[0])).map((x) => x[1]) : groups
  for (const group of sorted) {
    const links = [...group.querySelectorAll('[data-skill]')].sort((x, y) =>
      querying ? (rank.get(x) ?? 999) - (rank.get(y) ?? 999) : order.get(x) - order.get(y),
    )
    for (const a of links) a.hidden = querying && !rank.has(a)
    group.hidden = querying && links.every((a) => a.hidden)
    group.querySelector('.rows').append(...links)
  }
  directory.append(...sorted)
  const total = found.length
  const count = (n, one, many) => n + ' ' + (n === 1 ? one : many)
  $('#results').textContent = !total
    ? ''
    : matches === total
      ? count(total, 'matching skill', 'matching skills')
      : (matches ? count(matches, 'full match', 'full matches') : 'No full match') +
        '. Showing the ' + count(total, 'closest skill.', 'closest skills.')
  $('#empty').hidden = !querying || total !== 0
  clear.hidden = !search.value
  $('kbd').hidden = Boolean(search.value) || !matchMedia('(hover: hover)').matches
}
$('form').hidden = $('#ideas').hidden = false
$('kbd').textContent = /Mac|iP/.test(navigator.platform) ? '⌘K' : 'Ctrl K'
search.oninput = filter
$('form').onsubmit = (e) => {
  e.preventDefault()
  const link = $('.family:not([hidden]) [data-skill]:not([hidden])')
  if (link) link.focus()
  else $('#empty button').focus()
}
clear.onclick = $('#empty button').onclick = () => {
  search.value = ''
  filter()
  search.focus()
}
for (const idea of all('#ideas button'))
  idea.onclick = () => {
    search.value = idea.textContent
    filter()
  }
// The 404 page's search box lands here.
const asked = new URLSearchParams(location.search).get('q')
if (asked) {
  search.value = asked
  filter()
  if (!location.hash) $('#skills').scrollIntoView()
}
document.addEventListener('keydown', (e) => {
  if ((e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'k' && !$('dialog[open]')) {
    e.preventDefault()
    search.focus()
    search.select()
  }
})
$('kbd').hidden = !matchMedia('(hover: hover)').matches

// Mark the family being read.
const rail = $('#rail')
const spy = new IntersectionObserver(
  (entries) => {
    for (const { isIntersecting, target } of entries) {
      const link = rail.querySelector(`[href="#${target.id}"]`)
      if (isIntersecting) {
        link.setAttribute('aria-current', 'true')
        rail.scrollTo({ left: link.offsetLeft - (rail.clientWidth - link.offsetWidth) / 2 })
      } else link.removeAttribute('aria-current')
    }
  },
  { rootMargin: '-35% 0px -65% 0px' },
)
groups.forEach((group) => spy.observe(group))

// A forge glow follows the pointer across each card.
directory.addEventListener('pointermove', (e) => {
  const card = e.target.closest('.card')
  if (!card || e.pointerType === 'touch') return
  const r = card.getBoundingClientRect()
  card.style.setProperty('--x', (e.clientX - r.left) / baselineScale + 'px')
  card.style.setProperty('--y', (e.clientY - r.top) / baselineScale + 'px')
})

const dialog = $('#panel')
function route() {
  const id = location.hash.slice(1)
  const link = skills.get(id)
  if (!link) {
    if (dialog.open) dialog.close()
    return
  }
  const name = link.dataset.name
  const family = link.closest('.family')
  $('#name').textContent = name
  $('#description').textContent = link.querySelector('span').textContent
  $('#family').textContent = family.id
  // Standalone skills share a shelf, not a subject.
  const siblings = index.filter((e) => e.group === family).map((e) => e.a)
  const at = siblings.indexOf(link)
  $('#related').hidden = family.id === 'Standalone' || siblings.length < 2
  $('#related h3').textContent = 'More from ' + family.id
  $('#related div').replaceChildren(
    ...[...siblings.slice(at + 1), ...siblings.slice(0, at)].slice(0, 4).map((a) => {
      const other = document.createElement('a')
      other.href = a.hash
      other.dataset.open = a.dataset.skill
      other.translate = false
      other.textContent = a.dataset.name
      return other
    }),
  )
  $('#call').textContent =
    {
      explicit_only: 'By name only',
      helper: 'By name as a helper',
      owner: 'By name',
    }[link.dataset.mode] || 'By name or by family'
  $('#file').href = files.get(id)
  $('#file').textContent = files.get(id).split('/.agent/skills/').pop()
  $('#prompt').textContent =
    'Read github.com/Affan0786isOP/DevForge and use its ' +
    name +
    ' skill.'
  if (!dialog.open) dialog.showModal()
  dialog.scrollTop = 0
  $('#name').focus({ preventScroll: true })
}
document.addEventListener('click', (e) => {
  const a = e.target.closest('[data-skill],[data-open]')
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return
  e.preventDefault()
  a.focus({ preventScroll: true })
  visit(a.hash)
})
function visit(hash) {
  // Moving between skills in the panel keeps one step back to the page.
  if (dialog.open) history.replaceState(history.state, '', hash)
  else if (location.hash !== hash) history.pushState({ skill: true }, '', hash)
  route()
}
function closeEntry() {
  if (history.state?.skill) history.back()
  else {
    history.replaceState(null, '', location.pathname + location.search)
    dialog.close()
    $('#start').focus()
  }
}
$('#close').onclick = closeEntry
dialog.oncancel = (e) => {
  e.preventDefault()
  closeEntry()
}
dialog.onclick = (e) => {
  if (e.target === dialog && e.clientX < dialog.getBoundingClientRect().left)
    closeEntry()
}
window.addEventListener('hashchange', route)
route()

for (const button of all('.copy')) {
  const line = document.getElementById(button.getAttribute('aria-controls'))
  const label = button.innerHTML
  let timer
  button.hidden = false
  button.setAttribute('aria-live', 'polite')
  function reset() {
    clearTimeout(timer)
    button.innerHTML = label
  }
  // ComponentForge Animated state icons
  function say(state, text) {
    button.innerHTML = `<i aria-hidden="true" class="cf-state-icon" data-state="${state}"></i> ${text}`
  }
  if (button.closest('dialog')) dialog.addEventListener('close', reset)
  button.onclick = async () => {
    const text = line.textContent
    reset()
    try {
      await navigator.clipboard.writeText(text.trim())
      if (line.textContent !== text) return
      say('success', 'Copied!')
    } catch {
      line.focus()
      getSelection().selectAllChildren(line)
      say('error', 'Selected. Copy manually')
    }
    timer = setTimeout(reset, 2400)
  }
}

$('fieldset').hidden = false
$('fieldset').onchange = ({ target }) => {
  $('#host').textContent = target.value
  $('#dest').textContent = target.dataset.dest
}

// The forge. Each spark is one skill and each spray is one family. A strike
// throws them off the anvil. Positions come from the clock and the scroll
// offset alone, so scrolling back always returns the same picture.
const hero = $('.hero')
const canvas = $('#sparks')
const strike = $('#strike')
const still = $('#still')
const tip = $('#tip')
const pen = canvas.getContext('2d')
const FLIGHT = 1500
const sparks = []
let stage = { w: 0, h: 0 }
let struck = -Infinity
let hot = null
let pointer = null
let drifting = true
let lit = true
let frame = 0
let clock = 0
let before = 0

groups.forEach((group, f) => {
  const links = [...group.querySelectorAll('[data-skill]')]
  links.forEach((a, i) => {
    // Steady scatter: the same skill always lands in the same place.
    const jitter = Math.sin((f + 1) * 12.9 + i * 78.2)
    sparks.push({
      a,
      family: f,
      angle: ((-166 + (152 * f) / (groups.length - 1) + jitter * 5.5) * Math.PI) / 180,
      reach: 0.4 + (0.6 * (i + 1)) / links.length + jitter * 0.03,
      size: a.matches('.lead') ? 3.4 : 2 + Math.abs(jitter) * 0.7,
      delay: (i / links.length) * 260 + Math.abs(jitter) * 160,
      phase: jitter * 9,
      heat: 0,
    })
  })
})
const glow = document.createElement('canvas')
glow.width = glow.height = 64
{
  const g = glow.getContext('2d')
  const fill = g.createRadialGradient(32, 32, 0, 32, 32, 32)
  fill.addColorStop(0, 'rgba(255,176,92,.95)')
  fill.addColorStop(0.25, 'rgba(255,107,11,.45)')
  fill.addColorStop(1, 'rgba(255,107,11,0)')
  g.fillStyle = fill
  g.fillRect(0, 0, 64, 64)
}
function measureStage() {
  const h = hero.getBoundingClientRect()
  const a = strike.getBoundingClientRect()
  const w = h.width / baselineScale
  const height = h.height / baselineScale
  const x = (a.left + a.width * 0.493 - h.left) / baselineScale
  const y = (a.top + a.height * 0.5 - h.top) / baselineScale
  // On phones the sparks stay below the copy.
  const top = narrow.matches ? $('#line').getBoundingClientRect().bottom - h.top : 0
  stage = {
    w,
    h: height,
    x,
    y,
    rx: Math.min(470, narrow.matches ? w * 0.47 : w - x - 24),
    ry: Math.min(450, y - top - 14),
  }
  const density = Math.min(devicePixelRatio, 2) * baselineScale
  canvas.width = Math.round(w * density)
  canvas.height = Math.round(height * density)
  pen.setTransform(canvas.width / w, 0, 0, canvas.height / height, 0, 0)
  paint()
}
const easeOut = (t) => 1 - (1 - t) ** 4
function place(s, u, spread) {
  const r = s.reach * u * spread
  return [
    stage.x + Math.cos(s.angle) * r * stage.rx,
    stage.y + Math.sin(s.angle) * r * stage.ry + 46 * u * u * (s.reach - 0.3),
  ]
}
function paint() {
  const { w, h } = stage
  if (!w) return
  const past = calm.matches ? 0 : Math.min(1, Math.max(0, scrollY / innerHeight))
  const spread = 1 + past * 0.7
  pen.clearRect(0, 0, w, h)
  pen.lineCap = 'round'
  pen.globalCompositeOperation = 'lighter'
  for (const s of sparks) {
    const t = calm.matches ? 1 : Math.min(1, Math.max(0, (performance.now() - struck - s.delay) / FLIGHT))
    if (!t) continue
    const u = easeOut(t)
    const drift = calm.matches ? 0 : t * 4
    let [x, y] = place(s, u, spread)
    x += Math.sin(clock / 1700 + s.phase) * drift
    y += Math.cos(clock / 2100 + s.phase * 2) * drift
    const chosen = hot && s.family === hot.family
    const want = s === hot ? 1 : chosen ? 0.45 : 0
    s.heat += (want - s.heat) * (calm.matches ? 1 : 0.18)
    const flicker = calm.matches ? 0.8 : 0.72 + 0.2 * Math.sin(clock / 900 + s.phase * 3)
    const alpha = (hot && !chosen ? 0.35 : flicker) * (1 - past)
    // A tail while flying, a faint thread back to the anvil when chosen.
    if (t < 1) {
      const [tx, ty] = place(s, easeOut(Math.max(0, t - 0.07)), spread)
      pen.strokeStyle = `rgba(255,170,90,${0.85 * (1 - t) + 0.05})`
      pen.lineWidth = s.size * 0.8
      pen.beginPath()
      pen.moveTo(tx, ty)
      pen.lineTo(x, y)
      pen.stroke()
    }
    if (s.heat > 0.02) {
      const [mx, my] = place(s, 0.5, spread)
      pen.strokeStyle = `rgba(255,137,25,${s.heat * 0.5})`
      pen.lineWidth = 1
      pen.beginPath()
      pen.moveTo(stage.x, stage.y)
      pen.quadraticCurveTo(mx, my, x, y)
      pen.stroke()
    }
    const size = s.size * (narrow.matches ? 0.8 : 1) * (1 + s.heat * 1.3)
    pen.globalAlpha = Math.max(0, alpha)
    pen.drawImage(glow, x - size * 5, y - size * 5, size * 10, size * 10)
    pen.fillStyle = s.heat > 0.6 ? '#fff' : '#ffd9ae'
    pen.beginPath()
    pen.arc(x, y, size * 0.62, 0, 7)
    pen.fill()
    pen.globalAlpha = 1
    s.x = x
    s.y = y
  }
  if (hot) {
    tip.style.left = Math.min(w - 110, Math.max(110, hot.x)) + 'px'
    tip.style.top = hot.y + 'px'
  }
}
function tick(now) {
  frame = 0
  if (drifting) clock += Math.min(50, now - before)
  before = now
  if (pointer) aim()
  paint()
  run()
}
// Runs only while there is something to see.
function run() {
  const flying = performance.now() - struck < FLIGHT + 500
  const settling = sparks.some((s) => Math.abs(s.heat - (s === hot ? 1 : hot?.family === s.family ? 0.45 : 0)) > 0.02)
  if (!frame && lit && !document.hidden && !calm.matches && (drifting || flying || settling))
    frame = requestAnimationFrame(tick)
}
function wake() {
  if (calm.matches) paint()
  else run()
}
function aim() {
  let near = pointer.reach ** 2
  let found = null
  for (const s of sparks) {
    const d = (s.x - pointer.x) ** 2 + (s.y - pointer.y) ** 2
    if (d < near) {
      near = d
      found = s
    }
  }
  if (found === hot) return
  hot = found
  tip.hidden = !hot
  hero.classList.toggle('aiming', Boolean(hot))
  if (hot) {
    const name = document.createElement('strong')
    name.textContent = hot.a.dataset.name
    tip.replaceChildren(name, hot.a.closest('.family').id)
  }
}
function point(e) {
  const r = hero.getBoundingClientRect()
  const busy = e.target.closest('a,button,.instruction,h1,p')
  pointer = {
    x: busy ? -999 : (e.clientX - r.left) / baselineScale,
    y: busy ? -999 : (e.clientY - r.top) / baselineScale,
    reach: e.pointerType === 'touch' ? 30 : 24,
  }
  aim()
  wake()
}
hero.addEventListener('pointermove', point)
hero.addEventListener('pointerleave', () => {
  pointer = { x: -999, y: -999, reach: 1 }
  aim()
  pointer = null
  wake()
})
hero.addEventListener('click', (e) => {
  if (e.target.closest('a,button,.instruction') || getSelection().toString()) return
  point(e)
  if (!hot) return
  const { hash } = hot.a
  strike.focus({ preventScroll: true })
  visit(hash)
})
function hit() {
  struck = performance.now()
  if (!calm.matches)
    strike.firstElementChild.animate(
      { transform: ['none', 'translateY(7px) scale(1.03,.95)', 'translateY(-2px)', 'none'] },
      { duration: 320, easing: 'cubic-bezier(0.23,1,0.32,1)' },
    )
  wake()
}
strike.onclick = hit
still.onclick = () => {
  drifting = !drifting
  still.textContent = drifting ? 'Pause sparks' : 'Move sparks'
  wake()
}
function settle() {
  still.hidden = calm.matches
  wake()
}
calm.addEventListener('change', settle)
document.addEventListener('visibilitychange', wake)
window.addEventListener('scroll', () => {
  if (lit && !frame && !calm.matches) frame = requestAnimationFrame(tick)
}, { passive: true })
new IntersectionObserver(([entry]) => {
  lit = entry.isIntersecting
  wake()
}).observe(hero)
new ResizeObserver(measureStage).observe(hero)
new ResizeObserver(measureStage).observe(strike)
measureStage()
settle()
hit()
