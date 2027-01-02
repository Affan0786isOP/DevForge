const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const menu = $('#menu')
const nav = $('#links')
const shell = $('.page-shell')
const header = $('header')
let baselineScale = 1
// The shell is narrower than 768 design px, so the stacked layout applies.
let narrow

// Desktop uses a 1280 × 720 design space. Keep the physical viewport height
// in that space, and leave the native dialog and mobile document unscaled.
function measureHeader() {
  if (shell.hasAttribute('data-baseline'))
    shell.style.setProperty('--header-height', header.getBoundingClientRect().height / baselineScale + 'px')
}
// Firefox multiplies outerWidth by page zoom and frames have no outerWidth of
// their own, so neither can detect browser zoom. Use plain responsive flow
// there so native zoom still enlarges text at every step.
function canDetectZoom() {
  return window === top && !/\bGecko\/\d/.test(navigator.userAgent)
}
// Browser zoom shrinks innerWidth but leaves outerWidth alone, so their ratio
// is the zoom level. Window borders keep it just above 1 at 100%.
// shortcut: a docked side panel reads as zoom, revisit if browsers expose it
function zoomLevel() {
  const ratio = outerWidth / innerWidth
  return ratio > 1.05 ? ratio : 1
}
function updateBaseline() {
  const detectable = canDetectZoom()
  const zoom = detectable ? zoomLevel() : 1
  const desktop =
    detectable &&
    innerWidth * zoom >= 768 &&
    !shell.hasAttribute('data-disable-scaling') &&
    CSS.supports('zoom', '1.1')
  // Fit the window as it is at 100%, so browser zoom still enlarges the result.
  // Once the window reads as a phone, keep enough design width to stack in.
  const fit = Math.min(innerWidth / 1280, innerHeight / 720) * zoom
  baselineScale = !desktop ? 1 : innerWidth < 768 ? Math.max(1, Math.min(fit, innerWidth / 400)) : fit
  shell.toggleAttribute('data-baseline', desktop)
  shell.toggleAttribute('data-zoomed', desktop && zoom > 1)
  shell.toggleAttribute('data-no-zoom-detect', !detectable)
  shell.style.zoom = desktop && baselineScale !== 1 ? String(baselineScale) : ''
  if (desktop) {
    shell.style.setProperty('--stage-height', innerHeight / baselineScale + 'px')
    measureHeader()
  } else {
    shell.style.removeProperty('--stage-height')
    shell.style.removeProperty('--header-height')
  }
  const was = narrow
  narrow = shell.clientWidth < 768
  if (narrow !== was) setMenu(false)
}
updateBaseline()
new ResizeObserver(measureHeader).observe(header)
function setMenu(open) {
  menu.hidden = !narrow
  nav.hidden = narrow && !open
  menu.setAttribute('aria-expanded', String(open))
}
menu.onclick = () => {
  setMenu(nav.hidden)
  if (!nav.hidden) nav.querySelector('a').focus()
}
document.addEventListener('click', (e) => {
  if (!menu.contains(e.target)) setMenu(false)
})
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && narrow && !nav.hidden) {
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
  if (shell.clientWidth >= 1000)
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

// The forge. Each spark is one skill and each wedge is one family. The slash
// strikes the anvil and throws them out; springs carry them to their places.
// Everything is measured from the anvil, so the picture stays centred on it.
const hero = $('.hero')
const canvas = $('#sparks')
const strike = $('#strike')
const slash = strike.querySelector('.slash')
const flash = strike.querySelector('.flash')
const still = $('#still')
const tip = $('#tip')
const pen = canvas.getContext('2d')
const FALL = 170
const SPRING = 34
const DRAG = 6.4
const sparks = []
let stage = { w: 0, h: 0, x: 0, y: 0, key: '' }
let struck = -Infinity
let waiting = 0
let moving = 0
let hot = null
let pointer = null
let drifting = true
let lit = true
let frame = 0
let clock = 0
let before = 0

{
  // A wedge is as wide as its family, so sparks are evenly spread.
  const lists = groups.map((group) => [...group.querySelectorAll('[data-skill]')])
  const whole = lists.reduce((sum, list) => sum + list.length + 3, 0)
  let from = 0
  lists.forEach((list, family) => {
    const width = (list.length + 3) / whole
    list.forEach((a, i) => {
      const phase = i * 2.4 + family * 1.7
      sparks.push({
        a,
        family,
        turn: from + width * (0.12 + 0.76 * ((i * 0.618 + 0.3) % 1)),
        reach: Math.sqrt((i + 0.5) / list.length),
        size: a.matches('.lead') ? 3.3 : 2 + 0.6 * Math.abs(Math.sin(phase * 5)),
        phase,
        heat: 0,
        calm: 0,
        dim: 1,
        rest: [0, 0],
        px: 0,
        py: 0,
        vx: 0,
        vy: 0,
        out: false,
      })
    })
    from += width
  })
}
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
// Read the layout as fractions of the hero, whatever zoom applies. Called every
// frame: an anvil that moves without resizing tells no observer.
function locate() {
  const h = hero.getBoundingClientRect()
  const a = strike.getBoundingClientRect()
  if (!h.width) return
  const w = h.width / baselineScale
  const height = h.height / baselineScale
  const x = ((a.left + a.width * 0.493 - h.left) / h.width) * w
  const y = ((a.top + a.height * 0.5 - h.top) / h.height) * height
  const density = Math.min(devicePixelRatio, 2) * baselineScale
  const key = [w, height, x, a.width, density].map((n) => n.toFixed(2)).join()
  if (Math.abs(stage.x - x) + Math.abs(stage.y - y) > 0.5) {
    hero.style.setProperty('--glow-x', x.toFixed(1) + 'px')
    hero.style.setProperty('--glow-y', (y + 20).toFixed(1) + 'px')
  }
  stage.x = x
  stage.y = y
  if (key === stage.key) return
  Object.assign(stage, { key, w, h: height })
  canvas.width = Math.round(w * density)
  canvas.height = Math.round(height * density)
  pen.setTransform(canvas.width / w, 0, 0, canvas.height / height, 0, 0)
  arrange(h, a)
}
// Give every spark its own space in a dome around the anvil, clear of the copy
// on one side, the edge on the other and the brackets in the middle.
function arrange(h, a) {
  const { w, x, y } = stage
  const copy = narrow ? 14 : ($('.hero > p').getBoundingClientRect().right - h.left) / baselineScale + 20
  const top = narrow ? ($('#line').getBoundingClientRect().bottom - h.top) / baselineScale + 6 : 22
  const rx = Math.min(430, x - copy, w - x - 24)
  const ry = Math.min(460, y - top)
  const ix = Math.min((a.width / baselineScale) * 0.44, rx * 0.72)
  const iy = Math.min((a.height / baselineScale) * 0.5 + 16, ry * 0.62)
  const dome = (angle, radiusX, radiusY) => {
    const [c, s] = [Math.abs(Math.cos(angle)), Math.abs(Math.sin(angle))]
    return ((c / radiusX) ** 2.4 + (s / radiusY) ** 2.4) ** (-1 / 2.4)
  }
  const keep = (s) => {
    const angle = Math.min(-0.2, Math.max(-Math.PI + 0.2, Math.atan2(s.rest[1], s.rest[0])))
    const far = dome(angle, rx, ry)
    const r = Math.min(far, Math.max(Math.min(far, dome(angle, ix, iy)), Math.hypot(...s.rest)))
    s.rest = [Math.cos(angle) * r, Math.sin(angle) * r]
  }
  for (const s of sparks) {
    const angle = -Math.PI + 0.22 + s.turn * (Math.PI - 0.44)
    const near = Math.min(dome(angle, rx, ry), dome(angle, ix, iy))
    const r = near + (dome(angle, rx, ry) - near) * s.reach
    s.rest = [Math.cos(angle) * r, Math.sin(angle) * r]
  }
  // Push neighbours apart, so each one can be pointed at.
  const gap = narrow ? 21 : 29
  for (let round = 0; round < 60; round++) {
    for (let i = 0; i < sparks.length; i++)
      for (let j = i + 1; j < sparks.length; j++) {
        const [p, q] = [sparks[i].rest, sparks[j].rest]
        const [dx, dy] = [q[0] - p[0] || 0.01, q[1] - p[1]]
        const d = Math.hypot(dx, dy)
        if (d >= gap) continue
        const push = (gap - d) / 2 / d
        p[0] -= dx * push
        p[1] -= dy * push
        q[0] += dx * push
        q[1] += dy * push
      }
    sparks.forEach(keep)
  }
  if (calm.matches || struck === -Infinity) return
  // After a resize the springs would drag every spark across the page.
  if (performance.now() - struck > 1800) for (const s of sparks) [s.px, s.py] = s.rest
}
function throwSparks() {
  waiting = 0
  struck = performance.now()
  for (const s of sparks) {
    const away = Math.hypot(...s.rest) || 1
    const [nx, ny] = [s.rest[0] / away, s.rest[1] / away]
    // The first strike throws each spark from the metal. A later one knocks it
    // outwards from wherever it is, hardest near the anvil.
    const force = s.out ? 520 * Math.exp(-Math.hypot(s.px, s.py) / 330) + 90 : away * 5.4
    const swerve = Math.sin(s.phase * 3) * force * 0.16
    if (!s.out) s.px = s.py = 0
    s.vx += nx * force - ny * swerve
    s.vy += ny * force + nx * swerve
    s.out = true
  }
}
function move(seconds) {
  for (let left = seconds; left > 0; left -= 1 / 120) {
    const dt = Math.min(left, 1 / 120)
    for (const s of sparks) {
      s.vx += ((s.rest[0] - s.px) * SPRING - s.vx * DRAG) * dt
      s.vy += ((s.rest[1] - s.py) * SPRING - s.vy * DRAG) * dt
      s.px += s.vx * dt
      s.py += s.vy * dt
    }
  }
}
const goal = (s) => (s === hot ? 1 : hot && s.family === hot.family ? 0.5 : 0)
const mix = (a, b, k) => a + (b - a) * k
function paint() {
  const { w, h, x: ox, y: oy } = stage
  if (!w) return
  const quiet = calm.matches
  const past = quiet ? 0 : Math.min(1, Math.max(0, scrollY / innerHeight))
  const since = performance.now() - struck
  pen.clearRect(0, 0, w, h)
  pen.lineCap = 'round'
  pen.globalCompositeOperation = 'lighter'
  // Light thrown up by the blow, then a slow breath from the hot metal.
  const blow = quiet || since > 900 ? 0 : (1 - since / 900) ** 3
  const breath = quiet ? 0.5 : 0.5 + 0.5 * Math.sin(clock / 1400)
  const wide = strike.offsetWidth * (0.42 + blow * 0.9)
  pen.globalAlpha = Math.min(1, 0.26 + breath * 0.12 + blow * 0.7) * (1 - past)
  pen.drawImage(glow, ox - wide, oy - wide * 0.42, wide * 2, wide * 0.84)
  if (blow) {
    const ring = strike.offsetWidth * 0.95 * (1 - blow)
    pen.globalAlpha = blow * 0.8
    pen.strokeStyle = '#ffb066'
    pen.lineWidth = 0.5 + blow * 4
    pen.beginPath()
    pen.ellipse(ox, oy, ring, ring * 0.2, 0, Math.PI, 0)
    pen.stroke()
  }
  for (const s of sparks) {
    if (quiet) {
      ;[s.px, s.py] = s.rest
      s.out = true
    }
    if (!s.out) continue
    const spread = 1 + past * 0.7
    const sway = quiet ? 0 : (1 - s.calm) * 4.5
    const x = ox + s.px * spread + Math.sin(clock / 1500 + s.phase) * sway
    const y = oy + s.py * spread + Math.cos(clock / 1900 + s.phase * 2) * sway
    s.x = x
    s.y = y
    // Warmth rolls outwards from the metal through every spark.
    const wave = quiet ? 0 : Math.max(0, Math.sin(clock / 700 - Math.hypot(s.px, s.py) / 62)) ** 6
    const speed = Math.hypot(s.vx, s.vy)
    if (speed > 60 && !quiet) {
      const tail = Math.min(0.07, 26 / speed + 0.03)
      pen.globalAlpha = Math.min(0.9, speed / 700) * (1 - past)
      pen.strokeStyle = '#ffaa5a'
      pen.lineWidth = s.size * 0.8
      pen.beginPath()
      pen.moveTo(x - s.vx * tail, y - s.vy * tail)
      pen.lineTo(x, y)
      pen.stroke()
    }
    if (s.heat > 0.02) thread(s, x, y, ox, oy, 1 - past)
    const size = s.size * (narrow ? 0.8 : 1) * (1 + s.heat * 0.9 + wave * 0.35)
    pen.globalAlpha = Math.min(1, (0.62 + wave * 0.38 + blow * 0.3 + s.heat * 0.4) * s.dim) * (1 - past)
    pen.drawImage(glow, x - size * 5, y - size * 5, size * 10, size * 10)
    pen.fillStyle = s.heat > 0.4 ? '#fff' : '#ffd9ae'
    pen.beginPath()
    pen.arc(x, y, size * 0.62, 0, 7)
    pen.fill()
  }
  if (hot) {
    // A ring marks exactly which spark the label names.
    pen.globalCompositeOperation = 'source-over'
    pen.globalAlpha = hot.heat
    pen.strokeStyle = '#fff'
    pen.lineWidth = 1.5
    pen.beginPath()
    pen.arc(hot.x, hot.y, 9 + (1 - hot.heat) * 9, 0, 7)
    pen.stroke()
    const half = tip.offsetWidth / 2 + 8
    const left = Math.min(w - half, Math.max(half, hot.x))
    tip.style.left = (left / w) * 100 + '%'
    tip.style.top = (hot.y / h) * 100 + '%'
    tip.style.setProperty('--point', hot.x - left + 'px')
    tip.classList.toggle('under', hot.y < tip.offsetHeight + 24)
  }
  pen.globalAlpha = 1
}
// A line grows from the metal to the spark: up first, then out. A pulse runs
// along the one being named.
function thread(s, x, y, ox, oy, alpha) {
  const grown = Math.min(1, s.heat * 2.2)
  const [cx, cy] = [ox + (x - ox) * 0.22, oy + (y - oy) * 0.62]
  const at = (t) => [
    (1 - t) ** 2 * ox + 2 * t * (1 - t) * cx + t * t * x,
    (1 - t) ** 2 * oy + 2 * t * (1 - t) * cy + t * t * y,
  ]
  pen.globalAlpha = s.heat * 0.62 * alpha
  // Faint at the metal, where every line of the family meets.
  const fade = pen.createLinearGradient(ox, oy, x, y)
  fade.addColorStop(0, 'rgba(255,137,25,.12)')
  fade.addColorStop(0.45, 'rgba(255,137,25,.8)')
  fade.addColorStop(1, '#ff9a3c')
  pen.strokeStyle = fade
  pen.lineWidth = 0.7 + s.heat * 0.9
  pen.beginPath()
  pen.moveTo(ox, oy)
  pen.quadraticCurveTo(mix(ox, cx, grown), mix(oy, cy, grown), ...at(grown))
  pen.stroke()
  if (s !== hot || calm.matches || !drifting) return
  const [bx, by] = at((clock % 1100) / 1100)
  pen.globalAlpha = s.heat * alpha
  pen.drawImage(glow, bx - 11, by - 11, 22, 22)
}
function tick(now) {
  frame = 0
  const gone = Math.min(50, now - before)
  before = now
  if (drifting) clock += gone
  if (waiting && now >= waiting) throwSparks()
  locate()
  move(gone / 1000)
  // Heat follows the pointer at the same pace on any screen.
  const k = 1 - Math.exp(-gone / 55)
  for (const s of sparks) {
    const want = goal(s)
    s.heat = mix(s.heat, want, k)
    s.calm = mix(s.calm, want ? 1 : 0, k)
    s.dim = mix(s.dim, hot && !want ? 0.4 : 1, k)
  }
  paint()
  if (pointer) aim()
  run()
}
// Runs only while there is something to see.
function run() {
  if (frame || !lit || document.hidden || calm.matches) return
  const busy =
    drifting ||
    waiting ||
    performance.now() < moving ||
    performance.now() - struck < 1000 ||
    sparks.some((s) => Math.abs(s.heat - goal(s)) > 0.01 || Math.abs(s.vx) + Math.abs(s.vy) > 1)
  if (busy) frame = requestAnimationFrame(tick)
}
function wake() {
  if (!calm.matches) return run()
  locate()
  for (const s of sparks) {
    s.heat = goal(s)
    s.dim = hot && !s.heat ? 0.4 : 1
  }
  paint()
}
function aim() {
  let near = pointer.reach
  let found = null
  for (const s of sparks) {
    if (!s.out) continue
    // Hold on to the current spark a little, so the label doesn't flicker
    // between two neighbours.
    const d = Math.hypot(s.x - pointer.x, s.y - pointer.y) - (s === hot ? 4 : 0)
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
  if (frame) return
  wake()
}
function point(e) {
  const r = hero.getBoundingClientRect()
  const taken = e.target.closest('a,button,.instruction,h1,p')
  locate()
  pointer = {
    x: taken ? -999 : ((e.clientX - r.left) / r.width) * stage.w,
    y: taken ? -999 : ((e.clientY - r.top) / r.height) * stage.h,
    reach: e.pointerType === 'touch' ? 30 : 22,
  }
  aim()
}
hero.addEventListener('pointermove', point)
hero.addEventListener('pointerleave', () => {
  pointer = { x: -999, y: -999, reach: 1 }
  aim()
  pointer = null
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
  if (calm.matches) return wake()
  if (waiting) return
  // The slash is the hammer: it lifts, falls and lands as the sparks leave.
  const land = { duration: FALL + 420, easing: 'linear' }
  const at = FALL / (FALL + 420)
  slash.animate(
    [
      { transform: 'none', easing: 'cubic-bezier(0.23,1,0.32,1)' },
      { transform: 'translate(22px,-70px) rotate(7deg)', offset: at * 0.6, easing: 'cubic-bezier(0.7,0,1,1)' },
      { transform: 'translateY(10px)', offset: at, easing: 'cubic-bezier(0.23,1,0.32,1)' },
      { transform: 'none' },
    ],
    land,
  )
  strike.firstElementChild.animate(
    [
      { transform: 'none', offset: 0 },
      { transform: 'none', offset: at },
      { transform: 'translateY(6px) scale(1.025,.955)', offset: at + 0.06, easing: 'cubic-bezier(0.23,1,0.32,1)' },
      { transform: 'none' },
    ],
    land,
  )
  flash.animate({ opacity: [0, 0.95, 0], offset: [0, 0.04, 1] }, { duration: 1100, delay: FALL, easing: 'ease-out' })
  waiting = performance.now() + FALL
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
  if (calm.matches) waiting = 0
  wake()
}
calm.addEventListener('change', settle)
document.addEventListener('visibilitychange', () => {
  before = performance.now()
  wake()
})
window.addEventListener('scroll', () => {
  if (lit && !frame && !calm.matches) frame = requestAnimationFrame(tick)
}, { passive: true })
new IntersectionObserver(([entry]) => {
  lit = entry.isIntersecting
  wake()
}).observe(hero)
// A resize can take a few frames to finish moving the anvil, so keep looking
// for a moment, even while paused.
function recentre() {
  moving = performance.now() + 400
  if (calm.matches) requestAnimationFrame(wake)
  wake()
}
new ResizeObserver(recentre).observe(hero)
new ResizeObserver(recentre).observe(strike)
addEventListener('resize', recentre)
locate()
settle()
hit()
