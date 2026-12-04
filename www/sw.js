/* Lagjja: punë pa internet (vetëm për versionin në ueb / Home Screen).
   Faqet: së pari nga rrjeti (që versioni i ri të vijë menjëherë), pa rrjet nga kopja e ruajtur.
   API-ja nuk ruhet këtu; aplikacioni i ruan vetë përgjigjet e fundit. */
const C = "lagjja-v1";
const CORE = ["./", "manifest.webmanifest", "apple-touch-icon.png", "icon-192.png", "vendor/leaflet.js", "privatesia", "kushtet"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(C).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const r = e.request;
  const u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/")) return;
  e.respondWith(
    (async () => {
      const c = await caches.open(C);
      try {
        const ctl = new AbortController();
        const t = setTimeout(() => ctl.abort(), r.mode === "navigate" ? 5000 : 8000);
        const res = await fetch(r, { signal: ctl.signal });
        clearTimeout(t);
        if (res.ok && res.type === "basic") c.put(r, res.clone());
        return res;
      } catch (err) {
        const hit = (await c.match(r, { ignoreSearch: true })) || (r.mode === "navigate" ? await c.match("./") : null);
        if (hit) return hit;
        throw err;
      }
    })()
  );
});
