import re
o=[]
def U(ps,rest):
    for p in ps.split(','): o.append(p.strip()+rest)
def T(x): return f'{x}*2/8t {x}/8t~ {x}*6/8t' if x[0]!='<' else f'{x}*2/8t <'+','.join(n+'~' for n in x[1:-1].split(','))+f'>/8t {x}*6/8t'
F=lambda s: re.sub(r'T\(([^)]*)\)',lambda m:T(m[1]),s)
def A(t): o.append(F(t).strip())
def octv(s,d): return re.sub(r'([a-g][b#=]*)(\d)(?=[/,>~*])',lambda m:m[1]+str(int(m[2])+d),s)
def trem(s): return re.sub(r'(/8)(?!t|:)(?= |$)',r'\1:trem',s)
U('fl1,fl2','@159 | r4 !ff c=6/2~ | c6/8 r8 r4 r4')
A("""ob123@159 | r4 !ff <f5~,d5~,g#4~>/2 | <f5,d5,g4>/8 r8 r4 r4
cl123@159 | r4 !ff <d6~,g5~,e5~>/2 | <d6,g5,e5>/8 r8 r4 r4
eh@159 | r4 !ff d#5/2~ | d5/8 r8 r4 r4
hn12 in F@159 | r4 !ff <c5~,f#4~>/2 | <c5,f4>/8 r8 r4 r4
hn34 in F@159 | r4 !ff <a4~,d#4~>/2 | <a4,d4>/8 r8 r4 r4
bn123@159 | r4 !ff <g#3~,f3~,b=2~>/2 | <g3,f3,b2>/8 r8 r4 r4
va@159 | r4 !ff <d5,f4,g#3>/8 r8 r4 | r8 c5/16 b=4/16 bb4/16 a4/16 g#4/16 f4/16 e4/16 eb4/16 d4/16t b=3/16t g#3/16t | f3/8 !p e3/4 eb3/8~ eb3/16 d3/16 b=3/16 g#3/16 | a3/8 g#3/4 f3/8~ f3/16 e3/16 eb3/16t d3/16t b=3/16t | c4/8 b=3/4 ab3/8~ ab3/16 g3/16 f#3/16t f=3/16t d3/16t | eb4/8 d4/4 b=3/8~ b3/16 bb3/16 a3/16t g#3/16t f3/16t
vc@159 | r4 !ff b=2/8 r8 r4 | r4 r4 r8 !f d4/16t b=3/16t g#3/16t | f3/8 !p e3/4 eb3/8~ eb3/16 d3/16 b=2/16 g#2/16 | a3/8 g#3/4 f3/8~ f3/16 e3/16 eb3/16t d3/16t b=2/16t | c=4/8 b=3/4 ab3/8~ ab3/16 g3/16 f#3/16t f=3/16t d3/16t | eb4/8 d4/4 b=3/8~ b3/16 bb3/16 a3/16t g#3/16t f3/16t
cb@159 | r4 !ff b=2/8 r8 r4""")
U('vn1,vn2','@159 | r4 !ff c=6/2~ | c6/8. b=5/16 bb5/16 a5/16 g#5/16 f5/16 e5/16 eb5/16 d5/16t b=4/16t g#4/16t | f4/8 !p e4/4 eb4/8~ eb4/16 d4/16 b=3/16 g#3/16 | a4/8 g#4/4 f4/8~ f4/16 e4/16 eb4/16t d4/16t b=3/16t | c5/8 b=4/4 ab4/8~ ab4/16 g4/16 f#4/16t f=4/16t d4/16t | eb5/8 d5/4 b=4/8~ b4/16 bb4/16 a4/16t g#4/16t f4/16t')
S='f5/8 e5/4 eb5/4 d5/8'
A(f"""vn1@165 | !fp {S} | !f T(c#5) | !fp {S} | !f T(<e5,c#5>) | !fp {S} | {S} | {S} | {S} | !p g=5/8 f#5/4 f=5/4 e5/8 | ab5/8 g5/4 f#5/4 f=5/8 | a=5/8 g#5/4 g=5/4 f#5/8 | a5/8 g#5/4 g=5/4 !f f#5/8~ | f#5/8 f#5/32 g5/32 a5/32 b=5/32 c6/4 f#5/8 a5/32 b5/32 c6/32 d6/32 | e6/4~ e6/16 c6/16 a5/16 g5/16 f#5/16 e5/16 c5/16 b=4/16
vn2@165 | !fp T(g#4) | !f T(e4) | !fp T(g#4) | !f T(<e4,c#4>) | !fp T(g#4) | T(g#4) | T(g#4) | T(g#4) | !p g=4/8 f#4/4 f=4/4 e4/8 | ab4/8 g4/4 f#4/4 f=4/8 | a=4/8 g#4/4 g=4/4 f#4/8 | a4/8 g#4/4 g=4/4 !f f#4/8~ | f#4/8 f#4/32 g4/32 a4/32 b=4/32 c5/8 r8 r4 | !sf <c6,e5,a4,c4>/8 r8 r4 r4
va@165 | !fp d4/4 d#4/4 e4/8. f4/16 | !f T(c#4) | !fp d4/4 d#4/4 e4/8. f4/16 | !f T(<e4,c#4>) | !fp d4/4 d#4/4 e4/8. f4/16 | d4/4 d#4/4 e4/8. f4/16 | d4/4 d#4/4 e4/8. f4/16 | d4/4 d#4/4 e4/8. f4/16 | !p <bb4,c#4>/2.:trem | <b=4,d4>/2.:trem | <c5,eb4>/2.:trem | <c5,eb4>/2:trem <c5,eb4>/8:trem !f <c5,e=4>/8:trem | <c5,e4>/8 r8 <e5,a4,f#4,a3>/8 r8 r4 | r8 !f a4/32 b=4/32 c5/32 d5/32 e5/16 c5/16 a4/16 g4/16 f#4/8 r8
vc@165 | !fp b=3/2. | !f g=3/4 g#3/4 a3/8. bb3/16 | !fp b=3/2. | !f g3/4 g#3/4 a3/8. bb3/16 | !fp b=3/2. | b=3/2. | bb3/2. | a3/2.
cb@165 | - | !f g=3/4 g#3/4 a3/8. bb3/16 | - | !f g3/4 g#3/4 a3/8. bb3/16
hn1 in F@165 | !fp eb5/2. | - | !fp eb5/2. | - | !fp eb5/2~ eb5/8 r8""")
U('vc,cb','@173 | !p e3/4 f3/4 f#3/8. g3/16 | f3/4 f#3/4 g3/8. ab3/16 | f#3/4 g3/4 g#3/8. a3/16 | f#3/4 g3/4 g#3/8. a3/16 | !f a3/8 r8 r4 r4 | -')
for b in (166,168):
    U('fl1,fl2,ob1,ob2,ob3',f'@{b} | !f bb5/8 a5/4 g#5/4 g=5/8')
    U('cl1,cl2',f'@{b} | !f c=6/8 b5/4 a#5/4 a=5/8'); U('cl3',f'@{b} | !f c=5/8 b4/4 a#4/4 a=4/8')
    U('eh',f'@{b} | !f f=5/8 e5/4 d#5/4 d=5/8')
    U('hn2 in F',f'@{b} | !f b4/2.'); U('hn3 in F',f'@{b} | !f f5/8 e5/4 eb5/4 d5/8'); U('hn4 in F',f'@{b} | !f g#4/2.')
    U('bn1,bn2',f'@{b} | !f g=3/4 g#3/4 a3/8. bb3/16 | !fp b=3/4~ b3/8 r8 r4'); U('bn3',f'@{b} | !f g=2/4 g#2/4 a2/8. bb2/16')
