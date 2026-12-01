"""Harta e aplikacionit: ruan formën origjinale (ikona e Lagjja) dhe shton lagjet nga data/hoods.json.
Lagjet e reja vendosen me interpolim nga 3 fqinjët realë më të afërt (koordinatat OSM).
Objektet publike (OSM) i caktohen lagjes më të afërt reale. Licenca OSM: ODbL."""
import json,math,re
HD=json.load(open('data/hoods.json',encoding='utf-8'))
ORIG={'dardania':(390,700),'ulpiana':(250,630),'qendra':(480,400),'pejton':(510,545),'arberia':(310,250),'kalabria':(520,190),'tophane':(730,270),'mati1':(205,430),'velania':(775,455),'lakrishte':(640,620),'kodra':(560,800),'bregu':(790,680)}
OUTLINE=[[130,300],[250,150],[470,85],[700,115],[865,245],[915,470],[855,705],[705,870],[470,920],[255,865],[115,690],[80,480]]
cs=math.cos(math.radians(42.66))
m=lambda a,b:math.hypot((a[0]-b[0])*111320,(a[1]-b[1])*111320*cs)
LL={k:(v['lat'],v['lon']) for k,v in HD.items()}
ZG=json.load(open('www/data/zonat.geojson',encoding='utf-8'))['features']
def inpoly(x,y,p):
    c=False
    for i in range(len(p)):
        (x1,y1),(x2,y2)=p[i],p[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
XY=dict(ORIG)
for k in HD:
    if k in XY:continue
    nb=sorted(ORIG,key=lambda o:m(LL[k],LL[o]))[:3];w=[1/max(m(LL[k],LL[o]),50)**2 for o in nb]
    x=sum(ORIG[o][0]*wi for o,wi in zip(nb,w))/sum(w);y=sum(ORIG[o][1]*wi for o,wi in zip(nb,w))/sum(w)
    for _ in range(200):  # shtyje larg fqinjëve shumë të afërt, brenda kufirit
        cl=[q for q in XY.values() if math.hypot(q[0]-x,q[1]-y)<70]
        if not cl and inpoly(x,y,OUTLINE):break
        if cl:qx,qy=min(cl,key=lambda q:math.hypot(q[0]-x,q[1]-y));d=math.hypot(qx-x,qy-y) or 1;x+=(x-qx)/d*8;y+=(y-qy)/d*8
        if not inpoly(x,y,OUTLINE):x+=(500-x)*.05;y+=(500-y)*.05
    XY[k]=(round(x),round(y))
s=open('www/index.html',encoding='utf-8').read()
hoods=',\n'.join('{id:"%s",name:"%s",x:%d,y:%d,lat:%.5f,lon:%.5f,z:%s}'%(k,HD[k]['name'],XY[k][0],XY[k][1],*LL[k],json.dumps(HD[k]['zonat'])) for k in HD)
s=re.sub(r'const HOODS=\[.*?\n?\];','const HOODS=[\n'+hoods+'\n];',s,count=1,flags=re.S)
s=re.sub(r'const OUTLINE=\[.*?\];','const OUTLINE='+json.dumps(OUTLINE,separators=(',',':'))+';',s,count=1)
P=json.load(open('data/osm_prishtina.json',encoding='utf-8'))['objektet']
pois=[]
for p in P:
    z=[f['properties']['nr'] for f in ZG if any(inpoly(p['lon'],p['lat'],[tuple(q) for q in poly[0]]) for poly in f['geometry']['coordinates'])]
    cand=[k for k in HD if z and z[0] in HD[k]['zonat']] or list(HD)  # zona zyrtare -> lagjja; nëse ndahet, më e afërta
    h=min(cand,key=lambda k:m((p['lat'],p['lon']),LL[k]))
    pois.append({'id':p['id'],'layer':p['layer'],'h':h,'name':p['name'],'sub':p['sub'],'lat':p['lat'],'lon':p['lon']})
s=re.sub(r'const OSM_POIS=.*?;\n','const OSM_POIS='+json.dumps(pois,ensure_ascii=False,separators=(',',':'))+';\n',s,count=1,flags=re.S)
s=s.replace('  STATIC_POIS=OSM_POIS;','  OSM_POIS.forEach(p=>{const pt=randIn(hidx(p.h),rng(hash(p.id)),14);p.x=pt[0];p.y=pt[1]});STATIC_POIS=OSM_POIS;',1)
s=re.sub(r'data-x="[0-9.]+" data-y="[0-9.]+"><text>Gërmia[^<]*','data-x="952" data-y="318"><text>Gërmia',s,count=1)
PL=json.load(open('/home/user/poc/places.json',encoding='utf-8')) if __import__('os').path.exists('/home/user/poc/places.json') else []
if PL:
    json.dump(PL,open('data/osm_places.json','w',encoding='utf-8'),ensure_ascii=False)
PL=json.load(open('data/osm_places.json',encoding='utf-8'))
s=re.sub(r'const OSM_PLACES=.*?;\n','',s,flags=re.S)
s=s.replace('const OSM_POIS=','const OSM_PLACES='+json.dumps(PL,ensure_ascii=False,separators=(',',':'))+';\nconst OSM_POIS=',1)
open('www/index.html','w',encoding='utf-8').write(s)
print(XY)
