"""Reads notes*.src in shorthand and writes notes*.txt.
"(a4 b4)" = dotted eighth and sixteenth, in pairs.
"n D" = dotted eighth + sixteenth on the same note(s).
[b2 d3 e#3/4] = notes printed with slashes that mean sixteenths: each note (an eighth unless a length is given) is written out as sixteenths.
{b2/2 d3} = unmeasured tremolo (three slashes): each note gets :trem.
"vc.a, cb, vc.b-1 @3 | ..." = the same line for several players; -1 or +1 moves it by an octave. "cl12 in A" keeps its "in A"."""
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
        b=re.sub(r'\bT\(([^)]+)\)',lambda m:' '.join(x+'/8t' for x in m[1].split()),b)  # T(a4 b4 c5) = eighth triplets
        b=re.sub(r'\bS\(([^)]+)\)',lambda m:' '.join(x+'/16' for x in m[1].split()),b)  # S(...) = sixteenths
        b=re.sub(r'\(([^)]+)\)(~?)',lambda m:' '.join(x+('/8.' if i%2==0 else '/16') for i,x in enumerate(m[1].split()))+m[2],b)  # (a4 b4 b4 a4) = dotted eighth, sixteenth, ...
        b=re.sub(r'(<[^>]+>|[a-g][b#=]*\d) D(?![a-z])',lambda m:f'{m[1]}/8. {m[1]}/16',b)
        b=re.sub(r'\[([^\]]+)\]',sixt,b); b=re.sub(r'\{([^}]+)\}',trem,b)
        for p in hs.split(','):
            p=p.strip(); m=re.match(r'(\S+?)([+-]\d)?( in \w+)?$',p)
            L.append(f"{m[1]}{m[3] or ''}@{st.strip()} |{octv(b,int(m[2])) if m[2] else b}")
    open(f[:-3]+'txt','w').write('\n'.join(L)+'\n')