A("""ob1@173 | !p a#4/2. | b=4/2. | c5/2.~ | c5/4 eb5/4. !f f#5/8~ | f#5*9/8t | a5*9/8t
cl1@173 | !p d#5/2. | e5/2. | f=5/2.~ | f=5/2~ f5/8 !f g#5/8~ | g#5*9/8t | g#5*9/8t
eh@173 | !p d5/2. | f#5/2. | g5/2.~ | g5/2~ g5/8 !f c#5/8~ | c#5*9/8t | c#5*9/8t
bn12@173 | !p <c#4,a#3>/2. | <d4,b=3>/2. | <eb4~,c4~>/2. | <eb4~,c4~>/2 <eb4,c4>/8 !f <f#4~,e=4~>/8 | <f#4,e4>*9/8t | <f#4,e4>*9/8t
hn34 in F@174 | <a4,f#4>/2. | <bb4~,g4~>/2. | <bb4~,g4~>/2 <bb4,g4>/8 !f <b=4~,g4~>/8 | <b4,g4>*9/8t | <b4,g4>*9/8t
cl23@175 | !p <f=5~,d5~>/2. | <f=5~,d5~>/2 <f5,d5>/8 !f <f#5~,d5~>/8 | <f#5,d5>*9/8t | <f#5,d5>*9/8t
bn3@175 | !p f#3/4 g3/4 g#3/8. a3/16 | f#3/4 g3/4 g#3/8. a3/16 | !f a3*9/8t | c4*9/8t
ob23@176 | r4 r4 r8 !f <e=5~,c5~>/8 | <e5,c5>*9/8t | <e5,c5>*9/8t
hn12 in F@177 | !f <c#5,e4>*9/8t | <e5,g4>*9/8t""")
v1='bb4/8. c5/16 c5/8. c#5/16 c5/8t e5/8t g5/8t'; v2='c=5/8. d5/16 d5/8. eb5/16 eb5/8t f#5/8t a5/8t'
A(f"vn1@179 | !f {v1} | !p {v1} | !p {v1} | !p {v2} | !p {v2} | !p c5/8. d5/16 d5/8. eb5/16 eb5/8. f#5/16 | f#5/8. a5/16 a5/8. c6/16 c6/8t eb6/8t f#6/8t | !f <a6,a4,d4>/8 r8 r4 r4")
L='!fp b=3/8 d4/8 e=4/8 f4/8 g#4/8 a4/8 | bb4/8 a4/8 ab4/8 f4/8 d4/8t db4/8t c4/8t | !p b=3/8 d=4/8 e4/8 f4/8 g#4/8 a4/8 | bb4/8 a4/8 ab4/8 f4/8 e4/8t eb4/8t d4/8t | !p c#4/8 e=4/8 f#4/8 g4/8 a#4/8 b=4/8 | c=5/8 b=4/8 bb4/8 g4/8 e4/8t eb4/8t d4/8t'
M='!p c#4/8 e=4/8 f#4/8 g4/8 a#4/8 b=4/8 | e4/8 g4/8 a=4/8 bb4/8 c#5/8 d5/8 | g4/8 bb4/8 c=5/8 c#5/8 e5/8 f=5/8'
v1='g4/8. e4/16 e4/8. g4/16 g4/8t bb4/8t c#4/8t'; v2='a4/8. f#4/16 f4/8. a4/16 a4/8t c5/8t eb4/8t'
A(f"vn2@179 | !f {v1} | !p {v1} | !p {v1} | !p {v2} | !p {v2} | !p a4/8. f#4/16 f4/8. bb4/16 bb4/8. eb5/16 | eb5/8. c5/16 c5/8. <f#5,a4>/16 <f#5,a4>*3/8t | {L} | {trem(M)} | !fp f#4/2.:trem | !p <f=5,a4>/2.:trem | <f5,bb4>/2.:trem | !f <gb5,bb4>/2.:trem | r4 !p d=4/2:trem | d4/2.:trem | d4/4:trem eb4/4:trem c4/4:trem | a3/4:trem b=3/8:trem c4/8:trem d#4/8:trem e4/8:trem | f=4/8:trem a4/8:trem c5/8:trem e5/8:trem f=5/8:trem a4/8:trem | !f a#4/4 !f <c#5,e4>/4 r4 | r4 !f <f#5,b=4,d4>/8 r8 !p c#4/8 r8")
v1='e4/8. g4/16 g4/8. e4/16 e4/8t c#4/8t bb4/8t'; v2='f#4/8. a4/16 a4/8. f4/16 f4/8t eb4/8t c5/8t'
A(f"va@179 | !f {v1} | !p {v1} | !p {v1} | !p {v2} | !p {v2} | !p f#4/8. a4/16 a4/8. g4/16 g4/8. bb4/16 | bb4/8. eb4/16 e4/8. <f#4,a3>/16 <f#4,a3>/8t c4/8t eb4/8t | {trem(L)} | {octv(trem(M),-1)} | !fp f#4/2.:trem | !p <f=4,d4>/2.:trem | <f4,db4>/2.:trem | !f <gb4,db4>/2.:trem | r4 !p <a=3,f3>/2:trem | <a3,f3>/4:trem <g#3,e3>/2:trem | <g#3,e3>/4:trem <g=3,eb3>/8 r8 r4 | <e=3,c3>/2:trem <c4,a3>/4:trem | <c4,a3>/4:trem <e4,c4>/4:trem <a4,c4>/4:trem | !f <c#4,a#3>/4 !f <g4,a#3>/4 r4 | r4 !f <d5,f#4,b=3>/8 r8 !p a#3/8 r8")
v1='c#4/8. c=4/16 c4/8. bb3/16 bb3/8t g3/8t e3/8t'; v2='eb4/8. d4/16 d4/8. c4/16 c4/8t a3/8t f#3/8t'
tail="""!f f#4/4. a4/8 c=4/8 c#4/8 | !fp d4/4~ d4/8 r8 r4 | bb3/4. db4/8 e3/8 f3/8 | !f gb3/4. bb3/8 c3/8 db3/8 | !fp d=3/4~ d3/8 r8 r4 | b=2/4 r4 r4 | c3/8 r8 r4 a2/8 r8 | f#2/8 a2/8 b=2/8 c3/8 d#3/8 e3/8 | f=3/8 e3/8 c3/8 b=2/8 a2/8 g2/8 | !f f#2/4 !f e2/4 r4 | r4 !f f#2/8 r8 !p f#3/8 r8"""
for p,f in (('vc',trem),('cb',lambda s:s)):
    A(f"{p}@179 | !f {v1} | !p {v1} | !p {v1} | !p {v2} | !p {v2} | !p eb4/8. d4/16 d4/8. c4/16 c4/8. bb3/16 | bb3/8. f#3/16 f3/8. eb3/16 eb3/8. c3/16 | {octv(f(L),-1)} | {octv(M,-1)} | {tail}")
