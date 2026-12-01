"""Raportet mbikëqyrëse mujore të Drejtorisë së Investimeve Kapitale (2018–2021, Prishtina Online):
për çdo projekt: vlera, operatori, nr. i kontratës (= nr. i procedurës në e-Prokurim), situacionet e paguara, vlerësimi i progresit.
Rezultati: data/mbikeqyrja_mujore.json (çelësi: numri i procedurës 616-YY-N-a-b-c)."""
import pymupdf,re,json,glob,os
M=['janar','shkurt','mars','prill','maj','qershor','korrik','gusht','shtator','tetor','nentor','dhjetor']
def money(s):
    s=s.replace(' ','').replace('€','').strip('.,')
    if not re.search(r'\d',s):return None
    seps=[i for i,c in enumerate(s) if c in '.,']
    if not seps:return float(s)
    last=seps[-1];dec=len(s)-last-1
    if dec in (1,2):ip,fp=s[:last],s[last+1:]
    else:ip,fp=s,''
    ip=re.sub(r'[.,]','',ip)
    try:return float(ip+('.'+fp if fp else ''))
    except:return None
MON=r'\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?\s*€?'
DONE=re.compile(r'(?i)(?<!nuk )(?<!pa )(ka|kan[eë]|jan[eë]|është|eshte)?\s*p[eë]rfundua?r|pranim\w* teknik|pranuar teknikisht|periudh\w* e garanc|p[eë]rfunduan')
NOTDONE=re.compile(r'(?i)nuk (ka|kan[eë]|jan[eë]) p[eë]rfund|pa p[eë]rfunduar|para p[eë]rfundimit')
out={}
files=sorted(glob.glob('data/mujore/ik_*.pdf'),key=lambda f:(int(f.split('_')[1]),M.index(f.split('_')[2][:-4])))
for f in files:
    y=int(f.split('_')[1]);mo=M.index(f.split('_')[2][:-4])+1
    try:t=re.sub(r'\s+',' ',' '.join(p.get_text() for p in pymupdf.open(f)))
    except Exception as e:print(f,e);continue
    for seg in re.split(r'Projekti\s*:',t)[1:]:
        seg=seg[:4000]
        nm=re.match(r'\s*(.{5,200}?)\s*(Vlera e projektit|Vlera e kontrat)',seg)
        nr=re.search(r'Nr\.?\s*:?\s*(616)[\s\-/]*0?(\d{2})[\s\-/]*0*(\d{1,6})[\s\-/]*(\d)[\s\-/]*(\d)[\s\-/]*(\d)',seg)
        if not nm or not nr:continue
        key=f'616-{nr.group(2)}-{int(nr.group(3))}-{nr.group(4)}-{nr.group(5)}-{nr.group(6)}'
        v=re.search(r'Vlera e (?:projektit|kontrat\w*)\s*:?\s*(\d{1,3}(?:[ .,]\d{3})*(?:[.,]\d{1,2})?)',seg)
        op=re.search(r'Operatori\s*(?:ekonomik)?\s*:?\s*(.{3,80}?)\s*Nr',seg)
        sit=re.search(r'Pagesat e proceduara\)(.*?)(Vonesat|Shkalla)',seg)
        amts=[a for a in (money(x) for x in re.findall(MON,re.sub(r'Situacion\w*\s*\(?\s*[IVX ]+\s*\)?','',sit.group(1)) )) if a and a>50] if sit else []
        prog=re.search(r'Vlerësimi i progresit në projekt\s*(.{0,400}?)(?:\d+ \d+ \d+|RAPORTI MBIK|$)',seg)
        pr=(prog.group(1).strip() if prog else '')[:300]
        done=bool(DONE.search(pr)) and not NOTDONE.search(pr)
        rec={'muaji':f'{y}-{mo:02d}','emri':nm.group(1).strip(' "“”')[:150],'vlera':money(v.group(1)) if v else None,'operatori':op.group(1).strip() if op else None,
             'situacionet':amts,'paguar':round(sum(amts),2),'progresi':pr,'perfunduar':done}
        L=out.setdefault(key,[])
        if L and L[-1]['muaji']==rec['muaji']:
            if rec['paguar']>=L[-1]['paguar']:L[-1]=rec
        else:L.append(rec)
json.dump(out,open('data/mbikeqyrja_mujore.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(files),'raporte |',len(out),'kontrata |',sum(1 for v in out.values() if any(r['perfunduar'] for r in v)),'me "përfunduar" në vlerësim')
