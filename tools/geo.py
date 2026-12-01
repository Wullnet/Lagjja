"""Ndihmës: lokalizimi i tenderëve sipas emrit të rrugës (OSM) dhe zonave zyrtare."""
import json,re,unicodedata,math
n=lambda s:re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def inpoly(x,y,p):
    c=False
    for i in range(len(p)):
        (x1,y1),(x2,y2)=p[i],p[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
def load():
    R={}
    for e in json.load(open('data/osm_roads_raw.json',encoding='utf-8'))['elements']:
        nm=e['tags'].get('name:sq') or e['tags'].get('name')
        if not nm:continue
        k=' '.join(n(nm).split())
        if len(k)<8 or re.fullmatch(r'(rruga|rr) ?\w{0,3}( \d+)?',k):continue
        R.setdefault(k,[nm,[]])[1].extend((p['lat'],p['lon']) for p in e['geometry'])
    Z=json.load(open('www/data/zonat.geojson',encoding='utf-8'))['features']
    H=json.load(open('data/hoods.json',encoding='utf-8'))
    return R,Z,H
def zone_of(lat,lon,Z):
    for f in Z:
        if any(inpoly(lon,lat,[tuple(q) for q in poly[0]]) for poly in f['geometry']['coordinates']):return f['properties']['nr']
KW=re.compile(r'\b(rrug\w*|rr|trotuar\w*|asfalt\w*|kanaliz\w*|shesh\w*)\b')
def one(k,nm,pts,Z,H):
    zs={}
    for la,lo in pts:
        z=zone_of(la,lo,Z)
        if z:zs[z]=zs.get(z,0)+1
    if not zs:return None
    z,c=max(zs.items(),key=lambda t:t[1])
    if c/sum(zs.values())<.6:return None
    zp=[p for p in pts if zone_of(*p,Z)==z];la=sum(p[0] for p in zp)/len(zp);lo=sum(p[1] for p in zp)/len(zp)
    cs=math.cos(math.radians(42.66));cand=[h for h,v in H.items() if z in v['zonat']]
    return (min(cand,key=lambda h:math.hypot(H[h]['lat']-la,(H[h]['lon']-lo)*cs)) if cand else None,round(la,5),round(lo,5))
RURAL=re.compile(r'\b(zllash\w*|zllatar\w*|butovc\w*|marec\w*|prapashtic\w*|barilev\w*|mramor\w*|slivov\w*|keqekoll\w*|koliq\w*|llukar\w*|besi|dabishec\w*|prugoc\w*|trude|nishec\w*|bernic\w*|kukaj|matiqan\w*|lebane|siqev\w*|sharban\w*|grashtic\w*|rimanisht\w*|teneshdoll\w*|mazgit|bardhosh\w*|hajvali|fshat\w*)\b')
def locate(title,R,Z,H):
    """Kthen lagjen vetëm kur titulli përmend rrugë (pas fjalës kyçe) dhe të gjitha rrugët bien në të njëjtën lagje."""
    t=' '.join(n(title).split());m=KW.search(t)
    if RURAL.search(t):return None  # fshatrat: rrugët me emra të njëjtë ekzistojnë në disa vende
    if not m or re.search(r'\b(shkoll\w*|shmt|gjimnaz\w*|cerdh\w*|objekt\w*|perv[jy]etor\w*)\b',t[:m.start()+1] if False else ''):return None
    tail=t[m.start():];found=[]
    for k,(nm,pts) in R.items():
        i=re.search(r'\b'+re.escape(k)+r'\b',tail)
        if i:found.append((i.start(),k,nm,pts))
    if not found:return None
    found=[f for f in found if not any(f[1]!=g[1] and f[1] in g[1] for g in found)]  # hiq emrat që janë pjesë e një emri më të gjatë
    res=[one(k,nm,pts,Z,H) for _,k,nm,pts in sorted(found)]
    hs={r[0] for r in res if r}
    if len(hs)!=1 or None in hs or any(r is None for r in res):return {'rruga':', '.join(f[2] for f in sorted(found)),'hood':None}
    r0=res[0];return {'rruga':', '.join(f[2] for f in sorted(found)),'hood':r0[0],'lat':r0[1],'lon':r0[2]}

OFF=None
GEN={'fontana','stadiumi','sheshi','parku','tregu','universiteti','spitali','kolektori','gjimnazi','ambulanta','qendra','rrethrrotullimi','bulevardi','autostrada'}
def official(title,H,osm=None):
    """Lagjja sipas listës zyrtare rrugë -> Bashkësi Lokale (data/rruget_bl.json). Kthen None nëse nuk ka përputhje të qartë."""
    global OFF
    if OFF is None:OFF=json.load(open('data/rruget_bl.json',encoding='utf-8'))
    t=' '.join(n(title).split());m=KW.search(t)
    if not m or RURAL.search(t):return None
    tail=t[m.start():];hit=[]
    for k,(nm,zs) in OFF.items():
        if (' ' in k or (len(k)>=9 and k not in GEN)) and re.search(r'\b'+re.escape(k)+r'\b',tail):hit.append((k,nm,zs))
    hit=[h for h in hit if not any(h[0]!=g[0] and h[0] in g[0] for g in hit)]
    if not hit:return None
    hs=set()
    for k,nm,zs in hit:
        for z in zs:hs|={h for h,v in H.items() if z in v['zonat']}
    if len(hs)>1 and osm and osm.get('hood') in hs:hs={osm['hood']}
    if len(hs)>1:
        zs={z for _,_,Z in hit for z in Z}
        if len(zs)==1:hs={sorted(hs)[0]}
    if len(hs)!=1:return {'rruga':', '.join(h[1] for h in hit),'hood':None}
    r={'rruga':', '.join(h[1] for h in hit),'hood':hs.pop(),'burimi':'lista zyrtare e rrugëve (BL)'}
    if osm and osm.get('lat') and osm.get('hood')==r['hood']:r.update(lat=osm['lat'],lon=osm['lon'])
    return r
