// Caches only public shell assets and the offline page. Tenant pages and API data never enter it.
// Everything is fetched without cookies, so the server cannot personalize what is stored.
const CACHE = "pnm-public-{{ version|escapejs }}";
const ASSETS = [{% for asset in assets %}"{{ asset|escapejs }}"{% if not forloop.last %}, {% endif %}{% endfor %}];
const anonymous = (url) => new Request(url, { credentials: "omit", cache: "reload" });
const stored = async (key) => (await caches.open(CACHE)).match(key, { ignoreVary: true });
self.addEventListener("install", (event) => event.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS.map(anonymous))).then(() => self.skipWaiting())));
// Removes every other cache of ours, including older ones that could hold a personalized page.
self.addEventListener("activate", (event) => event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith("pnm-") && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  if (request.mode === "navigate") {
    event.respondWith(fetch(request).catch(() => stored(ASSETS[0])));
  } else if (ASSETS.includes(new URL(request.url).pathname)) {
    event.respondWith(fetch(request).catch(() => stored(request)));
  }
});
