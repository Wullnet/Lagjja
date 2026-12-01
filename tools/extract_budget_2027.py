"""Projektet kapitale të propozuara në buxhetin 2027 (data/buxheti_2027.xlsx, Komuna e Prishtinës, shtator 2026).
Lagjja: emri i lagjes ose rruga (lista zyrtare BL / OSM) në emrin e projektit. Rezultati: data/plan_2027.json"""
import openpyxl,re,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import geo
H=json.load(open('data/hoods.json',encoding='utf-8'));GR=geo.load()
ws=openpyxl.load_workbook('data/buxheti_2027.xlsx',read_only=True,data_only=True)['Sheet1']
out=[];sec=None;dr=''
for r in ws.iter_rows(values_only=True):
    c=[x for x in r if x is not None]
    if not c:continue
    if isinstance(c[0],str) and re.match(r'^(I|II|III)(\.\d+)*$',c[0].strip()):
        code=c[0].strip();sec=code if re.match(r'^(I\.4|II\.4|III\.4)',code) else None;dr=str(c[1]).strip() if len(c)>1 else dr;continue
    if not sec or not isinstance(c[0],(int,float)) or len(c)<3 or not isinstance(c[1],str):continue
    nums=[x for x in c[2:] if isinstance(x,(int,float))]
    if not nums:continue
    name=re.sub(r'\s+',' ',c[1]).strip();tot=nums[-1];t=geo.n(name)
    hs=[k for k,v in H.items() if v['regex'] and re.search(v['regex'],t)]
    if geo.RURAL.search(t) or re.search(r'\bfshat',t):hs=[]  # projekte në fshatra / disa vendbanime: nivel qyteti
    elif not hs:
        lo=geo.locate(name,*GR);L=geo.official(name,GR[2],lo) or lo
        if L and L.get('hood'):hs=[L['hood']]
    out.append({'e':name[:140],'b':round(tot),'d':dr.title()[:60],'hs':sorted(set(hs))})
json.dump(out,open('data/plan_2027.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out),'projekte kapitale 2027 | gjithsej €',round(sum(x['b'] for x in out)),'| me lagje',sum(1 for x in out if x['hs']))
for x in [x for x in out if x['hs']][:14]:print('  ',x['hs'],'|',x['e'][:70],'|',x['b'])
