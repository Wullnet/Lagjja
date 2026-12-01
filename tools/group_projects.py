"""1) Pagesat e projekteve në raportet 2021–2022 (kërkim në tekst; pranohet vetëm rreshti ku Buxheti = Paguar + Mbetja).
2) Projektet e vjetra: kontratë e nënshkruar (B52), afati kaloi para >2 vjetësh, pa anulim (B10/B11) -> 'me gjasë i përfunduar'.
3) Procedurat e të njëjtit projekt (titull i njëjtë, e njëjta lagje; p.sh. punë shtesë, ritenderim) bashkohen në një projekt."""
import json,re,unicodedata,datetime,pymupdf
n=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode())
STOP=set('i e te ne dhe per me nga tek ku si qe se rruga rr rruges rrugeve lagjen lagje lagjes komunen komunes prishtines prishtine ndertimi ndertim rikonstruimi rikonstruktimi renovimi vazhdim faza punimet pune shtese projekti lot llot zona zonen infrastruktures'.split())
tok=lambda s:{w[:6] for w in re.findall(r'[a-z]+',n(s)) if len(w)>=4 and w not in STOP}
TYPES=['rrug','park','shkoll','kolektor','kanaliz','bibliotek','zjarrf','cerdh','shesh','ishull','terren','tribun','trotuar','platos','tunel','qendr','mur','ndricim','urav','ujit','infrastruktur']
ROM={'i':1,'ii':2,'iii':3,'iv':4,'v':5,'vi':6,'pare':1,'dyte':2,'trete':3,'katert':4}
def faza(t):
    m=re.search(r'\bfaz\w*\s*(?:e\s*)?(\d|i{1,3}|iv|vi?|pare|dyte|trete|katert)\b',n(t))
    return (int(m.group(1)) if m.group(1).isdigit() else ROM.get(m.group(1))) if m else None
typ=lambda s:{t for t in TYPES if re.search(r'\b'+t,n(s))}
num=lambda x:float(x.replace(',',''))
ROWS=[]
for y,f in ((2021,'data/raporti_financiar_2021_vjetor.pdf'),(2022,'data/raporti_financiar_2022_vjetor.pdf')):
    t=n(' '.join(p.get_text() for p in pymupdf.open(f)))
    for m in re.finditer(r'\b(\d{5}) ([a-z"“][^0-9%]{8,220}?) ((?:-?[\d,]+\.\d\d |- )+)',t):
        v=[0.0 if x=='-' else num(x) for x in m.group(3).split()]
        if len(v)<3:continue
        b,rest,mb=v[0],v[1:-1],v[-1]
        if abs(b-(sum(rest)+mb))>1:continue  # validim: buxheti = pagesat + mbetja
        ROWS.append((y,m.group(1),m.group(2).strip(' "“”'),b,round(sum(rest),2)))
s=open('www/index.html',encoding='utf-8').read()
P=json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',s,re.S).group(1))
today=datetime.date(2026,12,1);found=likely=0
import os
SUP=json.load(open('data/mbikeqyrja_lidhur.json',encoding='utf-8')) if os.path.exists('data/mbikeqyrja_lidhur.json') else {}
OC={('k'+x['ocid'][-14:]):x['ocid'] for x in json.load(open('data/krpp_prishtina.json',encoding='utf-8'))}
nsup=0
for p in P:
    T=tok(p['t']);TY=typ(p['t']);old={x[0] for x in p.get('pay',[])}
    if p.get('fail'):continue
    endy=int(p['end'][-4:]) if p.get('end') else p['y']+1
    for y,code,name,b,pd in ROWS:
        if y in old or y<p['y'] or y>endy+1:continue
        E=tok(name);EY=typ(name);sh=len(T&E)
        if E and T and sh>=2 and sh/len(T)>=.7 and sh/len(E)>=.5 and (not TY or not EY or TY&EY):
            p.setdefault('pay',[]).append([y,round(b),round(pd),name[:90]]);old.add(y);found+=1
    if p.get('pay'):
        p['pay'].sort();p['paid']=sum(x[2] for x in p['pay'])
        con=p.get('con') or 0
        if con and p['paid']>con*1.15:p['mix']=1;p.pop('done',None)
        elif con and p['paid']>=con*.95:
            cum=0
            for yy,_,pd,_ in p['pay']:
                cum+=pd
                if cum>=con*.95:p['done']=yy;break
            p['st']=4
    p.pop('sup',None)
    sp=SUP.get(OC.get(p['id']))
    if sp:
        nsup+=1;v=sp['vlera'] or p.get('con') or 0
        p['sup']={'m':sp['muaji'],'v':round(v),'p':round(sp['paguar']),'pr':sp['progresi'][:220],'op':sp['operatori']}
        if sp['perfunduar'] or (v and sp['paguar']>=0.95*v):p['done']='mbikëqyrja '+sp['muaji'];p['st']=4;p['sup']['ok']=1
        else:p['st']=3;p.pop('likely',None);p['sup']['open']=1
    tp={t for t,_ in p.get('nt',[])}
    # Rregulla e përfundimit: kontratë e dhënë + afati i kaluar (ose 18 muaj nga dhënia kur afati mungon), pa anulim
    p.pop('likely',None);p.pop('stale',None)
    x0=R0.get(p['id']) if 'R0' in globals() else None
    if not p.get('fail') and not p.get('done') and not (p.get('sup') and p['sup'].get('open')) and not tp&{'B10','B11'}:
        if p.get('con') or 'B52' in tp or 'B08' in tp:
            if p.get('end'):e=datetime.datetime.strptime(p['end'],'%d.%m.%Y').date()
            else:
                d0=[datetime.datetime.strptime(d,'%d.%m.%Y').date() for t,d in p.get('nt',[]) if t in ('B52','B08')]
                e=(max(d0) if d0 else datetime.date(p['y'],12,31))+datetime.timedelta(days=548)
            if e<today and not (p.get('pay') and p['paid']<0.95*(p.get('con') or 1) and p['pay'][-1][0]>=2025):p['likely']=1;p['st']=4;likely+=1
        else:
            d0=[datetime.datetime.strptime(d,'%d.%m.%Y').date() for t,d in p.get('nt',[]) if t=='B05'] or [datetime.date(p['y'],6,30)]
            if (today-max(d0)).days>365:p['stale']=1
