"""Mbledhës për njoftimet publike. Respekton robots.txt; përdor User-Agent të identifikueshëm; nuk përdor përmbajtjen për trajnim AI.
KEDS: robots.txt ka Content-Signal search=yes, ai-train=no, use=reference -> shfaqim vetëm si referencë me lidhje te burimi.
Kujdes: kur KEDS nuk ka punime, faqja thotë 'Për momentin nuk ka punime të planifikuara'; parser-i i ngjarjeve reale NUK është testuar me punime reale."""
import re,sqlite3,httpx,html
UA='LagjjaBot/1.0 (public notices; reference with link)'
KEDS='https://www.keds-energy.com/shq/punime-ne-rrjet/njoftime-per-punime-ne-rrjet/'
def text(h):
    h=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S);return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h)))
def keds(client=None):
    c=client or httpx.Client(headers={'User-Agent':UA},timeout=30,follow_redirects=True)
    t=text(c.get(KEDS).text)
    if 'nuk ka punime të planifikuara' in t:return []
    return [{'lloji':'rryme','burimi':'KEDS','pershkrimi':m.strip()[:300],'url':KEDS} for m in re.findall(r'(Prishtin[^.]{20,300}\.)',t)]
def ruaj(db,items):
    c=sqlite3.connect(db)
    for i in items:c.execute('insert or ignore into outages(lloji,burimi,hood,fillimi,mbarimi,pershkrimi,url) values(?,?,?,?,?,?,?)',(i['lloji'],i['burimi'],i.get('hood'),i.get('fillimi',''),i.get('mbarimi'),i['pershkrimi'],i['url']))
    c.commit();c.close()
if __name__=='__main__':
    import sys;from app import DB,init;init();x=keds();ruaj(DB,x);print(len(x),'njoftime KEDS')
