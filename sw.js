/* DIPMAPPER_SW_V41 (24.9.45) DIPMAPPER_SW_V40 (24.9.44) DIPMAPPER_SW_V39 (24.9.43) DIPMAPPER_SW_V38 (24.9.42) DIPMAPPER_SW_V37 (24.9.41) DIPMAPPER_SW_V36 (24.9.40) DIPMAPPER_SW_V35 (24.9.39) DIPMAPPER_SW_V34 (24.9.38) DIPMAPPER_SW_V33 (24.9.37) DIPMAPPER_SW_V32 (24.9.36) DIPMAPPER_SW_V31 (24.9.35) DIPMAPPER_SW_V30 (24.9.34) DIPMAPPER_SW_V29 (24.9.33) DIPMAPPER_SW_V28 (24.9.32) DIPMAPPER_SW_V27 (24.9.31: rebuilt flags and sources) DIPMAPPER_SW_V26 (24.9.30: new cache names for the new credit guard and styles) DIPMAPPER_SW_V25 (24.9.29: new cache names so every visitor fetches the new site-wide styles and scripts once)  DIPMAPPER_SW_V24 (23.46 images instant; supersedes DIPMAPPER_SW_V23 and V22) — always the latest site, offline copy of what you opened or saved.
   Pages and data: always asked fresh from the server (no 10-minute browser cache); the saved copy is used only when offline.
   Versioned scripts and styles (?v=…): served from cache – a new release changes the version, so they can never be stale.
   Never touches other websites: map tiles, photos, weather and ads always go straight to the network. */
const SHELL_CACHE = 'dipmapper-v47-shell';
const ASSET_CACHE = 'dipmapper-v47-assets';
const PAGE_CACHE = 'dipmapper-pages'; // also filled by the Save button (saved places work offline)
const KEEP = [SHELL_CACHE, ASSET_CACHE, PAGE_CACHE];
const SHELL = ['/', '/spots', '/saved.html', '/offline.html', '/ds2.css', '/fonts.css', '/icons.svg', '/icon-192.png'];
const MAX_ASSETS = 400;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL_CACHE).then(c => Promise.all(SHELL.map(u => fetch(u, { cache: 'no-cache' }).then(r => r.ok && c.put(u, r)).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.indexOf('dipmapper') === 0 && !KEEP.includes(k)).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
function trim(name, max) {
  return caches.open(name).then(c => c.keys().then(ks => ks.length > max ? Promise.all(ks.slice(0, ks.length - max).map(k => c.delete(k))) : 0));
}
function fresh(req, cacheName, key) {
  return fetch(req, { cache: 'no-cache' }).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(cacheName).then(c => c.put(key, copy)).then(() => trim(cacheName, cacheName === PAGE_CACHE ? 120 : MAX_ASSETS)); }
    return res;
  });
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;            // ads, tiles, APIs, photos: untouched
  if (url.pathname === '/sw.js' || url.pathname.endsWith('-status.json')) return;
  if (req.mode === 'navigate') {
    e.respondWith(fresh(req, PAGE_CACHE, url.pathname).catch(() => caches.match(url.pathname, { ignoreSearch: true })
      .then(r => r || caches.match(url.pathname + '.html'))
      .then(r => r || caches.match('/offline.html'))));
    return;
  }
  if (/\.(css|js|svg|png|webp|jpg|woff2|json)$/.test(url.pathname)) {
    const versioned = /(^|&)v=/.test(url.search.slice(1)) || /\.woff2$/.test(url.pathname);
    if (versioned) {
      e.respondWith(caches.open(ASSET_CACHE).then(c => c.match(req).then(hit => hit || fresh(req, ASSET_CACHE, req).catch(() => caches.match(req, { ignoreSearch: true })))));
    } else if (/\.(png|webp|jpg|svg)$/.test(url.pathname)) {
      e.respondWith(caches.open(ASSET_CACHE).then(c => c.match(req).then(hit => { const net = fresh(req, ASSET_CACHE, req).catch(() => hit); return hit || net; })));
    } else {
      e.respondWith(fresh(req, ASSET_CACHE, req).catch(() => caches.match(req, { ignoreSearch: true })));
    }
  }
});
