"""Checks one stretch of the opera, written by hand from the printed vocal score. Changes nothing.
python3 check_stretch.py score/voices/<stretch>.txt [--loose]      format and rules: METHOD.md
Faults (exit 1): a note outside its bar, overlapping notes, a bar not filled, a bad tie, sung words that differ from the text file.
Looks (listed, not faults): sung notes outside the piano's chord, notes outside the line's range, bars per printed system.
--loose: older files that have no written rests and no text file of the same name."""
import re,sys,os,json
from fractions import Fraction as F
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(s): m=re.match(r"([A-G])(##|#|bb|b)?(-?\d)'?$",s.lstrip('^~')); assert m,'bad note '+s; return 12*(int(m[3])+1)+PC[m[1]]+{'##':2,'#':1,'b':-1,'bb':-2,None:0}[m[2]]
def main(path,loose):
    T,N,S,V,P,bad,look={1:F(4)},{},[],{},[],[],[]
    for no,l in enumerate(open(path),1):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': continue
        head,_,body=l.partition('|'); h=head.split(); k=h[0]
        if k=='T': a,b=h[2].split('/'); T[int(h[1])]=F(4*int(a),int(b)); continue
        if k=='N': N[h[1]]=(midi(h[3]),midi(h[4])); continue             # N line clef lowest highest | full name
        if k=='S': S.append((int(h[1]),int(h[2]),int(h[3]),int(h[4]))); continue   # S page system firstbar lastbar
        if k=='C': V[h[1]]=list(V[h[2]]); continue
        if k in('P','K','W','M','X'): continue
        if k!='V' and not re.match(r'[RLAMBUSIDTG]\d$',k): bad.append(f'line {no}: unknown kind {k}'); continue
        for t in body.split():
            m=re.match(r'([\d./]+)\+([\d./]+)(~\d|%|\*\d+|@\d)?:(.+)$',t)
            if not m: bad.append(f'line {no}: cannot read {t}'); continue
            q,d=F(m[1]),F(m[2])
            if k=='V': p,_,w=m[4].partition('='); V.setdefault(h[1],[]).append((int(h[2]),q,d,p,w))
            else:
                ns=[x for x in re.split(r'[,/\\]',m[4].lstrip('~')) if x]; mode=(m[3] or '-')[0]
                if mode=='*': ns=ns*(int(m[3][1:])//2)
                P.append((int(h[1]),q,d,k,[(q+d/len(ns)*i,d/len(ns),x) for i,x in enumerate(ns)] if mode in'%*' else [(q,d,x) for x in ns]))
    size=lambda b:T[max(x for x in T if x<=b)]
    bars=sorted({p[0] for p in P}); 
    if not bars: bars=[1]
    if bars!=list(range(bars[0],bars[-1]+1)): bad.append(f'piano bars missing: {sorted(set(range(bars[0],bars[-1]+1))-set(bars))}')
    snd={}
    for b,q,d,k,ns in P:
        if q+d>size(b): bad.append(f'bar {b} {k}: runs past the bar line')
        for t,l,x in ns:
            for z in x.split('&'):
                if z not in'rx':
                    try: snd.setdefault(b,[]).append((t,t+l,midi(z)%12))
                    except AssertionError as e: bad.append(f'bar {b} {k}: {e}')
    for b in bars:
        for name,ks in(('upper','RUAMDI'),('lower','LTASBI')):    # each staff filled by its voices together
            iv=sorted((q,q+d) for bb,q,d,k,_ in P if bb==b and (k[0] in ks)); t=F(0)
            for a,z in iv:
                if a>t: break
                t=max(t,z)
            if t<size(b) and not loose: bad.append(f'bar {b}: {name} staff filled only to beat {float(t)+1:g}; write the rest as r')
        vs={}
        for bb,q,d,k,_ in P:
            if bb==b: vs.setdefault(k,[]).append((q,q+d))
        for k,iv in vs.items():
            iv.sort()
            for x,y in zip(iv,iv[1:]):
                if y[0]<x[1]: bad.append(f'bar {b} {k}: overlap at beat {float(y[0])+1:g}')
    words={}
    for ln,ns in V.items():
        ns.sort(key=lambda n:n[:2]); last=None; w=''
        for b in range(ns[0][0],ns[-1][0]+1):
            t=F(0)
            for n in [n for n in ns if n[0]==b]:
                if n[1]<t: bad.append(f'{ln} bar {b}: overlap at beat {float(n[1])+1:g}')
                if n[1]>t and not loose: bad.append(f'{ln} bar {b}: gap at beat {float(t)+1:g}; write the rest as r')
                t=n[1]+n[2]
            if t>size(b) or (t<size(b) and not loose): bad.append(f'{ln} bar {b}: {float(t):g} beats, should be {float(size(b)):g}')
        for b,q,d,p,s in ns:
            if p=='r': last=None; continue
            if s=='~' and last!=p: bad.append(f'{ln} bar {b}: tie joins {last} and {p}')
            if not s: bad.append(f'{ln} bar {b}: {p} has no syllable (use _ or ~)')
            last=p; m=midi(p)
            if ln in N and not N[ln][0]<=m<=N[ln][1]: look.append(f'{ln} bar {b} beat {float(q)+1:g}: {p} is outside the range given')
            if snd.get(b) and not any(x<q+d and y>q and c==m%12 for x,y,c in snd[b]): look.append(f'{ln} bar {b} beat {float(q)+1:g}: {p} ({s}) is not in the piano chord')
            if s not in'_~': w+=s[:-1] if s.endswith('-') else s+' '
        words[ln]=w.strip()
    tx=path[:-4]+'.json'
    if not loose:
        if not os.path.exists(tx): bad.append('no text file '+os.path.basename(tx))
        else:
            said={}
            for s in json.load(open(tx))['statements']:
                for ln in s['lines']: said[ln]=(said.get(ln,'')+' '+s['german']).strip()
            for ln in words:
                if words[ln]!=said.get(ln): bad.append(f'{ln}: words differ\n   score: {words[ln]}\n   text:  {said.get(ln)}')
    if S:
        if S[0][2]!=bars[0] or S[-1][3]!=bars[-1] or any(y[2]!=x[3]+1 for x,y in zip(S,S[1:])): bad.append('the S lines do not cover the bars without a break')
    elif not loose: bad.append('no S lines (page, system, first bar, last bar)')
    print(f'{os.path.basename(path)}: bars {bars[0]}-{bars[-1]}, {len(P)} piano entries, '+', '.join(f'{k} {sum(n[3]!="r" for n in v)} notes' for k,v in V.items()))
    for x in look: print('  look:',x)
    for x in bad: print('  FAULT:',x)
    print('faults:',len(bad),' to look at again on the scan:',len(look)); return bool(bad)
if __name__=='__main__': sys.exit(main(sys.argv[1],'--loose' in sys.argv))
