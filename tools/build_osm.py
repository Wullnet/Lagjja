"""Vendos në hartë koordinatat reale të lagjeve dhe objektet publike nga OpenStreetMap.
Burimi: data/osm_raw_prishtina.json (Overpass). Licenca: ODbL, © OpenStreetMap contributors."""
from add_poi_contacts import contacts
import json,math,re
E_=json.load(open('data/osm_raw_prishtina.json',encoding='utf-8'))['elements']
ll=lambda e:(e.get('lat') or e['center']['lat'],e.get('lon') or e['center']['lon'])
NAMES={'dardania':'Dardania','ulpiana':'Ulpianë','qendra':'Qendra','pejton':'Qyteza Pejton','arberia':'Arbëri','kalabria':'Kalabria','tophane':'Tophane','mati1':'Mati 1','velania':'Velani','lakrishte':'Lakrishtë','bregu':'Bregu i Diellit'}
P={k:ll(next(e for e in E_ if e['tags'].get('place') and e['tags'].get('name')==v)) for k,v in NAMES.items()}
P['kodra']=(42.6567,21.1796)  # përafërsisht: OSM nuk ka pikë 'place' për Kodrën e Diellit (Banesat e Bardha)
lat0=sum(a for a,b in P.values())/len(P);lon0=sum(b for a,b in P.values())/len(P);cs=math.cos(math.radians(lat0))
ext=max(max(abs(a-lat0),abs((b-lon0)*cs)) for a,b in P.values());K=330/ext
pr=lambda a,b:(round(500+(b-lon0)*cs*K,1),round(500-(a-lat0)*K,1))
XY={k:pr(*v) for k,v in P.items()}
# kufiri: mbështjellja konvekse e lagjeve, e zgjeruar 35%
pts=sorted(XY.values())
def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
lo,up=[],[]
for p in pts:
    while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
    lo.append(p)
for p in reversed(pts):
    while len(up)>=2 and cross(up[-2],up[-1],p)<=0:up.pop()
    up.append(p)
hull=lo[:-1]+up[:-1];cx=sum(p[0] for p in hull)/len(hull);cy=sum(p[1] for p in hull)/len(hull)
OUT=[[round(cx+(x-cx)*1.35),round(cy+(y-cy)*1.35)] for x,y in hull]
def inpoly(x,y,p):
    c=False
    for i in range(len(p)):
        (x1,y1),(x2,y2)=p[i],p[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
LAY={'school':('arsim','Shkollë'),'kindergarten':('arsim','Çerdhe'),'clinic':('shendet','Qendër shëndetësore'),'hospital':('shendet','Spital'),'doctors':('shendet','Ordinancë'),'park':('gjelber','Park'),'playground':('gjelber','Kënd lojërash'),'bus_stop':('transport','Stacion autobusi'),'pitch':('sport','Fushë sportive'),'sports_centre':('sport','Qendër sportive')}
pois=[]
for e in E_:
    t=e['tags'];k=t.get('amenity') or t.get('leisure') or t.get('highway')
    if k not in LAY:continue
    a,b=ll(e);x,y=pr(a,b)
    if not inpoly(x,y,OUT):continue
    h=min(XY,key=lambda q:(XY[q][0]-x)**2+(XY[q][1]-y)**2)
    pois.append({'id':f'o{e["type"][0]}{e["id"]}','layer':LAY[k][0],'h':h,'name':t.get('name:sq') or t.get('name') or LAY[k][1],'sub':LAY[k][1]+' · OpenStreetMap','x':x,'y':y,'lat':round(a,6),'lon':round(b,6),**contacts(t)})
json.dump({'licenca':'ODbL, © OpenStreetMap contributors','lagjet':{k:{'lat':v[0],'lon':v[1]} for k,v in P.items()},'objektet':pois},open('data/osm_prishtina.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const OUTLINE=\[.*?\];','const OUTLINE='+json.dumps(OUT)+';',s,count=1)
for k,(x,y) in XY.items():
    a,b=P[k];s=re.sub(r'(\{id:"'+k+r'",name:"[^"]+",)x:[0-9.]+,y:[0-9.]+(,lat:[0-9.]+,lon:[0-9.]+)?',lambda m:f'{m.group(1)}x:{x},y:{y},lat:{a:.5f},lon:{b:.5f}',s,count=1)
js='const OSM_POIS='+json.dumps([{k:v for k,v in p.items()} for p in pois],ensure_ascii=False,separators=(',',':'))+';\n'
s=re.sub(r'const OSM_POIS=.*?;\n','',s,flags=re.S)
s=s.replace('let STATIC_POIS=[];',js+'let STATIC_POIS=[];',1)
s=s.replace('  const out=[];\n  STATIC_POIS=out;','  STATIC_POIS=OSM_POIS;',1)
gx,gy=pr(42.6725,21.1985)  # Parku i Gërmisë
s=re.sub(r'data-x="[0-9.]+" data-y="[0-9.]+"><text>Gërmia',f'data-x="{gx}" data-y="{gy}"><text>Gërmia',s,count=1)
open('www/index.html','w',encoding='utf-8').write(s)
import collections;print(len(pois),'objekte',collections.Counter(p['layer'] for p in pois));print(XY);print('Gërmia',gx,gy)
