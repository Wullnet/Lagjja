"""Rrugët e Prishtinës nga OSM (data/osm_roads_raw.json) -> www/data/roads.json, të thjeshtuara. Licenca ODbL, © OpenStreetMap contributors."""
import json,math
CL={'motorway':0,'trunk':0,'primary':1,'secondary':2,'tertiary':2}
cs=math.cos(math.radians(42.66))
def dp(pts,eps):
    if len(pts)<3:return pts
    (x1,y1),(x2,y2)=pts[0],pts[-1];dx,dy=x2-x1,y2-y1;L=math.hypot(dx,dy) or 1e-9
    d=[abs(dy*(x-x1)-dx*(y-y1))/L for x,y in pts[1:-1]];i=max(range(len(d)),key=d.__getitem__)
    return dp(pts[:i+2],eps)[:-1]+dp(pts[i+1:],eps) if d[i]>eps else [pts[0],pts[-1]]
out=[]
for e in json.load(open('data/osm_roads_raw.json',encoding='utf-8'))['elements']:
    g=[(p['lon']*111320*cs,p['lat']*111320) for p in e.get('geometry',[])]
    g=dp(g,4)
    q=[(round(y/111320*1e5),round(x/111320/cs*1e5)) for x,y in g]
    flat=[q[0][0],q[0][1]]+[v for a,b in zip(q[1:],q) for v in (a[0]-b[0],a[1]-b[1])]
    out.append([CL.get(e['tags']['highway'],3),e['tags'].get('name:sq') or e['tags'].get('name') or '',flat])
json.dump(out,open('www/data/roads.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
import os;print(len(out),'rrugë,',os.path.getsize('www/data/roads.json')//1024,'KB')
