"""Lidh raportet mbikëqyrëse mujore (data/mbikeqyrja_mujore.json) me tenderët e KRPP:
numri i procedurës (kur përputhet) ose: operatori = fituesi i tenderit + vlera e kontratës ±3% + titull i ngjashëm."""
import json,re,unicodedata
n=lambda s:re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode())
tok=lambda s:{w[:6] for w in n(s).split() if len(w)>=4 and w not in ('ndertimi','rruges','rrugeve','lagjen','komunes','prishtines','sh','shpk','llc')}
D=json.load(open('data/mbikeqyrja_mujore.json',encoding='utf-8'))
K=json.load(open('data/krpp_prishtina.json',encoding='utf-8'))
byk={x['ocid'].split('uhzcmx-')[1]:x for x in K}
res={};how={'nr':0,'op':0}
for key,L in D.items():
    last=L[-1];x=byk.get(key)
    if x:how['nr']+=1
    else:
        best=None
        for y in K:
            if not y.get('vlera_dhenies'):continue
            ok_op=last['operatori'] and any(len(tok(last['operatori'])&tok(f))>=1 for f in y['fituesit'])
            ok_v=last['vlera'] and abs(y['vlera_dhenies']-last['vlera'])<=max(0.03*last['vlera'],50)
            sh=len(tok(last['emri'])&tok(y['titulli']))
            sc=(2 if ok_op else 0)+(2 if ok_v else 0)+min(sh,3)
            if (ok_v and (ok_op or sh>=2)) or (ok_op and sh>=3):
                if not best or sc>best[0]:best=(sc,y)
        if best:x=best[1];how['op']+=1
    if x:res[x['ocid']]={'muaji':last['muaji'],'vlera':last['vlera'],'paguar':last['paguar'],'operatori':last['operatori'],'progresi':last['progresi'],
        'perfunduar':any(r['perfunduar'] for r in L),'muaj':len(L),'emri':last['emri']}
un={k:{'emri':L[-1]['emri'],'muaji':L[-1]['muaji'],'vlera':L[-1]['vlera'],'paguar':L[-1]['paguar'],'operatori':L[-1]['operatori'],'progresi':L[-1]['progresi'],'perfunduar':any(r['perfunduar'] for r in L),'viti':int(L[0]['muaji'][:4])} for k,L in D.items() if not any(v['emri']==L[-1]['emri'] for v in res.values())}
json.dump(un,open('data/mbikeqyrja_palidhur.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
json.dump(res,open('data/mbikeqyrja_lidhur.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(D),'kontrata në raporte |',len(res),'të lidhura me tenderë (nr:',how['nr'],', operator/vlerë/titull:',how['op'],')')
