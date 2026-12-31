const CACHE_VERSION = "pelvic-neck-v2.2.0";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./styles.css",
  "./app.js",
  "./data/program-data.js",
  "./data/illustrations.js",
  "./data/plates/ex01.webp",
  "./data/plates/ex02.webp",
  "./data/plates/ex03.webp",
  "./data/plates/ex04.webp",
  "./data/plates/ex05.webp",
  "./data/plates/ex06.webp",
  "./data/plates/ex07.webp",
  "./data/plates/ex08.webp",
  "./data/plates/ex09.webp",
  "./data/plates/ex10.webp",
  "./data/plates/ex11.webp",
  "./data/plates/ex12.webp",
  "./data/plates/ex13.webp",
  "./data/plates/ex14.webp",
  "./data/plates/ex15.webp",
  "./data/plates/ex16.webp",
  "./data/plates/ex17.webp",
  "./data/plates/ex18.webp",
  "./data/plates/ex19.webp",
  "./manifest.webmanifest",
  "./assets/fonts/fonts.css",
  "./assets/fonts/ibm-plex-arabic-arabic-400.woff2",
  "./assets/fonts/ibm-plex-arabic-latin-400.woff2",
  "./assets/fonts/ibm-plex-arabic-arabic-500.woff2",
  "./assets/fonts/ibm-plex-arabic-latin-500.woff2",
  "./assets/fonts/ibm-plex-arabic-arabic-600.woff2",
  "./assets/fonts/ibm-plex-arabic-latin-600.woff2",
  "./assets/fonts/ibm-plex-arabic-arabic-700.woff2",
  "./assets/fonts/ibm-plex-arabic-latin-700.woff2",
  "./assets/icons/favicon.svg",
  "./assets/icons/icon-192.png",
  "./assets/icons/icon-512.png",
  "./assets/icons/maskable-512.png",
  "./assets/icons/apple-touch-icon.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) => cache.addAll(CORE_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.startsWith("pelvic-neck-") && key !== CACHE_VERSION)
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;

  // Navigation requests fall back to cached index.html for full offline support.
  if (event.request.mode === "navigate") {
    event.respondWith(
      caches.match("./index.html").then((cached) => {
        if (cached) {
          fetch(event.request)
            .then((res) => {
              if (res && res.ok) caches.open(CACHE_VERSION).then((c) => c.put("./index.html", res.clone()));
            })
            .catch(() => {});
          return cached;
        }
        return fetch(event.request).catch(() => caches.match("./"));
      })
    );
    return;
  }

  // Cache-first for all static app assets (fonts, images, SVGs, JS, CSS).
  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request).then((response) => {
        if (response && response.ok && response.type === "basic") {
          const clone = response.clone();
          caches.open(CACHE_VERSION).then((cache) => cache.put(event.request, clone));
        }
        return response;
      });
    })
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});
