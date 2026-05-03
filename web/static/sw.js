const CACHE_NAME = "poultry-mobile-v1";
const APP_SHELL = [
    "/mobile",
    "/static/mobile.css",
    "/static/mobile.js",
    "/static/manifest.json"
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL))
    );
});

self.addEventListener("fetch", (event) => {
    const requestUrl = new URL(event.request.url);
    if (requestUrl.pathname.startsWith("/static/") || requestUrl.pathname === "/mobile") {
        event.respondWith(
            caches.match(event.request).then((cached) => cached || fetch(event.request))
        );
    }
});
