# Lagjja: statusi i projektit (v1.075)

Ky dokument shpjegon, në shqip të thjeshtë, çfarë ka aplikacioni, nga vijnë të dhënat dhe çfarë mbetet.

## 1. Çfarë është Lagjja
Aplikacion (web, iOS, Android) për banorët e Prishtinës. Për çdo lagje tregon:
- **Investimet publike:** tenderët, kontratat, pagesat e Komunës.
- **Hartën:** objektet publike (shkolla, shëndetësi, parqe, sport, stacione autobusi) dhe zonat zyrtare.
- **Raportimet e problemeve** nga qytetarët.
- **Asistentin:** përgjigje me burim për pyetje si "sa është paguar në lagjen time në 2024?".

## 2. Nga vijnë të dhënat (të gjitha publike)
| E dhëna | Burimi | Periudha | Shënim |
|---|---|---|---|
| Tenderët dhe kontratat | KRPP / e-Prokurimi (OCDS) | 2018–2025 | 1,640 tenderë të Komunës; 113 me lagje të identifikuar |
| Pagesat kapitale (totali) | Raportet financiare të Komunës | 2020–2026 | Totalet zyrtare |
| Pagesat sipas projekteve | Raportet financiare të Komunës | 2023–2026 | Përputhen me totalet zyrtare |
| Zonat urbane | Rregullorja 01-030/01-0134831/18, Shtojca 1 | — | 29 Bashkësi Lokale; kufijtë me pasaktësi 50–300 m |
| Objektet publike, rrugët | OpenStreetMap | dhjetor 2026 | Licenca ODbL, kërkon atribuim |
| Popullsia | ASK | 2011, 2024 | Komuna 227,466; qyteti 143,469. ASK nuk publikon sipas lagjeve |
| Statusi i tenderëve | e-Prokurimi (njoftimet B05/B08/B52/B10) | 2018–2025 | 104 tenderë të anuluar nuk llogariten si investime |
| Afatet e kontratave | e-Prokurimi (njoftimi B52) | 2018–2025 | Data e nënshkrimit + kohëzgjatja |

Brenda aplikacionit: **Profili → Burimet e të dhënave**.

## 3. Si lidhet një projekt me një lagje
1. Nëse titulli përmend lagjen ("parku në lagjen Kalabria"), merret ajo lagje.
2. Nëse përmend rrugën ("rruga Hasan Remniku"), rruga gjendet në OSM dhe shihet në cilën zonë zyrtare bie.
3. Nëse nuk ka asnjërën, projekti shfaqet te **"Investime në nivel qyteti"**.

Nuk i caktohet asnjë lagjeje një projekt që nuk mund të lokalizohet.

## 4. Çfarë NUK tregon aplikacioni (sepse nuk publikohet)
- **Progresi fizik i punimeve:** pagesa ≠ punë e kryer. Aplikacioni thotë gjithmonë "realizim financiar, jo fizik".
- **Popullsia sipas lagjeve.**
- **Njoftimet për ujë** (KRU nuk i publikon në format të lexueshëm) dhe **për rrymë** (KEDS: lidhja është gati, por kur u provua nuk kishte punime të planifikuara).
- **Lista e projekteve 2020–2022:** tabelat në PDF nuk pajtohen me totalet zyrtare; ruhen vetëm totalet.

## 5. Struktura e projektit
- `www/index.html`: aplikacioni (një skedar). `www/data/`: rrugët dhe zonat. `www/vendor/`: Leaflet (harta).
- `data/`: të dhënat burimore dhe të përpunuara (shih `data/README.md`).
- `tools/`: skriptet që i nxjerrin dhe i rifreskojnë të dhënat.
- `backend/`: serveri (FastAPI) për raportimet dhe API-n; `backend/test_api.py`: testet.
- `ios/`, `android/`: projektet native (Capacitor).

