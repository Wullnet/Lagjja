"""Tekst i lexueshëm nga raportet e ZKA (disa pjesë janë të koduara me zhvendosje +29 në fontin e trupit)."""
import pymupdf,re
def dec(t):return ''.join('ë' if ch=='s' else chr(ord(ch)+29) if ord(ch)<=93 else ch for ch in t)
def text(f):
    out=[]
    for p in pymupdf.open(f):
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                line=''
                for s in l['spans']:
                    t=s['text']
                    enc=any(ord(c)<32 for c in t) or (len(t)>3 and not re.search(r'[a-rt-z]',t) and re.search(r'[A-Z\\\]]',t))
                    line+=dec(t) if enc else t
                out.append(line)
    return re.sub(r'\s+',' ',' '.join(out))
if __name__=='__main__':
    import sys;t=text(sys.argv[1]);print(t[:1500])
