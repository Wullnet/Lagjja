# Privatësia për App Store dhe Google Play

Adresa e politikës së privatësisë (e kërkuar nga të dyja dyqanet):
**https://lagjja.vullnet-9.workers.dev/privatesia**  (kur të kemi domenin e vet, ndryshohet këtu dhe te `www/index.html`)

Para dorëzimit duhen plotësuar dy fusha te `www/privatesia.html`: `[EMRI I PËRGJEGJËSIT]` dhe `[EMAIL-I I KONTAKTIT]`.

## Apple: "App Privacy" (etiketat e të dhënave)
Aplikacioni **nuk bën ndjekje (tracking)** dhe nuk përdor SDK reklamash apo analitike.

| Lloji i të dhënës (Apple) | Mblidhet? | Lidhet me identitetin? | Për ndjekje? | Qëllimi |
|---|---|---|---|---|
| Identifikues → ID e pajisjes | Po (ID e rastësishme e gjeneruar nga aplikacioni, jo IDFA; ruhet te serveri si hash) | Jo | Jo | Funksionaliteti i aplikacionit, parandalimi i abuzimit |
| Përmbajtje e përdoruesit → Përmbajtje tjetër (postime, komente, vota, raportime) | Po | Jo | Jo | Funksionaliteti i aplikacionit |
| Vendndodhja → Vendndodhje e përafërt / e saktë | Vetëm kur përdoruesi shtyp "Përdor GPS" te një raportim (rrumbullakosur në rreth 10 m) | Jo | Jo | Funksionaliteti i aplikacionit |
| Emër, email, telefon, kontakte, foto, pagesa, shëndet | Jo | — | — | — |

Shënim: "Linked to You" = Jo, sepse nuk ka llogari dhe ID-ja nuk lidhet me emër, email apo telefon.

## Google Play: "Data safety"
- Mbledh të dhëna: **Po** (përmbajtje e përdoruesit dhe identifikues pajisjeje).
- Ndan të dhëna me palë të treta: **Jo** (Cloudflare është përpunues, jo ndarje).
- Të dhënat enkriptohen gjatë transmetimit: **Po** (HTTPS).
- Përdoruesit mund të kërkojnë fshirjen: **Po**, brenda aplikacionit (Profili → Fshi të dhënat e mia).
- Vendndodhja: opsionale, vetëm për raportimet.

## Çka duhet të mbetet e vërtetë
Nëse shtohet më vonë ngarkim fotosh, njoftime push, llogari ose analitikë, **politika dhe këto etiketa duhen përditësuar para publikimit të asaj versioni**.
