"""Projektet kapitale dhe pagesat vjetore nga raportet financiare buxhetore të Komunës (PDF), 2021–2025.
Kolonat lexohen sipas titujve (Buxheti / Shpenzimet [TM1..TM4] / Mbetja). Rreshtat me disa projekte në një qelizë ndahen.
Çdo drejtori validohet me rreshtin TOTALI. Përdorim: extract_capital_annual.py <pdf> <out.json> <viti>"""
import pymupdf,re,json,sys,unicodedata
n=lambda s:unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
H={k:v['regex'] for k,v in json.load(open('data/hoods.json',encoding='utf-8')).items() if v['regex']}
NUM=re.compile(r'-?\d{1,3}(?:,\d{3})*\.\d{2}|(?<![\w.])-(?![\w.])')
def nums(c):return [0.0 if t=='-' else float(t.replace(',','')) for t in NUM.findall(c or '')]
def run(pdf,out,year):
    d=pymupdf.open(pdf);res=[];checks=[];pos=[];dr='';sb=ss=0;seen=set()
    for p in d:
        for t in p.find_tables().tables:
            rows=t.extract()
            if not rows or 'Kodi' not in ' '.join(c or '' for c in rows[0]):continue
            hd=[(re.sub(r'\s+',' ',c or ''),i) for i,c in enumerate(rows[0]) if c and c.strip()]
            def reg(pred):
                out=[]
                for k,(h,i) in enumerate(hd):
                    if pred(h):out.append((i,hd[k+1][1] if k+1<len(hd) else len(rows[0])))
                return out
            RB=reg(lambda h:h.startswith('Buxheti'));RM=reg(lambda h:h.startswith('Mbetja'));RS=reg(lambda h:h.startswith('Shpenz') or h.startswith('Totali i Shpenz'));RN=reg(lambda h:h.startswith('Përshkrimi'))
            if not RB or not RS:continue
            def val(r,R):
                o=[]
                for a,b in R:
                    for c in r[a:b]:
                        v=nums(c)
                        if v:o.append(v);break
                    else:o.append([])
                return o
            for r in rows[1:]:
                r=[(c or '').strip() for c in r]
                if not any(r):continue
                joined=' '.join(c for c in r if c)
                if re.fullmatch(r'[\d\s=\-/+]+',joined) or 'Kodi i' in joined:continue
                name=' '.join(r[a] for a,b in RN for a in [a] ) if RN else ''
                name=' '.join(c for a,b in RN for c in r[a:b] if c and not NUM.fullmatch(c))
                codes=re.findall(r'\b\d{5}\b',' '.join(r[:RN[0][0]] if RN else r[:1]))
                bv=val(r,RB)[0];sv=[x for x in val(r,RS)]
                if not bv and RM and len(RS)==1 and sv and sv[0] and len(codes)==1:  # buxheti mungon në nxjerrje: Buxheti = Shpenzimet + Mbetja (formula e raportit)
                    mv=val(r,RM)[0]
                    if mv:bv=[round(sv[0][0]+mv[0],2)]
                if re.match(r'(TOTALI|GJITHSEJ|N[EË]NTOTAL)',re.sub(r'\s','',name).upper()) or re.match(r'(TOTALI|GJITHSEJ|N[EË]NTOTAL)',re.sub(r'\s','',joined).upper()):
                    allv=nums(' '.join(c for c in r if c and not c.endswith('%')))
                    tb=bv[0] if bv else (allv[0] if allv else None)
                    if len(RS)>1:ts=sum(x[0] for x in sv if x) if bv else sum(allv[1:1+len(RS)])
                    else:ts=sv[0][0] if (bv and sv and sv[0]) else (allv[1] if len(allv)>1 else None)
                    c=(dr,tb,ts,round(sb,2),round(ss,2))
                    if c not in checks:checks.append(c);pos.append(len(res))
                    sb=ss=0;continue
                if not bv:
                    nd=re.sub(r'\s+',' ',joined).strip()
                    if re.match(r'(Drejtoria|DREJTORIA)',nd) and nd!=dr:
                        if sb or ss:
                            c=(dr,None,None,round(sb,2),round(ss,2))
                            if c not in checks:checks.append(c)
                        dr=nd;sb=ss=0
                    continue
                k=max(len(codes),1)
                if k>1 and len(bv)!=k:  # qelizë me disa projekte ku vlerat nuk përputhen: çifto sa të jetë e mundur
                    k=min(k,len(bv));codes=codes[:k]
                if len(bv)<k or not bv:continue
                names=[l.strip() for l in name.split('\n') if l.strip()] if False else None
                for j in range(k):
                    b=bv[j] if k>1 else bv[0]
                    pick=lambda x:(x[j] if j<len(x) else 0.0) if k>1 else (x[0] if x else 0.0)
                    s=sum(pick(x) for x in sv)
                    code=codes[j] if codes else None
                    key=(code,round(b,2),round(s,2)) if code else (round(b,2),round(s,2),re.sub(r'\W','',name)[:40])
                    if key in seen:continue
                    seen.add(key);sb+=b;ss+=s
                    res.append({'kodi':code,'drejtoria':dr,'emri':re.sub(r'\s+',' ',name).strip() if k==1 else None,'buxheti':b,'paguar':s,'viti':year})
    # Raporti vetë e deklaron totalin ("për shpenzime kapitale janë shpenzuar X"); tabelat pas këtij seksioni rilistojnë projektet sipas burimit.
    OFF={2020:16421119.14,2021:17340427.99,2022:18365239.45,2023:37524475.95}  # nga tabelat krahasuese 3-vjeçare të raporteve 2022–2025
    txt=re.sub(r'\s+',' ',' '.join(pg.get_text() for pg in d))
    m=re.search(r'për shpenzime kapitale janë shpenzuar ([\d,]+(?:\.\d\d)?)',txt)
    off=OFF.get(year) or (float(m.group(1).replace(',','')) if m else None)
    cut=None;cum=0
    if off:
        for i,x in enumerate(res):
            cum+=x['paguar']
            if abs(cum-off)<2:cut=i+1;break
        if not cut:  # përdor rreshtat TOTALI të raportit
            ct=0
            for c,ps in zip([c for c in checks if c[1] is not None],[q for c,q in zip(checks,pos) if c[1] is not None]):
                ct+=c[2] or 0
                if abs(ct-off)<2:cut=ps;break
        if cut:res=res[:cut]
    run.official=off;run.cut=bool(cut)
    for x in res:
        x['lagjja']=None
        if x['emri']:
            hs=[k for k,p in H.items() if re.search(p,n(x['emri']))];x['lagjja']=hs[0] if len(hs)==1 else None
        x['burimi']=f'Komuna e Prishtinës, Raporti financiar buxhetor janar–dhjetor {year}'
    json.dump(res,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1);return res,checks
if __name__=='__main__':
    res,checks=run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
    ok=sum(1 for c in checks if c[1] is not None and abs(c[1]-c[3])<1 and abs((c[2] or 0)-c[4])<1);checks_tot=sum(1 for c in checks if c[1] is not None)
    print(sys.argv[3],len(res),'projekte | buxheti',round(sum(x['buxheti'] for x in res)),'| paguar',round(sum(x['paguar'] for x in res)),'| me lagje',sum(1 for x in res if x['lagjja']),'| pa emër',sum(1 for x in res if not x['emri']),f'| drejtori OK {ok}/{checks_tot} (me TOTALI)','| zyrtare',run.official,'| përputhet' if run.cut else '| NUK PËRPUTHET')
    for dr,tb,ts,sb,ss in checks:
        if tb is None:print(f'   {dr[:38]:38} (pa rresht TOTALI në raport) nxjerrë {sb:>14,.2f} {ss:>14,.2f}');continue
        if not(abs(tb-sb)<1 and abs((ts or 0)-ss)<1):print(f'   {dr[:38]:38} TOTALI {tb or 0:>14,.2f} {ts or 0:>14,.2f} | nxjerrë {sb:>14,.2f} {ss:>14,.2f}')
