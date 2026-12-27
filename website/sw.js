// Written by build.js: the version and file list change with every build.
const VERSION = '__VERSION__'
const FILES = __FILES__
const base = new URL('./', location).pathname
const known = new Set(FILES.map((file) => base + file))
const saved = (path) => caches.match(path, { cacheName: VERSION })

addEventListener('install', (e) => {
  skipWaiting()
  e.waitUntil(
    caches.open(VERSION).then((cache) =>
      // One missing file must not cost visitors the rest.
      Promise.allSettled(FILES.map((file) => cache.add(new Request(base + file, { cache: 'reload' })))),
    ),
  )
})
addEventListener('activate', (e) => {
  e.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith('devforge-') && k !== VERSION).map((k) => caches.delete(k))))
      .then(() => clients.claim()),
  )
})
async function page(request, url) {
  const home = url.pathname === base
  if (home && url.search === '?saved') return (await saved(base)) ?? fetch(request)
  try {
    const response = await fetch(request)
    if (response.status < 500) return response
    const friendly = await saved(base + '500.html')
    return friendly ? new Response(friendly.body, { status: response.status, headers: friendly.headers }) : response
  } catch (error) {
    const spare = navigator.onLine
      ? await saved(base + 'connection.html')
      : ((home && (await saved(base))) || (await saved(base + 'offline.html')))
    if (spare) return spare
    throw error
  }
}
// Pages always come from the network first, so nobody is stuck on an old copy.
// Versioned files and fonts never change, so those come from the cache.
addEventListener('fetch', (e) => {
  const { request } = e
  const url = new URL(request.url)
  if (request.method !== 'GET' || url.origin !== location.origin) return
  if (request.mode === 'navigate') return e.respondWith(page(request, url))
  const key = url.pathname + url.search
  if (!known.has(key)) return
  e.respondWith(
    url.search || url.pathname.endsWith('.woff2')
      ? saved(key).then((hit) => hit ?? fetch(request))
      : fetch(request).catch(async (error) => {
          const hit = await saved(key)
          if (hit) return hit
          throw error
        }),
  )
})
