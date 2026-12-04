/* Lagjja: serveri në Cloudflare (Worker + D1).
 *
 * Shërben aplikacionin (www/) si skedarë statikë dhe API-n e vogël të komunitetit:
 * vota, "Çka sheh në terren", postime, komente, raportime dhe titujt e lajmeve.
 * Pa llogari: pajisja dërgon një ID të rastësishme (X-Lagjja-Device) që ruhet vetëm si hash.
 * Nuk ruhen IP, emra apo email. Leximet ruhen në cache 30–300 sekonda, ndaj databaza lexohet pak.
 */

const PRIV = /(\+?\d[\d\s\-\/.]{7,}\d)|([\w.+-]+@[\w-]+\.[\w.]+)/;
const LINK = /https?:\/\/|www\./i;
const PCAT = ["njoftim", "humbur", "kafshe", "vullnet", "ndihme", "ngjarje", "infra"];
const RCAT = ["rruge", "ndricim", "mbeturina", "kanalizim", "gjelber", "tjeter"];
const POST_TTL_DAYS = { humbur: 30, kafshe: 30, ngjarje: 30 }; // të tjerat: 180 ditë
const LIMIT = { post: 5, comment: 30, vote: 300, flag: 20, report: 5 }; // në ditë, për pajisje
const HIDE_AT = 3; // postimi/komenti fshihet pas 3 raportimeve
const DAY = 86400000;

const ID = /^[\w.-]{3,48}$/;
const HOOD = /^[a-z0-9-]{2,32}$/;

/* ---------- ndihmës ---------- */
const ALLOWED_ORIGINS = [/^capacitor:\/\/localhost$/, /^https?:\/\/localhost(:\d+)?$/, /^http:\/\/127\.0\.0\.1(:\d+)?$/, /^https:\/\/[\w.-]+\.workers\.dev$/, /^https:\/\/[\w.-]+\.pages\.dev$/];
function cors(req) {
  const o = req.headers.get("Origin") || "";
  const ok = ALLOWED_ORIGINS.some((r) => r.test(o));
  return ok ? { "Access-Control-Allow-Origin": o, "Access-Control-Allow-Headers": "Content-Type, X-Lagjja-Device", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", Vary: "Origin" } : {};
}
function json(req, data, status = 200, maxAge = 0) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": maxAge ? `public, max-age=${maxAge}` : "no-store", ...cors(req) },
  });
}
const err = (req, msg, status = 400) => json(req, { error: msg }, status);

async function deviceHash(req, env) {
  const raw = (req.headers.get("X-Lagjja-Device") || "").trim();
  if (!/^[A-Za-z0-9-]{16,64}$/.test(raw)) return null;
  const data = new TextEncoder().encode((env.SALT || "lagjja") + ":" + raw);
  const h = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(h)].slice(0, 16).map((b) => b.toString(16).padStart(2, "0")).join("");
}
/* Etiketë anonime e autorit (vetëm për bllokim): nuk kthehet në ID të pajisjes */
async function tagRows(rows) {
  return Promise.all(rows.map(async ({ device, ...r }) => {
    const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("a:" + device));
    r.a = [...new Uint8Array(h)].slice(0, 5).map((b) => b.toString(16).padStart(2, "0")).join("");
    return r;
  }));
}
async function airPrishtina(env) {
  if (!env.IQAIR_KEY) return { on: false };
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS air (id INTEGER PRIMARY KEY, at INTEGER NOT NULL, data TEXT NOT NULL)").run();
  const row = await env.DB.prepare("SELECT at, data FROM air WHERE id = 1").first();
  const now = Date.now();
  if (row && now - row.at < 30 * 60 * 1000) return JSON.parse(row.data);
  try {
    const r = await fetch(`https://api.airvisual.com/v2/nearest_city?lat=42.6629&lon=21.1655&key=${encodeURIComponent(env.IQAIR_KEY)}`, { headers: { Accept: "application/json" } });
    const j = await r.json();
    const pol = j && j.status === "success" && j.data && j.data.current && j.data.current.pollution;
    if (!pol || typeof pol.aqius !== "number") throw new Error("pa të dhëna");
    const out = { on: true, city: j.data.city, aqi: pol.aqius, main: pol.mainus, ts: pol.ts, src: "IQAir" };
    await env.DB.prepare("INSERT INTO air (id, at, data) VALUES (1, ?1, ?2) ON CONFLICT(id) DO UPDATE SET at = ?1, data = ?2").bind(now, JSON.stringify(out)).run();
    return out;
  } catch (e) {
    return row ? { ...JSON.parse(row.data), stale: true } : { on: false };
  }
}
const today = () => new Date().toISOString().slice(0, 10);

