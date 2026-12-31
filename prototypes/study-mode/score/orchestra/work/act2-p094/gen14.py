"""Bars 333-379."""
L=[]; a=L.append
def t(c,n): return f"{c}/8t "+' '.join([c]*(n-1))
A5='<a4,a3>'
# 333-343, key 0
def two(h,c,long): # sf eighth tied over
    x=f"r2 r4 r8 !sf {c}/8~ | {long}"; a(f"{h}@333 | {x} | {x}")
ww=lambda c:f"{c}/2.~ {c}/8 r8"; hh=lambda c:f"{c}/4~ {c}/8 r8 r2"
two('ob123','b4',ww('b4')); two('eh','f#4',ww('f#4')); two('cl12 in B','<g4,e4>',ww('<g4,e4>')); two('cl3 in B','g3',ww('g3'))
two('hn12 in F','<f#5,a4>',hh('<f#5,a4>')); two('hn34 in F','<c5,c4>',hh('<c5,c4>'))
m=lambda o:f"a{o}/8. d{o+1}/16 d{o+1}/8. d#{o+1}/16 d{o+1}/8. e{o+1}/16"
f=lambda x:x
run=lambda o:f"b{o}/16 a{o} g{o} f{o} e{o} d{o} c{o} bb{o-1}"
x=f"!p {m(2)} e3/4~ | e3/2~ e3/8 r8 r4"; a(f"bn1@333 | {x} | {x}")
x="r2 r4 !sf <e3,e2>/4~ | <e3,e2>/2~ <e3,e2>/8 r8 r4"; a(f"bn23@333 | {x} | {x}")
a("timp@333 | !pp a2:tr/2. a2/8 r8 | - | !pp a2:tr/2. a2/8 r8 | - | !pp a2:tr/1 | a2:tr/1 | a2:tr/1 | a2:tr/1 | a2:tr/1 | a2:tr/1 | a2:tr/4 a2/8 r8 r2")
a("vn1@333 | !p "+' | '.join([t(A5,12)]*6))
a(f"vn2@333 | !p {m(3)} e4/8 r8 | r2 {run(4)} | !p {m(3)} e4/8 r8 | r2 {run(4)} | !p {m(3)} e4/8. a3/16 | {m(3)} e4/8. a3/16")
a(f"vc@333 | !p {m(2)} e3/8 r8 | r2 {run(3)} | !p {m(2)} e3/8 r8 | r2 {run(3)} | !p {m(2)} e3/8. a2/16 | {m(2)} e3/8. a2/16")
a("va@333 | !p "+' | '.join([t(A5,12)]*10)); a("vn2@339 | "+' | '.join([t(A5,12)]*4))
for v in ('vn2','va'): a(f"{v}@343 | {t(A5,6)} {t('<ab4,ab3>',3)} <ab4,ab3>/8t <ab4,ab3> !f <g4,g3>")
x="!p <a3,a2>/8 r8 r4 r4 !sf <e4,e3>/4~ | <e4,e3>/4~ <e4,e3>/8 r8 r2"
a(f"cb@333 | {x} | {x} | <a3,a2>/8 r8 r4 r2 | <a3,a2>/8 r8 r4 r2 | <a3,a2>/8 r8 r4 r2")
u=lambda o:(f"a{o}/8. c{o+1}/16 c{o+1}/8. eb{o+1}/16 eb{o+1}/8. f#{o+1}/16 f#{o+1}/8. c{o+1}/16 | c{o+1}/8. eb{o+1}/16 eb{o+1}/8. f#{o+1}/16 f#{o+1}/8. a{o+1}/16 a{o+1}/8. eb{o+1}/16 | "
 f"eb{o+1}/8. f#{o+1}/16 f#{o+1}/8. a{o+1}/16 a{o+1}/8. bb{o+1}/16 bb{o+1}/8. b={o+1}/16 | b{o+1}/8. c{o+2}/16 c{o+2}/8. c#{o+2}/16 c#{o+2}/8. d{o+2}/16 d{o+2}/8. eb{o+2}/16 | "
 f"eb{o+2}/8. e={o+2}/16 e={o+2}/8. f{o+2}/16 f{o+2}/8. f#{o+2}/16 f#{o+2}/8. !f g{o+2}/16")
