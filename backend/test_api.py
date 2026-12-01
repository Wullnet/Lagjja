import os,tempfile,pytest
os.environ['LAGJJA_DB']=tempfile.mktemp(suffix='.db');os.environ['LAGJJA_ADMIN_TOKEN']='t'
from fastapi.testclient import TestClient
from backend.app import app
@pytest.fixture(scope='module')
def c():
    with TestClient(app) as cl:yield cl
def test_health(c):assert c.get('/health').json()['ok']
def test_summary_pa_pagesa(c):
    s=c.get('/hoods/kalabria/summary').json();assert s['projekte']>0 and s['paguar'] is None and s['burimi']=='KRPP/OCDS'
def test_lagje_e_panjohur(c):assert c.get('/hoods/xyz/summary').status_code==404
def test_projekte_qyteti(c):assert len(c.get('/projects?city=true&limit=5').json())==5
def test_kontraktoret_pa_emra_bosh(c):assert all(k['emri'] for k in c.get('/top-contractors').json()['kontraktoret'])
def test_kapitale_totali(c):
    d=c.get('/capital').json();assert len(d)>100 and round(sum(x['buxheti'] for x in d))==47062048 and round(sum(x['paguar_2026'] for x in d))==13232177
def test_raportimi(c):
    r=c.post('/reports',json={'hood':'dardania','kategoria':'rruge','pershkrimi':'Gropë e madhe në rrugë'});assert r.status_code==201 and 'nuk është dërguar' in r.json()['shenim']
    assert c.post('/reports',json={'hood':'x','kategoria':'rruge','pershkrimi':'Gropë e madhe në rrugë'}).status_code==422
    assert c.post('/reports',json={'hood':'dardania','kategoria':'rruge','pershkrimi':'shkurt'}).status_code==422
def test_portali_kerkon_token(c):
    assert c.patch('/reports/1/status?status=zgjidhur').status_code==401
    assert c.patch('/reports/1/status?status=zgjidhur',headers={'x-admin-token':'gabim'}).status_code==401
    assert c.patch('/reports/1/status?status=zgjidhur',headers={'x-admin-token':'t'}).status_code==200
def test_kapitale_2025(c):
    d=c.get('/capital?year=2025').json();assert round(sum(x['buxheti'] for x in d))==72256626 and round(sum(x['paguar'] for x in d))==71516079
    assert c.get('/capital?year=1999').status_code==404
def test_kapitale_zyrtare(c):
    v={x['viti']:x for x in c.get('/capital/official').json()['vitet']};assert v[2024]['paguar']==56358577.25 and v[2020]['buxheti'] is None
    assert round(sum(x['paguar'] for x in c.get('/capital?year=2024').json()))==56358578
def test_kapitale_2023_perputhet(c):
    d=c.get('/capital?year=2023').json();assert round(sum(x['paguar'] for x in d))==37524476 and round(sum(x['buxheti'] for x in d))==86501200
