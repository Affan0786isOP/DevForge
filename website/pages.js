import { readFileSync } from 'node:fs'
import { anvil } from './mark.js'

// Recovery pages carry their own styles, art and script, because the server
// that failed may not be able to send anything else.
const icons = readFileSync(new URL('components/animated-icons/icons.css', import.meta.url), 'utf8')
const logo = encodeURIComponent(readFileSync(new URL('favicon.svg', import.meta.url), 'utf8'))
export const css = (base) => `@font-face{font-family:Sofia;src:url(${base}fonts/sofia-sans.woff2);font-weight:100 900;font-display:swap}
@font-face{font-family:Display;src:url(${base}fonts/sofia-sans-extra-condensed.woff2);font-weight:100 900;font-display:swap}
@media (prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}
:root{color-scheme:dark;-webkit-tap-highlight-color:transparent}
*{box-sizing:border-box}[hidden]{display:none!important}
::selection{background:#ff6b0b;color:#041d3c}
body{margin:0;min-height:100svh;display:grid;grid-template-rows:auto 1fr;background:#020f21;color:#f4f6f8;font:450 18px/1.42 Sofia,Arial,sans-serif;overflow-wrap:anywhere;padding:max(10px,env(safe-area-inset-top)) max(6%,(100% - 1120px)/2) max(24px,env(safe-area-inset-bottom))}
.brand{display:inline-flex;align-items:center;gap:10px;min-height:44px;width:fit-content;color:inherit;text-decoration:none;font:850 28px/1 Display,Arial Narrow,sans-serif;letter-spacing:-.025em;view-transition-name:brand}
.brand img{width:40px;height:40px;background:#f4f6f8;border-radius:9px;padding:3px}`
const layout = `main{display:grid;grid-template-columns:1.1fr 1fr;gap:40px;align-items:center}
h1{font:850 clamp(56px,9vw,118px)/.9 Display,Arial Narrow,sans-serif;letter-spacing:-.03em;margin:0;text-wrap:balance}
p{margin:22px 0;max-width:32em;color:#dbe3eb}
main>svg{width:min(100%,420px);justify-self:center;overflow:visible;view-transition-name:anvil}
.actions{display:flex;flex-wrap:wrap;gap:8px 24px;align-items:center}
.actions a,.actions button,#guess a{min-height:48px;display:inline-flex;align-items:center;gap:.6em;font:inherit;font-weight:650;color:inherit;background:none;border:0;padding:0;cursor:pointer;text-underline-offset:.2em;text-decoration:underline 1px;touch-action:manipulation}
.actions .main{background:#ff6b0b;color:#041d3c;padding:0 1.2em;border-radius:4px;text-decoration:none}
form{display:flex;max-width:460px;margin:0 0 22px;background:#f4f6f8;border-radius:6px;overflow:hidden}
form:focus-within{outline:3px solid #ff8919;outline-offset:3px}
input{flex:1;min-width:0;font:inherit;border:0;padding:0 16px;background:none;color:#041d3c;color-scheme:light;outline:none}
input::placeholder{color:#425264;opacity:1}
form button{font:inherit;font-weight:700;border:0;background:#ff6b0b;color:#041d3c;min-height:52px;padding:0 18px;cursor:pointer}
form button:focus-visible{outline:3px solid #041d3c;outline-offset:-5px}
a:focus-visible,.actions button:focus-visible{outline:3px solid #ff8919;outline-offset:4px;border-radius:4px}
small{display:block;color:#b4c3d3;font-size:14px;margin-top:22px}
@media (hover:hover) and (pointer:fine){.main:hover,form button:hover{background:#ff8919!important}.actions a:not(.main):hover,#guess a:hover{text-decoration:underline 2px #ff6b0b}}
@media (prefers-reduced-motion:no-preference){.trying main>svg{animation:strike .7s cubic-bezier(.23,1,.32,1) infinite;transform-origin:50% 100%}@keyframes strike{20%{transform:translateY(8px) scale(1.03,.95)}45%{transform:none}}}
@media (width<768px){main{grid-template-columns:1fr;align-content:center;gap:36px;padding:28px 0}main>svg{width:min(62vw,260px);justify-self:start;order:-1}body{font-size:17px}}
${icons}`

