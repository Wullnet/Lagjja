"""Projektet kapitale dhe pagesat e vitit 2025 nga raporti vjetor financiar buxhetor i Komunës (PDF, faqet me tabelat 'Kodi i projektit').
Validim: shumat krahasohen me rreshtin TOTALI të çdo drejtorie."""
import pymupdf,re,json,sys,os,unicodedata
n=lambda s:unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
H={k:v['regex'] for k,v in json.load(open('data/hoods.json',encoding='utf-8')).items() if v['regex']}
num=lambda c:float(c.replace(',','')) if c and re.fullmatch(r'-?[\d,]+\.\d\d',c.strip()) else None
def run(pdf,out):
    d=pymupdf.open(pdf);res=[];checks=[];seen=set();last=None;dr='';sb=ss=0;pend='';pnum=False
    for p in d:
        for t in p.find_tables().tables:
            rows=t.extract()
            if not rows or 'Kodi' not in ' '.join(c or '' for c in rows[0]):continue
            cur=None
            for r in rows[2:]:
                cells=[(c or '').strip() for c in r if c and c.strip()]
                if not cells:continue
                vals=[num(c) for c in cells];nums=[v for v in vals if v is not None]
                txt=[c for c,v in zip(cells,vals) if v is None and not c.endswith('%') and c!='-']
                if re.sub(r'\s','',' '.join(txt)).upper().startswith('TOTALI'):
                    (last.__setitem__('emri',last['emri']+' '+pend) if pend and last and not pnum else None);pend='';pnum=False
                    checks.append((dr,nums[0] if nums else None,nums[1] if len(nums)>1 else None,round(sb,2),round(ss,2)));cur=None;sb=ss=0;continue
                if not nums and txt and not re.fullmatch(r'\d{5}',cells[0]):
                    if re.match(r'(Drejtoria|DREJTORIA)',txt[0]):dr=' '.join(txt);cur=None
                    else:pend=(pend+' '+' '.join(txt)).strip()
                    continue
                code=cells[0] if re.fullmatch(r'\d{5}',cells[0]) else None
                name=' '.join(c for c in txt if c!=code)
                b,s=(nums+[None,None])[:2]
                if b is None:continue
                if not code:pend=(pend+' '+name).strip();pnum=True;continue  # pjesë e emrit me 'mbetjen', i përket rreshtit me kod që vjen
                if pend and not pnum and last and re.match(r'[A-ZÇË]',name or 'x'):last['emri']+=' '+pend  # vazhdim i emrit të mëparshëm
                elif pend:name=pend+' '+name
                pend='';pnum=False
                key=(code,name,b,s)
                if key in seen:continue
                seen.add(key);sb+=b;ss+=s or 0
                cur={'kodi':code,'drejtoria':dr,'emri':re.sub(r'\s+',' ',name),'buxheti':b,'paguar':s or 0.0};res.append(cur);last=cur
    for x in res:
        x['emri']=re.sub(r'\s+',' ',re.sub(r'Kodi i projektit Përshkrimi Buxheti Shpenzimet Mbetja( Progresi i në %)? 1 2 3 3=2-3 4=3/2','',re.sub(r'\s+',' ',x['emri']))).strip();hs=[k for k,p in H.items() if re.search(p,n(x['emri']))]
        x['lagjja']=hs[0] if len(hs)==1 else None;x['viti']=2025;x['burimi']='Komuna e Prishtinës, Raporti financiar buxhetor janar–dhjetor 2025'
    json.dump(res,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    return res,checks
if __name__=='__main__':
    res,checks=run(sys.argv[1],sys.argv[2])
    print(len(res),'projekte | buxheti',round(sum(x['buxheti'] for x in res)),'| paguar',round(sum(x['paguar'] for x in res)),'| me lagje',sum(1 for x in res if x['lagjja']))
    for dr,tb,ts,sb,ss in checks:print(f'{dr[:40]:40} TOTALI {tb:>14,.2f} {ts:>14,.2f} | nxjerrë {sb:>14,.2f} {ss:>14,.2f} {"OK" if tb and abs(tb-sb)<1 and abs((ts or 0)-ss)<1 else "DIFERENCË"}')
