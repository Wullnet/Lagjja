"""Gjetjet e auditimit (ZKA) për Komunën e Prishtinës 2020–2024 që lidhen me kontratat/projektet.
Rezultati: data/zka_gjetjet.json [{viti, nr, titulli, teksti}]"""
import re,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from zka_text import text
KW=re.compile(r'(?i)kontrat|vones|penal|pranim|përfundim|garanc|punë(?:t)? e kryera|situacion|projekt')
out=[]
for y in range(2020,2025):
    f=f'data/zka/zka_{y}.pdf'
    if not os.path.exists(f):continue
    t=text(f)
    # seksioni i gjetjeve deri te progresi i rekomandimeve
    a=t.find('Gjetjet dhe rekomandimet',t.find('Opinioni i Auditimit')+50);b=t.find('Progresi në zbatimin e rekomandimeve',a+100)
    body=t[a:b if b>0 else None]
    pos=[m.start() for m in re.finditer(r' Gjetja ',body)]
    for i,ps in enumerate(pos):
        pre=body[max(0,ps-220):ps];pre=re.split(r'(?<=[.)])\s|Rekomandimi?\s*\d*\s',pre)[-1]
        pre=re.sub(r'\S*[\^=_`]\S*','',pre);tit=re.sub(r'^[\d.\s]+','',re.sub(r'\s+',' ',pre)).strip()
        txt=body[ps+1:pos[i+1] if i+1<len(pos) else ps+3500][:3500]
        if len(KW.findall(txt))<3 or not re.search(r'(?i)kontrat|projekt',tit+txt[:600]):continue
        txt=re.sub(r'\S*[\^=_`]\S*','',txt)
        out.append({'viti':y,'nr':i+1,'titulli':tit[:160],'teksti':re.sub(r'\s+',' ',txt)})
json.dump(out,open('data/zka_gjetjet.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
import collections;print(len(out),'gjetje për kontrata/projekte',collections.Counter(x['viti'] for x in out))
for x in out[:12]:print(' ',x['viti'],x['nr'],x['titulli'][:110])