# 2b) kontratat nga raportet mbikëqyrëse pa tender të lidhur: shtohen si projekte kur lagjja njihet
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import geo
HD=json.load(open('data/hoods.json',encoding='utf-8'));GR=geo.load();added=0
UN=json.load(open('data/mbikeqyrja_palidhur.json',encoding='utf-8')) if os.path.exists('data/mbikeqyrja_palidhur.json') else {}
CATS=[('arsim',r'shkoll|cerdh|gjimnaz'),('shendet',r'shendet|ambulanc|qmf|spital'),('uje',r'kanaliz|uje|gyp'),('ndricim',r'ndricim'),('sport',r'sport|palestr|tribun|fush'),('gjelber',r'park|gjelb|lojra|lojer'),('rruge',r'.')]
for k,u in UN.items():
    t=n(u['emri']);hs=[h for h,v in HD.items() if v['regex'] and re.search(v['regex'],t)]
    if not hs:
        lo=geo.locate(u['emri'],*GR);L=geo.official(u['emri'],GR[2],lo) or lo
        if L and L.get('hood'):hs=[L['hood']]
    if len(hs)!=1 or not u['vlera'] or u['vlera']<1000 or u['viti']<2020:continue
    v=u['vlera'];done=u['perfunduar'] or u['paguar']>=0.95*v
    P.append({'id':'m'+re.sub(r'\W','',k),'t':u['emri'][:110],'h':hs[0],'c':next(c for c,r in CATS if re.search(r,t)),'y':u['viti'],'plan':round(v),'con':round(v),'paid':round(u['paguar']),'prog':0,
      'st':4 if done else 3,'ctr':(u['operatori'] or '')[:60],'d':'Burimi: raporti mbikëqyrës mujor i Drejtorisë së Investimeve Kapitale ('+u['muaji']+'). Tenderi në KRPP nuk u gjet.',
      'sup':{'m':u['muaji'],'v':round(v),'p':round(u['paguar']),'pr':u['progresi'][:220],'op':u['operatori'],**({'ok':1} if done else {'open':1})},**({'done':'mbikëqyrja '+u['muaji']} if done else {})});added+=1
print('nga raportet mbikëqyrëse pa tender, të shtuara:',added)
# bashkëpunimi me institucione të tjera (vetëm nëse përmendet në titull/përshkrim)
CO=re.compile(r'(?i)(?:në |ne )?bashk[eë](?:punim|financim)\w* (?:me |nga )?((?:ministri|qeveri|bashkimi evropian|kfw|usaid|undp|giz|banka bot)[^,.;)]{0,60})')
for p in P:
    m=CO.search(p['t']+' '+(p.get('d') or ''))
    if m:p['co']=m.group(1).strip()
# 3) grupimi
used=set();out=[]
for i,p in enumerate(P):
    if i in used:continue
    T=tok(p['t']);grp=[]
    for j in range(i+1,len(P)):
        q=P[j]
        if j in used or q['h']!=p['h']:continue
        U=tok(q['t'])
        if T and U and len(T&U)/len(T|U)>=.75 and typ(p['t'])==typ(q['t']) and faza(p['t'])==faza(q['t']):grp.append(j)
    if grp:
        rel=[P[j] for j in grp];used.update(grp)
        p['rel']=[{k:q[k] for k in ('id','t','y','plan','con','st','fail','nt','sig','end','paid','pay','done','likely','b52','sup') if k in q} for q in rel]
    out.append(p)
js='const PROJECTS='+json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';\n'
s=re.sub(r'const PROJECTS=\[.*?\];\n',lambda m:js,s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s)
print('me raport mbikëqyrës:',nsup);print('rreshta të validuar në raportet 2021–22:',len(ROWS),'| pagesa të reja:',found,'| me gjasë të përfunduar:',likely,'| projekte pas bashkimit:',len(out),'nga',len(P))
for p in out:
    if p.get('rel'):print('  ',p['t'][:50],p['y'],'+',[(q['y'],q['plan']) for q in p['rel']])
