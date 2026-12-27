// Conveniences on top of a page that already works without them. Loads after
// app.js and shares its helpers: $, all, calm, dialog, skills, groups, visit.
;(() => {
const root = document.documentElement
const precise = matchMedia('(hover: hover) and (pointer: fine)')
const topDialog = () => all('dialog[open]').at(-1)
const editable = (el) => el.closest?.('input, textarea, select, [contenteditable]')
const store = {
  get: (key) => { try { return localStorage.getItem(key) } catch { return null } },
  set: (key, value) => { try { localStorage.setItem(key, value) } catch {} },
}
// Popovers sit above open dialogs, but only work from inside them.
function float(el) {
  const home = topDialog() || document.body
  if (el.parentElement !== home) {
    if (el.matches(':popover-open')) el.hidePopover()
    home.append(el)
  }
  if (!el.matches(':popover-open')) el.showPopover()
}
const sink = (el) => el.matches(':popover-open') && el.hidePopover()
const clamp = (n, low, high) => Math.max(low, Math.min(high, n))

// Notices
const notice = $('#notice')
let noticeTimer
function say(text, state = 'success', stay = false) {
  clearTimeout(noticeTimer)
  float(notice)
  notice.innerHTML = `<i aria-hidden="true" class="cf-state-icon" data-state="${state}"></i> `
  notice.append(text)
  if (!stay) noticeTimer = setTimeout(() => sink(notice), 2600)
}
async function copy(text, done) {
  try {
    await navigator.clipboard.writeText(text)
    say(done)
  } catch {
    say('Your browser blocked copying', 'error')
  }
}

// Scroll progress and scrollbar. The page scrolls natively; these only follow
// it, or ask it to move when the thumb is dragged.
const progress = $('#progress')
const bar = $('#scroll')
const thumb = $('#thumb')
const toTop = $('#top')
let scrollFrame = 0
const range = () => Math.max(1, root.scrollHeight - innerHeight)
function follow() {
  scrollFrame = 0
  const at = clamp(scrollY / range(), 0, 1)
  progress.style.transform = `scaleX(${at})`
  if (!bar.hidden) {
    const size = Math.max(48, (innerHeight / root.scrollHeight) * bar.clientHeight)
    thumb.style.height = size + 'px'
    thumb.style.transform = `translateY(${at * (bar.clientHeight - size)}px)`
  }
  const far = scrollY > innerHeight
  if (!far && document.activeElement === toTop) $('.skip').focus({ preventScroll: true })
  toTop.hidden = !far
}
const queue = () => (scrollFrame ||= requestAnimationFrame(follow))
addEventListener('scroll', queue, { passive: true })
new ResizeObserver(queue).observe(document.body)
addEventListener('resize', queue)
function showBar() {
  bar.hidden = !precise.matches || matchMedia('(forced-colors: active)').matches
  root.classList.toggle('own-scroll', !bar.hidden)
  follow()
}
precise.addEventListener('change', showBar)
showBar()

const places = [...all('main > section[id]').filter((s) => s.id !== 'skills'), ...groups]
const place = (y) => {
  const found = places
    .map((el) => [el.getBoundingClientRect().top + scrollY, el])
    .filter(([top]) => top <= y + innerHeight * 0.4)
    .sort((a, b) => b[0] - a[0])[0]
  return found ? (found[1].querySelector('h2, h3') ?? found[1]).textContent.trim() : 'DevForge'
}
let grip = null
const along = (e) => {
  const free = bar.clientHeight - thumb.offsetHeight
  return clamp((e.clientY - bar.getBoundingClientRect().top - (grip ?? thumb.offsetHeight / 2)) / free, 0, 1) * range()
}
bar.onpointerdown = (e) => {
  if (e.button) return
  e.preventDefault()
  grip = e.target === thumb ? e.clientY - thumb.getBoundingClientRect().top : thumb.offsetHeight / 2
  bar.setPointerCapture(e.pointerId)
  bar.classList.add('held')
  scrollTo({ top: along(e), behavior: 'instant' })
}
bar.onpointermove = (e) => {
  if (grip !== null) scrollTo({ top: along(e), behavior: 'instant' })
  hint(place(along(e)), { left: bar.getBoundingClientRect().left - 4, y: e.clientY })
}
bar.onpointerup = bar.onpointercancel = () => {
  grip = null
  bar.classList.remove('held')
}
bar.onpointerleave = () => grip === null && sink(tipBox)

function goTop() {
  scrollTo({ top: 0, behavior: calm.matches ? 'instant' : 'smooth' })
  $('.skip').focus({ preventScroll: true })
}
toTop.onclick = goTop

// Tooltips repeat a control's label or add its shortcut, so screen readers
// skip them and get aria-label and aria-keyshortcuts instead.
const tipBox = $('#hint')
let tipTimer
function hint(text, { left, x, y }) {
  tipBox.textContent = text
  float(tipBox)
  const { offsetWidth: w, offsetHeight: h } = tipBox
  tipBox.style.left = clamp(left === undefined ? x - w / 2 : left - w, 8, innerWidth - w - 8) + 'px'
  tipBox.style.top = clamp(left === undefined ? y : y - h / 2, 8, innerHeight - h - 8) + 'px'
}
function tipFor(el) {
  if (!el.isConnected || !el.getClientRects().length) return
  const r = el.getBoundingClientRect()
  const above = r.top > 60
  hint(el.dataset.tip, { x: r.left + r.width / 2, y: above ? r.top - 42 : r.bottom + 10 })
}
const hideTip = () => {
  clearTimeout(tipTimer)
  sink(tipBox)
}
document.addEventListener('pointerover', (e) => {
  const el = e.target.closest?.('[data-tip]')
  if (e.pointerType === 'touch' || (el && el.contains(e.relatedTarget))) return
  if (!el) return
  clearTimeout(tipTimer)
  tipTimer = setTimeout(tipFor, 350, el)
})
document.addEventListener('pointerout', (e) => {
  const el = e.target.closest?.('[data-tip]')
  if (el && !el.contains(e.relatedTarget)) hideTip()
})
document.addEventListener('focusin', (e) => {
  hideTip()
  if (e.target.matches('[data-tip]:focus-visible')) tipFor(e.target)
})
document.addEventListener('pointerdown', (e) => !bar.contains(e.target) && hideTip())
addEventListener('scroll', () => grip === null && hideTip(), { passive: true })
$('#strike').dataset.tip = 'Strike the anvil'
$('#file').dataset.tip = 'Opens on GitHub'
$('#still').dataset.tip = 'Stops the drifting'
search.dataset.tip = 'Press / or ' + $('kbd').textContent

// Dialogs: click outside to close, and drag the sheet down on a phone.
for (const box of all('.sheet, #lightbox')) {
  box.querySelector('.done').onclick = () => box.close()
  box.addEventListener('click', (e) => {
    if (e.target !== box) return
    const r = box.getBoundingClientRect()
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) box.close()
  })
  const handle = box.querySelector('.grip')
  if (!handle) continue
  let from = null
  handle.onpointerdown = (e) => {
    from = e.clientY
    handle.setPointerCapture(e.pointerId)
  }
  handle.onpointermove = (e) => {
    if (from !== null) box.style.transform = `translateY(${Math.max(0, e.clientY - from)}px)`
  }
  handle.onpointerup = handle.onpointercancel = (e) => {
    if (from !== null && e.type === 'pointerup' && e.clientY - from > 80) box.close()
    from = null
    box.style.transform = ''
  }
}

// Share
const share = $('#share')
const address = (hash = '') => location.origin + location.pathname + hash
function shareIt(link = dialog.open ? skills.get(location.hash.slice(1)) : null) {
  const name = link ? link.dataset.name : 'DevForge'
  const text = link ? `${name}, a DevForge skill for coding agents` : document.title
  const url = address(link?.hash)
  $('#share-title').textContent = 'Share ' + name
  $('#share-what').textContent = link ? link.querySelector('span').textContent : $('.hero > p').textContent
  $('#share-link').value = url
  const q = (values) => new URLSearchParams(values)
  const spots = [
    ['X', 'https://x.com/intent/post?' + q({ text, url })],
    ['LinkedIn', 'https://www.linkedin.com/sharing/share-offsite/?' + q({ url })],
    ['Reddit', 'https://www.reddit.com/submit?' + q({ url, title: text })],
    ['WhatsApp', 'https://wa.me/?' + q({ text: text + ' ' + url })],
    ['Email', `mailto:?subject=${encodeURIComponent(text)}&body=${encodeURIComponent(url)}`],
  ].map(([label, href]) => {
    const a = document.createElement('a')
    a.textContent = label
    a.href = href
    if (!href.startsWith('mailto')) Object.assign(a, { target: '_blank', rel: 'noopener noreferrer' })
    return a
  })
  if (navigator.share) {
    const more = document.createElement('button')
    more.type = 'button'
    more.textContent = 'More apps…'
    more.onclick = () => navigator.share({ title: name, text, url }).catch(() => {})
    spots.unshift(more)
  }
  share.querySelector('.places').replaceChildren(...spots)
  hideTip()
  share.showModal()
}
for (const button of all('[data-share]')) {
  button.hidden = false
  button.onclick = () => shareIt()
}
$('#share-link').onfocus = (e) => e.target.select()
$('#share-copy').onclick = () => copy($('#share-link').value, 'Link copied')

// Drawing viewer
const lightbox = $('#lightbox')
const art = $('#art')
let shown = 0
let pan = null
function zoom(on) {
  art.classList.toggle('zoomed', on)
  $('#art-zoom').setAttribute('aria-pressed', String(on))
  art.firstElementChild.style.translate = ''
}
function draw(step) {
  shown = (step + groups.length) % groups.length
  const group = groups[shown]
  art.replaceChildren(group.querySelector('.scene').cloneNode(true))
  $('#art-title').textContent = group.id
  $('#art-text').textContent = group.querySelector('.tagline').textContent
  $('#art-count').textContent = `${shown + 1} of ${groups.length}`
  zoom(false)
}
function view(name) {
  draw(groups.findIndex((g) => g.id === name))
  hideTip()
  lightbox.showModal()
}
for (const button of all('[data-view]')) button.onclick = () => view(button.dataset.view)
$('#art-back').onclick = () => draw(shown - 1)
$('#art-next').onclick = () => draw(shown + 1)
$('#art-zoom').onclick = () => zoom(!art.classList.contains('zoomed'))
art.ondblclick = $('#art-zoom').onclick
lightbox.onkeydown = (e) => {
  if (e.key === 'ArrowLeft') draw(shown - 1)
  if (e.key === 'ArrowRight') draw(shown + 1)
}
art.onpointerdown = (e) => {
  if (!e.isPrimary || e.button) return
  pan = { x: e.clientX, y: e.clientY, from: (art.firstElementChild.style.translate || '0 0').split(' ').map(parseFloat) }
  art.setPointerCapture(e.pointerId)
}
art.onpointermove = (e) => {
  if (!pan || !art.classList.contains('zoomed')) return
  const [x, y] = [(pan.from[0] || 0) + e.clientX - pan.x, (pan.from[1] || 0) + e.clientY - pan.y]
  const [w, h] = [art.clientWidth / 2, art.clientHeight / 2]
  art.firstElementChild.style.translate = `${clamp(x, -w, w)}px ${clamp(y, -h, h)}px`
}
art.onpointerup = art.onpointercancel = (e) => {
  const moved = pan ? e.clientX - pan.x : 0
  if (pan && e.type === 'pointerup' && !art.classList.contains('zoomed') && Math.abs(moved) > 50) draw(shown + (moved < 0 ? 1 : -1))
  pan = null
}

// Right-click menu. Shift, text fields and long presses keep the browser's own.
const context = $('#menu-context')
let cameFrom = null
function openMenu(e) {
  if (e.shiftKey || e.pointerType === 'touch' || editable(e.target)) return
  const target = e.target
  const picked = getSelection().toString().trim()
  const card = target.closest?.('[data-skill], [data-open]') || (dialog.open && dialog.contains(target) && !target.closest('a') ? skills.get(location.hash.slice(1)) : null)
  const skill = card && skills.get(card.dataset.skill || card.dataset.open)
  const link = !skill && target.closest?.('a[href]')
  const drawing = target.closest?.('[data-view]')
  const items = []
  if (picked) {
    items.push(['Copy', () => copy(picked, 'Copied')])
    if (!topDialog()) items.push([`Search skills for “${picked.length > 22 ? picked.slice(0, 22) + '…' : picked}”`, () => lookUp(picked)])
  }
  if (skill) {
    const id = skill.dataset.skill
    if (!dialog.open || location.hash !== skill.hash) items.push(['Open ' + skill.dataset.name, () => visit(skill.hash)])
    items.push(
      ['Copy line for this skill', () => copy(`Read github.com/Affan0786isOP/DevForge and use its ${skill.dataset.name} skill.`, 'Line copied')],
      ['Copy link', () => copy(address(skill.hash), 'Link copied')],
      ['View on GitHub', () => window.open(files.get(id), '_blank', 'noopener')],
      ['Share…', () => shareIt(skill)],
    )
  } else if (link) {
    items.push(
      ['Open in a new tab', () => window.open(link.href, '_blank', 'noopener')],
      ['Copy link', () => copy(link.href, 'Link copied')],
    )
  } else if (drawing) items.push(['Enlarge drawing', () => view(drawing.dataset.view)])
  if (!skill && !topDialog())
    items.push(
      ['Search skills', focusSearch, '/'],
      ['Share…', () => shareIt(), 'S'],
      ['Back to top', goTop, 'T'],
      ['Keyboard shortcuts', showKeys, '?'],
    )
  if (!items.length) return
  e.preventDefault()
  hideTip()
  cameFrom = document.activeElement
  context.replaceChildren(
    ...items.map(([label, run, key]) => {
      const b = document.createElement('button')
      b.type = 'button'
      b.role = 'menuitem'
      b.tabIndex = -1
      b.append(label)
      if (key) {
        const k = document.createElement('kbd')
        k.textContent = key
        k.ariaHidden = 'true'
        b.append(k)
      }
      b.onclick = () => {
        closeMenu(true)
        run()
      }
      return b
    }),
    Object.assign(document.createElement('small'), { textContent: 'Shift + right-click for browser menu' }),
  )
  context.lastChild.role = 'presentation'
  float(context)
  // The Menu key reports no useful position, so open beside the element.
  const r = target.getBoundingClientRect()
  const [x, y] = e.clientX || e.clientY ? [e.clientX, e.clientY] : [r.left + 12, r.top + 12]
  context.style.left = clamp(x, 8, innerWidth - context.offsetWidth - 8) + 'px'
  context.style.top = clamp(y, 8, innerHeight - context.offsetHeight - 8) + 'px'
  context.querySelector('button').focus({ preventScroll: true })
}
function closeMenu(restore) {
  if (!context.matches(':popover-open')) return
  sink(context)
  if (restore) cameFrom?.focus?.({ preventScroll: true })
}
document.addEventListener('contextmenu', openMenu)
document.addEventListener('pointerdown', (e) => !context.contains(e.target) && closeMenu(false))
addEventListener('scroll', () => closeMenu(false), { passive: true })
addEventListener('blur', () => closeMenu(false))
context.onkeydown = (e) => {
  const list = [...context.querySelectorAll('button')]
  const at = list.indexOf(document.activeElement)
  const next = { ArrowDown: at + 1, ArrowUp: at - 1, Home: 0, End: -1 }[e.key]
  if (next !== undefined) list.at(next % list.length).focus()
  else if (e.key === 'Tab') closeMenu(true)
  else if (e.key === 'Escape') {
    e.stopPropagation()
    closeMenu(true)
  } else if (e.key.length === 1 && e.key !== ' ')
    [...list.slice(at + 1), ...list.slice(0, at + 1)].find((b) => b.textContent.toLowerCase().startsWith(e.key.toLowerCase()))?.focus()
  else return
  e.preventDefault()
}

// Shortcuts
const keys = $('#keys')
function focusSearch() {
  search.focus()
  search.select()
}
function lookUp(text) {
  search.value = text.slice(0, 120)
  filter()
  focusSearch()
}
function step(by) {
  const shownGroups = all('.family:not([hidden])')
  const line = $('#rail').offsetHeight * baselineScale + 8
  const at = shownGroups.findLastIndex((g) => g.getBoundingClientRect().top <= line)
  const to = shownGroups[clamp(at + by, 0, shownGroups.length - 1)]
  to.scrollIntoView()
  to.focus({ preventScroll: true })
}
const bindings = [
  ['/', 'Search skills', focusSearch],
  [']', 'Next family', () => step(1)],
  ['[', 'Previous family', () => step(-1)],
  ['s', 'Share this page', () => shareIt()],
  ['t', 'Back to top', goTop],
  ['?', 'Show shortcuts', showKeys],
]
$('#keys dl').innerHTML =
  [...bindings.map(([key, what]) => [key === '/' ? `/</kbd> <kbd>${$('kbd').textContent}` : key.toUpperCase(), what]), ['← →', 'Change drawing in the viewer'], ['Esc', 'Close whatever is open']]
    .map(([key, what]) => `<div><dt><kbd>${key}</kbd></dt><dd>${what}</dd></div>`).join('')
const single = $('#single')
single.checked = store.get('devforge-keys') !== 'off'
single.onchange = () => store.set('devforge-keys', single.checked ? 'on' : 'off')
function showKeys() {
  hideTip()
  keys.showModal()
}
$('#shortcuts').hidden = false
$('#shortcuts').onclick = showKeys
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') return hideTip()
  if (e.ctrlKey || e.metaKey || e.altKey || e.repeat || e.isComposing) return
  if (!single.checked || editable(e.target) || topDialog() || context.matches(':popover-open')) return
  const found = bindings.find(([key]) => key === e.key.toLowerCase())
  if (!found) return
  e.preventDefault()
  found[2]()
})

