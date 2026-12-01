"""Ndërton PROJECTS në www/index.html nga data/krpp_prishtina.json (vetëm projekte me lagje të përmendur qartë në titull)."""
import json,re,unicodedata,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import geo
GR=geo.load()
n=lambda s:unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
H={k:v['regex'] for k,v in json.load(open('data/hoods.json',encoding='utf-8')).items() if v['regex']}
C=[('arsim',r'shkoll|cerdh|gjimnaz'),('shendet',r'shendet|ambulanc|qmf|spital'),('uje',r'kanaliz|uje|gyp'),('ndricim',r'ndri[cç]im'),('sport',r'sport|palestr|tribun|fush'),('gjelber',r'park|gjelb|lojra|lojer'),('rruge',r'.')]
def cat(t):
    for k,p in C:
        if re.search(p,t):return k
r=json.load(open('data/krpp_prishtina.json',encoding='utf-8'));out=[];seen=set()
for x in r:
    if x['data'][:4]<'2020':continue  # vetëm nga 2020
    t=n(x['titulli'])
    if x['kategoria']!='works' and not x['infrastrukture']:continue
    hs=[k for k,p in H.items() if re.search(p,t)];loc=None
    if not hs:
        lo=geo.locate(x['titulli'],*GR);loc=geo.official(x['titulli'],GR[2],lo) or lo
        if loc and loc['hood']:hs=[loc['hood']]
    if len(hs)!=1:continue
    con=x['vlera_dhenies'] or 0
    p={'id':'k'+x['ocid'][-14:],'t':re.sub(r'\s+',' ',x['titulli']).strip(' "“”')[:110],'h':hs[0],'c':cat(t),'y':int(x['data'][:4]),
       'plan':round(x['vlera_tenderit'] or con),'con':round(con),'paid':0,'prog':0,'st':2 if con else 1,
       'ctr':', '.join(x['fituesit'])[:60] if con else 'Në proces tenderimi',
       'd':'Burimi: KRPP (e-Prokurimi), '+x['data']+'.'+(' Lagjja u gjet nga rruga në titull ('+loc['rruga']+', '+loc.get('burimi','OSM')+').' if loc else '')}
    if loc:
        p['rr']=loc['rruga']
        if loc.get('lat'):p.update(lat=loc['lat'],lon=loc['lon'])
    if (p['t'],p['y']) in seen or not p['plan']:continue
    seen.add((p['t'],p['y']));out.append(p)
js='const PROJECTS='+json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';'
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const PROJECTS=\[.*?\];\n',lambda m:js+'\n',s,count=1,flags=re.S)
city=[];seen2=set()
for x in r:
    if x['data'][:4]<'2020':continue
    if x['kategoria']!='works' and not x['infrastrukture']:continue
    if any(re.search(p,n(x['titulli'])) for p in H.values()):continue
    L0=geo.locate(x['titulli'],*GR);L=geo.official(x['titulli'],GR[2],L0) or L0
    if L and L['hood']:continue
    v=x['vlera_tenderit'] or x['vlera_dhenies'] or 0;t=re.sub(r'\s+',' ',x['titulli']).strip(' "“”')[:100]
    if not v or (t,x['data'][:4]) in seen2:continue
    seen2.add((t,x['data'][:4]));city.append({'o':x['ocid'],'t':t,'y':int(x['data'][:4]),'v':round(v),'k':1 if x['vlera_dhenies'] else 0})
city.sort(key=lambda c:-c['v'])
s=re.sub(r'const CITY=\[.*?\];',lambda m:'const CITY='+json.dumps(city,ensure_ascii=False,separators=(',',':'))+';',s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s);print(len(out),'projekte reale |',len(city),'në nivel qyteti')
import collections;print(collections.Counter(p['h'] for p in out))
