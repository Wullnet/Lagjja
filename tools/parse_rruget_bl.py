"""Lista zyrtare: emri i rrugës -> Bashkësia Lokale (draft-rregullorja për BL, Aneksi 3; data/rregullorja_bashkesite_lokale_draft.pdf).
Rezultati: data/rruget_bl.json {rruga_normalizuar: [emri, nr_zones]} vetëm për BL urbane (zonat 1–29)."""
import pymupdf,re,json,unicodedata
n=lambda s:' '.join(re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()).split())
d=pymupdf.open('data/rregullorja_bashkesite_lokale_draft.pdf')
t=re.sub(r'\s+',' ',' '.join(d[i].get_text() for i in range(19,len(d))))
t=re.sub(r'Republika e Kosovës.*?Municipality of Prishtina \d+','',t)
rows=re.findall(r'(\d{2}_\d{4,5}) (.{2,70}?) BL\s*(.{2,45}?)(?= \d{2}_\d{4,5}|$)',t)
BL={'kalabria 1':1,'vreshtat':2,'ulpiana':3,'tophane':4,'taslixhe':5,'sofali':6,'shkabaj':7,'qendra':8,'prishtina e re 2':9,'prishtina e re 1':10,'pejton lakerishta':11,'pejton lakreishta':11,
 'medreseja':12,'medrese':12,'mati 3':13,'mati 2':13,'mati 1 jugu':14,'lagjja e muhaxhireve':15,'kolovica':16,'kodra e trimave 2':17,'kodra e trimave 1':18,'kodra e diellit':19,'kalabria 2':20,
 'hajvali':21,'hajvalia':21,'dodona':22,'dardania':23,'cagllavica 2':24,'cagllavica 1':25,'arberia 2':26,'arberia 1':27,'aktash':28,'aktashi':28,'mati 1 veri':29,'mati 1 veriu':29}
out={};skip=0
for code,street,bl in rows:
    b=n(bl.replace('Mati i Vjetër','').replace('(','').replace(')',''))
    b=re.sub(r'^bl ','',b)
    z=BL.get(b) or BL.get(b.split(' bl ')[-1])
    if not z:skip+=1;continue
    k=n(street)
    if len(k)<4:continue
    out.setdefault(k,[street.strip(),[]]);out[k][1]=sorted(set(out[k][1]+[z]))
json.dump(out,open('data/rruget_bl.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
import collections;print(len(rows),'rreshta |',len(out),'rrugë urbane |',skip,'rurale/të panjohura | me disa zona:',sum(1 for v in out.values() if len(v[1])>1))
print(collections.Counter(z for v in out.values() for z in v[1]).most_common(30))
