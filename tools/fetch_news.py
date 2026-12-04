"""Të rejat në Prishtinë: njoftimet e Komunës dhe titujt e mediave.

Baza ligjore (Ligji Nr. 08/L-205 për të drejtën e autorit, GZ Nr. 22, 12.10.2023):
- Neni 6.1: tekstet zyrtare administrative nuk mbrohen (njoftimet e Komunës).
- Neni 6.2.3: lajmet e ditës si fakte nuk mbrohen; raportimet e zakonshme të medieve
  riprodhohen vetëm pasi kanë kaluar së paku 12 orë nga publikimi.
- Neni 76.2: e drejta e botuesve të shtypit nuk vlen për hiperlidhjet dhe për fjalë
  individuale ose ekstrakte shumë të shkurtra.
Prandaj për mediat ruhen VETËM titulli, emri i medias, data dhe lidhja, dhe vetëm pas
12 orësh. Nuk kopjohet teksti, as fotot. Merren titujt që përmendin Prishtinën, pa kronikë të zezë.

Burimet: RSS zyrtar i Komunës (lloji "news") dhe RSS-të e mediave në MEDIA.
Ekzekutohet çdo ditë (p.sh. nga tools/update_data.sh); lajmet e reja bashkohen
me të vjetrat në data/lajme.json dhe mbahen 120 ditë.

Përdorimi: python3 tools/fetch_news.py
"""
import datetime as dt
import email.utils
import json
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
from pathlib import Path

FEED = "https://prishtina.rks-gov.net/feed/?post_type=news"
# (emri i medias, adresa, lloji). Të verifikuara më 3.12.2026: robots.txt lejon lexuesit e zakonshëm.
# Gazeta Express nuk është këtu: RSS-ja e saj mbrohet nga Cloudflare dhe nuk lexohet automatikisht.
# Nacionale: robots.txt kthen 403, por RSS-në e publikon vetë në /sq/xk/rss.xml.
MEDIA = [
    ("KALLXO.com", "https://kallxo.com/feed/", "rss"),
    ("Klan Kosova", "https://klankosova.tv/sitemap/news.xml", "newsmap"),
    ("Nacionale", "https://www.nacionale.com/sq/xk/rss.xml", "rss"),
    ("ATV", "https://atvlive.tv/feed", "rss"),
    ("Vox Kosova", "https://voxkosova.com/sq/rss.xml", "rss"),
    # Koha: robots.txt dhe faqet e tjera kërkojnë verifikim Cloudflare; përdoret vetëm /rss që e publikon vetë (Atom).
    ("Koha", "https://www.koha.net/rss", "atom"),
    # Telegrafi: robots.txt lejon /feeds/feed.rss (RSS që e shpall vetë), verifikuar më 5.12.2026.
    ("Telegrafi", "https://telegrafi.com/feeds/feed.rss", "rss"),
]
PRISHTINA = re.compile(r"prishtin|kryeqytet", re.I)
# Të gjitha lajmet për Prishtinën, përveç kronikës së zezë (NOT_DAILY). DAILY mbahet për filtrim të mundshëm më vonë.
DAILY = re.compile(r"\bujë|\buji|\bujit|rrym|keds|\bkru\b|rrug|trafik|autobus|transport|mbeturin|ndot|ajri|ngroh|termokos|shkoll|çerdh|punime|mbyll|parkim|kanaliz|reshje|borë|bora|vërshim|ndriçim|\bpark|semafor|qarkullim", re.I)
NOT_DAILY = re.compile(r"aksident|humb(i|ën)? jetën|vdes|djeg|vdiq|vdekje|vrar|vras|plagos|lëndo|lëndua|sulm|rrah|therr|dhun|kërcën|armë|arrest|ndalohet|mbajtje|burg|dënua|dënim|gjykat|prokurori|vjedh|grabit|drog|kontraband|zjarr|trafikim|kidnap|rrëmb|pa shenja jete|i pajetë|e pajetë|vetëvra|helmua|mbyt", re.I)  # kronika e zezë
MIN_AGE_H = 12
ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "data" / "lajme.json"
INDEX = ROOT / "www" / "index.html"
KEEP_DAYS, MAX_ITEMS = 120, 80
KS = ZoneInfo("Europe/Belgrade")  # ora e Kosovës


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch(url=FEED, source="Komuna e Prishtinës", official=True, kind="rss"):
    req = urllib.request.Request(url, headers={"User-Agent": "Lagjja/1.0 (lexues RSS)"})
    opener = urllib.request.build_opener(NoRedirect)
    try:
        body = opener.open(req, timeout=40).read()
    except urllib.error.HTTPError as e:  # serveri e kthen RSS-në edhe me 302
        body = e.read()
    root = ET.fromstring(body)
    out = []
    if kind == "atom":
        ns = {"a": "http://www.w3.org/2005/Atom"}
        rows = []
        for e in root.findall("a:entry", ns):
            ln = e.find("a:link", ns)
            rows.append((e.findtext("a:title", namespaces=ns), ln.get("href") if ln is not None else None, e.findtext("a:published", namespaces=ns) or e.findtext("a:updated", namespaces=ns)))
    elif kind == "newsmap":  # Google News sitemap: titulli dhe data janë në news:news
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "n": "http://www.google.com/schemas/sitemap-news/0.9"}
        rows = [(x.findtext("n:news/n:title", namespaces=ns), x.findtext("s:loc", namespaces=ns), x.findtext("n:news/n:publication_date", namespaces=ns)) for x in root.findall("s:url", ns)]
    else:
        rows = [(it.findtext("title"), it.findtext("link"), it.findtext("pubDate") or it.findtext("pubdate")) for it in root.iter("item")]
    for t, u, d in rows:
        if not (t and u and d):
            continue
        if official and not u.startswith("https://prishtina.rks-gov.net/"):
            continue
        when = dt.datetime.fromisoformat(d.replace("Z", "+00:00")) if kind in ("newsmap", "atom") else email.utils.parsedate_to_datetime(d)
        if not official:
            age_h = (dt.datetime.now(dt.timezone.utc) - when).total_seconds() / 3600
            if age_h < MIN_AGE_H or not PRISHTINA.search(t) or NOT_DAILY.search(t):
                continue
        loc = when.astimezone(KS)
        out.append({"t": re.sub(r"\s+", " ", t).strip(), "d": loc.date().isoformat(), "h": loc.strftime("%H:%M"), "u": u.strip(), "s": source, "z": 1 if official else 0})
    return out


