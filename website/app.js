const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const phone = matchMedia('(max-width:850px)')
const links = all('[data-skill]')
const groups = all('[data-group]')
const tabs = all('[data-tab]')
const search = $('input')
const title = $('h1')
const summary = $('#summary')
const line = $('#line')
const copy = $('#copy')
const back = $('#back')
const headline = title.cloneNode(true)
const cover = [title, summary, line, copy].map((el) => el.textContent)
const files = new Map()
let active = ''
let current = ''
let timer

for (const link of links) {
  files.set(link.dataset.skill, link.href)
  link.href = '#' + link.dataset.skill
}
for (const link of all('[data-example]')) link.href = '#' + link.dataset.example
$('.search').hidden = copy.hidden = false

function filter() {
  const q = search.value.trim().toLowerCase()
  const counts = new Map()
  let total = 0
  for (const section of groups) {
    const name = section.dataset.group
    let count = 0
    for (const a of section.querySelectorAll('[data-skill]')) {
      const match = [a.textContent, name, a.dataset.description].some((v) =>
        v.toLowerCase().includes(q),
      )
      a.hidden = !match
      if (a.closest('h2')) a.nextElementSibling.hidden = match
      if (match) count++
    }
    counts.set(name, count)
    section.querySelector('span').textContent = count
    total += count
  }
  const selected = counts.get(active)
    ? active
    : tabs.find((t) => counts.get(t.dataset.tab))?.dataset.tab
  for (const section of groups) {
    const name = section.dataset.group
    section.hidden = !counts.get(name) || (phone.matches && selected !== name)
    section.classList.toggle('active', active === name && !current)
  }
  for (const tab of tabs) {
    tab.hidden = !counts.get(tab.dataset.tab)
    if (tab.dataset.tab === (phone.matches ? selected : active))
      tab.setAttribute('aria-current', 'true')
    else tab.removeAttribute('aria-current')
  }
  $('#clear').hidden = !search.value
  $('#empty').hidden = !!total
  $('[role=status]').textContent =
    total + ' matching skill' + (total === 1 ? '' : 's')
}
search.oninput = filter
$('#clear').onclick = $('#empty button').onclick = () => {
  search.value = ''
  filter()
  search.focus()
}
for (const tab of tabs)
  tab.onclick = (e) => {
    e.preventDefault()
    active = tab.dataset.tab
    filter()
    const group = $('#group-' + active)
    if (phone.matches)
      tab.scrollIntoView({ block: 'nearest', inline: 'nearest' })
    else group.scrollIntoView({ block: 'nearest' })
    const first = group.querySelector('a:not([hidden])')
    if (!phone.matches) first.scrollIntoView({ block: 'nearest' })
    first.focus({ preventScroll: true })
  }

function route() {
  const id = location.hash.slice(1)
  const link = links.find((a) => a.dataset.skill === id)
  const previous = current
  current = link ? id : ''
  document.body.classList.toggle('open', !!link)
  back.hidden = $('dl').hidden = !link
  for (const a of links) a.removeAttribute('aria-current')
  clearTimeout(timer)
  if (link) {
    active = link.closest('section').dataset.group
    link.setAttribute('aria-current', 'page')
    title.textContent = link.textContent
    summary.textContent = link.dataset.description
    $('#family').textContent = active
    $('#call').textContent =
      {
        explicit_only: 'By name only',
        helper: 'By name as a helper',
        owner: 'By name',
      }[link.dataset.mode] || 'By name or by family'
    const file = $('#file')
    file.href = files.get(id)
    file.textContent = file.href.split('/.agent/skills/').pop()
    line.textContent =
      'Read github.com/Affan0786isOP/DevForge and use its ' +
      link.textContent +
      ' skill.'
    copy.textContent = 'Copy line for this skill'
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches)
      $('#page').animate([{ opacity: 0.6 }, { opacity: 1 }], {
        duration: 150,
        easing: 'ease-out',
      })
    $('.cover').scrollTop = 0
    if (
      phone.matches ||
      $('.spread').getBoundingClientRect().bottom < innerHeight
    )
      scrollTo(0, 0)
    title.focus({ preventScroll: true })
  } else {
    title.replaceChildren(...headline.cloneNode(true).childNodes)
    ;[summary, line, copy].forEach((el, i) => (el.textContent = cover[i + 1]))
  }
  filter()
  if (!link && previous && !id) {
    const source = document.querySelector('[data-skill="' + previous + '"]')
    if (source.getClientRects().length) source.focus({ preventScroll: true })
    else search.focus({ preventScroll: true })
  }
}
document.addEventListener('click', (e) => {
  const a = e.target.closest('[data-skill],[data-example]')
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return
  e.preventDefault()
  if (location.hash !== a.hash) {
    history.replaceState(
      { ...history.state, y: scrollY, from: a.dataset.example || '' },
      '',
    )
    history.pushState({ entry: true }, '', a.hash)
  }
  route()
})
back.onclick = () => {
  if (history.state?.entry) history.back()
  else {
    history.replaceState(null, '', location.pathname + location.search)
    route()
    scrollTo(0, 0)
    title.focus({ preventScroll: true })
  }
}
window.onpopstate = () => {
  route()
  const state = history.state
  if (!current && state?.y != null) {
    if (state.from)
      $('[data-example="' + state.from + '"]').focus({ preventScroll: true })
    requestAnimationFrame(() => scrollTo(0, state.y))
  }
}
phone.onchange = filter
copy.onclick = async () => {
  const text = line.textContent
  clearTimeout(timer)
  try {
    await navigator.clipboard.writeText(text)
    if (text !== line.textContent) return
    copy.textContent = 'Copied!'
  } catch {
    if (text !== line.textContent) return
    line.focus()
    getSelection().selectAllChildren(line)
    copy.textContent = 'Text selected. Copy manually'
  }
  timer = setTimeout(
    () => (copy.textContent = current ? 'Copy line for this skill' : cover[3]),
    2500,
  )
}
route()
