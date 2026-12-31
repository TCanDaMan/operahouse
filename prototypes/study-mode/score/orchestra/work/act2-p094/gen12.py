"""Bars 317-332."""
L=[]; a=L.append
t=lambda c,p: f"{c}/8t "+' '.join([p]*11)
A,Ap='<ab4,ab3>','<ab4,ab3>'
a('vn2@321 | !p '+' | '.join(t(A,Ap) for _ in range(12)))
a('va@321 | !p '+' | '.join(t(A,Ap) for _ in range(8)))
a('vc@329 | !p '+' | '.join(t('<ab3,ab2>','<ab3,ab2>') for _ in range(4)))
def m(o,kind):
    o1=o+1
    b=f'ab{o}/8. db{o1}/16 db{o1}/8. d={o1}/16 d={o1}/8. eb{o1}/16 '
    return b+{'h':f'eb{o1}/4~','l':f'eb{o1}/8. ab{o}/16','e':f'eb{o1}/8. e={o1}/16'}[kind]
up=lambda o:f'e={o}/8. f{o}/16 f{o}/8. gb{o}/16 gb{o}/8. g={o}/16 g={o}/8. ab{o}/16'
run=lambda o:f'bb{o}/16 ab{o} gb{o} fb{o} eb{o} db{o} cb{o} bbb{o-1}'
a(f"bn3@321 | !p {m(2,'h')} | eb3/2~ eb3/8 r8 r4 | !p {m(2,'h')} | eb3/2~ eb3/8 r8 r4")
a(f"vc@321 | !p {m(2,'h')} | eb3/8 r8 r4 !p {run(3)} | !p {m(2,'h')} | eb3/8 r8 r4 !p {run(3)} | !p {m(2,'l')} | {m(2,'l')} | {m(2,'e')} | {up(3)}")
a(f"cb@321 | !p {m(3,'h')} | eb4/2~ eb4/8 r8 r4 | !p {m(3,'h')} | eb4/2~ eb4/8 r8 r4 | !p {m(2,'l')} | {m(2,'l')} | {m(2,'e')} | {up(3)} | !p ab3/8 r8 r4 r2")
a(f"vn1@321 | ab3/8 r8 r4 r2 | r2 !p {run(4)} | ab3/8 r8 r4 r2 | r2 !p {run(4)} | ab3/8 r8 r4 r2")
a(f"vn1@329 | !p {m(3,'l')} | {m(3,'l')} | {m(3,'e')} | {up(4)}")
a(f"va@329 | !p {m(3,'l')} | {m(3,'l')} | {m(3,'e')} | e=4/8. f4/16 f4/8. gb4/16 gb4/8. <g=4,g=3>/16 <g=4,g=3>/8. <ab4,ab3>/16")
for h,c in (('hn12 in F','<eb5,eb4>'),('hn34 in F','<eb4,eb3>'),('bn1','ab2')):
    a(f"{h}@328 | r2 r4 r8. !p {c}/16 | {c}/8 r8 r4 r4 r8. {c}/16 | {c}/8 r8 r4 r4 r8. {c}/16 | {c}/8 r8 r4 r2")
for h,c in (('ob23','bb4'),('eh','f5'),('cl23 in B','<gb4,gb3>'),('hn12 in F','<ab4,f4>'),('hn34 in F','<cb5,cb4>'),('bn12','<db4,bb3>')):
    x=f"r2 r4 r8 !sf {c}/8~ | {c}/2.~ {c}/8 r8"; a(f"{h}@321 | {x} | {x}")
open('notes12.txt','w').write('\n'.join(L)+'\n')