const script = (base, name) => `const base=${JSON.stringify(base)},again=document.querySelector('#again')
function retry(){document.documentElement.classList.add('trying')
if(again)again.innerHTML='<i aria-hidden="true" class="cf-state-icon" data-state="loading"></i> Trying again'
setTimeout(()=>{location.pathname.endsWith('/${name}.html')?location.replace(base):location.reload()},400)}
if(again){again.hidden=false;again.onclick=retry}
addEventListener('pageshow',e=>{if(e.persisted)location.reload()})
const back=document.querySelector('#back')
if(back&&history.length>1){back.hidden=false;back.onclick=()=>history.back()}`

const pages = {
  404: {
    title: 'Page not found',
    state: 'missing',
    h1: 'This page isn’t here.',
    text: 'The address may be mistyped, or the page may have moved.',
    noRetry: true,
  },
  500: {
    title: 'Server error',
    state: 'broken',
    h1: 'Something broke on our side.',
    text: 'You didn’t cause it. Try again in a moment.',
    // Vercel fills these in when it serves the page for a platform error.
    after: '<small id="trace">Error ::vercel:ERROR_CODE:: · Request ::vercel:REQUEST_ID::</small>',
    code: "const trace=document.querySelector('#trace');if(trace.textContent.includes('::'))trace.hidden=true",
  },
  offline: {
    title: 'You’re offline',
    state: 'cold',
    h1: 'You’re offline.',
    text: 'This page will load by itself when your connection returns. The skill catalogue is saved on this device.',
    home: 'Open the saved catalogue',
    code: "addEventListener('online',retry)",
  },
  connection: {
    title: 'Can’t reach DevForge',
    state: 'apart',
    h1: 'Can’t reach DevForge.',
    text: 'You seem to be online, but the site isn’t answering. Check any VPN or firewall, then try again.',
    home: 'Open the saved catalogue',
    saved: true,
    code: "addEventListener('online',retry)",
  },
}
export const names = Object.keys(pages)
export function page(name, base, ids) {
  const it = pages[name]
  const home = base + (it.saved ? '?saved' : '')
  const search = `<div id="guess" hidden><p>Were you looking for <a translate="no"></a>?</p></div>
<form action="${base}"><input type="search" name="q" aria-label="Search skills" placeholder="Search the skills" autocomplete="off"><button>Search</button></form>`
  // Offer the skill whose name is in the address, if there is one.
  const guess = `const ids=${JSON.stringify(ids)},words=decodeURI(location.pathname).toLowerCase().split('/').filter(Boolean)
const hit=words.reverse().map(w=>ids.find(id=>id===w.replace(/\\.(html|md)$/,''))).find(Boolean)
if(hit){const g=document.querySelector('#guess'),a=g.querySelector('a');a.textContent=hit;a.href=base+'#'+hit;g.hidden=false}`
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${it.title} — DevForge</title><meta name="robots" content="noindex"><meta name="theme-color" content="#020F21">
<link rel="icon" href="${base}favicon.png"><style>${css(base)}
${layout}</style></head>
<body><header><a class="brand" translate="no" href="${base}"><img src="data:image/svg+xml,${logo}" alt="">DevForge</a></header>
<main><div><h1>${it.h1}</h1><p>${it.text}</p>${it.noRetry ? search : ''}
<div class="actions">${it.noRetry ? '' : '<button hidden class="main" id="again">Try again</button>'}<a href="${home}">${it.home ?? 'Browse the skills'}</a><button hidden id="back">Go back</button></div>${it.after ?? ''}</div>
${anvil(it.state)}</main>
<script>${script(base, name)}
${it.noRetry ? guess : it.code}</script></body></html>`
}
