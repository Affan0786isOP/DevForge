const $ = (selector) => document.querySelector(selector)
const all = (selector) => [...document.querySelectorAll(selector)]
const menu = $('#menu')
const nav = $('nav')
const narrow = matchMedia('(max-width:800px)')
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

const examples = all('.example')
let index = 0
function showExample(change) {
  index = (index + change + examples.length) % examples.length
  examples.forEach((el, i) => (el.hidden = i !== index))
  $('#position').textContent = [index + 1, examples.length]
    .map((n) => String(n).padStart(2, '0'))
    .join(' / ')
}
$('#arrows').hidden = false
$('#prev').onclick = () => showExample(-1)
$('#next').onclick = () => showExample(1)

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
for (const a of all('[data-example]')) a.href = '#' + a.dataset.example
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
  const a = e.target.closest('[data-skill],[data-example]')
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
