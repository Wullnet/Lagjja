"""Për projektet në aplikacion: lexon njoftimin B52 (nënshkrimi i kontratës) nga e-Prokurimi:
data e nënshkrimit dhe kohëzgjatja e kontratës -> afati i planifikuar i përfundimit. Kërkesa të ngadalta (1/sek).
Rezultati: data/b52_kontratat.json. Njoftimet janë publike; përdoren si referencë me lidhje te burimi."""
import json,re,html,time,urllib.request,urllib.parse,http.cookiejar,os,sys,io
B='https://e-prokurimi.rks-gov.net/SPIN_PROD/APPLICATION/IPN/DocumentManagement/'
OUT='data/b52_kontratat.json'
s=open('www/index.html',encoding='utf-8').read()
P=json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',s,re.S).group(1))
R={('k'+x['ocid'][-14:]):x for x in json.load(open('data/krpp_prishtina.json',encoding='utf-8'))}
done=json.load(open(OUT,encoding='utf-8')) if os.path.exists(OUT) else {}
def opener():
    cj=http.cookiejar.CookieJar();op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj));op.addheaders=[('User-Agent','LagjjaBot/1.0 (referencë publike)')];return op
def get(op,u,data=None):
    time.sleep(1);return op.open(urllib.request.Request(u,data=data),timeout=90).read()
def pdf_text(op,page_url,html_):
    f={m.group(1):html.unescape(m.group(2)) for m in re.finditer(r'<input[^>]*name="(__[A-Z]+)"[^>]*value="([^"]*)"',html_)}
    f['__EVENTTARGET']='uiDokumentPodaci$uiDocumentCtl$uiOpenDocumentPdf';f['__EVENTARGUMENT']=''
    h=get(op,page_url,urllib.parse.urlencode(f).encode()).decode('utf-8','ignore')
    l=re.findall(r'DocumentForDispositionFrm\.aspx\?id=[\w-]+&Extension=Pdf&fileName=B52',h)
    if not l:return None
    b=get(op,B+l[0])
    if b[:4]!=b'%PDF':return None
    import pymupdf
    return re.sub(r'\s+',' ',' '.join(p.get_text() for p in pymupdf.open(stream=b,filetype='pdf')))
for p in P:
    x=R.get(p['id']);u=x and x.get('url_dokumenti')
    if not u or u.endswith('id=') or x['ocid'] in done:continue
    op=opener();rec={'b52':None}
    try:
        h=get(op,u).decode('utf-8','ignore')
        ids=list(dict.fromkeys(re.findall(r'DokumentPodaciFrm\.aspx\?id=(\d+)',h)))
        for i in ids:
            pu=B+'DokumentPodaciFrm.aspx?id='+i;hh=h if pu==u else get(op,pu).decode('utf-8','ignore')
            if 'B52 Njoftimi për nënshkrimin' not in re.sub(r'<[^>]+>',' ',hh).split('Njoftimet të tjera')[0]:continue
            t=pdf_text(op,pu,hh)
            if not t:break
            d=re.findall(r'Data e nënshkrimit te kontratës: (\d\d\.\d\d\.\d{4})',t)
            dite=re.search(r'Ne dite: ?(\d+)',t);muaj=re.search(r'Ne muaj: ?(\d+)',t)
            fp=re.search(r'Data e fillimi: ?(\d\d\.\d\d\.\d{4})?.{0,20}Data e përfundimit: ?(\d\d\.\d\d\.\d{4})?',t)
            rec={'b52':pu,'nenshkrimi':d[-1] if d else None,'dite':int(dite.group(1)) if dite else None,'muaj':int(muaj.group(1)) if muaj else None,
                 'fillimi':fp.group(1) if fp else None,'perfundimi':fp.group(2) if fp else None}
            break
    except Exception as e:rec={'gabim':str(e)[:80]}
    done[x['ocid']]=rec;json.dump(done,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(len(done),x['ocid'],rec.get('nenshkrimi'),rec.get('dite'),rec.get('muaj'),flush=True)
print('GATI',len(done))