async function allow(env, dev, kind) {
  const d = today();
  const r = await env.DB.prepare("INSERT INTO limits (device, day, kind, n) VALUES (?1, ?2, ?3, 1) ON CONFLICT(device, day, kind) DO UPDATE SET n = n + 1 RETURNING n").bind(dev, d, kind).first();
  return (r?.n || 0) <= LIMIT[kind];
}

function cleanText(s, max) {
  if (typeof s !== "string") return null;
  const t = s.replace(/\s+/g, " ").trim();
  if (!t || t.length > max) return null;
  return t;
}

/* Lexim me cache (Cache API e Cloudflare): shumë përdorues, një pyetje në databazë. */
async function cached(req, ctx, maxAge, build) {
  const cache = caches.default;
  const key = new Request(new URL(req.url).toString(), { method: "GET" });
  let res = await cache.match(key);
  if (res) {
    res = new Response(res.body, res);
    for (const [k, v] of Object.entries(cors(req))) res.headers.set(k, v);
    return res;
  }
  const data = await build();
  const out = json(req, data, 200, maxAge);
  const toCache = new Response(JSON.stringify(data), { headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": `public, max-age=${maxAge}` } });
  ctx.waitUntil(cache.put(key, toCache));
  return out;
}

/* Pas një shkrimi, fshihet leximi i ruajtur në cache, që të tjerët ta shohin menjëherë. */
function purge(ctx, url, path) {
  ctx.waitUntil(caches.default.delete(new Request(new URL(path, url.origin).toString(), { method: "GET" })));
}

/* ---------- API ---------- */
async function api(req, env, ctx, url) {
  const p = url.pathname.replace(/\/+$/, "");
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });

  if (p === "/api/health") return json(req, { ok: true, salt: !!env.SALT, time: new Date().toISOString() });

  /* Numrat e votave për disa projekte njëherësh */
  if (p === "/api/counts" && req.method === "GET") {
    const ids = (url.searchParams.get("ids") || "").split(",").filter((x) => ID.test(x)).slice(0, 60);
    if (!ids.length) return json(req, {});
    return cached(req, ctx, 60, async () => {
      const q = ids.map((_, i) => "?" + (i + 1)).join(",");
      const out = {};
      for (const id of ids) out[id] = { up: 0, down: 0, nuk: 0, po: 0, kryer: 0 };
      const v = await env.DB.prepare(`SELECT project, v, COUNT(*) n FROM votes WHERE project IN (${q}) GROUP BY project, v`).bind(...ids).all();
      for (const r of v.results) out[r.project][r.v === 1 ? "up" : "down"] = r.n;
      const f = await env.DB.prepare(`SELECT project, k, COUNT(*) n FROM field WHERE project IN (${q}) GROUP BY project, k`).bind(...ids).all();
      for (const r of f.results) out[r.project][r.k] = r.n;
      return out;
    });
  }

  /* Ajri në Prishtinë nga IQAir (vetëm kur çelësi IQAIR_KEY është vendosur). Një thirrje në 30 min për gjithë përdoruesit. */
  if (p === "/api/air" && req.method === "GET") {
    return cached(req, ctx, 600, () => airPrishtina(env));
  }

  /* Titujt e lajmeve (mbushen nga detyra e planifikuar) */
  if (p === "/api/news" && req.method === "GET") {
    return cached(req, ctx, 300, async () => {
      const r = await env.DB.prepare("SELECT t, s, z, d, h, u FROM news WHERE z = 1 OR ts <= ?1 ORDER BY d DESC, h DESC LIMIT 80").bind(Date.now() - MIN_AGE_H * 3600000).all();
      return { at: new Date().toISOString(), items: r.results };
    });
  }

  /* Postimet e komunitetit */
  if (p === "/api/posts" && req.method === "GET") {
    const hood = url.searchParams.get("hood") || "";
    if (!HOOD.test(hood)) return err(req, "Lagjja nuk është e saktë");
    return cached(req, ctx, 30, async () => {
      const now = Date.now();
      const r = await env.DB.prepare(
        "SELECT p.id, p.hood, p.scope, p.cat, p.body, p.ts, p.device, (SELECT COUNT(*) FROM comments c WHERE c.target = 'p:' || p.id AND c.hidden = 0) com FROM posts p WHERE p.hidden = 0 AND p.exp > ?2 AND (p.hood = ?1 OR p.scope = 'qytet') ORDER BY p.ts DESC LIMIT 40"
      ).bind(hood, now).all();
      return tagRows(r.results);
    });
  }

  if (p === "/api/comments" && req.method === "GET") {
    const target = url.searchParams.get("target") || "";
    if (!/^[pj]:[\w.-]{1,48}$/.test(target)) return err(req, "Objekti nuk është i saktë");
    return cached(req, ctx, 20, async () => {
      const r = await env.DB.prepare("SELECT id, body, ts, device FROM comments WHERE target = ?1 AND hidden = 0 ORDER BY ts DESC LIMIT 50").bind(target).all();
      return tagRows(r.results);
    });
  }

  if (req.method !== "POST") return err(req, "Nuk u gjet", 404);

  /* Të gjitha shkrimet kërkojnë ID të pajisjes */
  const dev = await deviceHash(req, env);
  if (!dev) return err(req, "Mungon ID e pajisjes", 401);
  let b;
  try { b = await req.json(); } catch { return err(req, "Të dhënat nuk janë JSON"); }
  const now = Date.now();

  if (p === "/api/vote") {
    if (!ID.test(b.project || "") || ![1, -1, 0].includes(b.v)) return err(req, "Vota nuk është e saktë");
    if (!(await allow(env, dev, "vote"))) return err(req, "Ke arritur kufirin e ditës", 429);
    if (b.v === 0) await env.DB.prepare("DELETE FROM votes WHERE project = ?1 AND device = ?2").bind(b.project, dev).run();
    else await env.DB.prepare("INSERT INTO votes (project, device, v, ts) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(project, device) DO UPDATE SET v = excluded.v, ts = excluded.ts").bind(b.project, dev, b.v, now).run();
    return json(req, { ok: true });
  }

  if (p === "/api/field") {
    if (!ID.test(b.project || "") || !["nuk", "po", "kryer", ""].includes(b.k)) return err(req, "Zgjedhja nuk është e saktë");
    if (!(await allow(env, dev, "vote"))) return err(req, "Ke arritur kufirin e ditës", 429);
    if (!b.k) await env.DB.prepare("DELETE FROM field WHERE project = ?1 AND device = ?2").bind(b.project, dev).run();
    else await env.DB.prepare("INSERT INTO field (project, device, k, ts) VALUES (?1, ?2, ?3, ?4) ON CONFLICT(project, device) DO UPDATE SET k = excluded.k, ts = excluded.ts").bind(b.project, dev, b.k, now).run();
    return json(req, { ok: true });
  }

  if (p === "/api/posts") {
    const body = cleanText(b.body, 500);
    if (!body || body.length < 3) return err(req, "Shkruaj të paktën 3 shkronja");
    if (!HOOD.test(b.hood || "") || !["lagje", "qytet"].includes(b.scope) || !PCAT.includes(b.cat)) return err(req, "Të dhënat nuk janë të sakta");
    if (PRIV.test(body)) return err(req, "Hiq numrat e telefonit ose email-et");
    if (LINK.test(body)) return err(req, "Lidhjet nuk lejohen në postime");
    if (!(await allow(env, dev, "post"))) return err(req, "Ke arritur kufirin: 5 postime në ditë", 429);
    const exp = now + (POST_TTL_DAYS[b.cat] || 180) * DAY;
    const r = await env.DB.prepare("INSERT INTO posts (hood, scope, cat, body, device, ts, exp) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7) RETURNING id").bind(b.hood, b.scope, b.cat, body, dev, now, exp).first();
    purge(ctx, url, "/api/posts?hood=" + encodeURIComponent(b.hood));
    return json(req, { ok: true, id: r.id });
  }

  if (p === "/api/comments") {
    const body = cleanText(b.body, 280);
    if (!body) return err(req, "Komenti është bosh ose shumë i gjatë");
    if (!/^[pj]:[\w.-]{1,48}$/.test(b.target || "")) return err(req, "Objekti nuk është i saktë");
    if (PRIV.test(body)) return err(req, "Pa numra telefoni ose email në komente");
    if (LINK.test(body)) return err(req, "Lidhjet nuk lejohen në komente");
    if (!(await allow(env, dev, "comment"))) return err(req, "Ke arritur kufirin e ditës", 429);
    const r = await env.DB.prepare("INSERT INTO comments (target, body, device, ts) VALUES (?1, ?2, ?3, ?4) RETURNING id").bind(b.target, body, dev, now).first();
    purge(ctx, url, "/api/comments?target=" + encodeURIComponent(b.target));
    return json(req, { ok: true, id: r.id });
  }

  if (p === "/api/delete-me") {
    // Fshin gjithçka të lidhur me këtë pajisje (politika e privatësisë, pika 7).
    const st = ["DELETE FROM votes WHERE device = ?1", "DELETE FROM field WHERE device = ?1", "DELETE FROM posts WHERE device = ?1", "DELETE FROM comments WHERE device = ?1", "DELETE FROM reports WHERE device = ?1", "DELETE FROM flags WHERE device = ?1", "DELETE FROM limits WHERE device = ?1"];
    const rs = await env.DB.batch(st.map((q) => env.DB.prepare(q).bind(dev)));
    const n = rs.reduce((a, r) => a + (r.meta?.changes || 0), 0);
    return json(req, { ok: true, deleted: n });
  }

  if (p === "/api/flag") {
    const m = /^(post|comment):(\d{1,12})$/.exec(b.item || "");
    if (!m) return err(req, "Objekti nuk është i saktë");
    if (!(await allow(env, dev, "flag"))) return err(req, "Ke arritur kufirin e ditës", 429);
    const ins = await env.DB.prepare("INSERT OR IGNORE INTO flags (item, device, ts) VALUES (?1, ?2, ?3)").bind(b.item, dev, now).run();
    if (ins.meta.changes) {
      const t = m[1] === "post" ? "posts" : "comments";
      await env.DB.prepare(`UPDATE ${t} SET flags = flags + 1, hidden = CASE WHEN flags + 1 >= ?2 THEN 1 ELSE hidden END WHERE id = ?1`).bind(Number(m[2]), HIDE_AT).run();
    }
    return json(req, { ok: true });
  }

  if (p === "/api/reports") {
    const body = cleanText(b.body || "", 500) || "";
    if (!HOOD.test(b.hood || "") || !RCAT.includes(b.cat)) return err(req, "Të dhënat nuk janë të sakta");
    if (PRIV.test(body)) return err(req, "Hiq numrat e telefonit ose email-et nga përshkrimi");
    const lat = typeof b.lat === "number" && Math.abs(b.lat - 42.66) < 0.3 ? Math.round(b.lat * 1e4) / 1e4 : null;
    const lon = typeof b.lon === "number" && Math.abs(b.lon - 21.16) < 0.3 ? Math.round(b.lon * 1e4) / 1e4 : null;
    if (!(await allow(env, dev, "report"))) return err(req, "Ke arritur kufirin: 5 raportime në ditë", 429);
    const r = await env.DB.prepare("INSERT INTO reports (hood, cat, body, lat, lon, device, ts) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7) RETURNING id").bind(b.hood, b.cat, body, lat, lon, dev, now).first();
    return json(req, { ok: true, id: r.id });
  }

  return err(req, "Nuk u gjet", 404);
}

