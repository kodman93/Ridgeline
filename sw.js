const CACHE = "ridgeline-v11";
const FILES = [
  "./", "index.html", "figures.js", "manifest.webmanifest", "icon-192.png", "icon-512.png",
  "fonts/barlow-latin-400-normal.woff2", "fonts/barlow-latin-500-normal.woff2", "fonts/barlow-latin-600-normal.woff2",
  "fonts/barlow-condensed-latin-500-normal.woff2", "fonts/barlow-condensed-latin-600-normal.woff2"
];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(k => k.startsWith("ridgeline-") && k !== CACHE).map(k => caches.delete(k))
  )).then(() => self.clients.claim()));
});

// Saved copy first, always: opens instantly with no service.
// When there is service, a fresh copy is fetched in the background for next time.
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  const key = e.request.mode === "navigate" ? "index.html" : e.request;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(key, { ignoreSearch: true });
    const refresh = fetch(e.request).then(r => {
      if (r && r.ok) c.put(key, r.clone());
      return r;
    }).catch(() => null);
    if (hit) { e.waitUntil(refresh); return hit; }
    return (await refresh) || Response.error();
  }));
});
