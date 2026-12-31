"""Writes notes1.txt from notes.src: a head like "vc,cb,bn23@20" makes one line for each; "cbn-8" sets that copy an octave lower; a note without a length is a quarter."""
import re,os
D=os.path.dirname(os.path.abspath(__file__)); out=[]
for l in open(D+'/notes.src'):
    l=l.rstrip('\n')
    if not l.strip() or l.startswith('#'): out.append(l); continue
    h,b=l.split('|',1); h,at=h.strip().split('@'); at,_,cr=at.partition(' ')
    for x in h.split(','):
        t=b
        if x.endswith('-8'): x=x[:-2]; t=re.sub(r'(?<![\w:!/])([a-g](?:=|bb|b|##|#)?)(\d)',lambda m:m[1]+str(int(m[2])-1),t)
        t=' '.join(y+'/4' if re.match(r'[a-g<]',y) and '/' not in y else y for y in t.split())
        out.append(f'{x}@{at} | {t}')
open(D+'/notes1.txt','w').write('\n'.join(out)+'\n')