A("""ob12@185 | r4 r4 !f <a5,f#5>*3/8t | <a5,f=5>/8 r8 r4 r4
ob3@185 | r4 r4 !f c5/8t c5/8t eb5/8t | d5/8 r8 r4 r4 | !p bb4/2. | b=3/4~ b3/8 r8 r4 | bb4/2. | c#4/4~ c4/8 r8 r4 | !p c=5/2. | c#4/2. | e4/2. | g4/8 bb4/8 c5/8 c#5/8 e5/8 f=5/8 | !fp f#5/2. | !p f=5/2. | f5/2. | !f db5/2. | - | - | - | r4 r4 a4/4 | c5/4 e5/4 f=5/4 | !f f#5/4 r4 r4
cl12@185 | r4 r4 !f <g#5,d5>*2/8t <g5,f=5>/8t | <g=5,e5>/8 r8 r4 r4
hn12 in F@185 | r4 r4 !f <e5,e4>*3/8t | <e5,e4>/8 r8 r4 r4
cl3@186 | !fp c#5/2. | c=4/2~ c4/8 r8 | c#5/2. | c=4/2~ c4/8 r8 | !p c#5/2. | c=5/4. a4/8 f#4/8t f=4/8t e4/8t | !p d#4/2. | f#4/2. | a4/8 c5/8 d5/8 d#5/8 f#5/8 g=5/8 | - | !p b4/2. | c=5/2.~ | !f c5/2.
hn3 in F@186 | !fp f#5/2. | f=4/2~ f4/8 r8 | f#5/2. | f=4/2~ f4/8 r8 | g#4/2. | g=4/2~ g4/8 r8
hn4 in F@186 | !fp f#4/2. | f=3/2~ f3/8 r8 | f#4/2. | f=3/2~ f3/8 r8 | g#3/2. | g=3/2~ g3/8 r8
bn3@186 | !fp b=2/2. | bb1/2~ bb1/8 r8 | b=2/2. | bb1/2~ bb1/8 r8 | c#3/2. | c=2/2. | !p c#2/2. | e2/2. | g2/8 bb2/8 c3/8 c#3/8 e3/8 f=3/8
eh@187 | !p f=5/2. | f#4/4~ f4/8 r8 r4 | f=5/2. | g#4/4~ g4/8 r8 r4 | !p g=5/2. | g#4/2. | b4/2. | d4/8 f4/8 g4/8 g#4/8 b4/8 c=5/8 | !fp c#5/2. | !p c=5/2. | c5/2. | !f db5/2. | - | - | - | r4 r4 e4/4 | g4/4 b4/4 c=5/4 | !f c#5/4 r4 r4
cl1@194 | a4/4. d#5/8 f#5/8 g=5/8 | !fp g#5/2. | !p e5/2. | c=5/2. | !f ab4/2. | !p e=4/2.~ | e4/2.~ | e4/4 f=4/4 d4/4 | d4/2~ d4/8 r8
cl2@194 | f#4/4. d#4/8 f#4/8 g=4/8 | !fp g#4/2. | !p e4/2. | c=4/2. | !f ab3/2. | !p e=3/2.~ | e3/2.~ | e3/4 f=3/2 | f#3/2~ f3/8 r8
hn1 in F@195 | !fp c#5/4. e5/8 g4/8 g#4/8 | !fp a4/4~ a4/8 r8 r4 | - | !f ab4/2. | - | - | - | r4 r4 e5/4~ | e5/4 e5/4 e5/4 | !f f5/4 r4 r4
hn2 in F@195 | !f c#4/4. e4/8 g3/8 g#3/8 | !fp a3/4~ a3/8 r8 r4 | - | !f f4/2. | - | - | - | r4 r4 e4/4~ | e4/4 e4/4 e4/4 | !f f4/4 r4 r4
ob1@196 | !p a5/2. | bb5/2. | !f bb5/2. | !p a5/8 g#5/8 f5/8 d5/8 b=4/8 a4/8~ | a4/4 g#4/8 r8 r4
ob2@196 | !p d5/2. | db5/2. | !f gb5/2. | !p f5/8 e5/8 d5/8 b=4/8 g#4/8 f4/8~ | f4/4 e4/8 r8 r4
bn1@197 | bb3/4. db4/8 e=3/8 f3/8 | !f f#3/4~ f3/8 r8 r4 | !p a3/2.~ | a3/4 g#3/2~ | g#3/4 g=3/4. f#3/8 | a3/2.~ | a3/8 r8 r4 r4
bn2@197 | bb3/4. db4/8 e=3/8 f3/8 | !f f#3/4~ f3/8 r8 r4 | !p f=3/2.~ | f3/4 e3/2~ | e3/4 eb3/4 c3/4 | c3/2.~ | c3/8 r8 r4 r4
bn3@197 | bb2/4. db3/8 e=2/8 f2/8 | !f f#2/4~ f2/8 r8 r4 | !p d3/2. | b=2/2. | c3/2 a2/4 | f#2/2. | f=2/8 r8 r4 r4
cbn@198 | !f gb2/4. bb2/8 c2/8 db2/8 | !fp d=2/2. | b=1/2. | c2/2 a1/4 | f#1/2. | f=1/8 r8 r4 r4
fl1@199 | !p a4/2.~ | a4/4 g#4/2~ | g#4/4 g=4/4. f#4/8 | a4/2~ a4/8 r8
fl2@199 | !p f=4/2.~ | f4/4 e4/2~ | e4/4 eb4/2 | e=4/2~ e4/8 r8""")
U('bn1,bn2','@186 | !fp b=3/2. | bb2/2~ bb2/8 r8 | b=3/2. | bb2/2~ bb2/8 r8 | c#4/2. | c=3/2. | !p c#3/2. | e3/2. | g3/8 bb3/8 c4/8 c#4/8 e4/8 f=4/8')
U('hn3 in F,hn4 in F','@198 | !f db4/4. f4/8 g3/8 ab3/8 | !fp a=3/4~ a3/8 r8 r4 | - | - | - | r4 g4/4 g4/4 | !f g#4/4 r4 r4')
for p,n in (('fl1','g5'),('ob1','g5'),('fl2','e=5'),('ob2','e=5'),('cl1','a4'),('cl2','f#4')):
    m=n.replace('=',''); m=re.sub('#','',m)
    A(f"{p}@190 | !p {n}/2.~ | {m}*9/8t | !p {n}/4~ {m}*6/8t | {m}/4~ {m}*6/8t".replace(' | '+m+'*9',' | '+n+'*9').replace('| '+m+'/4~','| '+n+'/4~'))
