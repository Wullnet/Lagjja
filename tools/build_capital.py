"""Vendos data/kapitale_2026.json në www/index.html si CAPITAL."""
import json,re
o=json.load(open('data/kapitale_2026.json',encoding='utf-8'))
def dr(d):
    d=re.sub(r'\s*-\s*\d{5}$|\s*-\d{5}$','',re.sub(r'^\d{5}\s*-\s*','',d)).strip();return d.capitalize() if d.isupper() else d
HK={}
for yy in (2023,2024,2025,2026):
    for z in json.load(open(f'data/kapitale_{yy}.json',encoding='utf-8')):
        if z.get('lagjja') and z.get('kodi'):HK.setdefault(str(z['kodi']),z['lagjja'])
cap=[{'k':str(x['kodi']),'e':x['emri'][:110],'d':dr(x['drejtoria']),'b':round(x['buxheti']),'p':round(x['paguar_2026']),'h':x['lagjja'] or HK.get(str(x['kodi']))} for x in o]
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const CAPITAL=\[.*?\];',lambda m:'const CAPITAL='+json.dumps(cap,ensure_ascii=False,separators=(',',':'))+';',s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print(len(cap),'projekte kapitale,',sum(1 for c in cap if c['h']),'me lagje')

Y={}
for y in (2023,2024,2025):
    o=json.load(open(f'data/kapitale_{y}.json',encoding='utf-8'))
    Y[y]=[{'k':str(x['kodi']),'e':(x['emri'] or 'Projekti '+str(x['kodi']))[:110],'d':dr(x['drejtoria']),'b':round(x['buxheti']),'p':round(x['paguar']),'h':x['lagjja'] or HK.get(str(x['kodi']))} for x in o]
V=json.load(open('data/kapitale_vjetore.json',encoding='utf-8'))['vitet']
s=open('www/index.html',encoding='utf-8').read()
js='const CAPY='+json.dumps(Y,ensure_ascii=False,separators=(',',':'))+';\nconst CAPOFF='+json.dumps([[v['viti'],v['buxheti'],v['paguar']] for v in V])+';'
s=re.sub(r'const CAPITAL25=\[.*?\];',lambda m:js,s,count=1,flags=re.S) if 'const CAPITAL25=' in s else re.sub(r'const CAPY=.*?;\nconst CAPOFF=.*?;',lambda m:js,s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print({y:len(v) for y,v in Y.items()},'projekte; seria zyrtare',len(V),'vite')
