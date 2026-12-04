# Lagjja në Cloudflare

Një Worker i vetëm (`lagjja`) shërben aplikacionin (`www/`) dhe API-n e komunitetit (`/api/*`).
Databaza është D1 `lagjja-db` (Evropë Lindore), e krijuar më 4.12.2026 me tabelat nga `schema.sql`.
Lajmet merren vetë çdo 30 minuta (Cron Trigger, minutat 7 dhe 37). Titujt e mediave ruhen menjëherë, por shfaqen vetëm 12 orë pas publikimit.

## Publikimi pa token (rekomandohet): nga GitHub
1. Cloudflare → **Workers & Pages** → **Create** → **Import a repository** → zgjidh `Wullnet/Lagjja`.
2. **Root directory:** `cloud`
3. **Deploy command:** `npx wrangler deploy` (build command bosh).
4. Pas publikimit: **Settings → Variables and Secrets** → shto sekretin `SALT` me një varg të rastësishëm të gjatë.
   Ai i bën ID-të e pajisjeve të pakthyeshme. Pa të, serveri përdor një vlerë bazë.

Çdo push në `main` e publikon versionin e ri automatikisht.

## Ajri në Prishtinë (IQAir), opsional
Karta "Ajri sot në Prishtinë" del vetëm kur serveri ka çelësin e IQAir.
1. Krijo llogari falas te dashboard.iqair.com → API → plani "Community".
2. **Lexo kushtet e përdorimit të API-së** dhe konfirmo që lejojnë shfaqjen në një aplikacion publik falas, me përmendje të burimit.
3. Cloudflare → Workers & Pages → `lagjja` → **Settings → Variables and Secrets** → shto sekretin `IQAIR_KEY`.
4. Serveri e thërret IQAir më së shumti një herë në 30 minuta (48 herë në ditë, nën kufirin falas prej 500 në ditë) dhe e ruan në tabelën `air`.

Pa çelës, `/api/air` kthen `{"on":false}` dhe karta nuk shfaqet.

## Publikimi me token (alternativa)
```bash
cd cloud && npm install && CLOUDFLARE_API_TOKEN=... npx wrangler deploy
```

## Provë lokale
```bash
cd cloud && npm install
npx wrangler d1 execute lagjja-db --local --file=schema.sql
npx wrangler dev --test-scheduled
```
Hap `http://localhost:8787/?` dhe në konsolë vendos `window.LAGJJA_API=""` para ngarkimit, ose përdor URL-në e workers.dev.

## API
| Metoda | Rruga | Çka bën | Cache |
|---|---|---|---|
| GET | `/api/news` | titujt e lajmeve (Komuna + media, ligjshëm) | 5 min |
| GET | `/api/posts?hood=` | postimet e lagjes dhe të qytetit | 30 s |
| GET | `/api/comments?target=p:ID` | komentet | 20 s |
| GET | `/api/counts?ids=a,b` | votat dhe "Çka sheh në terren" | 60 s |
| GET | `/api/air` | ajri në Prishtinë (IQAir), vetëm me `IQAIR_KEY` | 10 min + 30 min në D1 |
| POST | `/api/posts`, `/api/comments`, `/api/vote`, `/api/field`, `/api/flag`, `/api/reports` | shkrimet | — |

Shkrimet kërkojnë kokën `X-Lagjja-Device` (ID e rastësishme e pajisjes, ruhet vetëm si hash).
Kufijtë ditorë për pajisje: 5 postime, 30 komente, 300 vota, 20 raportime të përmbajtjes, 5 raportime problemesh.
Numrat e telefonit, email-et dhe lidhjet refuzohen. Pas 3 raportimeve postimi ose komenti fshihet.