### Rifreskimi i të dhënave
```bash
sh tools/update_data.sh
```
Shkarkon tenderët e rinj nga KRPP dhe rindërton projektet. Raportet e reja financiare shtohen me `tools/extract_capital_annual.py`.

## 6. Çka kemi me bo (përditësuar 4.12.2026)

**Ajri në Prishtinë (IQAir): kodi është gati, aktivizohet më vonë**
1. Krijo llogari falas te dashboard.iqair.com → API → plani "Community".
2. Lexo kushtet e përdorimit të API-së: a lejojnë shfaqjen në një aplikacion publik falas, me përmendje të burimit? Nëse jo, mos e aktivizo.
3. Kopjo çelësin dhe vendose në Cloudflare (formati i përgjigjes `nearest_city` u verifikua me dokumentimin e IQAir më 4.12.2026): Workers & Pages → `lagjja` → Settings → Variables and Secrets → sekreti `IQAIR_KEY`.

**Në fund, pasi aplikacioni të jetë plotësuar (vendim i 5.12.2026)**
- Dërgimi i raportimeve te Komuna me email: fillimisht butoni "Dërgo te Komuna" nga email-i i vetë banorit, pastaj letër zyrtare te Komuna për dërgim automatik. Deri atëherë raportimet nuk dërgohen te asnjë institucion; ndarja sipas drejtorive është gati (karta "Kush kujdeset për këtë").
- Ajri: IQAir pret çelësin. Burimet zyrtare nuk janë live: faqja e Komunës ("Parametrat e ndotësve të ajrit, pilot projekt") lidhet me `air.fara.io`, që nuk përgjigjet, dhe me raporte të viteve 2016–2018; `airqualitykosova.rks-gov.net` ridrejton te `cons.rks-gov.net` (kontrolluar 5.12.2026). Alternativë e mundshme: stacionet e IHMK përmes AQICN (duhet token dhe lexim i kushteve).

**Monetizimi: më vonë, pasi të jetë ndërtuar aplikacioni (vendim i 5.12.2026)**
Aplikacioni mbetet falas për qytetarët. Para çdo të ardhure:
- Subjekti ligjor: OJQ (më e mira për grante) apo SH.P.K. (reklama, B2B); konsultë me jurist/kontabilist.
- SALT, paneli admin, analitikë pa gjurmim (p.sh. Cloudflare Web Analytics, pa cookies), vendim për LICENSE.
- Leje me shkrim nga KRPP për ripërdorimin e të dhënave (pa të nuk ka produkt tenderësh apo API).
- Verifiko pagesat nga Kosova (Google Play merchant, Apple, e-commerce i bankave vendore).
Rendi i propozuar:
1. Grante (KCSF, UNDP, BE) dhe një sponsor fillestar i etiketuar qartë, pa ndryshim për qytetarët.
2. Katalogu i bizneseve lokale (falas + profil me pagesë) dhe reklama sipas lagjes pa gjurmim, me etiketë "Sponsorizuar" dhe politikë privatësie të ndryshuar (sot thotë "nuk ka reklama").
3. Njoftime për tenderë për kompani, vetëm me leje nga KRPP; vlera nga automatizimi, jo nga të dhënat publike.
Taksitë: shfaqen vetëm si listim me pagesë (vendim i 5.12.2026), jo si listë falas.
Kujdes: pa renditje/nota për lagjet nga të dhëna të paplota; pa pagesë nga Komuna që ndikon në atë që publikojmë; pa abonim për qytetarët; OSM (ODbL) kërkon ndarjen e bazave të derivuara; pa sponsorizime politike.

**Propozime të ruajtura për më vonë (5.12.2026)**
1. Testet automatike para çdo versioni: hapja e ekraneve, butonat kryesorë, gabimet, orët e autobusëve, përkthimet.
2. Paketa e letrave për leje: KRPP, KRU, KEDS, Trafiku Urban, Gazeta Express, Dukagjini, "Pastrimi".
3. "A të ndihmoi kjo?" 👍/👎 te kartat e Udhëzuesit, pa të dhëna personale.
4. "Dërgoja dikujt" (WhatsApp) për kartat e Udhëzuesit.
5. Kontroll javor automatik i lidhjeve zyrtare.
6. Aplikacion më i shpejtë: të dhënat jashtë `index.html`.

