# data/krpp_prishtina.json
Tenderët e "KUVENDI I KOMUNES SE PRISHTINES" 2018–2025 (1,640), nga arkivi OCDS i KRPP-së
(https://data.open-contracting.org/en/publication/115), nxjerrë me `tools/extract_krpp.py`.

**Kujdes:** botuesi (KRPP) nuk ka deklaruar licencë ripërdorimi. Para publikimit të gjerë kërkohet leje me shkrim.
`vlera_dhenies` = vlera e kontraktuar, jo e paguar. Lokacioni nuk është në të dhëna; nxirret më vonë nga titulli.

# data/kapitale_2026.json
119 projekte kapitale të Komunës, buxheti dhe pagesat janar–shtator 2026, nga
`Raporti-Financiar-Buxhetor-Korrik-Shtator-2026.xlsx` (prishtina.rks-gov.net/raportet-financiare), me `tools/extract_capital.py`.
Totalet përputhen me rreshtat "GJITHSEJ" të raportit (buxheti €47,062,048; paguar €13,232,177 + €13,884,491 vendime gjyqësore).
"Realizimi financiar" = paguar / buxhet, jo progres fizik.

# data/osm_prishtina.json
Koordinatat e lagjeve dhe 320 objekte publike (shkolla, çerdhe, shëndetësi, parqe, sport, stacione autobusi) nga OpenStreetMap.
Licenca ODbL: © OpenStreetMap contributors. Kodra e Diellit: pozicion i përafërt (OSM nuk ka pikë për lagjen).

# data/ask_popullsia_prishtine.json
Popullsia e vendbanimit Prishtinë (ASK): 2011 = 198,897; 2024 = 227,466 (58,710 familje). ASK nuk publikon popullsi sipas lagjeve.

# data/hoods.json
24 lagje me emrin, koordinatat OSM dhe regex-in për njohjen në titujt e tenderëve/projekteve. Burim i përbashkët për
`tools/build_map.py`, `tools/build_projects.py`, `tools/extract_capital.py` dhe backend-in.

# www/data/roads.json
Rrugët e Prishtinës nga OSM (ODbL), të thjeshtuara me `tools/build_roads.py`, për hartën reale të lagjes.

# data/zonat_zyrtare.geojson, www/data/zonat.geojson
29 zonat urbane (Bashkësitë Lokale) nga Rregullorja 01-030/01-0134831/18, Shtojca 1 (`data/shtojca_1_ndarja_e_zonave.pdf`).
Poligonet u nxorën nga vektorët e PDF-së sipas ngjyrave të legjendës dhe u georeferencuan me 8 pika kontrolli OSM
(gabimi mesatar 48 m; në disa zona deri ~300 m). Përdoren vetëm në hartën reale; ikona/harta skematike ruan formën origjinale.
`data/hoods.json`: 26 lagjet e aplikacionit (12 origjinale + 14 që mungonin) dhe zonat zyrtare ku bëjnë pjesë.

# data/kapitale_2025.json
112 projekte kapitale të vitit 2025 (buxheti €72,256,626; paguar €71,516,079) nga raporti vjetor
`data/raporti_financiar_2025_vjetor.pdf`, me `tools/extract_capital_2025.py`. Pagesat përputhen me rreshtat TOTALI të
të 12 drejtorive. Raportet e viteve 2024 e më herët nuk janë të publikuara në faqen e Komunës (raportet-financiare).

# data/kapitale_vjetore.json, data/kapitale_2023.json, data/kapitale_2024.json (+2025 rifreskuar)
Totalet zyrtare të pagesave kapitale 2020–2025, nga raportet financiare buxhetore vjetore (2022–2025, prishtina.rks-gov.net dhe
prishtinaonline.com) dhe raporti TM-4 2021. Çdo raport përsërit 3 vitet e mëparshme me të njëjtat shifra.
Listat e projekteve (`tools/extract_capital_annual.py`): 2023, 2024 dhe 2025 përputhen me totalin zyrtar (kur buxheti mungon në
nxjerrje, rikthehet me formulën e raportit: Buxheti = Shpenzimet + Mbetja). Për 2020–2022 tabelat e PDF-ve nuk mund të pajtohen me totalet, ndaj ruhen vetëm totalet.

# data/b52_kontratat.json
Për projektet në aplikacion: data e nënshkrimit të kontratës dhe kohëzgjatja, nga njoftimet publike B52 në e-Prokurim
(`tools/fetch_b52.py`, 1 kërkesë/sek). Afati i planifikuar = nënshkrimi + kohëzgjatja. Afati i garancionit nuk publikohet.
`tools/link_payments.py` lidh tenderët me pagesat e raporteve financiare (titull i ngjashëm, i njëjti lloj projekti, deri 2 vjet pas afatit).
"Përfunduar" = pagesë ≥98% e buxhetit në raportin e fundit; nuk do të thotë domosdoshmërisht përfundim fizik.

# data/njoftimet_eprokurim.json
Për 616 tenderë infrastrukturorë: lista e njoftimeve në e-Prokurim (B05 kontratë, B08 dhënie, B52 nënshkrim, B10 anulim)
me `tools/fetch_notices.py all` (1 kërkesë/sek, ~15 min). 493 me kontratë, 104 të anuluar, 9 pa vazhdim.
Tenderët e anuluar nuk llogariten në totalet e investimeve.

# data/popullsia_lagjet_vleresim.json (NUK përdoret në aplikacion)
Vlerësim i popullsisë sipas lagjeve nga ASK 2024 (vendbanimet) + vëllimi i ndërtesave të banimit në OSM (`tools/estimate_population.py`).
Nuk e kalon kontrollin: Dardania del ~5,400, ndërsa studimi i Komunës (Plani Rregullues "Dardania", 2007) numëron 13,381.
Shkaku: në OSM mungojnë katet/blloqet e banimit në qendër. Duhet burim tjetër (p.sh. votuesit sipas qendrave të votimit, KQZ).

# Statusi i projekteve (v1.020)
- `tools/group_projects.py`: procedurat e të njëjtit projekt (titull i njëjtë, e njëjta lagje dhe fazë) bashkohen;
  pagesat 2021–2022 kërkohen në tekstin e raporteve (pranohet vetëm rreshti ku Buxheti = Paguar + Mbetja);
  "Me gjasë i përfunduar" = kontratë e nënshkruar (B52), afati kaloi para >2 vjetësh, pa anulim (B10/B11).
- Pipeline: build_projects -> build_capital -> link_payments -> group_projects (shih tools/update_data.sh).

# data/mbikeqyrja_mujore.json, data/mbikeqyrja_lidhur.json
37 raporte mbikëqyrëse mujore të Drejtorisë së Investimeve Kapitale (qershor 2018 – nëntor 2021, Prishtina Online,
`investimet_kapitale_<muaji>_<viti>.pdf`; PDF-të nuk ruhen në Git, shih .gitignore). `tools/extract_mujore.py` nxjerr për 89 kontrata:
vlerën, operatorin, situacionet e paguara dhe vlerësimin e progresit. `tools/link_mujore.py` i lidh me tenderët e KRPP
(numri i procedurës ose operatori = fituesi + vlera ±3% + titull): 54 të lidhura. Ky burim ka përparësi ndaj "me gjasë i përfunduar".

# data/rruget_bl.json
Lista zyrtare e rrugëve sipas Bashkësive Lokale (draft-rregullorja për BL, Aneksi 3): 1,546 rrugë urbane -> zonat 1–29.
`tools/parse_rruget_bl.py`. Përdoret si burimi i parë për gjetjen e lagjes sipas rrugës (OSM mbetet rezervë); emrat e një fjale
të shkurtër ose të përgjithshëm (p.sh. "Fontana") nuk pranohen.
# data/mbikeqyrja_palidhur.json
Kontratat nga raportet mbikëqyrëse pa tender të gjetur në KRPP; shtohen si projekte kur lagjja njihet (14).

# data/zka/ (raportet e auditimit 2020–2024) dhe data/zka_gjetjet.json
Raportet vjetore të ZKA për Komunën e Prishtinës (Prishtina Online; teksti i trupit është i koduar me zhvendosje +29 dhe
deshifrohet me `tools/zka_text.py`). `tools/extract_zka.py` nxjerr 47 gjetje për kontrata/projekte; `tools/link_zka.py`
i lidh me projektet kur fraza e titullit gjendet në gjetje dhe tregon fjalinë përkatëse.
# Periudha
Nga v1.023 aplikacioni tregon vetëm projektet nga viti 2020 e tutje.

# Statusi sipas fakteve (v1.026) dhe ligji
Pa hamendësime: "Përfunduar" vetëm kur raportet e Komunës (financiare ose mbikëqyrëse) tregojnë pagesë ≥95% të kontratës.
Sipas Doracakut të KRPP për menaxhimin e kontratave (2024, data/doracaku_menaxhimi_kontratave_2024.pdf): kontrata konsiderohet e
realizuar plotësisht vetëm me Certifikatën e Pranimit Përfundimtar (lëshohet brenda 30 ditëve pas skadimit të periudhës së garancisë);
kjo certifikatë nuk publikohet në e-Prokurim. Kontratat e nënshkruara publikohen me njoftimin B52. Dëmet e likuiduara: maks. 10%.
Kontratat pa konfirmim pagese shfaqen "Pa konfirmim"; tenderët pa vendim mbi 12 muaj, gjithashtu.

# data/buxheti_2027.xlsx, data/plan_2027.json
Propozim-buxheti i Komunës për 2027 (shtator 2026, prishtina.rks-gov.net). `tools/extract_budget_2027.py` nxjerr 133 projekte
kapitale (€56.6 mln); 25 përmendin lagje (projektet për disa lagje shfaqen te secila; projektet në fshatra mbeten në nivel qyteti).
# data/degjime/
Listat e debateve publike 2024–2026 (Prishtina Online) dhe datat e diskutimeve për buxhetin 2027 (20–24.07.2026).

# Buxheti i vitit të ardhshëm
`sh tools/update_budget.sh <viti> <url-e Excel-it> "<përshkrimi i burimit>"` shkarkon buxhetin (Excel nga prishtina.rks-gov.net/buxheti/),
nxjerr projektet kapitale sipas lagjeve (`tools/extract_budget.py`) dhe përditëson aplikacionin (viti shfaqet vetë: PLAN_YEAR).
