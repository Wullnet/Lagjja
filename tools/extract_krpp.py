"""Nxjerr tenderët e Komunës së Prishtinës nga arkivi OCDS i KRPP-së (data.open-contracting.org/en/publication/115).
Përdorim: python3 -I tools/extract_krpp.py <dosja_me_YYYY.jsonl.gz> data/krpp_prishtina.json
Të dhënat: KRPP (licenca nuk është deklaruar nga botuesi; shih data/README.md)."""
import gzip,json,glob,re,sys,os
ENTITY='KUVENDI I KOMUNES SE PRISHTINES'
INFRA=re.compile(r'rrug|trotuar|ndri[cç]im|park|shkoll|[cç]erdh|kanaliz|asfalt|rehabilit|nd[eë]rtim|ujesjell|sheshi|var(r)?ez|gjelb',re.I)
def run(src,out):
    res=[]
    for f in sorted(glob.glob(os.path.join(src,'*.jsonl.gz'))):
        for l in gzip.open(f,'rt',encoding='utf-8'):
            x=json.loads(l);t=x.get('tender') or {}
            if ((t.get('procuringEntity') or {}).get('party') or {}).get('name')!=ENTITY: continue
            aw=x.get('award') or []
            res.append({'ocid':x['ocid'],'data':x.get('date','')[:10],'titulli':t.get('title',''),
              'kategoria':t.get('mainProcurementCategory'),'metoda':t.get('procurementMethodDetails'),
              'vlera_tenderit':(t.get('value') or {}).get('amount'),
              'vlera_dhenies':round(sum((a.get('value') or {}).get('amount') or 0 for a in aw),2) if aw else None,
              'fituesit':sorted({(s.get('party') or {}).get('name','') for a in aw for s in a.get('suppliers',[])}),
              'infrastrukture':bool(INFRA.search(t.get('title',''))),
              'burimi':'KRPP/OCDS','url_dokumenti':next((d.get('url') for d in t.get('documents',[]) if d.get('url')),None)})
    res.sort(key=lambda r:r['data'])
    json.dump(res,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(len(res),'tenderë ->',out)
if __name__=='__main__': run(sys.argv[1],sys.argv[2])
