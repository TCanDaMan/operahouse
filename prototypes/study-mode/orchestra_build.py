"""Join typed pieces into one orchestra file: python3 orchestra_build.py <stretch> <work folder>
The work folder holds
  sections.txt   one line per section: first bar, last bar, quarter notes in a bar (4.5 = 9/8), key (sharps +, flats -), e.g. "238 241 4 2"
  head.txt       the comment lines for the top of the file (source, pages, doubtful spots as "# ? bar N ...")
  notes*.txt     one line per player and run of bars: "cl1 in A@165 | !pp a5/2 bb5/4 | - | ..."; "-" is a whole bar's rest
  marks*.txt     the lines for <stretch>-marks.txt
A run may cross any number of sections; it is cut here. Writes score/orchestra/<stretch>.txt and <stretch>-marks.txt.
Keep the work folder: the output is overwritten each time, so correct the pieces, not the output."""
import re, glob, sys, os
name, W = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/score/orchestra/{name}.txt'
rd = lambda f: open(f'{W}/{f}').read()
num = lambda x: float(x) if '.' in x else int(x)
SEC = [tuple(map(num, l.split())) for l in rd('sections.txt').split('\n') if l.strip()]
REST = {1:'r4', 4.5:'r4. r4. r4.', 9:'r2. r2. r2.', 2:'r2', 3:'r2.', 4:'r1', 6:'r1.',}
ORD = 'fl ob eh cl bcl hn bn cbn tp tb tu timp bell hp stp stb drum thunder vn va vc cb'.split()
out = {s: [] for s in SEC}; seen = {}
for f in sorted(glob.glob(f'{W}/notes*.txt')):
    for n, l in enumerate(open(f), 1):
        l = l.split('#!')[0].strip()
        if not l or l[0] == '#': continue
        h, *b = l.split('|'); m = re.match(r'(.+?)@(\d+)$', h.strip())
        if not m: sys.exit(f'{f}:{n}: no "player@bar" at the start')
        st = int(m[2]); b = [x.strip() for x in b]; p = m[1].split(' ')[0]
        if st < SEC[0][0] or st+len(b)-1 > SEC[-1][1]: sys.exit(f'{f}:{n}: bars {st}-{st+len(b)-1} run outside the sections')
        for i, x in enumerate(b, st):
            if x != '-' and seen.setdefault((p, i), f'{f}:{n}') != f'{f}:{n}': print(f'{p} bar {i} typed twice: {seen[p, i]} and {f}:{n}')
        for s in SEC:
            i0, i1 = max(st, s[0]), min(st+len(b)-1, s[1])
            if i0 > i1: continue
            R = 'r2.' if '[3/4]' in m[1] else 'r1' if '[4/4]' in m[1] else 'r1.' if '[6/4]' in m[1] else REST[s[2]]
            bb = [R if x == '-' else x for x in b[i0-st:i1-st+1]]
            if not all(x == R for x in bb): out[s].append(f'{m[1]}@{i0} | ' + ' | '.join(bb))
def key(l):
    h = l.split('@')[0]; f = re.match('[a-z]+', h)[0]; f = f if f in ORD else f[:2]
    return ORD.index(f), h, int(re.search(r'@(\d+)', l)[1])
t = [rd('head.txt').rstrip()]
for s in SEC:
    if out[s]: t.append(f'@bars {s[0]}-{s[1]} {"9/8" if s[2] == 4.5 else f"{s[2]}/4"} key={s[3]}'); t += sorted(out[s], key=key)
open(OUT, 'w').write('\n'.join(t)+'\n')
open(OUT.replace('.txt', '-marks.txt'), 'w').write('\n'.join(open(f).read().rstrip() for f in sorted(glob.glob(f'{W}/marks*.txt')))+'\n')
