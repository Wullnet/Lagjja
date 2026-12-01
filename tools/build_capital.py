"""Vendos data/kapitale_2026.json në www/index.html si CAPITAL."""
import json,re,unicodedata
_n=lambda s:unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
ROM={'i':1,'ii':2,'iii':3,'iv':4,'v':5,'vi':6,'pare':1,'dyte':2,'trete':3,'katert':4}
def faza(t):
    m=re.search(r'\bfaz\w*\s*(?:e\s*)?(\d|i{1,3}|iv|vi?|pare|dyte|trete|katert)\b',_n(t))
    return (int(m.group(1)) if m.group(1).isdigit() else ROM.get(m.group(1))) if m else None
KEY=lambda x:str(x['kodi'])+('|f'+str(faza(x.get('emri'))) if faza(x.get('emri')) else '')
o=json.load(open('data/kapitale_2026.json',encoding='utf-8'))
def dr(d):
    d=re.sub(r'\s*-\s*\d{5}$|\s*-\d{5}$','',re.sub(r'^\d{5}\s*-\s*','',d)).strip();return d.capitalize() if d.isupper() else d
HK={}
for yy in (2023,2024,2025,2026):
    for z in json.load(open(f'data/kapitale_{yy}.json',encoding='utf-8')):
        if z.get('lagjja') and z.get('kodi'):HK.setdefault(str(z['kodi']),z['lagjja'])
cap=[{'k':KEY(x),'e':x['emri'][:110],'d':dr(x['drejtoria']),'b':round(x['buxheti']),'p':round(x['paguar_2026']),'h':x['lagjja'] or HK.get(str(x['kodi']))} for x in o]
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const CAPITAL=\[.*?\];',lambda m:'const CAPITAL='+json.dumps(cap,ensure_ascii=False,separators=(',',':'))+';',s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print(len(cap),'projekte kapitale,',sum(1 for c in cap if c['h']),'me lagje')

Y={}
for y in (2023,2024,2025):
    o=json.load(open(f'data/kapitale_{y}.json',encoding='utf-8'))
    Y[y]=[{'k':KEY(x),'e':(x['emri'] or 'Projekti '+str(x['kodi']))[:110],'d':dr(x['drejtoria']),'b':round(x['buxheti']),'p':round(x['paguar']),'h':x['lagjja'] or HK.get(str(x['kodi']))} for x in o]
V=json.load(open('data/kapitale_vjetore.json',encoding='utf-8'))['vitet']
s=open('www/index.html',encoding='utf-8').read()
js='const CAPY='+json.dumps(Y,ensure_ascii=False,separators=(',',':'))+';\nconst CAPOFF='+json.dumps([[v['viti'],v['buxheti'],v['paguar']] for v in V])+';'
s=re.sub(r'const CAPITAL25=\[.*?\];',lambda m:js,s,count=1,flags=re.S) if 'const CAPITAL25=' in s else re.sub(r'const CAPY=.*?;\nconst CAPOFF=.*?;',lambda m:js,s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print({y:len(v) for y,v in Y.items()},'projekte; seria zyrtare',len(V),'vite')