/* ---------- Lajmet: çdo orë (Ligji 08/L-205: vetëm titull + lidhje, media pas 12 orësh) ---------- */
const NEWS_SOURCES = [
  { s: "Komuna e Prishtinës", url: "https://prishtina.rks-gov.net/feed/?post_type=news", kind: "rss", z: 1 },
  { s: "KALLXO.com", url: "https://kallxo.com/feed/", kind: "rss", z: 0 },
  { s: "Klan Kosova", url: "https://klankosova.tv/sitemap/news.xml", kind: "newsmap", z: 0 },
  { s: "Nacionale", url: "https://www.nacionale.com/sq/xk/rss.xml", kind: "rss", z: 0 },
  { s: "ATV", url: "https://atvlive.tv/feed", kind: "rss", z: 0 },
  { s: "Vox Kosova", url: "https://voxkosova.com/sq/rss.xml", kind: "rss", z: 0 },
  { s: "Koha", url: "https://www.koha.net/rss", kind: "atom", z: 0 },
  { s: "Telegrafi", url: "https://telegrafi.com/feeds/feed.rss", kind: "rss", z: 0 },
];
const PRISHTINA = /prishtin|kryeqytet/i;
const KRONIKA = /aksident|humb(i|ën)? jetën|vdes|djeg|vdiq|vdekje|vrar|vras|plagos|lëndo|lëndua|sulm|rrah|therr|dhun|kërcën|armë|arrest|ndalohet|mbajtje|burg|dënua|dënim|gjykat|prokurori|vjedh|grabit|drog|kontraband|zjarr|trafikim|kidnap|rrëmb|pa shenja jete|i pajetë|e pajetë|vetëvra|helmua|mbyt/i;
const MIN_AGE_H = 12;

