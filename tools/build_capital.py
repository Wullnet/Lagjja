"""Vendos data/kapitale_2026.json në www/index.html si CAPITAL."""
import json,re
o=json.load(open('data/kapitale_2026.json',encoding='utf-8'))
def dr(d):
    d=re.sub(r'\s*-\s*\d{5}$|\s*-\d{5}$','',re.sub(r'^\d{5}\s*-\s*','',d)).strip();return d.capitalize() if d.isupper() else d
cap=[{'e':x['emri'][:110],'d':dr(x['drejtoria']),'b':round(x['buxheti']),'p':round(x['paguar_2026']),'h':x['lagjja']} for x in o]
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const CAPITAL=\[.*?\];',lambda m:'const CAPITAL='+json.dumps(cap,ensure_ascii=False,separators=(',',':'))+';',s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print(len(cap),'projekte kapitale,',sum(1 for c in cap if c['h']),'me lagje')