A(f"vn1@192 | {M} | !fp f#5/2.:trem | !p <a5,d5>/2.:trem | <bb5,db5>/2.:trem | !f <bb5,db5>/2.:trem | !p <a5,f5>/8:trem <g#5,e5>/8:trem <f5,d=5>/8:trem <d5,b=4>/8:trem <b4,g#4>/8:trem <a4,f4>/8:trem | <f4,d4>/8 r8 r4 r4 | - | - | f=4/4~ f4/16 g4/16 a4/16 b=4/16 c5/16 d5/16 e5/16 f=5/16 | !f f#5/4 !f <g5,a#4>/4 r4 | r4 !f <f#5,b=4,d4>/8 r8 !p f#4/8 r8")
for p,n in dict(ob1='f5',ob2='d5',ob3='g#4',cl1='g5',cl2='e5',cl3='c#5',eh='d#5',bn1='b=3',bn2='b=3',bn3='b=2').items(): A(f"{p}@206 | r4 !f {n}/2~ {n}/8 r8")
for p,n in dict(hn1='eb5',hn2='a4',hn3='c5',hn4='eb4').items(): A(f"{p} in F@206 | r4 !f {n}/2~ {n}/8 r8")
A("""vn1@206 | r4 !f c#6/4~ c6/16 c=6/16 b5/16 g#5/16 f5/16 d5/16 c#5/16 c=5/16 | !fp <b4,g#4>/1:trem | !p <b4,g#4>/1:trem | <d5,g=4>/1:trem | !fp <f5,bb4>/1:trem | <f5,bb4>/1:trem | <f5,bb4>/8 r8 <a4~,a3>/4 a4/16q b=4/16q c#5/16q d#5/16q e#5/16q f#5/16q g#5/16q a5/16q b5/16q c#6/16q | !f d6/1:trem | !p d6/1:trem | d6/1:trem | d6/1:trem | <g6,g5>/1:trem | <g6,g5>/1:trem | - | - | !p <c=6,c=5>/1:trem | <c=6,c=5>/1:trem | <c=6,c=5>/1:trem | <d6,d5>/1:trem | <d6,d5>/4:trem <e6,e5>/4:trem <f=6,f=5>/4:trem <g6,g5>/4:trem | !ff g6/1~ | g6/16 f6/16 e6/16 d#6/16 c=6/16 a5/16 g5/16 f5/16 e5/16 d#5/16 c=5/16 a4/16 g4/16t f4/16t e4/16t d#4/16t c=4/16t a3/16t
vn2@206 | r4 !f c#6/4~ c6/16 c=6/16 b5/16 g#5/16 f5/16 r16 r8 | !fp f4/1:trem | !p f4/1:trem | <bb4,d4>/1:trem | !fp <bb4,f4>/1:trem | <bb4,f4>/1:trem | <db5,f4>/4:trem <db5,eb4>/4:trem <db5,f4>/4:trem <c#5,f#4>/4:trem | !f d5/1:trem | !p d5/1:trem | d5/1:trem | d5/1:trem | g5/1:trem | g5/1:trem | g5/1:trem | g5/1:trem | !p <e5,g4>/1:trem | <e5,a4>/2..:trem <f=5,a4>/8:trem | <f=5,a4>/1:trem | <f=5,a4>/1:trem | <f=5,f=4>/4:trem <g5,g4>/4:trem <a5,a4>/4:trem <b5,b4>/4:trem | !ff <c=6,c=5>/1:trem | <c=6,c=5>/8 r8 c6/16 a5/16 g5/16 f5/16 e5/16 d#5/16 c=5/16 a4/16 g4/16t f4/16t e4/16t d#4/16t c=4/16t a3/16t
va@206 | r4 !f <d5,d4,g#3>/8 r8 r4 r4 | !fp d4/1:trem | !p d4/1:trem | <f4,bb3>/1:trem | !fp <db4,bb3>/1:trem | <db4,bb3>/1:trem | <db4,bb3>/4:trem <a4,c#4>/2:trem <a4,c#4>/4:trem | !f <a4,f#4>/2:trem !p <a4,f4>/8 r8 r4 | - | - | - | g4/1:trem | g4/1:trem | g4/1:trem | g4/1:trem
va.a@221 | !p <e4,c=4>/1:trem | a3/2..:trem <f=4,a3>/8:trem | <f=4,a3>/1:trem | <f=4,a3>/1:trem | <a4,a3>/4:trem <g4,g3>/4:trem <f=4,a3>/4:trem <g4,b3>/4:trem | !ff <e5,e4>/1:trem | <e5,e4>/8 r8 r4 r2
va.b@221 | !p <e4,c=4>/1:trem | e4/2..:trem f=3/8:trem | f=3/1:trem | d3/1:trem | d3/1:trem | !ff <c=4,e3>/1:trem | <c=4,e3>/8 r8 r4 r2
eh@209 | r4 !f a4/4:^ b4/4:^ c5/4:^ | !fp c5/1~ | c5/1~ | c5/4 bb4/4:^ c5/4:^ c#5/4:^ | !f c#5/4~ c5/8 r8 r2
bn2@211 | r8 f#3/16t g3/16t a3/16t bb3/4. db4/8 e3/8 f=3/8
bn3@211 | r8 f#2/16t g2/16t a2/16t bb2/4. db3/8 e2/8 f=2/8
bn23@212 | <gb3~,gb2~>/2 <gb3,gb2>/4. <f#3,f#2>/8 | !f <d3~,d2~>/2 <d3,d2>/8 r8 r4
hn12 in F@213 | !f <e5~,a4~>/2 <e5,a4>/8 r8 r4
hn34 in F@213 | !f <c#5~,e4~>/2 <c5,e4>/8 r8 r4
fl1@213 | !f a5/2.~ !p a5/8 r8
fl2@213 | !f f#5/2.~ !p f5/8 r8
fl3@213 | !f d5/2.~ !p d5/8 r8
ob1@213 | !f a5/2~ !p a5/8 r8 r4
ob2@213 | !f f#5/2~ !p f5/8 r8 r4
ob3@213 | !f d5/2~ !p d5/8 r8 r4""")
U('vc,cb',"@206 | r4 !f b=3/4~ b3/8 r8 r4 | - | r8 !p a#3/16t b3/16t c#4/16t d4/4. f4/8 g#3/8 a=3/8 | bb3/4~ bb3/8 r8 r2 | - | r8 f#3/16t g3/16t a3/16t bb3/4. db4/8 e3/8 f=3/8 | f#3/2~ f3/8 f3/4 a3/32 g#3/32 f3/32 e=3/32 | !f d3/4~ d3/8 r8 r2")
U('ob1,ob2,ob3','@209 | r4 !f d5/4:^ e5/4:^ f5/4:^ | !fp f5/1~ | f5/1~ | f5/4 eb5/4:^ f5/4:^ f#5/4:^')
U('cl1,cl2,cl3','@209 | r4 !f e5/4:^ f#5/4:^ g5/4:^ | !fp g5/1~ | g5/1~ | g5/4 f=5/4:^ g5/4:^ g#5/4:^ | !f g#5/4~ g5/8 r8 r2')
U('hn1 in F,hn2 in F,hn3 in F,hn4 in F','@209 | r4 !f a4/4:^ b4/4:^ c5/4:^ | !fp c5/1~ | c5/1~ | c5/4 bb4/4:^ c5/4:^ c#5/4:^')
sc=[l+str(k) for k in range(2,8) for l in 'cdefgab']
def run(a,n):
    i=sc.index(a); return ' '.join(x+('/32' if j<6 else '/32t') for j,x in enumerate(sc[i:i+n]))