def main():
    old = json.loads(STORE.read_text()) if STORE.exists() else []
    by = {x["u"]: x for x in old if x.get("z", 1) or not NOT_DAILY.search(x["t"])}
    got = fetch()
    if not got:
        raise SystemExit("RSS i Komunës nuk ktheu asnjë njoftim; të dhënat e vjetra mbeten.")
    for name, url, kind in MEDIA:
        try:
            got += fetch(url, name, official=False, kind=kind)
        except Exception as e:  # një media që nuk përgjigjet nuk ndal të tjerat
            print(f"kalova {name}: {e}")
    for x in got:
        by[x["u"]] = x
    cut = (dt.date.today() - dt.timedelta(days=KEEP_DAYS)).isoformat()
    items = sorted((x for x in by.values() if x["d"] >= cut), key=lambda x: (x["d"], x.get("h", ""), x["t"]), reverse=True)[:MAX_ITEMS]
    STORE.write_text(json.dumps(items, ensure_ascii=False, indent=1))
    js = "let LAJME=" + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + ';let LAJME_AT="' + dt.date.today().isoformat() + '";'
    s = INDEX.read_text()
    if re.search(r"^(?:const|let) LAJME=.*$", s, flags=re.M):
        s = re.sub(r"^(?:const|let) LAJME=.*$", lambda m: js, s, count=1, flags=re.M)
    else:
        s = s.replace("const NOTIFS=[];", js + "\nconst NOTIFS=[];", 1)
    INDEX.write_text(s)
    print(f"{len(items)} njoftime në {STORE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
