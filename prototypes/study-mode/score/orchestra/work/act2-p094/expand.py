"""Reads notes*.src in shorthand and writes notes*.txt.
"(a4 b4)" = dotted eighth and sixteenth, in pairs.
"n D" = dotted eighth + sixteenth on the same note(s).
[b2 d3 e#3/4] = notes printed with slashes that mean sixteenths: each note (an eighth unless a length is given) is written out as sixteenths.
{b2/2 d3} = unmeasured tremolo (three slashes): each note gets :trem.
"vc.a, cb, vc.b-1 @3 | ..." = the same line for several players; -1 or +1 moves it by an octave. "cl12 in A" keeps its "in A".
P(a b c) = eighth, 16th triplet, eighth triplet (printed as a triplet of dotted eighth, sixteenth, eighth; same lengths).
Q() quarters, E() eighths, W() 32nds, Y() 16th triplets, V() 32nd quintuplets. K(a b c) = a/2 tied to an eighth, then the 16th triplet b c b.
H(a b c) = a/8. a/16 b/4 and the triplet a c a. a%b*n = the two notes in turn as 32nds, n times (a printed two-note tremolo)."""
import re,glob
N=r'(<[^>]+>|[a-g](?:bb|##|b|#|=)?\d)(?:/(\d+(?:t|\.\.?)?))?'
def sixt(m):
    out=[]
    for t in m[1].split():
        if t[0] in '!r': out.append(t+('' if t[0]=='!' or t[1:] else '8')); continue
        k=re.fullmatch(N+r'(~?)',t); d=k[2] or '8'
        n=int(16/int(re.match(r'\d+',d)[0])*(1.75 if d.endswith('..') else 1.5 if d.endswith('.') else 1))
        q=re.sub(r'(?<=[a-g])(bb|##|b|#|=)','',k[1]); out+=[k[1]+'/16']+[q+'/16']*(n-1)
    return ' '.join(out)
def trem(m): return ' '.join(t if t[0] in '!r' else t+':trem' for t in m[1].split())
def octv(b,o): return re.sub(r'(?<![!/\w])([a-g](?:bb|##|b|#|=)?)(\d)',lambda m:m[1]+str(int(m[2])+o),b)
for f in glob.glob('notes*.src'):
    L=[]
    for l in open(f):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': L.append(l); continue
        h,b=l.split('|',1); hs,st=h.rsplit('@',1)
        b=re.sub(r'\bR\((\S+) (\S+)\)',lambda m:f"{m[1]}/4~ {re.sub('[#=]','',m[1])}/8t {re.sub('[#=]','',m[1])}/8t {re.sub('[#=]','',m[1])}/8t {m[2]}/8t {re.sub('[#=]','',m[2])}/8t {re.sub('[#=]','',m[2])}/8t~ {re.sub('[#=]','',m[2])}/8 {re.sub('[#=]','',m[2])}/8",b)  # R(a4 a4) = quarter tied into two triplets, tied into two eighths
        b=re.sub(r'(\S+)%(\S+?)\*(\d+)',lambda m:' '.join([m[1]+'/32 '+m[2]+'/32']*int(m[3])),b)
        for k,d in (('Q','4'),('E','8'),('W','32'),('Y','16t'),('V','32q')): b=re.sub(r'\b'+k+r'\(([^)]+)\)',lambda m:' '.join(x+'/'+d for x in m[1].split()),b)
        b=re.sub(r'\bP\((\S+) (\S+) (\S+)\)',r'\1/8 \2/16t \3/8t',b)
        b=re.sub(r'\bK\((\S+) (\S+) (\S+)\)',r'\1/2~ \1/8 \2/16t \3/16t \2/16t',b)
        b=re.sub(r'\bH\((\S+) (\S+) (\S+)\)',r'\1/8. \1/16 \2/4 \1/8t \3/8t \1/8t',b)
        b=re.sub(r'\bT\(([^)]+)\)',lambda m:' '.join(x+'/8t' for x in m[1].split()),b)  # T(a4 b4 c5) = eighth triplets
        b=re.sub(r'\bS\(([^)]+)\)',lambda m:' '.join(x+'/16' for x in m[1].split()),b)  # S(...) = sixteenths
        b=re.sub(r'\(([^)]+)\)(~?)',lambda m:' '.join(x+('/8.' if i%2==0 else '/16') for i,x in enumerate(m[1].split()))+m[2],b)  # (a4 b4 b4 a4) = dotted eighth, sixteenth, ...
        b=re.sub(r'(<[^>]+>|[a-g][b#=]*\d) D(?![a-z])',lambda m:f'{m[1]}/8. {m[1]}/16',b)
        b=re.sub(r'\[([^\]]+)\]',sixt,b); b=re.sub(r'\{([^}]+)\}',trem,b)
        for p in hs.split(','):
            p=p.strip(); m=re.match(r'((?:vn1 vn2)|\S+?)([+-]\d)?((?: in \w+)?(?: \[\d/4\])?)$',p)
            L.append(f"{m[1]}{m[3] or ''}@{st.strip()} |{octv(b,int(m[2])) if m[2] else b}")
    open(f[:-3]+'txt','w').write('\n'.join(L)+'\n')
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
        l=re.sub(r'![<>] ','',l)  # so that a second run does not double them
        m=re.match(r'(\S+)(.*?)@(\d+) \|',l)
        if not m: out.append(l); continue
        bars=l.rstrip('\n').split('|'); ps=pl(m[1])+(['vn2'] if m[2].startswith(' vn2') else [])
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