**Të dhëna që përditësohen çdo vit**
- Festat me datë të lëvizshme (Bajramet, Pashkët): shtoji te `HOLV` në `www/index.html` sapo MPB/BQK të publikojë kalendarin zyrtar të vitit (kontrolluar 5.12.2026: kalendari 2026 nuk u gjet; 2025 është në bqk-kos.org). Festat me datë fikse janë te `HOLF`.
- Orari i mbledhjes së mbeturinave sipas lagjes: nuk ka burim aktual. Faqja e Komunës ("Fatura e mbeturinave / Oraret...") ka vetëm pagesën e faturës; i vetmi orar sipas lagjeve është plani operativ i "Pastrimit" i vitit 2021. Fute kur Komuna ose "Pastrimi" të publikojë orar të ri.

**Vendime dhe të dhëna që i jep ti**
- Emri i përgjegjësit dhe email-i i kontaktit te `www/privatesia.html` dhe `www/kushtet.html` (`[EMRI I PËRGJEGJËSIT]`, `[EMAIL-I I KONTAKTIT]`).
- Sekreti `SALT` në Cloudflare: `/api/health` ende tregon `"salt":false`.
- Paneli admin për moderim (kërkesë e Apple për komunitetin).
- Email te KRPP për leje ripërdorimi të të dhënave (nuk kanë licencë të deklaruar).
- Konsultim i shkurtër ligjor për të dhënat personale (raportimet, komentet).

**Pret leje nga jashtë**
- Kontratat e 2026 pas 6 marsit mungojnë: arkivi OCDS i KRPP-së (data.open-contracting.org, publikimi 115) nuk është rifreskuar që nga 8.3.2026, dhe API-ja e drejtpërdrejtë `ocdskrpp.rks-gov.net/krppAPI` kthen `null` për çdo kërkesë (kontrolluar 5.12.2026). e-Prokurimi nuk ka RSS/API publike. Shtoje te letra për KRPP: rikthimi i API-së OCDS; njofto edhe Open Contracting Partnership që rifreskimi ka ndaluar.
- Periudha në aplikacion: investimet nga 2022 (viti i parë i plotë i mandatit të kryetarit aktual, që mori detyrën më 7.12.2021) deri në 2026, plus plani 2027.
- Parkimi (Prishtina Parking): zonat, çmimet dhe pagesa me SMS shtohen kur rregullorja e ndryshuar (votuar nga Kuvendi në nëntor 2026) të publikohet zyrtarisht. Rregullorja e 2023 u anulua pjesërisht nga Gjykata Supreme në shtator 2025; mediat japin çmime të ndryshme.
- Trafiku Urban: pozita live e autobusëve (GPS). Kërkon marrëveshje me operatorin.
- KRU (uji) dhe KEDS (rryma): ndërprerjet te Ballina. Kërkon leje me shkrim; tani ka vetëm lidhje.

**Para App Store**
- Build-i nativ: Mac për iOS, Android Studio për Android.
- Shkurtoret e ikonës (prek gjatë ikonën: Kërko, Autobusët, Numrat e emergjencës, Të rejat): provo në iPhone/Android pas build-it nativ, sidomos hapjen kur aplikacioni është i mbyllur.
- Ekranet dhe përshkrimet (shqip/anglisht), etiketat e privatësisë sipas `docs/APP_STORE_PRIVATESIA.md`.
- Shërbim pllakash për hartën (serverët e OSM-së lejojnë vetëm përdorim të lehtë).

## 7. Versionet
Versioni shfaqet pranë emrit "Lagjja" në aplikacion. Çdo hap ka commit-in e vet, ndaj mund të kthehemi te çdo version i mëparshëm.
