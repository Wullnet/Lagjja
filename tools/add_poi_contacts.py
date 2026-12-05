"""Shton telefonin, emailin, faqen e internetit dhe orarin te objektet publike (OSM_POIS në www/index.html).
Burimi: etiketat e OpenStreetMap (ODbL) në data/osm_raw_prishtina.json. Merret vetëm ajo që është e shënuar aty;
asgjë nuk shkruhet me dorë. Skripta mund të ekzekutohet sa herë që rifreskohet OSM."""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
EMAIL = re.compile(r'^[^@\s;,]+@[^@\s;,]+\.[A-Za-z]{2,}$')

def contacts(t):
    out = {}
    ph = []
    for k in ('phone', 'contact:phone', 'contact:mobile', 'mobile'):
        for x in re.split(r'[;,]', t.get(k, '')):
            d = re.sub(r'[^\d+]', '', x)
            if len(re.sub(r'\D', '', d)) >= 6 and d not in [re.sub(r'[^\d+]', '', y) for y in ph]:
                ph.append(x.strip())
    if ph: out['ph'] = ph[:2]
    for k in ('email', 'contact:email'):
        e = t.get(k, '').split(';')[0].strip()
        if EMAIL.match(e): out['em'] = e.lower(); break
    for k in ('website', 'contact:website', 'url'):
        w = t.get(k, '').split(';')[0].strip()
        if w and ' ' not in w:
            out['web'] = w if w.startswith('http') else 'https://' + w; break
    if t.get('opening_hours'): out['oh'] = t['opening_hours'].strip()
    return out

if __name__ == '__main__':
    f = ROOT / 'www/index.html'
    s = f.read_text()
    m = re.search(r'const OSM_POIS=(\[.*?\]);\n', s, re.S)
    P = json.loads(m.group(1))
    raw = {e['type'][0] + str(e['id']): e for e in json.load(open(ROOT / 'data/osm_raw_prishtina.json'))['elements']}
    n = 0
    for p in P:
        for k in ('ph', 'em', 'web', 'oh'): p.pop(k, None)
        e = raw.get(p['id'][1] + p['id'][2:])
        if e:
            c = contacts(e.get('tags', {}))
            if c: p.update(c); n += 1
    s = s[:m.start(1)] + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
    f.write_text(s)
    print('objekte me kontakt/orar:', n, 'nga', len(P))