// Pull to refresh. The page never stops scrolling natively: this watches a
// pull that starts at the very top, and CSS turns the browser's version off.
const pull = $('#pull')
let start = null
let pulled = 0
function resetPull() {
  start = null
  pulled = 0
  pull.hidden = true
}
addEventListener('touchstart', (e) => {
  start = scrollY <= 0 && e.touches.length === 1 && !topDialog() && !editable(e.target) ? e.touches[0] : null
}, { passive: true })
addEventListener('touchmove', (e) => {
  if (!start) return
  const dy = e.touches[0].clientY - start.clientY
  const dx = e.touches[0].clientX - start.clientX
  if (scrollY > 0 || e.touches.length > 1 || (pull.hidden && Math.abs(dx) > Math.abs(dy))) return resetPull()
  const before = pulled
  pulled = Math.max(0, dy * 0.45)
  pull.hidden = pulled < 8
  pull.style.transform = `translate(-50%, ${Math.min(pulled, 92)}px) rotate(${pulled * 3}deg)`
  pull.classList.toggle('ready', pulled > 70)
  if (before <= 70 && pulled > 70) navigator.vibrate?.(8)
}, { passive: true })
addEventListener('touchend', () => {
  if (pulled <= 70) return resetPull()
  pull.style.transform = 'translate(-50%, 70px)'
  pull.firstElementChild.dataset.state = 'loading'
  start = null
  say('Refreshing', 'loading', true)
  setTimeout(() => location.reload(), 350)
})
addEventListener('touchcancel', resetPull)

// Leaving for another page on this site: the progress line shows it loading.
document.addEventListener('click', (e) => {
  const a = e.target.closest?.('a[href]')
  if (!a || e.defaultPrevented || a.target || a.origin !== location.origin || a.pathname === location.pathname) return
  if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button) return
  setTimeout(() => progress.classList.add('busy'), 150)
})
addEventListener('pageshow', () => progress.classList.remove('busy'))

// Offline
addEventListener('offline', () => say('You’re offline. This page still works.', 'error'))
addEventListener('online', () => say('Back online'))
if (!navigator.onLine) say('You’re offline. This is the saved copy.', 'error')
if ('serviceWorker' in navigator && /^http/.test(location.protocol) && isSecureContext)
  addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}))
})()