a("vn1@339 | "+u(3)); a("vc@339 | "+u(2))
a("bn1@342 | r8. !p c4/16 c4/8. c#4/16 c#4/8. d4/16 d4/8. eb4/16 | eb4/8. e=4/16 e=4/8. f4/16 f4/8. f#4/16 f#4/8. !f g4/16 | r2 !p b3/8t b3 b3 !sf c4/4 | r2 !p b3/8t b3 b3 !sf c4/4")
a("ob12@342 | r8. c5/16 c5/2.~ | c5/4~ c5/8 r8 r2"); a("cl12 in B@342 | r8. d5/16 d5/2.~ | d5/4~ d5/8 r8 r2"); a("hn34 in F@342 | r8. g4/16 g4/2.~ | g4/4~ g4/8 r8 r2")
a("hn12 in F@342 | r2 r4 r8. <e5,e4>/16 | <e5,e4>/2 <eb5,eb4>/4~ <eb5,eb4>/8 r8"); a("bn23@342 | r2 r4 r8. a2/16 | a2/2 ab2/4~ ab2/8 r8")
a("tp12 in C@343 | r8. <c5,c4>/16 <c5,c4>/2 <c5,c4>/8 r8"); a("cb@343 | <a3,a2>/8 r8 r4 <ab3,ab2>/8 r8 r4")
# 344-348
a("fl1@344 | r2 r4 !sf d6:tr/4 | !p g5/8 r8 r4 r4 !sf d6:tr/4 | !p g5/8 r8 r4 "+t('c#6',6)+" | "+t('c#6',12)+" | !f c=6/4~ c6/8 r8 r2")
a("ob1@344 | r2 r4 !sf d5:tr/4 | !p g4/8 r8 r4 r4 !sf d5:tr/4 | !p g4/8 r8 r4 "+t('c#6',6)+" | "+t('c#6',12)+" | !f c=6/4~ c6/8 r8 r2")
a("ob23@346 | r2 !p "+t('<e5,b=4>',6)+" | "+t('<e5,b4>',12)+" | !f <e5,c=5>/4~ <e5,c5>/8 r8 r2")
a("cl1 in B@344 | r2 r4 !sf e5:tr/4 | !p a4/8 r8 r4 r4 !sf e5:tr/4 | !p a4/8 r8 r4 "+t('f#5',6)+" | "+t('f#5',12)+" | !f f#5/4~ f#5/8 r8 r2")
a("cl23 in B@346 | r2 !p "+t('<c#5,a4>',6)+" | "+t('<c#5,a4>',12)+" | !f <d=5,c=5>/4~ <d5,c5>/8 r8 r2")
x="!p "+t('<d5,d4>',9)+" !sf <c5,g4>/4"; a(f"hn12 in F@344 | {x} | {x} | !p {t('<d5,d4>',6)} <d5,d4>/8 r8 r4")
x="r2 !p <b4,f#4>/8t <b4,f#4> <c5,f#4> !sf <c5,g4>/4"; a(f"hn34 in F@344 | {x} | {x}")
a("hn1 in F@348 | !f b4/2. c5/4"); a("hn2 in F@348 | !f g4/2 g#4/4 a4/4"); a("hn34 in F@348 | !f f=4/2. f4/4")
x="r2 !p g3/8t g3 g3 !sf ab3/4"; a(f"bn2@344 | {x} | {x} | - | - | !f gb3/2. f3/4"); a("bn1@348 | !f bb3/2. ab3/4")
d=lambda n:f"{n}/8. {n}/16 {n}/8. {n}/16"
a(f"tp1 in C@344 | !p {d('g4')} g4/8 r8 r4 | !p {d('g4')} g4/8 r8 r4 | !p {d('g4')} {t('g4',6)} | {t('g4',12)} | !f c5/4~ c5/8 r8 r2")
a(f"tp2 in C@344 | !p {d('e4')} e4/8 r8 r4 | !p {d('e4')} e4/8 r8 r4 | !p {d('e4')} e4/8 r8 r4")
a("vn1@344 | !p g5:tr/2. d6/8 r8 | !p g5:tr/2. d6/8 r8 | !p g5:tr/2 c#6/8 r8 r8 !p c#6/8~ | c#6/8 c#6/4 c#6:tr/8 c#6:tr/2 | !f c=6/4~ c6/8. b5/16 bb5 g5 e5 eb5~ eb5 d5 cb5/16t bb4 ab4")
x=lambda o:f"!p g{o}/8. c{o+1}/16 c{o+1}/8. c#{o+1}/16 c#{o+1}/8t c#{o+1} d{o+1} d{o+1}/8 r8"
a(f"vn2@344 | {x(4)} | {x(4)} | !p g4/8. c5/16 c5/8. c#5/16 c#5/8 r8 r4 | - | !f <e4,c=4>:trem/2 <e4,c#4>:trem/4 <f4,d4>:trem/4")
a(f"va@344 | {x(3)} | {x(3)} | !p g3/8. c4/16 c4/8. e4/16 g4/8 r8 r4 | - | !f a#3:trem/2 bb3:trem/4 ab3:trem/4")
x="!p g2/8 r8 r4 r8 e3/16t f#3 g3 !sf ab3/4"; a(f"vc@344 | {x} | {x} | !p g2/8 r8 r4 g3/8 r8 r4 | - | !f f#3/2. f=3/4")
x="!p <g3,g2>/8 r8 r4 r2"; a(f"cb@344 | {x} | {x} | {x} | - | !p f#3/2. f=3/4")
open('notes14.txt','w').write('\n'.join(L)+'\n')
