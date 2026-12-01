"""VLERËSIM i popullsisë sipas lagjeve (ASK nuk publikon të dhëna nën nivelin e vendbanimit).
Metoda: popullsia zyrtare ASK 2024 e çdo vendbanimi ndahet nëpër zonat urbane zyrtare (Bashkësitë Lokale) ku shtrihet,
proporcionalisht me vëllimin e ndërtesave të banimit nga OpenStreetMap (sipërfaqja e ndërtesës × numri i kateve).
Brenda zonave që i ndajnë dy lagje të aplikacionit, ndarja bëhet sipas ndërtesave më afër secilës lagje."""
import json,math
ASK=json.load(open('data/ask_vendbanimet_2024.json',encoding='utf-8'))
Z=json.load(open('www/data/zonat.geojson',encoding='utf-8'))['features']
H=json.load(open('data/hoods.json',encoding='utf-8'))
B=json.load(open('data/osm_ndertesat_raw.json'))
# vendbanimi ASK -> zonat zyrtare (nr); qyteti merr të gjitha zonat e tjera urbane
SET={'Matiçan':[13],'Çagllavicë':[24,25],'Hajvali':[21],'Kolovicë':[16],'Sofali':[6]}
CITY='Prishtinë'
RES={'apartments':5,'residential':3,'house':2,'detached':2,'semidetached_house':2,'terrace':2,'dormitory':4,'yes':2}
cs=math.cos(math.radians(42.65))
def inpoly(x,y,p):
    c=False
    for i in range(len(p)):
        (x1,y1),(x2,y2)=p[i],p[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
def zone(lon,lat):
    for f in Z:
        if any(inpoly(lon,lat,poly[0]) for poly in f['geometry']['coordinates']):return f['properties']['nr']
vol={};pts={}
for e in B:
    t=e.get('tags',{});k=t.get('building')
    if k not in RES or t.get('amenity') or t.get('shop'):continue
    b=e.get('bounds')
    if not b:continue
    c=e.get('center') or {'lat':(b['minlat']+b['maxlat'])/2,'lon':(b['minlon']+b['maxlon'])/2}
    a=(b['maxlat']-b['minlat'])*111320*(b['maxlon']-b['minlon'])*111320*cs*0.8
    a=min(a,2500 if k=='yes' else 6000)
    try:lv=float(str(t.get('building:levels','')).split(';')[0])
    except:lv=RES[k] if k!='yes' else (2 if a<150 else 4 if a<400 else 7)  # pa kate në OSM: sipas madhësisë së ndërtesës
    v=a*max(1,min(lv,25));z=zone(c['lon'],c['lat'])
    if z:vol[z]=vol.get(z,0)+v;pts.setdefault(z,[]).append((c['lat'],c['lon'],v))
zpop={}
city_z=[f['properties']['nr'] for f in Z if not any(f['properties']['nr'] in v for v in SET.values())]
for s,zs in list(SET.items())+[(CITY,city_z)]:
    tot=sum(vol.get(z,0) for z in zs)
    for z in zs:zpop[z]=round(ASK[s]*vol.get(z,0)/tot) if tot else 0
# zona -> lagjet e aplikacionit
hp={}
for z,p in zpop.items():
    hs=[h for h,v in H.items() if z in v['zonat']]
    if not hs:continue
    if len(hs)==1:hp[hs[0]]=hp.get(hs[0],0)+p;continue
    zf=next(f for f in Z if f['properties']['nr']==z);ring=max([q[0] for q in zf['geometry']['coordinates']],key=len)
    cx=sum(q[0] for q in ring)/len(ring);cy=sum(q[1] for q in ring)/len(ring)
    REF={h:((H[h]['lat'],H[h]['lon']) if inpoly(H[h]['lon'],H[h]['lat'],ring) else (cy,cx)) for h in hs}
    w={h:0 for h in hs}
    for la,lo,v in pts.get(z,[]):
        h=min(hs,key=lambda h:math.hypot(REF[h][0]-la,(REF[h][1]-lo)*cs));w[h]+=v
    T=sum(w.values()) or 1
    for h in hs:hp[h]=hp.get(h,0)+round(p*w[h]/T)
out={'metoda':__doc__.strip(),'burimi':'ASK, Regjistrimi 2024 (vendbanimet e Komunës së Prishtinës); OpenStreetMap (ndërtesat, ODbL)','zonat':{str(k):v for k,v in sorted(zpop.items())},'lagjet':dict(sorted(hp.items(),key=lambda t:-t[1])),
     'totali_zonave_urbane':sum(zpop.values()),'komuna_2024':ASK.get('PRISHTINË')}
json.dump(out,open('data/popullsia_lagjet_vleresim.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('KONTROLL Dardania (studimi i Komunës 2007: 13,381):',hp.get('dardania'));print('ndërtesa banimi në zona:',sum(len(v) for v in pts.values()),'| totali urban',out['totali_zonave_urbane'],'nga komuna',out['komuna_2024'])
for h,p in out['lagjet'].items():print(f'  {H[h]["name"]:26} {p:>7,}')
