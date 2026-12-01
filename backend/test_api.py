from fastapi.testclient import TestClient
import os,tempfile
os.environ['LAGJJA_DB']=tempfile.mktemp(suffix='.db');os.environ['LAGJJA_ADMIN_TOKEN']='t'
from backend.app import app
with TestClient(app) as c:
    assert c.get('/health').json()['ok']
    s=c.get('/hoods/kalabria/summary').json();print(s);assert s['projekte']>0 and s['paguar'] is None
    print(len(c.get('/projects?city=true&limit=5').json()),c.get('/top-contractors').json()['kontraktoret'][:2])
    r=c.post('/reports',json={'hood':'dardania','kategoria':'rruge','pershkrimi':'Gropë e madhe në rrugë'});assert r.status_code==201;print(r.json())
    assert c.post('/reports',json={'hood':'x','kategoria':'rruge','pershkrimi':'Gropë e madhe në rrugë'}).status_code==422
    assert c.patch('/reports/1/status?status=zgjidhur').status_code==401
    assert c.patch('/reports/1/status?status=zgjidhur',headers={'x-admin-token':'t'}).status_code==200
    from backend import collectors;print('keds:',collectors.keds())
print('TESTET OK')
