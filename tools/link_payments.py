"""Lidh projektet e tenderëve (PROJECTS) me pagesat nga raportet financiare (2023–2026) sipas ngjashmërisë së titullit,
dhe me njoftimet B52 (data e nënshkrimit, kohëzgjatja). Statusi 'Përfunduar' vendoset vetëm kur raporti tregon pagesë të plotë (>=98%)."""
import json,re,unicodedata,datetime,os
n=lambda s:unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
STOP=set('i e te ne dhe per me nga ne tek ku si qe se rruga rr rruges rrugeve lagjen lagje lagjes komunen komunes prishtines prishtine ndertimi ndertim rikonstruimi rikonstruktimi renovimi vazhdim faza punimet pune shtese projekti lot llot zona zonen'.split())
TYPES=['rrug','park','shkoll','kolektor','kanaliz','bibliotek','zjarrf','cerdh','shesh','ishull','terren','tribun','trotuar','platos','tunel','qendr','mur','ndricim','urav','ujit']
typ=lambda s:{t for t in TYPES if re.search(r'\b'+t,n(s))}
ROM={'i':1,'ii':2,'iii':3,'iv':4,'v':5,'vi':6,'pare':1,'dyte':2,'trete':3,'katert':4}
def faza(t):
    m=re.search(r'\bfaz\w*\s*(?:e\s*)?(\d|i{1,3}|iv|vi?|pare|dyte|trete|katert)\b',n(t))
    return (int(m.group(1)) if m.group(1).isdigit() else ROM.get(m.group(1))) if m else None
tok=lambda s:{w for w in re.findall(r'[a-z0-9]+',n(s)) if len(w)>=4 and w not in STOP}
CAP=[]
for y in (2023,2024,2025,2026):
    for x in json.load(open(f'data/kapitale_{y}.json',encoding='utf-8')):
        CAP.append((y,x.get('emri') or '',x['buxheti'],x.get('paguar',x.get('paguar_2026')) or 0,x.get('lagjja'),tok(x.get('emri')),typ(x.get('emri'))))
B52=json.load(open('data/b52_kontratat.json',encoding='utf-8')) if os.path.exists('data/b52_kontratat.json') else {}
NT=json.load(open('data/njoftimet_eprokurim.json',encoding='utf-8')) if os.path.exists('data/njoftimet_eprokurim.json') else {}
R={('k'+x['ocid'][-14:]):x for x in json.load(open('data/krpp_prishtina.json',encoding='utf-8'))}
s=open('www/index.html',encoding='utf-8').read()
P=json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',s,re.S).group(1))
linked=done=0
for p in P:
    T=tok(p['t']);best={}
    TY=typ(p['t'])
    x0=R.get(p['id']);k0=B52.get(x0['ocid']) if x0 else None
    endy=p['y']+1
    if k0 and k0.get('nenshkrimi'):
        dd=k0.get('dite') or ((k0.get('muaj') or 0)*30) or 365
        endy=(datetime.datetime.strptime(k0['nenshkrimi'],'%d.%m.%Y')+datetime.timedelta(days=dd)).year
    sigy=datetime.datetime.strptime(k0['nenshkrimi'],'%d.%m.%Y').year if k0 and k0.get('nenshkrimi') else p['y']
    miny=sigy;maxy=endy+1  # pagesat pranohen nga nënshkrimi deri 1 vit pas afatit të kontratës
    FZ=faza(p['t'])
    for y,e,b,pd,h,E,EY in CAP:
        if not T or not E or y<miny or y>maxy:continue
        fz=faza(e)
        if FZ and fz and FZ!=fz:continue
        sh=len(T&E);j=sh/len(T|E)
        if sh>=2 and sh/len(T)>=.8 and sh/len(E)>=.7 and (h in (None,p['h'])) and (not TY or not EY or TY&EY):
            if y not in best or j>best[y][0]:best[y]=(j,e,b,pd)
    for k in ('pay','done','sig','dur','end','mix','b52','fail','nt'):p.pop(k,None)
    p['paid']=0
    if best:
        p['pay']=[[y,round(v[2]),round(v[3]),v[1][:90]] for y,v in sorted(best.items())];linked+=1
        p['paid']=sum(x[2] for x in p['pay'])
        con=p.get('con') or 0
        if con and p['paid']>con*1.15:p['mix']=1  # pagesat e linjës buxhetore përfshijnë edhe kontrata/faza të tjera
        elif con and p['paid']>=con*.95:
            cum=0
            for yy,_,pd,_ in p['pay']:
                cum+=pd
                if cum>=con*.95:p['done']=yy;break
            p['st']=4;done+=1
        elif p['paid']>0:p['st']=max(p['st'],3)
    x=R.get(p['id']);k=B52.get(x['ocid']) if x else None
    if k and k.get('nenshkrimi'):
        p['sig']=k['nenshkrimi'];dd=k.get('dite') or ((k.get('muaj') or 0)*30) or None
        if dd:
            p['dur']=dd;p['end']=(datetime.datetime.strptime(k['nenshkrimi'],'%d.%m.%Y')+datetime.timedelta(days=dd)).strftime('%d.%m.%Y')
        if k.get('b52'):p['b52']=k['b52']
fails=0
for p in P:
    x=R.get(p['id']);L=NT.get(x['ocid']) if x else None
    if not isinstance(L,list):continue
    tp={t for t,_ in L};p['nt']=[[t,d] for t,d in L]
    b10=[d for t,d in L if t=='B10']
    if b10 and 'B52' not in tp:
        p['fail']='Anuluar më '+b10[-1];p['st']=1;fails+=1
        for k in ('done','pay','mix'):p.pop(k,None)
        p['paid']=0
    elif 'B52' in tp:p['st']=max(p['st'],2)
    elif 'B08' in tp:p['st']=max(p['st'],2)
print('anuluar:',fails)
C=json.loads(re.search(r'const CITY=(\[.*?\]);',s,re.S).group(1));cf=0
for c in C:
    L=NT.get(c.get('o'))
    c.pop('x',None)
    if isinstance(L,list):
        tp={t for t,_ in L};b10=[d for t,d in L if t=='B10']
        if b10 and 'B52' not in tp:c['x']='Anuluar më '+b10[-1];cf+=1
s=re.sub(r'const CITY=\[.*?\];',lambda m:'const CITY='+json.dumps(C,ensure_ascii=False,separators=(',',':'))+';',s,count=1,flags=re.S)
print('qyteti: anuluar',cf,'nga',len(C))
js='const PROJECTS='+json.dumps(P,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';\n'
s=re.sub(r'const PROJECTS=\[.*?\];\n',lambda m:js,s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s)
print(len(P),'projekte |',linked,'të lidhur me pagesat |',done,'të përfunduar (pagesë e plotë) |',sum(1 for p in P if p.get('sig')),'me B52')
for p in [p for p in P if p.get('pay')][:6]:print('  ',p['t'][:55],'->',[(a,c,b) for a,b,c,_ in p['pay']],'done' if p.get('done') else '')
