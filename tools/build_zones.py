"""Lagjet e aplikacionit (ikona: 12 origjinale + lagjet që mungonin) dhe lidhja me 29 zonat urbane zyrtare.
Zonat zyrtare: Rregullorja 01-030/01-0134831/18, Shtojca 1 (data/shtojca_1_ndarja_e_zonave.pdf), georeferencuar me pika kontrolli OSM.
Gjeoreferencimi përdoret vetëm në hartën reale; ikona ruan formën origjinale."""
import json
G=json.load(open('data/zonat_zyrtare.geojson',encoding='utf-8'))
AN=json.load(open('data/layout_anchors.json'))
# id: [emri, regex, zonat zyrtare (nr)]
D={'dardania':['Dardania',r'dardani',[23]],'ulpiana':['Ulpiana',r'ulpian',[3]],'qendra':['Qendra',r'\bqafa\b|\bqafes\b',[8]],
 'pejton':['Pejton',r'pejton',[11]],'arberia':['Arbëria',r'arberi|dragodan',[27,26]],'kalabria':['Kalabria',r'kalabri|apollon',[1,20]],
 'tophane':['Tophane',r'tophan',[4]],'mati1':['Mati 1',r'mati\s*(1|i)\b',[14,29]],'velania':['Velania',r'velani',[22]],
 'lakrishte':['Lakrishte',r'lakeri?sht',[11]],'kodra':['Kodra e Diellit',r'kodr\w* e diell|sunny hill|lagj\w* e studenteve',[19]],
 'bregu':['Bregu i Diellit',r'bregu i diell|bregut te diell',[19]],
 'vreshta':['Vreshtat',r'vresht',[2]],'taslixhe':['Taslixhe',r'taslixh|cameri',[5]],'sofali':['Sofali',r'sofali',[6]],
 'shkabaj':['Shkabaj',r'shkabaj',[7]],'prishtinaere':['Prishtina e Re',r'prishtin\w* e re|veternik|lagj\w* e spitalit',[10,9]],
 'medresa':['Medresa',r'medres|qendra historike',[12]],'mati2':['Mati 2 (Mati i Vjetër)',r'mati\s*(2|ii)\b|mati i vjet',[13]],
 'muhaxheret':['Lagjja e Muhaxherëve',r'muhaxher',[15]],'kolovice':['Kolovica',r'kolovic|fusha e pajtimit',[16]],
 'kodratrimave':['Kodra e Trimave',r'kodr\w* e trimave|besian',[18,17]],'hajvali':['Hajvali',r'hajvali',[21]],
 'dodona':['Dodona',r'dodon|vellush',[22]],'cagllavica':['Çagllavica',r'cagllavic',[25,24]],'aktash':['Aktash',r'aktash',[28]]}
def cen(r):
    a=cx=cy=0
    for i in range(len(r)-1):
        (x1,y1),(x2,y2)=r[i],r[i+1];f=x1*y2-x2*y1;a+=f;cx+=(x1+x2)*f;cy+=(y1+y2)*f
    return (cy/(3*a),cx/(3*a))
Z={f['properties']['nr']:f for f in G['features']}
H={}
for k,(nm,rx,zs) in D.items():
    if k in AN:la,lo=AN[k]  # lagjet origjinale: koordinatat OSM
    else:
        pts=[cen(max([p[0] for p in Z[z]['geometry']['coordinates']],key=len)) for z in zs];la=sum(p[0] for p in pts)/len(pts);lo=sum(p[1] for p in pts)/len(pts)
    H[k]={'name':nm,'regex':rx,'zonat':zs,'lat':round(la,5),'lon':round(lo,5)}
json.dump(H,open('data/hoods.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
NM={23:'Dardania',3:'Ulpiana',8:'Qendra',11:'Pejton & Lakrishte',27:'Arbëria 1',26:'Arbëria 2',1:'Kalabria 1',20:'Kalabria 2',4:'Tophane',14:'Mati 1 Jug',29:'Mati 1 Veri',19:'Kodra e Diellit',22:'Dodona',2:'Vreshtat',5:'Taslixhe',6:'Sofali',7:'Shkabaj',10:'Prishtina e Re 1',9:'Prishtina e Re 2',12:'Medresa',13:'Mati 2 (Mati i Vjetër)',15:'Lagjja e Muhaxherëve',16:'Kolovica',18:'Kodra e Trimave 1',17:'Kodra e Trimave 2',21:'Hajvali',25:'Çagllavica 1',24:'Çagllavica 2',28:'Aktash'}
web=[{'type':'Feature','properties':{'nr':n,'emri':'B.L. '+NM[n]},'geometry':{'type':'MultiPolygon','coordinates':[[[[round(x,5),round(y,5)] for x,y in p[0]]] for p in f['geometry']['coordinates']]}} for n,f in sorted(Z.items())]
json.dump({'type':'FeatureCollection','features':web},open('www/data/zonat.geojson','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(H),'lagje në aplikacion,',len(web),'zona zyrtare')
