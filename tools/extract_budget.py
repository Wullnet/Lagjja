"""Projektet kapitale të buxhetit të vitit të ardhshëm (Excel i Komunës së Prishtinës) -> data/plan_<viti>.json dhe www/index.html.
Përdorim: python3 -I tools/extract_budget.py <viti> <skedari.xlsx> "<përshkrimi i burimit>"
Lagjja: emri i lagjes ose rruga (lista zyrtare BL / OSM) në emrin e projektit. Rezultati: data/plan_2027.json"""
import openpyxl,re,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import geo
H=json.load(open('data/hoods.json',encoding='utf-8'));GR=geo.load()
Y=int(sys.argv[1]) if len(sys.argv)>1 else 2027;F=sys.argv[2] if len(sys.argv)>2 else f'data/buxheti_{Y}.xlsx';SRC=sys.argv[3] if len(sys.argv)>3 else f'Buxheti {Y} i Komunës së Prishtinës'
wb=openpyxl.load_workbook(F,read_only=True,data_only=True);ws=wb[wb.sheetnames[0]]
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
    lo2=geo.locate(name,*GR);ll=[lo2['lat'],lo2['lon']] if lo2 and lo2.get('lat') else None
    out.append({'e':name[:140],'b':round(tot),'d':dr.title()[:60],'hs':sorted(set(hs)),'ll':ll})
json.dump(out,open(f'data/plan_{Y}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
s=open('www/index.html',encoding='utf-8').read()
s=re.sub(r'const PLAN27=.*?;\n','const PLAN27='+json.dumps([[x['e'],x['b'],x['hs'],x['d'],x['ll']] for x in out],ensure_ascii=False,separators=(',',':'))+';\n',s,count=1,flags=re.S)
s=re.sub(r'const PLAN_YEAR=\d+;','const PLAN_YEAR=%d;'%Y,s,count=1)
s=re.sub(r'const P27SRC=".*?";','const P27SRC='+json.dumps(SRC,ensure_ascii=False)+';',s,count=1)
open('www/index.html','w',encoding='utf-8').write(s)
print(len(out),'projekte kapitale 2027 | gjithsej €',round(sum(x['b'] for x in out)),'| me lagje',sum(1 for x in out if x['hs']),'| me pozicion në hartë',sum(1 for x in out if x['ll']))
for x in [x for x in out if x['hs']][:14]:print('  ',x['hs'],'|',x['e'][:70],'|',x['b'])
