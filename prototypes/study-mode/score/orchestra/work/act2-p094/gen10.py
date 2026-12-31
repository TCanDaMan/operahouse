"""Bars 255-316; the repeated-note patterns are written by script."""
def T(c,p,l): return p.replace('X',c)
A='X/8t X X r8t X X X X X X/8 r8'           # flutes, bassoons 277
B='X/8t X X X X r8t r8t X X X X X'            # 278, 280
C='X/8t X X r8/8 X/8~ X/8t X X X X X'       # 279
P='X/8t X X~ X X X X X X X/8 r8'            # 258-259
Q='X/8t X X~ X X X X X X X/16 X/8 X/16~'    # 260
R='X/8 X/8~ X/8t X X X X X'                 # 306-309
def f(p,c):  # accidental only on the first
    import re
    plain=re.sub(r'(?<=[a-g])[b#=](?=\d)','',c); i=p.index('X'); return p[:i]+c+p[i+1:].replace('X',plain)
def H(c): # half bar: tied sixteenth, three eighths, sixteenth
    return f('X/16 X/8 X X X/16',c)
def S(*cs): return ' '.join(f'{c}/16t {c} {c}' if i==0 else f'{c} {c} {c}' for i,c in enumerate(cs))
L=[]
a=L.append
a(f"vn1.a@258 | !p {f(P,'bb4')} | {f(P,'c#5')} | {f(Q,'e5')[:-1]} | !p {H('g5')} {H('a5')[:-5]}c6/16~ | {H('c6')} {S('d6','e6','f6','g6')} | !f g6/4~ g6/8 r8 r2")
a(f"vn1.b@258 | !p {f(P,'bb4')} | {f(P,'a4')} | {f(Q,'c=5')} | !p {H('c5')} {H('e5')[:-5]}f5/16~ | {H('f5')}~ {S('f5','g5','a5','b5')} | !f b5/4~ b5/8 r8 r2")
a(f"vn2.a@258 | !p {f(P,'f4')} | {f(P,'f=4')} | {f(Q,'g#4')[:-1]} | !p {H('g=4')} {H('c5')}~ | {H('c5')} {S('d5','e5','f5','g5')} | !f <g5,b4>/4~ <g5,b4>/8 r8 r2")
a(f"vn2.b@258 | !p {f(P,'d4')} | {f(P,'c#4')} | {f(Q,'<e4,c=4>')} | !p {H('<e4,c4>')} {H('<a4,c4>')}~ | {H('<a4,c4>')} {S('<a4,f4>','<b4,g4>','<c5,a4>','<d5,b4>')} | !f <c#5,e4>/4~ <c5,e4>/8 r8 r2")
a(f"va@258 | !p d4/4 bb3/4~ bb3/8 r8 r4 | {f(P,'a3')} | {f(Q,'g#3')[:-1]} | !p g=3/16 g3/8 c4 c4 c4/16 {H('<e4,a3>')} | {H('<f4,a3>')} {S('<a3,f3>','<b3,g3>','<c4,a3>','<d4,b3>')} | !f <c#4,e3>/4~ <c4,e3>/8 r8 r2")
a(f"fl12@277 | !p {f(A,'<c5,e4>')} | - | !p {f(C,'<c5,e4>')}")
a(f"bn12@277 | !p {f(A,'<b3,g3>')} | - | !p {f(C,'<b3,g3>')}")
a(f"eh@278 | !p {f(B,'b4')}")
a(f"cl23 in B@278 | !p {f(B,'<b#3,g3>')} | - | !p {f(B,'<b#3,g3>')}")
a(f"cl1 in B@280 | !p {f(B,'f4')}")
for b in (306,308):
    a(f"ob1@{b} | !p {f(R,'db5')}"); a(f"eh@{b} | !p {f(R,'b=4')}"); a(f"cl23 in B@{b} | !p {f(R,'<c#4,a3>')}")
a(f"hn12 in F@309 | !sf {f(R,'<b=4,f4>')}"); a(f"hn34 in F@309 | !sf {f(R,'<g4,c#4>')}")
open('notes10.txt','w').write('\n'.join(L).replace('r8/8','r8')+'\n')
