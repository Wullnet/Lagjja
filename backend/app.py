"""Backend i Lagjja v1.004 (FastAPI + SQLite). Nis: uvicorn backend.app:app --reload
Burimet: data/krpp_prishtina.json (KRPP/OCDS). Pagesat dhe realizimi fizik nuk ekzistojnë në këtë burim."""
import json,os,re,sqlite3,unicodedata,secrets
from pathlib import Path
from fastapi import FastAPI,HTTPException,Header,Query
from pydantic import BaseModel,Field
ROOT=Path(__file__).resolve().parent.parent
DB=os.environ.get('LAGJJA_DB',str(ROOT/'backend'/'lagjja.db'))
ADMIN=os.environ.get('LAGJJA_ADMIN_TOKEN')  # pa token, shkrimi i ndërprerjeve është i çaktivizuar
HOODS={k:v['regex'] for k,v in json.load(open(Path(__file__).resolve().parent.parent/'data'/'hoods.json',encoding='utf-8')).items() if v['regex']}
ASCII=lambda s:unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
def db():
    c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;return c
def init(reload=False):
    c=db();c.executescript("""create table if not exists tenders(ocid text primary key,data text,titulli text,kategoria text,vlera_tenderit real,vlera_dhenies real,fituesit text,hood text,infra int,url text);
    create table if not exists reports(id integer primary key,hood text not null,kategoria text not null,pershkrimi text not null,lat real,lon real,status text default 'i raportuar',burimi text default 'qytetar',krijuar text default current_timestamp);
    create table if not exists outages(id integer primary key,lloji text,burimi text,hood text,fillimi text,mbarimi text,pershkrimi text,url text,unique(burimi,url,fillimi));""")
    if reload or not c.execute('select 1 from tenders limit 1').fetchone():
        f=ROOT/'data'/'krpp_prishtina.json'
        if f.exists():
            for x in json.load(open(f,encoding='utf-8')):
                hs=[k for k,p in HOODS.items() if re.search(p,ASCII(x['titulli']))]
                c.execute('insert or replace into tenders values(?,?,?,?,?,?,?,?,?,?)',(x['ocid'],x['data'],x['titulli'],x['kategoria'],x['vlera_tenderit'],x['vlera_dhenies'],json.dumps(x['fituesit'],ensure_ascii=False),hs[0] if len(hs)==1 else None,int(x['infrastrukture']),x['url_dokumenti']))
    c.commit();c.close()
from fastapi.middleware.cors import CORSMiddleware
app=FastAPI(title='Lagjja API',version='1.009')
app.add_middleware(CORSMiddleware,allow_origins=os.environ.get('LAGJJA_CORS','*').split(','),allow_methods=['GET','POST'],allow_headers=['Content-Type'])
@app.on_event('startup')
def _s():init()
def rows(q,a=()):
    c=db();r=[dict(x) for x in c.execute(q,a)];c.close();return r
def src(r):  # çdo përgjigje financiare ka burimin dhe statusin e verifikimit
    return {'burimi':'KRPP/OCDS','statusi':'i përpunuar automatikisht','paguar':None,'realizimi_fizik':None,**r}
@app.get('/health')
def health():return {'ok':True,'versioni':'1.009'}
@app.get('/hoods/{hood}/summary')
def summary(hood:str):
    if hood not in HOODS:raise HTTPException(404,'lagje e panjohur')
    r=rows('select count(*) n,coalesce(sum(vlera_tenderit),0) tender,coalesce(sum(vlera_dhenies),0) kontrata from tenders where hood=? and (infra=1 or kategoria="works")',(hood,))[0]
    return src({'lagjja':hood,'projekte':r['n'],'vlera_tenderit':r['tender'],'vlera_kontratave':r['kontrata']})
@app.get('/projects')
def projects(hood:str|None=None,year:int|None=None,city:bool=False,limit:int=Query(50,le=500)):
    q='select * from tenders where (infra=1 or kategoria="works")';a=[]
    if city:q+=' and hood is null'
    elif hood:q+=' and hood=?';a.append(hood)
    if year:q+=' and substr(data,1,4)=?';a.append(str(year))
    return [src(x) for x in rows(q+' order by vlera_tenderit desc limit ?',a+[limit])]
@app.get('/top-contractors')
def top(hood:str|None=None):
    out={};
    for x in rows('select fituesit,vlera_dhenies from tenders where vlera_dhenies>0'+(' and hood=?' if hood else ''),(hood,) if hood else ()):
        for f in filter(None,json.loads(x['fituesit'])):out[f]=out.get(f,0)+x['vlera_dhenies']
    return src({'kontraktoret':sorted(({'emri':k,'vlera':round(v)} for k,v in out.items()),key=lambda z:-z['vlera'])[:10],'shenim':'Vlera ndahet plotësisht te çdo fitues; kontratat me shumë fitues numërohen shumëfish.'})
class Report(BaseModel):
    hood:str;kategoria:str=Field(pattern='^(rruge|ndricim|uje|mbetje|gjelber|tjeter)$');pershkrimi:str=Field(min_length=10,max_length=1000);lat:float|None=None;lon:float|None=None
RESP={'rruge':'Komuna','ndricim':'Komuna','uje':'KRU Prishtina','mbetje':'Komuna / pastrimi','gjelber':'Komuna','tjeter':'Komuna'}
@app.post('/reports',status_code=201)
def new_report(r:Report):
    if r.hood not in HOODS:raise HTTPException(422,'lagje e panjohur')
    c=db();cur=c.execute('insert into reports(hood,kategoria,pershkrimi,lat,lon) values(?,?,?,?,?)',(r.hood,r.kategoria,r.pershkrimi,r.lat,r.lon));c.commit();i=cur.lastrowid;c.close()
    return {'id':i,'status':'i raportuar','institucioni_i_mundshem':RESP[r.kategoria],'shenim':'Raportimi nuk është dërguar te institucioni dhe nuk ka konfirmim pranimi prej tij.'}
@app.get('/reports')
def reports(hood:str|None=None):return [{**x,'burimi':'qytetar (i paverifikuar)'} for x in rows('select * from reports'+(' where hood=?' if hood else '')+' order by id desc limit 200',(hood,) if hood else ())]
@app.patch('/reports/{rid}/status')  # portal minimal për institucionet
def set_status(rid:int,status:str=Query(pattern='^(i raportuar|pranuar nga institucioni|në trajtim|zgjidhur|refuzuar)$'),x_admin_token:str|None=Header(None)):
    if not ADMIN or not x_admin_token or not secrets.compare_digest(x_admin_token,ADMIN):raise HTTPException(401,'token i pavlefshëm')
    c=db();n=c.execute('update reports set status=? where id=?',(status,rid)).rowcount;c.commit();c.close()
    if not n:raise HTTPException(404,'raportimi nuk ekziston')
    return {'id':rid,'status':status}
@app.get('/capital')
def capital(hood:str|None=None,year:int=2026):
    f=ROOT/'data'/f'kapitale_{year}.json'
    if not f.exists():raise HTTPException(404,'nuk ka raport për këtë vit')
    d=json.load(open(f,encoding='utf-8'))
    for x in d:x.setdefault('paguar_2026',x.get('paguar'))
    return [{**x,'statusi':'i verifikuar (dokument zyrtar)','shenim':'Realizim financiar, jo fizik.'} for x in d if not hood or x['lagjja']==hood]
@app.get('/capital/official')
def capital_official():
    return json.load(open(ROOT/'data'/'kapitale_vjetore.json',encoding='utf-8'))
@app.get('/outages')
def outages():return rows('select * from outages order by fillimi desc limit 100')
