"""Lidh gjetjet e auditimit (data/zka_gjetjet.json) me projektet në aplikacion: emri i projektit (ose rruga/objekti në thonjëza) gjendet në tekstin e gjetjes."""
import json,re,unicodedata
n=lambda s:' '.join(re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()).split())
STOP=set('ndertimi ndertim rikonstruimi rikonstruktimi renovimi rruges rrugeve rruga lagjen lagje komunes prishtines prishtine dhe per ne te i e me nga faza vazhdim projekti infrastruktures'.split())
G=json.load(open('data/zka_gjetjet.json',encoding='utf-8'))
s=open('www/index.html',encoding='utf-8').read()
P=json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',s,re.S).group(1))
hits=0
def key(t):return [w for w in n(t).split() if len(w)>=4 and w not in STOP]
for p in [x for q in P for x in [q]+q.get('rel',[])]:
    p.pop('zka',None);K=key(p['t'])
    if len(K)<2:continue
    phrase=' '.join(K[:3])
    for g in G:
        tn=n(g['teksti'])
        if g['viti']<p['y']:continue
        # kërkohet fraza kryesore e titullit (2–3 fjalë të njëpasnjëshme) në tekstin e gjetjes
        ok=any(' '.join(K[i:i+2]) in tn for i in range(len(K)-1)) and sum(1 for w in set(K) if w in tn.split())>=max(2,int(len(set(K))*.6))
        if ok:
            raw=g['teksti'];sents=re.split(r'(?<=[.;])\s+',raw);ex=None
            for i2,se in enumerate(sents):
                ns=n(se)
                if any(' '.join(K[i:i+2]) in ns for i in range(len(K)-1)):ex=' '.join(sents[i2:i2+2]);break
            if not ex:continue
            tt=re.search(r'[ÇCd]ështja\s+[A-Z]\d+\s*[-–]\s*[^.]{5,110}',g['titulli']+' '+g['teksti'][:300]);tt=('Çështja'+tt.group(0)[7:]) if tt else g['titulli']
            p.setdefault('zka',[]).append({'y':g['viti'],'t':re.split(r' Gjetja| ZYRA',tt)[0][:120],'ex':re.sub(r'\s+',' ',ex)});hits+=1
js='const PROJECTS='+json.dumps(P,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';\n'
s=re.sub(r'const PROJECTS=\[.*?\];\n',lambda m:js,s,count=1,flags=re.S)
open('www/index.html','w',encoding='utf-8').write(s)
print('lidhje projekt–gjetje auditimi:',hits)
for p in [x for q in P for x in [q]+q.get('rel',[]) if x.get('zka')][:8]:print('  ',p['t'][:55],'|',[(z['y'],z['t'][:50]) for z in p['zka']])
