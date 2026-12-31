"""Reads notes*.src in shorthand and writes notes*.txt. "n D" = dotted eighth + sixteenth on the same note(s)."""
import re,glob
for f in glob.glob('notes*.src'):
    t=open(f).read()
    t=re.sub(r'(<[^>]+>|[a-g][b#=]*\d) D(?![a-z])',lambda m:f'{m[1]}/8. {m[1]}/16',t)
    open(f[:-3]+'txt','w').write(t)
# hairpins.txt: printed wedges ("< players | bar:beat ..."), put into the notes*.txt as !< and !>
import sys,collections
sys.path.insert(0,'../../../..')
from parse import dur
H=collections.defaultdict(list); left=set()
def pl(t):
    a=t.split('.')[0]; m=re.match(r'(vn)(\d)|([a-z]+)(\d*)',a)
    return [a] if m[1] else [m[3]+d for d in m[4]] or [m[3]]
for l in open('hairpins.txt'):
    if l[0] not in '<>': continue
    ps,bs=l[1:].split('|')
    for p in ps.split():
        for b in bs.split(): n,x=b.split(':'); H[p,int(n)].append((float(x)-1,l[0])); left.add((p,b,l[0]))
for f in sorted(glob.glob('notes*.txt')):
    out=[]
    for l in open(f):
        m=re.match(r'(\S+)(.*?)@(\d+) \|',l)
        if not m: out.append(l); continue
        bars=l.rstrip('\n').split('|'); ps=pl(m[1])
        for i in range(1,len(bars)):
            n=int(m[3])+i-1; want=set()
            for p in ps: want|=set(H.get((p,n),[]))
            if not want: continue
            pos=0; d='4'; o=[]; done=set()
            for t in bars[i].split():
                if t[0]!='!' and t!='-':
                    for x,s in sorted(want-done):
                        if abs(pos-x)<.1: o.append('!'+s); done.add((x,s)); [left.discard((p,f'{n}:{x+1:g}',s)) for p in ps]
                    if t[0]=='^': pos+=len(t.split(';')[0].split(','))/8
                    else:
                        u=re.sub(r':[a-z^]+|~','',t); q=re.search(r'/([\d.tq]+)$',u) or re.match(r'r([\d.t]+)$',u)
                        if q: d=q[1]
                        pos+=float(dur(d))
                o.append(t)
            bars[i]=' '+' '.join(o)+' '
        out.append('|'.join(bars).rstrip()+'\n')
    open(f,'w').write(''.join(out))
for x in sorted(left): print('wedge not placed:',*x)
