const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const menu = $('#menu')
const nav = $('nav')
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
  lines(button).forEach((d, i) => live[i].setAttribute('d', d))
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
const search = $('input')
const more = $('#more')
const clear = $('#clear')
const skills = new Map()
const files = new Map()
for (const a of all('[data-skill]')) {
  const id = a.dataset.skill
  skills.set(id, a)
  files.set(id, a.href)
  a.href = '#' + id
}
let expanded = false
const tokens = (s) =>
  s.toLowerCase().replace(/[-_]/g, ' ').trim().split(/\s+/).filter(Boolean)
function filter() {
  const terms = tokens(search.value)
  const querying = terms.length > 0
  let total = 0
  for (const [i, group] of groups.entries()) {
    const links = group.querySelectorAll('[data-skill]')
    const family = group.id + ' ' + group.querySelector('.label').textContent
    let count = 0
    for (const a of links) {
      const text = tokens(
        [family, a.textContent, a.dataset.description].join(' '),
      ).join(' ')
      a.hidden = !terms.every((term) => text.includes(term))
      if (!a.hidden) count++
    }
    total += count
    group.querySelector('.count').textContent = count
    group.hidden = querying ? !count : !expanded && i >= 3
    if (querying) group.removeAttribute('name')
    else group.setAttribute('name', 'directory')
    group.open = querying && count > 0
  }
  $('#results').textContent = querying
    ? total + ' matching skill' + (total === 1 ? '' : 's')
    : ''
  $('#empty').hidden = total !== 0
  clear.hidden = !search.value
  more.hidden = querying
  more.textContent = expanded ? 'Show fewer families ↑' : 'View all families ↓'
  more.setAttribute('aria-expanded', String(expanded))
}
$('form').hidden = false
search.oninput = filter
$('form').onsubmit = (e) => {
  e.preventDefault()
  const link = $('.family:not([hidden]) [data-skill]:not([hidden])')
  if (link) {
    link.closest('details').open = true
    link.focus()
  } else $('#empty button').focus()
}
clear.onclick = $('#empty button').onclick = () => {
  search.value = ''
  filter()
  search.focus()
}
more.onclick = () => {
  expanded = !expanded
  filter()
  const target = expanded ? groups[3].querySelector('summary') : more
  target.focus({ preventScroll: true })
  target.scrollIntoView({ block: 'nearest' })
}
filter()

const dialog = $('dialog')
function route() {
  const id = location.hash.slice(1)
  const link = skills.get(id)
  if (!link) {
    if (dialog.open) dialog.close()
    return
  }
  $('#name').textContent = link.textContent
  $('#description').textContent = link.dataset.description.replaceAll('`', '')
  $('#family').textContent = link.closest('details').id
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
    link.textContent +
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
  if (location.hash !== a.hash) history.pushState({ skill: true }, '', a.hash)
  route()
})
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
  if (button.closest('dialog')) dialog.addEventListener('close', reset)
  button.onclick = async () => {
    const text = line.textContent
    reset()
    try {
      await navigator.clipboard.writeText(text)
      if (line.textContent !== text) return
      button.textContent = 'Copied!'
    } catch {
      line.focus()
      getSelection().selectAllChildren(line)
      button.textContent = 'Selected. Copy manually'
    }
    timer = setTimeout(reset, 2400)
  }
}