const unCdata = (s) => (s || "").replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1").replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#0?39;|&apos;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&#8211;/g, "–").replace(/&#8217;/g, "’").replace(/\s+/g, " ").trim();
const tag = (x, t) => { const m = new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`, "i").exec(x); return m ? unCdata(m[1]) : ""; };

function parseFeed(xml, kind) {
  const rows = [];
  if (kind === "atom") {
    for (const e of xml.match(/<entry[\s>][\s\S]*?<\/entry>/g) || []) {
      const href = /<link[^>]*href="([^"]+)"/.exec(e);
      rows.push({ t: tag(e, "title"), u: href ? href[1] : "", d: tag(e, "published") || tag(e, "updated") });
    }
  } else if (kind === "newsmap") {
    for (const e of xml.match(/<url>[\s\S]*?<\/url>/g) || []) rows.push({ t: tag(e, "news:title"), u: tag(e, "loc"), d: tag(e, "news:publication_date") });
  } else {
    for (const e of xml.match(/<item[\s>][\s\S]*?<\/item>/g) || []) rows.push({ t: tag(e, "title"), u: tag(e, "link"), d: tag(e, "pubDate") || tag(e, "pubdate") });
  }
  return rows.filter((r) => r.t && r.u && r.d);
}

const KS = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Belgrade", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false });
function ksParts(date) {
  const o = Object.fromEntries(KS.formatToParts(date).map((x) => [x.type, x.value]));
  return { d: `${o.year}-${o.month}-${o.day}`, h: `${o.hour === "24" ? "00" : o.hour}:${o.minute}` };
}

async function refreshNews(env) {
  const now = Date.now();
  const rows = [];
  for (const src of NEWS_SOURCES) {
    try {
      const r = await fetch(src.url, { headers: { "User-Agent": "Lagjja/1.0 (lexues RSS)" }, redirect: "manual", cf: { cacheTtl: 300 } });
      const xml = await r.text();
      for (const it of parseFeed(xml, src.kind)) {
        const when = new Date(it.d);
        if (isNaN(when)) continue;
        if (src.z) { if (!it.u.startsWith("https://prishtina.rks-gov.net/")) continue; }
        else {
          // Kandidati ruhet menjëherë (feed-et si Telegrafi mbajnë vetëm ~2 orë lajme), por /api/news
          // e shfaq vetëm pasi të kalojnë MIN_AGE_H orë nga publikimi (Ligji 08/L-205, neni 6.2.3).
          if (!PRISHTINA.test(it.t) || KRONIKA.test(it.t)) continue;
        }
        rows.push({ ...it, ...ksParts(when), s: src.s, z: src.z, ts: when.getTime() });
      }
    } catch (e) { console.log("burimi dështoi", src.s, String(e)); }
  }
  const stmts = rows.map((x) => env.DB.prepare("INSERT INTO news (u, t, s, z, d, h, ts) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7) ON CONFLICT(u) DO UPDATE SET t = excluded.t").bind(x.u, x.t, x.s, x.z, x.d, x.h, x.ts));
  stmts.push(env.DB.prepare("DELETE FROM news WHERE ts < ?1").bind(now - 120 * DAY));
  stmts.push(env.DB.prepare("DELETE FROM posts WHERE exp < ?1").bind(now));
  stmts.push(env.DB.prepare("DELETE FROM limits WHERE day < ?1").bind(new Date(now - 3 * DAY).toISOString().slice(0, 10)));
  await env.DB.batch(stmts);
  return rows.length;
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname.startsWith("/api/")) {
      try { return await api(req, env, ctx, url); }
      catch (e) { console.log(String(e)); return err(req, "Gabim në server. Provo përsëri.", 500); }
    }
    return env.ASSETS.fetch(req);
  },
  async scheduled(_ev, env, ctx) {
    ctx.waitUntil(refreshNews(env));
  },
};
export { parseFeed, refreshNews };