A(f"""hp@213 | !f <a4,f4,d4,a3,d3,d2>/8 r8 <a3,a2>/8 r8 {run('d3',21)} | !p <d6,d5>/8 r8 r4 r2
hp.b@213 | r2 {run('d2',21)}
hp@219 | !p g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 | g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 g5/16 g6/16 | g5/8 r8 r4 r2
hp.b@219 | !p <e5,g4,c=4>/8 r8 r4 r2
hp@224 | !p <d6,f=5,a4,d4,a3,f=3,d3>/8 r8 r4 r2""")
A("""timp@213 | !f d3/2.:tr !p d3/8 r8
tb12@213 | !p <f4,d4>/1 | <d4,b3>/2.. <b3,g3>/8 | <b3,g3>/1
tp2 in D@213 | !p g4/1 | a4/2.. c5/8 | c5/1 | - | !p f4/1 | a4/2.. bb4/8 | bb4/1
tp3 in D@213 | !p c4/1 | e4/2.. f4/8 | f4/1 | - | !p a4/1 | f4/2.. d4/8 | d4/1
tp1 in D@217 | !p c5/1 | d5/2.. f5/8 | f5/1
tb1@218 | !p e4/2.. c=4/8 | c=4/1
fl1@217 | !p d5/1 | e5/2.. g5/8 | g5/1 | - | !p g5/1 | a5/2.. c=6/8 | c=6/1 | d6/1~ | d6/4 e6/4 f=6/4 g6/4 | !ff g6/1~ | g6/8 r8 r4 r2
fl2@217 | !p b4/1 | b4/2.. e5/8 | e5/1
fl3@217 | !p g4/1 | g4/2.. c=5/8 | c=5/1
cl1@218 | f#4/2.. a4/8 | a4/1 | - | !p f#5/1 | d=5/2.. b5/8 | b5/1
eh@217 | !p d5/1 | b4/2.. g=4/8 | g=4/1 | - | - | !p b4/2.. e5/8 | e5/1 | e5/1~ | e5/4 d5/4 c=5/4 d5/4 | !ff d5/1~ | d5/2.~ d5/8 r8
ob1@221 | !p c=5/1 | e5/2.. f=5/8 | f=5/1 | a5/1~ | a5/4 g5/4 f=5/4 g5/4 | !ff g5/1~ | g5/2~ g5/8 r8 r4
ob2@224 | f=5/1~ | f5/4 g5/4 a5/4 b5/4 | !ff c=6/1~ | c6/8 r8 r4 r2
ob3@224 | d5/1~ | d5/4 e5/4 f=5/4 g5/4 | !ff e5/1~ | e5/2~ e5/8 r8 r4
cl2@221 | !p a4/1 | b4/2.. d=5/8 | d=5/1 | e5/1~ | e5/4 f#5/4 g=5/4 a5/4
hn1 in F@224 | c5/1~ | c5/4 d5/4 e5/4 f#5/4 | !ff g5/1~ | g5/2~ g5/8 r8 r4
hn2 in F@224 | e4/1~ | e4/4 d4/4 c4/4 d4/4 | !ff b4/1~ | b4/2.~ b4/8 r8
hn34 in F@221 | !p <b4,g4>/1 | <g4,e4>/2.. <c5,c4>/8 | <c5,c4>/1
hn3 in F@224 | a4/1~ | a4/4 b4/4 c5/4 d5/4 | !ff d5/1~ | d5/2.~ d5/8 r8
hn4 in F@224 | a3/1~ | a3/1 | !ff e4/1~ | e4/2.~ e4/8 r8
bn1@222 | !p a3/2.. c=4/8
bn12@223 | <c=4,a3>/1 | <a3~,f=3~>/1 | <a3,f3>/4 <g3,e3>/4 <f=3,d3>/4 <d4,b3>/4 | !ff <e4~,c=4~>/1 | <e4~,c4~>/2. <e4,c4>/8 r8
bn3@223 | f=3/1 | d3/1~ | d3/2.. g3/8 | !ff e3/1~ | e3/2.~ e3/8 r8
thunder@224 | !p c3/1:tr | c3/1:tr | !f c3/1:tr | c3/1:tr
fl23@226 | !ff <e6~,c=6~>/1 | <e6,c6>/8 r8 r4 r2
cl1@226 | !ff d=5/1~ | d5/2.~ d5/8 r8
cl23@226 | !ff <a5~,f5~>/1 | <a5~,f5~>/2. <a5,f5>/8 r8
tp12 in D@226 | !ff <d5~,d4~>/1 | <d5~,d4~>/2 <d5,d4>/8 r8 r4
tp3 in D@226 | !ff bb3/1~ | bb3/2.~ bb3/8 r8
tb1@226 | !ff c=4/1~ | c4/2.~ c4/8 r8 | - | - | r4 !ff ab4/4 g4/4 f4/4 | a=4/4 !ff ab4/4 g4/4 f4/4 | a=4/4 !ff f=4/4 e4/4 d#4/4 | f#4/4 !ff f=4/4 e4/4 d#4/4 | f#4/4 d=4/4 c#4/4 c=4/4 | eb4/4 r4 r2 | r4 bb3/4 a=3/4 g#3/4 | c=4/4 r4 r2
tb2@226 | !ff a3/1~ | a3/2.~ a3/8 r8 | - | - | r4 !ff ab3/4 g3/4 f3/4 | a=3/4 !ff ab3/4 g3/4 f3/4 | a=3/4 !ff f=3/4 e3/4 d#3/4 | f#3/4 !ff f=3/4 e3/4 d#3/4 | f#3/4 r4 r2 | r4 c=4/4 b3/4 a#3/4 | d4/4 r4 r2 | r4 ab3/4 g=3/4 f#3/4 | f=3/1~ | f3/2 d3/4~ d3/8 r8
tb3@226 | !ff e3/1~ | e3/2.~ e3/8 r8 | f2/2 f=2/2 | e2/2 eb2/2 | d2/1~ | d2/1~ | d2/4 r4 r2 | - | r4 !f d3/4 c#3/4 c=3/4 | eb3/4 c=3/4 b2/4 a#2/4 | d3/4 bb2/4 a=2/4 g#2/4 | c=3/4 ab2/4 g=2/4 f#2/4 | f=2/1~ | f2/4 r4 r2
cbtuba@226 | !ff f2/1~ | f2/1~ | f2/2 f=2/2 | e2/2 eb2/2 | d2/1~ | d2/1~ | d2/1~ | d2/1~ | d2/1~ | d2/1~ | d2/1~ | d2/1 | f=2/1~ | f2/2 d2/2 | !p b1/4~ b1/8 r8 r2
cbn@226 | !ff f1/1~ | f1/1~ | f1/2 f=1/2 | e1/2 eb1/2 | d1/1~ | d1/1~ | d1/1~ | d1/1~ | d1/1~ | d1/1~ | d1/4 r4 r2 | - | f=2/1~ | f2/2 d2/2 | !p b1/1~ | b1/1~ | b1/4 r4 r2
timp@226 | !ff f#2/1:tr | f#2/1:tr
timp@230 | !f d3/1:tr | d3/1:tr | d3/1:tr | d3/1:tr | d3/1:tr | d3/1:tr | d3/1:tr | d3/1:tr | !f b2/4 r4 b2/4 r8 b2/16t b2/16t b2/16t | b2/4 r4 r4 b2/4 | !p b2/1:tr | b2/1:tr | b2/1:tr | !p b2/1:tr | b2/1:tr | b2/1:tr
""")
U('vc,cb','@225 | r2 r4 !ff d3/16q c=3/16q b2/16q a2/16q g2/16q')
W='r4 !ff ab4/4 g4/4 f4/4 | a=4/4 !ff ab4/4 g4/4 f4/4 | a=4/4 !ff f=4/4 e4/4 d#4/4 | f#4/4 !ff f=4/4 e4/4 d#4/4 | f#4/4 d=4/4 c#4/4 c=4/4 | eb4/4'
U('ob1,ob2,ob3',f'@230 | {W} r4 r2')
C='r4 !ff bb4/4 a4/4 g4/4 | b=4/4 !ff bb4/4 a4/4 g4/4 | b=4/4 !ff g=4/4 f#4/4 e#4/4 | g#4/4 !ff g=4/4 f#4/4 e#4/4 | g#4/4 e=4/4 d#4/4 d=4/4 | f=4/4 d=4/4 c#4/4 c=4/4 | e4/4 c=4/4 b3/4 a#3/4 | d=4/4 bb3/4 a=3/4 g3/4 | g=3/1~ | g3/2 e3/4~ e3/8 r8'
U('cl1,cl2,cl3',f'@230 | {C}'); U('bcl',f'@230 | {octv(C,-1)}')
B=octv(W,-1)+' c=3/4 b2/4 a#2/4 | d3/4 bb2/4 a=2/4 g#2/4 | c=3/4 ab2/4 g=2/4 f#2/4 | f=2/1~ | f2/2 '
P=' | !p b2/1~ | b2/1~ | b2/1~ | b2/4 r4 r2'
U('bn1,bn2',f'@230 | {B}d3/2{P}'); U('bn3',f'@230 | {B}d2/2{octv(P,-1)}')
q=lambda s: re.sub(r'(?<!r)(/[124])(?= |$)',r'\1:trem',s)
V=W+' c=4/4 b3/4 a#3/4 | d4/4 bb3/4 a=3/4 g#3/4 | '
A('vn1@230 | '+q(V)+'c=4/8 r8 r4 r2'); A('vn2@230 | '+q(V+'c=4/4 ab3/4 g=3/4')+' r4')
f8='f3/8 a3/8 b#2/8 c3/8 d3/8 r8 r4'
A('va@228 | !ff '+'f3/8:trem a3/8:trem b#2/8:trem c3/8:trem d3/8 r8 r4 | - | '+q(octv(W,-1)+' c=4/4 b3/4 a#3/4 | d4/4 bb3/4 a=3/4 g#3/4 | c=4/4 ab3/4 g=3/4 f#3/4 | e#3/1 | e#3/2 !p d3/2'))
lo='f3/8 a3/8 b#2/8 c3/8 d3/8 f=3/8 g#2/8 a2/8 | bb2/8 db3/8 e=2/8 f=2/8 f#2/8 a2/8 b#1/8 c2/8'
hi='f3/8 a3/8 b#3/8 c4/8 d4/8 f=4/8 g#3/8 a3/8 | bb3/8 db4/8 e=3/8 f=3/8 f#3/8 a3/8 b#2/8 c3/8'
A('vc@226 | !ff f#2/1:trem | f2/8 r8 r4 r2 | !ff '+trem(lo)+' | !ff d2/1~ | d2/1~ | d2/8 r8 '+q('!ff f=3/4 e3/4 d#3/4 | f#3/4 !ff f=3/4 e3/4 d#3/4 | f#3/4 d=3/4 c#3/4 c=3/4 | eb3/4 c=3/4 b2/4 a#2/4 | d3/4 bb2/4 a=2/4 g#2/4 | c=3/4 ab2/4 g=2/4 <f#3,f#2>/4 | <e#3,e#2>/1 | <e#3,e#2>/2 d3/2')+' | !p b2/4 r4 r2')
A('cb@226 | !ff f#2/1:trem | f2/8 r8 r4 r2 | !ff '+trem(hi)+' | !ff d3/1~ | d3/1~ | d3/1~ | d3/1~ | d3/8 r8 r4 r2 | '+q('r4 c=4/4 b3/4 a#3/4 | d4/4 bb3/4 a=3/4 g#3/4 | c=4/4 ab3/4 g=3/4 f#3/4 | e#3/1 | e#3/2 d3/2')+' | b2/4 r4 r2')
A("""hn1 in E@242 | r2 !p db5/2 | c5/2 b=4/2 | d=5/1~ | d5/4 r4 r2
hn2 in E@242 | r2 !p b=3/2 | c4/2 c#4/4. d4/8 | b3/1~ | b3/4 r4 r2
hn3 in E@242 | r2 !p f4/2~ | f4/1~ | f4/1~ | f4/4 r4 r2
hn4 in E@242 | r2 !p g3/2~ | g3/1~ | g3/1~ | g3/4 r4 r2
ob1@246 | r2 !pp bb4/2 | a4/2 g#4/2 | b=4/1~ | b4/2.~ b4/8 r8
cl2@246 | r2 !pp g=4/2~ | g4/1~ | g4/1~ | g4/2.~ g4/8 r8
bn1@246 | r2 !pp g#3/2 | a3/2 a#3/4. b3/8 | g#3/1~ | g3/2.~ g3/8 r8
bcl@248 | !pp e3/1~ | e3/2.~ e3/8 r8""")
U('vc,cb','@246 | !pp d=3/1~ | d3/1~ | d3/4 r4 r2')
U('vn1,vn2','@249 | r2 e#4/16t f#4/16t g#4/16t a4/16t a#4/16t b4/16t c#5/16t d5/16t e5/16t e#5/32 f5/32 g#5/32 a#5/32 | !ff b5/8 r8 r4 r2')
t='!ff b5/1~ | b5/2 a#5/2~ | a5/2 a=5/2 | g#5/2 g=5/2~ | '
U('fl1,ob1',f'@250 | {t}g5/1~ | !sf g5/2 f5/4. e5/8 | !p c6/4 b5/2.~ | b5/4 r4 r2')
U('fl2',f'@250 | {t}g5/1~ | !sf g5/4~ g5/8 r8 r2'); U('ob2',f'@250 | {t}g5/1~ | g5/8 r8 r4 r2')
U('fl2,fl3','@257 | r4 !p b5/2.')
c='!ff c#6/1~ | c6/2 c=6/2~ | c6/2 b5/2 | bb5/2 a5/2~ | a5/1~ | '
U('cl1',f'@250 | {c}a5/8 r8 r4 r2 | - | r4 !p g5/2.'); U('cl2',f'@250 | {c}!sf a5/2 g5/8 r8 r4')
A("""fl3@250 | !ff g=5/1~ | g5/2 f#5/2 | e#5/2~ e5/8 r8 r4
ob3@250 | !ff g=5/1~ | g5/2 f#5/2 | e#5/2 d5/2~ | d5/1
cl3@250 | !ff a=5/1~ | a5/2 g5/2 | g=5/2 c5/2~ | c5/1~ | c5/4 r4 r2
eh@250 | !ff f5/1~ | f5/2 f=5/2~ | f5/2 f#5/2 | a5/2 f5/2~ | f5/1~ | f5/2. e#5/4 | - | r4 !p c5/2. | r4 a4/2.
hn1 in F@250 | !ff f#5/1~ | f5/2 f=5/2~ | f5/2 f#5/2~ | f5/1~ | f5/4~ f5/8 r8 r2
hn2 in F@250 | !ff d5/1~ | d5/2 db5/2 | c5/2.~ c5/8 r8
hn3 in F@250 | !ff b4/1~ | b4/2 bb4/2 | a4/2 a4/2~ | a4/1 | b4/1~ | !sf b4/1
hn4 in F@250 | !ff g#4/1~ | g4/2 g=4/2 | f#4/2 f4/2~ | f4/1 | g#4/1~ | !sf g4/1
bn12@250 | !ff <e4~,c4~>/1 | <e4,c4>/2 <d#4,b#3>/2 | <d=4,b=3>/2 <d4~,b3~>/2 | <d4,b3>/1 | <e4~,c4~>/1 | !sf <e4,c4>/1 | !p <d4~,b3~>/1 | <d4,b3>/4 r4 r2 | r4 !p <b3,f3>/2.
bn3@250 | !ff e3/1~ | e3/2 f3/2 | g#3/2 b3/2~ | b3/4 r4 r2 | f3/1~ | !sf f3/1 | !p b3/1~ | b3/4 r4 r2 | r4 !p d3/2.
tp1 in E@252 | r2 !f c#4/2 | d4/2 eb4/4. e=4/8 | g4/1~ | g4/2. f#4/4
tp2 in E@250 | !ff g4/1~ | g4/2 f#4/2~ | f4/2 f=4/8 r8 r4
tp3 in E@250 | !ff eb4/1~ | e4/2 d4/2 | c#4/2~ c4/8 r8 r4
tb12@250 | !ff <e4~,c4~>/1 | <e4,c4>/2 <d#4,b#3>/2 | <d=4~,b=3~>/1 | <d4,b3>/1 | <e4~,c4~>/1 | !sf <e4,c4>/4 r4 r2 | !p <d4~,b3~>/1 | <d4,b3>/4 r4 r2 | - | r4 !f <f3,d3>/4 r2
tb3@250 | !ff e3/1~ | e3/2 f3/2 | g#3/4~ g3/8 r8 r2 | - | f3/1~ | !sf f3/2.~ f3/8 r8 | !p f3/1~ | f3/4 r4 r2 | - | r4 !f b2/4 r2
cbtuba@250 | !ff f2/1~ | f2/1~ | f2/1~ | f2/1~ | f2/1~ | f2/8 r8 r4 r2 | !p b2/1~ | b2/4 r4 r2 | - | r4 !ff b1/4 r2
cbn@250 | !ff f1/1~ | f1/1~ | f1/1~ | f1/1~ | f1/4 r4 r2 | - | - | - | - | r4 !ff b1/4 r2
timp@250 | !ff f#2/1:tr | f#2/1:tr | f#2/1:tr | f#2/1:tr | f#2/1:tr | f#2/1:tr | !p b2/1:tr | b2/1:tr | !p b2/1:tr | b2/2:tr !f b2/2:tr
va@250 | !ff <TOP,e=4,g=3>/8 r8 r4 r2 | - | r2 !ff e#4/2 | f4/2 g4/4. g#4/8 | b4/1~ | b4/2. a#4/4 | !p b4/2~ b4/8 r8 r4 | - | - | r4 !ff <b3,d3>/4 r2
vc@250 | !ff f2/8 r8 r4 r2 | - | r2 !ff e#4/2 | f4/2 g4/4. g#4/8 | b4/1~ | b4/2. a#4/4 | !p b4/1 | b3/2~ b3/8 r8 r4 | - | r4 !ff b2/4 r2
cb@250 | !ff <f3,f2>/1:trem | <f3,f2>/1:trem | <f3,f2>/1:trem | <f3,f2>/1:trem | <f3,f2>/8 r8 r4 r2 | - | !p <b3,b2>/4 r4 r2 | - | - | r4 !ff b2/4 r2
vn1@256 | !p <f5,b4,d4>/4 r4 r2 | - | - | r4 !ff b3/4 r2
vn2@256 | !p <d5,f4,b3>/4 r4 r2 | - | - | r4 !ff b3/4 r2""")
for p in ('tp2','tp3'): A(p+' in E@259 | r4 !f g3/4 r2')
open('notes6.src','w').write('\n'.join(o).replace('TOP','c5')+'\n')
A("""ob23@256 | !p <f5~,d5~>/1 | <f5,d5>/4 !p <d5,b4>/2.
cl23@256 | !p <e5~,c5~>/1 | <e5,c5>/4 r4 r2 | r4 !p <c5,g4>/2.
hn12 in F@256 | !p <c#5~,a4~>/1 | <c5,a4>/4 r4 r2
hn34 in F@257 | r4 !p <a4,f#4>/2.""")
open('notes6.src','w').write('\n'.join(o).replace('TOP','c5')+'\n')
