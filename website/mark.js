import { readFileSync } from 'node:fs'

// The DevForge mark from favicon.svg, lit for a dark stage. Ids take a prefix
// so two copies can share a page.
const source = readFileSync(new URL('favicon.svg', import.meta.url), 'utf8')
const shape = (id) =>
  source
    .match(new RegExp(`d="([^"]+)" fill="url\\(#${id}\\)"`, 'g'))
    .map((m) => m.slice(3, m.indexOf('"', 3)))
const steel = shape('anvil')[0]
const slash = shape('slash')[0]
const [left, right] = shape('bracket')

// state: hot (home), missing (404), broken (500), cold (offline), apart (connection)
export function anvil(state = 'hot') {
  const cold = state === 'cold' || state === 'apart'
  const heat = cold ? '#3d5a78' : 'url(#hot)'
  const gap = state === 'apart' ? 70 : 0
  return `<svg viewBox="290 306 670 494" aria-hidden="true"><defs>
<linearGradient id="steel" x2="0" y2="1"><stop stop-color="#5d7c9b"/><stop offset=".3" stop-color="#2c4d70"/><stop offset="1" stop-color="#0d2745"/></linearGradient>
<linearGradient id="hot" x2="0" y2="1"><stop stop-color="#ffd08a"/><stop offset="1" stop-color="#ff6b0b"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#ff6b0b" stop-opacity=".75"/><stop offset="1" stop-color="#ff6b0b" stop-opacity="0"/></radialGradient>
<clipPath id="body"><path d="${steel}"/></clipPath></defs>
<path fill="url(#steel)" d="${steel}"/>
<g clip-path="url(#body)"><path fill="#86a0b8" opacity=".55" d="${shape('facet')[0]}"/>${cold ? '' : '<ellipse cx="620" cy="560" rx="300" ry="120" fill="url(#glow)"/>'}<path fill="${heat}" d="${shape('ember')[0]}"/>${state === 'hot' ? `<path class="flash" fill="#fff6e6" opacity="0" d="${shape('ember')[0]}"/>` : ''}</g>
<g fill="${cold ? '#9db1c6' : '#f4f6f8'}"><path transform="translate(${-gap})" d="${left}"/><path transform="translate(${gap})" d="${right}"/></g>
${state === 'missing' ? `<path fill="none" stroke="#ff8919" stroke-width="5" stroke-dasharray="16 11" d="${slash}"/>` : `<path class="slash" fill="${heat}" d="${slash}"/>`}
${state === 'broken' ? '<path fill="none" stroke="#ffd08a" stroke-width="9" stroke-linejoin="round" d="M640 582L600 624L648 660L612 704L636 748"/>' : ''}
${state === 'apart' ? '<path fill="none" stroke="#ff8919" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 18" d="M506 412H760"/>' : ''}</svg>`
}
