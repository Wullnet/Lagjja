"""Për çdo tender (në aplikacion dhe në nivel qyteti): lista e njoftimeve në e-Prokurim (B05 kontratë, B08 dhënie, B52 nënshkrim,
B10 anulim, etj.) me datat. Përdoret për statusin: i anuluar, i dhënë, i nënshkruar. 1 kërkesë/sek. Rezultati: data/njoftimet_eprokurim.json"""
import json,re,html,time,urllib.request,os,sys
OUT='data/njoftimet_eprokurim.json'
R={x['ocid']:x for x in json.load(open('data/krpp_prishtina.json',encoding='utf-8'))}
s=open('www/index.html',encoding='utf-8').read()
P=json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',s,re.S).group(1))
want=[x['ocid'] for x in R.values() if ('k'+x['ocid'][-14:]) in {p['id'] for p in P}]
if len(sys.argv)>1 and sys.argv[1]=='all':want+=[o for o,x in R.items() if (x['kategoria']=='works' or x['infrastrukture']) and o not in want]
done=json.load(open(OUT,encoding='utf-8')) if os.path.exists(OUT) else {}
op=urllib.request.build_opener();op.addheaders=[('User-Agent','LagjjaBot/1.0 (referencë publike)')]
for o in want:
    u=R[o].get('url_dokumenti')
    if not u or u.endswith('id=') or o in done:continue
    try:
        time.sleep(1);h=op.open(u,timeout=90).read().decode('utf-8','ignore')
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h)))
        part=t.split('Njoftimet të tjera në procedurën e njëjtën të prokurimit:')[-1][:3000]
        L=[(m.group(1),m.group(3)) for m in re.finditer(r'\b(B\d\d)\b (.{3,90}?) (\d\d\.\d\d\.\d{4}) \d\d:\d\d',part)]
        own=re.search(r'Lloji i dokumentit\* (B\d\d)',t);dn=re.search(r'Data e njoftimit (\d\d\.\d\d\.\d{4})',t)
        if own and dn and (own.group(1),dn.group(1)) not in L:L.append((own.group(1),dn.group(1)))
        done[o]=sorted(set(L),key=lambda x:x[1][6:]+x[1][3:5]+x[1][:2])
    except Exception as e:done[o]={'gabim':str(e)[:60]}
    json.dump(done,open(OUT,'w',encoding='utf-8'),ensure_ascii=False)
    print(len(done),o,done[o],flush=True)
print('GATI',len(done))
