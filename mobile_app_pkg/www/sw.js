/* Lời Bản service worker.
 * - App shell + recorded broadcast audio are cached so Dictionary and
 *   Broadcast work without signal.
 * - AI endpoints (/api/*, /v1/*) are never cached: always network.
 * Bump VERSION whenever shipped files change.
 */
const VERSION = 'loiban-v82';
const SHELL = [
  './',
  './index.html',
  './manifest.json',
  './css/tokens.css',
  './css/base.css',
  './css/components.css',
  './css/government-theme.css',
  './css/pwa.css',
  './css/refine.css',
  './css/learn.css',
  './css/responsive.css',
  './js/web_bridge.js',
  './js/pwa.js',
  './js/data/lexicon.js',
  './js/mvnToRpa.js',
  './js/bundle.js',
  './js/vendor/qrcode.js',
  './icon.svg',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './logo_loi_ban.png',
  './logo_2026_d83c28.png',
  './trong_dong.svg',
  './audio/manifest.json',
];

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(VERSION);
    // cache: 'reload' skips the browser's HTTP cache, otherwise a new release could
    // be installed with yesterday's files.
    await cache.addAll(SHELL.map((u) => new Request(u, { cache: 'reload' })));
    // Recorded phrases: best effort, a missing file must not break install.
    try {
      const list = await (await fetch('./audio/manifest.json')).json();
      const files = list.map((e) => './audio/' + (e.filename || e.file)).filter(Boolean);
      await Promise.allSettled(files.map((f) => cache.add(f)));
    } catch (e) {}
  })());
});

// The page asks the waiting version to take over when the user taps "Tải lại".
self.addEventListener('message', (event) => {
  if (event.data === 'skipWaiting') self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/v1/')) return;
  // Range requests (audio seeking on Safari) go straight to the network.
  if (req.headers.has('range')) return;

  if (req.mode === 'navigate') {
    // Open instantly from the cached page: waiting on the network here meant a blank
    // screen for as long as the server took to wake up. The page is refreshed in the
    // background for next time; new releases arrive through a new VERSION (the app
    // then shows "Đã có phiên bản Lời Bản mới").
    event.respondWith((async () => {
      const cache = await caches.open(VERSION);
      const cached = (await cache.match(req, { ignoreSearch: true })) ||
        (await cache.match('./index.html'));
      const network = fetch(req).then((res) => {
        if (res.ok) cache.put('./index.html', res.clone());
        return res;
      });
      if (cached) {
        event.waitUntil(network.catch(() => {}));
        return cached;
      }
      return network;
    })());
    return;
  }

  // Static assets: cache first (ignoring ?v= cache-busters), refresh in background.
  event.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const cached = await cache.match(req, { ignoreSearch: true });
    const network = fetch(req).then((res) => {
      if (res.ok && res.type === 'basic') cache.put(req, res.clone());
      return res;
    }).catch(() => null);
    return cached || (await network) || new Response('', { status: 504 });
  })());
});
