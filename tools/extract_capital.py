"""Nxjerr projektet kapitale dhe pagesat (TM1–TM3 2026) nga raporti financiar buxhetor i Komunës së Prishtinës (Excel).
Burimi: prishtina.rks-gov.net/raportet-financiare. Shënim: 'progresi' këtu është realizim FINANCIAR (shpenzuar/buxhet), jo fizik."""
import openpyxl,json,re,sys,unicodedata
n=lambda s:unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
H={'dardania':r'dardani','ulpiana':r'ulpian','pejton':r'pejton','arberia':r'arberi|dragodan','kalabria':r'kalabri|sofali','tophane':r'tophan','mati1':r'\bmati\b','velania':r'velani','lakrishte':r'lakrisht','kodra':r'kodra e diell','bregu':r'bregu i diell'}
def num(v):return v if isinstance(v,(int,float)) else None
def run(f,out):
    ws=openpyxl.load_workbook(f,read_only=True,data_only=True)['Shpenzimet kapitale'];res=[];cur=None;dr=''
    for r in ws.iter_rows(values_only=True):
        r=list(r)+[None]*9;txt=r[1] if isinstance(r[1],str) else ''
        if re.match(r'\s*(Drejtoria|DREJTORIA|\d{5}\s*-)',txt) and not any(num(x) for x in r[2:9]):dr=re.sub(r'\s+',' ',txt).replace('Adm inistr','Administr').strip();cur=None;continue
        if txt.strip().startswith('LMFPP') and (cur is None or cur.get('skip')):cur=None;continue
        if not any(x is not None for x in r):continue  # rreshtat bosh nuk e mbyllin projektin
        if 'GJITHSEJ' in txt or isinstance(r[1],int):cur=None;continue
        if isinstance(r[0],str):cur=None;continue
        if cur is None:cur={'drejtoria':dr,'emri':'','kodi':None,'v':[None]*8,'skip':txt.strip().startswith('Ekzekutim')};res.append(cur)
        if txt:cur['emri']=(cur['emri']+' '+txt).strip()
        if num(r[0]):cur['kodi']=int(r[0])
        for i in range(2,9):
            if num(r[i]) is not None and cur['v'][i-2] is None:cur['v'][i-2]=r[i]
        if (cur['kodi'] and cur['v'][0] is not None) or (cur['skip'] and any(num(x) is not None for x in r[2:9])):cur=None
    out_=[]
    for x in res:
        b,_,t1,t2,t3,mb,pct=x['v'][0],x['v'][1],x['v'][2],x['v'][3],x['v'][4],x['v'][5],x['v'][6]
        if x.get('skip') or not b or not x['emri']:continue
        b=b+(_ if isinstance(_,(int,float)) else 0)  # buxheti i rishikuar (kolona 3)
        paid=round(sum(v or 0 for v in (t1,t2,t3)),2);nm=re.sub(r'\s+',' ',x['emri'])
        hs=[k for k,p in H.items() if re.search(p,n(nm))]
        out_.append({'kodi':x['kodi'],'drejtoria':x['drejtoria'],'emri':nm,'buxheti':b,'paguar_2026':paid,'realizimi_financiar':round(paid/b,4) if b else None,'lagjja':hs[0] if len(hs)==1 else None,'burimi':'Komuna e Prishtinës, Raporti financiar buxhetor korrik–shtator 2026'})
    json.dump(out_,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1);return out_
if __name__=='__main__':
    o=run(sys.argv[1],sys.argv[2]);import collections
    print(len(o),'projekte | buxheti',round(sum(x['buxheti'] for x in o)),'| paguar',round(sum(x['paguar_2026'] for x in o)),'| me lagje',sum(1 for x in o if x['lagjja']))
    print(collections.Counter(x['drejtoria'] for x in o).most_common(12))
    for x in [x for x in o if x['lagjja']][:8]:print(' ',x['lagjja'],x['emri'][:70],x['buxheti'],x['paguar_2026'])
