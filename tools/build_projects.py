"""Ndërton PROJECTS në www/index.html nga data/krpp_prishtina.json (vetëm projekte me lagje të përmendur qartë në titull)."""
import json,re,unicodedata
n=lambda s:unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
H={'dardania':r'dardani','ulpiana':r'ulpian','pejton':r'pejton','arberia':r'arberi|bill clinton','kalabria':r'kalabri|sofali','tophane':r'tophan','mati1':r'\bmati\s*1\b','velania':r'velani','lakrishte':r'lakrisht','kodra':r'kodra e diell','bregu':r'bregu i diell'}
C=[('arsim',r'shkoll|cerdh|gjimnaz'),('shendet',r'shendet|ambulanc|qmf|spital'),('uje',r'kanaliz|uje|gyp'),('ndricim',r'ndri[cç]im'),('sport',r'sport|palestr|tribun|fush'),('gjelber',r'park|gjelb|lojra|lojer'),('rruge',r'.')]
def cat(t):
    for k,p in C:
        if re.search(p,t):return k
r=json.load(open('data/krpp_prishtina.json',encoding='utf-8'));out=[];seen=set()
for x in r:
    t=n(x['titulli'])
    if x['kategoria']!='works' and not x['infrastrukture']:continue
    hs=[k for k,p in H.items() if re.search(p,t)]
    if len(hs)!=1:continue
    con=x['vlera_dhenies'] or 0
    p={'id':'k'+x['ocid'][-14:],'t':re.sub(r'\s+',' ',x['titulli']).strip(' "“”')[:110],'h':hs[0],'c':cat(t),'y':int(x['data'][:4]),
       'plan':round(x['vlera_tenderit'] or con),'con':round(con),'paid':0,'prog':0,'st':2 if con else 1,
       'ctr':', '.join(x['fituesit'])[:60] if con else 'Në proces tenderimi',
       'd':'Burimi: KRPP (e-Prokurimi), '+x['data']+'. Pagesat dhe realizimi fizik nuk publikohen në KRPP.'}
    if (p['t'],p['y']) in seen or not p['plan']:continue
    seen.add((p['t'],p['y']));out.append(p)
js='const PROJECTS='+json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';'
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const PROJECTS=\[.*?\n ?\];',lambda m:js,s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print(len(out),'projekte reale')
import collections;print(collections.Counter(p['h'] for p in out))
