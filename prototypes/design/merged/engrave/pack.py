"""Verovio's drawing, taken apart line by line for the viewer: python3 pack.py DIR ../score-data.js > ../engraving.json
Units: 40 to a staff space. x runs on through the whole prelude; y is measured down from each staff's top line."""
import json, re, sys
from lxml import etree as E
D, SC = sys.argv[1], json.loads(open(sys.argv[2]).read().split('=', 1)[1])
P = E.XMLParser(huge_tree=True); svg = E.parse(D + '/full.svg', P).getroot(); mei = E.parse(D + '/full.mei', P).getroot(); tm = json.load(open(D + '/time.json'))
S = '{http://www.w3.org/2000/svg}'; M = '{http://www.music-encoding.org/ns/mei}'; ID = '{http://www.w3.org/XML/1998/namespace}id'; Q = 40 / 180
cls = lambda e: (e.get('class') or '').split(' ')[0]
def r(v): return round(v * Q)
nums = lambda s: [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', s)]
# which staff each engraved thing belongs to
staff = {}
for st in mei.iter(M + 'staff'):
    for e in st.iter():
        if e.get(ID): staff[e.get(ID)] = int(st.get('n')) - 1
for e in mei.iter():
    if e.get(ID) and e.get(ID) not in staff:
        if e.get('startid'): staff[e.get(ID)] = staff[e.get('startid')[1:]]
        elif e.tag == M + 'arpeg' and e.get('plist'): staff[e.get(ID)] = staff[e.get('plist').split()[0][1:]]
        elif (e.get('staff') or '').isdigit(): staff[e.get(ID)] = int(e.get('staff')) - 1
at = {i: ev['qstamp'] for ev in tm for i in ev.get('on', [])}
N = len(SC['lines']); G = {}; glyphs = []; paths = {p.get('id').split('-')[0]: p.get('d') for p in svg.iter(S + 'path') if p.get('id')}
def gl(u):
    k = u.get('href').lstrip('#').split('-')[0]
    if k not in G: G[k] = len(glyphs); glyphs.append([k, paths[k]])
    return G[k]
L = [dict(h={}, g=[], l=[], b=[], s=[], p=[], d=[], t=[]) for _ in range(N)]; top = [None] * N; heads = []; bars = []; rest = {}
tempo = {t[1] for t in SC['tempo'] if t[1]}
STEP = 'cdefgab'; pitch = {n.get(ID): int(n.get('oct')) * 7 + STEP.index(n.get('pname')) for n in mei.iter(M + 'note')}
high = {n.get(ID): int(n.get('oct.ges')) * 7 + STEP.index(n.get('pname')) for n in mei.iter(M + 'note') if n.get('oct.ges')}  # under an 8va line: as it sounds
rolled = {k.get(ID) for a in mei.iter(M + 'arpeg') for p in (a.get('plist') or a.get('startid') or '').split() for e in mei.iter(M + 'chord', M + 'note') if e.get(ID) == p[1:] for k in e.iter(M + 'note')}
ms = [g for g in svg.iter(S + 'g') if cls(g) == 'measure']
for g in ms[0]:
    if cls(g) == 'staff': top[staff[g.get('id')]] = min(nums(p.get('d'))[1] for p in g.findall(S + 'path'))
bars.append(r(min(nums(p.get('d'))[0] for g in ms[0] if cls(g) == 'staff' for p in g.findall(S + 'path'))))
cross = {n.get(ID): int(n.get('staff')) - 1 for n in mei.iter(M + 'note', M + 'chord') if n.get('staff')}  # beamed with one staff, printed on another
def draw(e, i, note=None, kind=''):
    i = cross.get(e.get('id'), i)
    c = cls(e); o = L[i]; y0 = top[i]
    if c == 'verse': return  # sung words: the viewer draws those itself
    if c in ('clef', 'keySig', 'meterSig') : kind = c
    if c == 'note': note = e.get('id')
    if c == 'arpeg':  # the wavy line of a rolled chord: Verovio lays it flat and turns it, we draw it upright
        a = [nums(u.get('transform'))[:2] for u in e.iter(S + 'use')]; x, y = a[0]; end = y - (a[-1][0] - x) - 142; n = max(2, round((y - end) / 71)); o['p'].append([r(v) for k in range(n + 1) for v in (x + (-32 if k % 2 else 32) - 40, y + (end - y) * k / n - y0)]); return
    if e.tag == S + 'use':
        x, y = nums(e.get('transform'))[:2]; v = [gl(e), r(x), r(y - y0)]
        if cls(e.getparent()) == 'notehead': heads.append((i, note, v))
        else: o['g'].append(v)
        if cls(e.getparent()) in ('rest', 'mRest'): rest[e.getparent().get('id')] = v[1]
    elif e.tag == S + 'path':
        n = nums(e.get('d'))
        if 'C' in e.get('d'): o['s'].append([r(v - (y0 if k % 2 else 0)) for k, v in enumerate(n)])
        else: o['l'].append([r(n[0]), r(n[1] - y0), r(n[2]), r(n[3] - y0)])
    elif e.tag == S + 'polygon': o['b'].append([r(v - (y0 if k % 2 else 0)) for k, v in enumerate(nums(e.get('points')))])
    elif e.tag == S + 'polyline': o['p'].append([r(v - (y0 if k % 2 else 0)) for k, v in enumerate(nums(e.get('points')))])
    elif e.tag == S + 'ellipse': o['d'].append([r(float(e.get('cx'))), r(float(e.get('cy')) - y0)])
    elif e.tag == S + 'text':
        s = ' '.join(''.join(e.itertext()).split())
        if s and s not in tempo and not re.match(r'(stacc|accent|tenuto|wedge|slur)-?[\d /.]*$', s): o['t'].append([r(float(e.get('x'))), r(float(e.get('y')) - y0), s])
    for k in e:
        if isinstance(k.tag, str): draw(k, i, note, kind)
for m in ms:
    for g in m:
        c = cls(g)
        if c == 'barLine': bars.append(r(max(nums(p.get('d'))[0] for p in g.findall(S + 'path')))); continue
        if c == 'tempo' or not c: continue
        i = staff.get(g.get('id'))
        if i is None: print('no staff for', c, file=sys.stderr); continue
        if c == 'staff':
            for k in g:
                if k.tag == S + 'g': draw(k, i)
        else: draw(g, i)
# match every notehead to our own note, by line, beat and written step
start = [b[4] for b in SC['bars']]; miss = 0; X = {}
for i, l in enumerate(SC['lines']):
    pool = {}
    for j, n in enumerate(l['n']): pool.setdefault((round((start[n[0] - 1] + n[1]) * 48), n[4]), []).append(j)
    h = [None] * len(l['n']); left = []
    for k, nid, v in heads:
        if k != i: continue
        t = round(at.get(nid, -9) * 48); near = lambda st, ds: next((pool[t + d, st] for d in ds if pool.get((t + d, st))), None)
        js = nid in high and near(high[nid], (0, 1, -1, 2, -2)) or near(pitch[nid], (0, 1, -1, 2, -2))
        if not js and nid in rolled: js = near(pitch[nid], range(0, -18, -1))  # Verovio staggers the notes of a rolled chord
        if not js:  # a tremolo between two notes: the second is printed halfway along
            js = next((a for (q, st), a in pool.items() if a and st == pitch[nid] and l['n'][a[0]][7] & 8 and q <= t < q + l['n'][a[0]][2] * 48), None)
            if js: h[js.pop(0)] = v; continue
        if not js: left.append((nid, v)); continue
        j = js.pop(0); h[j] = v; q = start[l['n'][j][0] - 1] + l['n'][j][1]; X[round(q, 3)] = min(X.get(round(q, 3), 1e9), v[1])
    # what is left over: same bar, same written step, in order (Verovio's clock slips inside a bar with nested tuplets)
    free = {}
    for j, n in enumerate(l['n']):
        if h[j] is None: free.setdefault((n[0], n[4]), []).append(j)
    for nid, v in sorted(left, key=lambda w: w[1][1]):
        js = free.get((sum(b <= v[1] + 12 for b in bars[1:]) + 1, high.get(nid, pitch[nid])))
        if js: h[js.pop(0)] = v
        else: miss += 1; L[i]['g'].append(v)
    L[i]['h'] = h; miss += sum(v is None for v in h)
    for k in 'glbspdt': L[i][k].sort(key=lambda v: v[1] if k == 'g' else v[0])
print('unmatched notes', miss, 'bars', len(bars), 'glyphs', len(glyphs), file=sys.stderr)
xs = []; last = -1
for t, x in sorted(X.items()):
    if x > last: xs.append([t, x]); last = x
json.dump(dict(glyphs=glyphs, bars=bars, tops=[r(t - top[0]) for t in top], at=xs, lines=L), sys.stdout, separators=(',', ':'), ensure_ascii=False)
