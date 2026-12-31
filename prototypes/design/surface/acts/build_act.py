"""One whole act for the surface: python3 build_act.py ACT STUDY_DIR ENGRAVED_DIR OUT_DIR
ACT         act1, act2 or act3: what belongs to it is in ACT.json
STUDY_DIR   prototypes/study-mode of the singers' branch, after build_stretch.py has run for each stretch (data/ and musicxml/)
ENGRAVED_DIR  one folder per stretch with Verovio's drawing (../../merged/engrave/engrave.cjs)
Writes OUT_DIR/ACT.js (bars, names, a coarse picture of every scene) and OUT_DIR/ACT-N.json, the notes and engraving in pieces of about 40 bars.
A stretch without data yet becomes a short gap with its name. Bars are numbered through the act up to the first gap, and from 1 in every scene after it."""
import bisect, json, os, pathlib, re, subprocess, sys
from lxml import etree as E
here = pathlib.Path(__file__).resolve().parent; merged = here.parents[1] / 'merged'; ID = sys.argv[1]; ST, EN, OUT = map(pathlib.Path, sys.argv[2:5]); OUT.mkdir(parents=True, exist_ok=True)
C = json.load(open(here / f'{ID}.json')); r = lambda x, n=3: (lambda v: int(v) if v == int(v) else v)(round(float(x), n)); LONG = 40; GAP = 4
dia = lambda s, o: int(o) * 7 + 'CDEFGAB'.index(s); SEMI = dict(zip('CDEFGAB', (0, 2, 4, 5, 7, 9, 11)))
src = (merged / 'build_grail.py').read_text(); VOW = eval('{' + src.split('VOW = {', 1)[1].split('}\n', 1)[0] + '}'); VOW.update(json.load(open(ST / 'score/voices/vowels.json')))
def vowel(s, first, last):
    """The vowel a syllable is sung on. Hand-made list first, then German spelling."""
    if s in VOW: return VOW[s]
    w = re.sub(r"[^a-zäöüß]", '', s.lower()); m = re.search(r'[aeiouyäöü]+', w)
    if not m: return '@'
    v, rest = m[0], w[m.end():]
    if v[:2] in ('ei', 'ai', 'ey', 'ay'): return 'aI'
    if v[:2] in ('eu', 'äu'): return 'OI'
    if v[:2] == 'au': return 'aU'
    if v[:2] == 'ie': return 'i'
    long = not rest or rest[0] == 'h' or len(rest) == 1 and rest not in ('n', 's', 'm', 't') or len(v) > 1
    if v[0] == 'e': return '@' if not first and rest in ('', 'n', 'r', 'l', 's', 'm', 't', 'st', 'nd', 'rn', 'ln', 'ns', 'rt') or w in ('ge', 'be') else 'e' if long else 'E'
    return {'a': 'a', 'ä': 'E', 'ö': 'e', 'ü': 'y', 'y': 'y'}.get(v[0]) or {'i': 'Ii', 'o': 'Oo', 'u': 'Uu'}[v[0]][long]
# ---------- the three kinds of source, all turned into: bars, lines (as in ../../merged/score-data.js), engraving, text, stage directions, tempo words
def finished(js, eng, last=None):
    d = json.loads((merged / js).read_text().split('=', 1)[1].rstrip().rstrip(';')); e = json.load(open(merged / eng))
    for l in d['lines']:
        if any(v[1] for v in l.get('tr', [])) or l.get('shift') is None: l['hands'] = [[l['n'][i][0], k, l.get('shift', 0)] for i, k in l['tr']]  # which crook or instrument, by bar
    return d, e
def stretch(name):
    d = json.load(open(ST / f'data/parsifal-{name}.json')); tidy = lambda w: re.sub(r'(?<=[^\s_])_+(?=\s|$)', '', w)  # a typing sign for a held syllable, not a word
    for l in d['lines']:
        for n in l['notes']:
            if 'syllable' in n: n['syllable'] = tidy(n['syllable'])
    for q in d['text']['statements']: q['german'] = tidy(q['german']); q['words'] = [[tidy(w[0]), *w[1:]] for w in q['words']]
    for q in d['stage']: q['english'] = re.sub(r'\s*(\[[^\]]*\bpage \d[^\]]*\]|\([^()]*\bpage \d+\.?\))', '', q['english'])  # notes to ourselves about the print
    NEW = lambda i: C['same'].get(i, i); X = E.parse(str(ST / f'musicxml/parsifal-{name}.musicxml')).getroot()
    B = []; S = 0
    for b in d['bars']: B.append([*b['time'], b['keyFifths'], b['quarterBpm'], S]); S += b['time'][0] * 4 / b['time'][1]
    div = int(X.find('.//divisions').text); known = {l['id']: l for l in d['lines']}; voices = [l for l in d['lines'] if l['kind'] == 'voice']; ids = [l['id'] for l in voices] + (['bells'] if 'bells' in known else []) + ['piano']; parts = X.findall('part'); assert len(parts) == len(ids)
    out = []
    for id_, part in zip(ids, parts):
        two = id_ == 'piano'; staves = {1: [], 2: []} if two else {1: []}; clef = {k: [] for k in staves}; open_ = {}
        have = {}
        for n in known[id_]['notes']: have.setdefault((n['bar'], n['midi']), []).append(n)
        for m in part.findall('measure'):
            b = int(m.get('number')); t = at = 0
            for e in m:
                if e.tag == 'attributes':
                    for c in e.findall('clef'):
                        k = {'G': 'treble', 'F': 'bass'}[c.findtext('sign')] + ('8' if c.findtext('clef-octave-change') == '-1' else ''); s = int(c.get('number', 1)); bb, q = (b, t / div) if t / div < B[b - 1][0] * 4 / B[b - 1][1] - .01 else (b + 1, 0)
                        if not clef[s] or clef[s][-1][2] != k: clef[s].append([bb, r(q), k])
                elif e.tag == 'backup': t -= int(e.findtext('duration'))
                elif e.tag == 'forward': t += int(e.findtext('duration'))
                elif e.tag == 'note' and e.find('grace') is None:
                    if e.find('chord') is None: at = t; t += int(e.findtext('duration'))
                    p = e.find('pitch')
                    if p is None: continue
                    s = int(e.findtext('staff') or 1); q = at / div; L = int(e.findtext('duration')) / div; st, o, al = p.findtext('step'), int(p.findtext('octave')), int(p.findtext('alter') or 0); mi = 12 * (o + 1) + SEMI[st] + al
                    tr = e.find('.//tremolo'); fl = 0
                    if tr is not None:
                        fl = 8 | (2048 if tr.get('type') == 'single' else 1024 if tr.get('type') == 'stop' else 0)
                        if tr.get('type') != 'single': q -= L if tr.get('type') == 'stop' else 0; L *= 2
                    near = min(have.get((b, mi), []), key=lambda n: abs(n['beat'] - q), default=None)
                    if near is not None and abs(near['beat'] - q) > (L + .01 if fl else .02): near = None
                    tied = any(x.get('type') == 'stop' for x in e.findall('tie'))
                    staves[s].append(dict(bar=b, q=q, len=L, mi=mi, dia=dia(st, o), fl=fl, tied=tied, d=near))
        for s, ns in staves.items():
            ns.sort(key=lambda n: (n['bar'], n['q'], n['mi'])); held = {}; res = []; sy = {}; me = []
            for n in ns:
                x = B[n['bar'] - 1][4] + n['q']; n['snd'] = n['len']
                if n['tied']:
                    h = held.get(n['mi'])
                    if h and abs(h['end'] - x) < .02: h['snd'] += n['len']; h['end'] += n['len']; n['snd'] = 0; continue
                n['end'] = x + n['len']; held[n['mi']] = n
            for i, n in enumerate(ns):
                d_ = n['d'] or {}; dy = d_.get('dyn', .35); f = n['fl'] | (2 if not n['snd'] else 1 if n['snd'] > n['len'] + .01 else 0) | (256 if two and d_.get('voice', 'L')[0] != 'A' else 128 if two else 0)
                res.append([n['bar'], r(n['q'], 5), r(n['len'], 5), n['mi'], n['dia'], 0, '', f, r(n['snd'], 5), r(dy, 2)] + ([r(d_['dynEnd'], 2)] if d_.get('dynEnd', dy) != dy else []))
                if 'syllable' in d_:
                    prev = sy[max(sy)] if sy else None; k = d_['statement'] * 100 + (d_['word'] if d_.get('word') is not None else -1)
                    if k % 100 == 99:  # a word without an entry: names, and small words said again
                        T = d['text']['statements'][d_['statement']]['words']
                        if prev and prev[1]: k = prev[2]; T[k % 100][0] += d_['syllable']
                        else: T.append([d_['syllable'], '']); k = d_['statement'] * 100 + len(T) - 1
                    sy[i] = [d_['syllable'], int(d_['wordGoesOn']), k, vowel(d_['syllable'], not (prev and prev[1]), not d_['wordGoesOn'])]
                elif d_.get('melisma'): me.append(i)
            c = clef[s] or [[1, 0, 'bass']]; lid = id_ if not two else 'pianoR' if s == 1 else 'pianoL'
            lid = NEW(lid); out.append(dict(id=lid, name=C['names'].get(lid) or known[id_]['name'], clef=c[0][2], n=res, cl=c[1:], **({'sy': sy, 'me': me} if sy else {})))
    SMALL = dict(und='and', du='you', er='he', ihm='him, to him', fort='away', Kundry='her name', Titurel='his name', Amfortas='his name', Klingsor='his name', Keiner='no one')
    for q in d['text']['statements']:
        for w in q['words']: w[1] = w[1] or SMALL.get(re.sub(r'[^\w]', '', w[0]), '')
    text = [{'german': q['german'], 'english': q['english'], 'words': q['words'], 'older': {}, 'notes': []} for q in d['text']['statements']]
    for i, q in enumerate(text):
        who = d['text']['statements'][i]['lines']; best = [v[2] for v in next((l['sy'] for l in out if l['id'] in map(NEW, who) and any(v[2] // 100 == i for v in l.get('sy', {}).values())), {}).values() if not v[1] and v[2] // 100 == i]; q['ids'] = best
        if len(best) != len(q['german'].split(' ')): print(name, 'words do not line up:', q['german'][:60], len(best), len(q['german'].split(' ')))
    tempo = [[w['bar'], w['text']] for w in d['tempoWords'] if w['text'][0] != '(' and w['text'][0].isupper()]
    s = dict(bars=B, lines=out, tempo=[[b, t, None] for b, t in tempo], text=text, stage=d['stage'], moments=[])
    seen = None
    for b in d['bars']:
        if b['passage'] != seen: seen = b['passage']; s['moments'] += [[b['bar'], seen[0].upper() + seen[1:].replace("'", '’')]] if seen != 'opening' else []
    e = engraved(name, s); sr = d['text'].get('second_reading') or {}; s['read'] = len(sr.get('bars') or []) >= .08 * len(B); return s, e
def engraved(name, s):
    """Adds the full orchestra, where it has been entered (orchestra.py), and matches Verovio's drawing to the notes"""
    B = s['bars']
    if (EN / name / 'orch.json').exists(): o = json.load(open(EN / name / 'orch.json')); s['lines'] += o['lines']; s['orch'] = [o['a'], o['z']]
    j = EN / name / 'score.js'; j.write_text('const SCORE=' + json.dumps(s, ensure_ascii=False))
    # Verovio's clock runs over in a bar with nested tuplets: start every bar again on time
    tj = EN / name / 'time.json'; raw = EN / name / 'time-raw.json'
    if not raw.exists(): raw.write_text(tj.read_text())
    tm = json.load(open(raw)); ms = [v['qstamp'] for v in tm if 'measureOn' in v]; assert len(ms) == len(B)
    for v in tm: k = max(0, bisect.bisect_right(ms, v['qstamp'] + 1e-6) - 1); v['qstamp'] = B[k][4] + v['qstamp'] - ms[k]
    tj.write_text(json.dumps(tm))
    p = subprocess.run([sys.executable, 'pack.py', str(EN / name), str(j)], cwd=merged / 'engrave', capture_output=True, text=True); print(name, len(B), 'bars;', p.stderr.strip().split('\n')[-1])
    if p.returncode: print(p.stderr[-1500:]); sys.exit(1)
    return json.loads(p.stdout)
def calm(w):
    """A slur from one staff of the piano to the other comes out of Verovio as a tall arch. Keep its two ends and lower the arch to what a printer would draw."""
    if len(w) != 14 or abs(w[7] - w[1]) < 160 and max(abs(w[i] - w[1]) for i in (3, 5, 9, 11)) < 280: return w
    x0, y0, x1, y1 = w[0], w[1], w[6], w[7]; at = lambda x: y0 + (y1 - y0) * (x - x0) / ((x1 - x0) or 1); off = {i: w[i + 1] - at(w[i]) for i in (2, 4, 8, 10)}; top = max(map(abs, off.values())); most = min(130, 60 + .12 * abs(x1 - x0))
    if top <= most: return w
    v = list(w)
    for i, f, q in ((2, .28, 1), (4, .72, 1), (8, .72, .86), (10, .28, .86)): v[i] = x0 + (x1 - x0) * f; v[i + 1] = at(v[i]) + (1 if off[2] + off[4] > 0 else -1) * most * q
    return v
def load(n):
    if n == 'prelude': d, e = finished('score-data.js', 'engraving.json'); d['bars'] = d['bars'][:110]; d.update(text=[], stage=[], moments=[], read=True); return d, e
    if n == 'grail':
        d, e = finished('grail-data.js', 'engraving-grail.json')
        if (EN / 'grail/orch.json').exists(): e = engraved('grail', d)
        d.update(moments=[], read=bool(json.load(open(ST / 'score/voices/grail-text.json')).get('second_reading', {}).get('independent'))); return d, e
    return stretch(n) if (ST / f'data/parsifal-{n}.json').exists() and (EN / n / 'full.svg').exists() else None
# ---------- joined: one row of bars, one row of x
ORCH = []; BARS = []; X0 = []; XN = []; scenes = []; pieces = []; glyph = {}; glyphs = []; lines = {}; order = []; texts = 0; stage = []; tempo = []; beat = 0; x = 965; known = True; key = None; clefs = {}; prev = {}
size = lambda b: b[0] * 4 / b[1]
for sc in C['scenes']:
    parts = [load(n) for n in sc['from']]; a = len(BARS) + 1; ok = all(parts); mom = [[a + b - 1, t] for b, t in sc.get('moments', [])] if ok else []; over = {}; b0 = beat; who = []
    if not ok:
        known = False
        for _ in range(GAP): BARS.append([4, 4, 0, 60, r(beat)]); X0.append(x); XN.append(x + 60); beat += 4; x += 900
        key = None
    for part in parts if ok else []:
        d, e = part; [G.update(s=[calm(w) for w in G['s']]) for G in e['lines']]; first = len(BARS) + 1; n = len(d['bars']); B = d['bars']; E_ = e['lines']; at = e['at']; bx = e['bars'][:n + 1]; base = B[0][4]; off = beat - base
        onset = {round(t, 3): v for t, v in at}; left = next((v for t, v in at if t >= base), bx[0] + 300) - 84; same = key == (B[0][:3])  # the clef again only where the key or the metre changes
        U = left if same else bx[0]; shift = x - U; gm = []
        for g in e['glyphs']:
            if g[0] not in glyph: glyph[g[0]] = len(glyphs); glyphs.append(g)
            gm.append(glyph[g[0]])
        for i, b in enumerate(B): X0.append(r((U if i == 0 else bx[i]) + shift)); XN.append(r(onset.get(round(b[4], 3), (left + 84 if i == 0 else bx[i] + 60)) + shift)); BARS.append([*b[:4], r(b[4] + off)])
        beat = BARS[-1][4] + size(BARS[-1]); x = bx[n] + shift; key = B[-1][:3]
        for i, l in enumerate(d['lines']):
            if l['id'] not in lines: lines[l['id']] = dict(id=l['id'], name=l['name'], clef=l['clef'], shift=l.get('shift', 0), tr=l.get('tr', [[0, 0]]), cl=[], w=[], hands=[]); order.append(l['id'])
            L = lines[l['id']]; now = L['cl'][-1][2] if L['cl'] else L['clef']
            if now != l['clef']: L['cl'].append([first, 0, l['clef']])
            L['cl'] += [[first + b - 1, q, k] for b, q, k in l['cl'] if b <= n]; L['w'] += [[first + w[0] - 1, *w[1:]] for w in l.get('w', []) if w[0] <= n]; L['hands'] += [[first + h[0] - 1, *h[1:]] for h in l.get('hands', []) if h[0] <= n]
        step = LONG if len(d['lines']) < 26 else LONG // 2; cuts = list(range(0, max(1, n - step // 2), step)) + [n]
        if n < LONG // 2 and pieces: cuts = [0, n]
        full = d.get('orch')  # the bars with the full orchestra are pieces of their own, so that the page can leave out the piano there
        if full:
            ORCH.append([first + full[0] - 1, first + full[1] - 1]); ends = sorted({0, full[0] - 1, full[1], n}); cuts = [0]
            for u, v in zip(ends, ends[1:]): k = max(1, round((v - u) / (LONG // 2 if full[0] - 1 <= u < full[1] else LONG))); cuts += [u + (v - u) * i // k for i in range(1, k + 1)]
        for u, v in zip(cuts, cuts[1:]):
            lo = -1e9 if u == 0 else bx[u]; hi = 1e9 if v == n and n == len(e['bars']) - 1 else bx[v]; low = U - 1 if u == 0 else -1e9; o = X0[first - 1 + u]; dx = shift - o; P = dict(a=first + u, z=first + v - 1, lines={}, text={}, at=[[r(t + off), r(q + dx)] for t, q in at if B[u][4] <= t < B[v - 1][4] + size(B[v - 1])], x=o)
            for i, l in enumerate(d['lines']):
                pick = [k for k, w in enumerate(l['n']) if u < w[0] <= v]; new = {k: j for j, k in enumerate(pick)}; G = E_[i]; J = lambda arr, j, xs: [[(gm[q] if j == 1 and z == 0 else r(q + dx) if xs(z) else q) for z, q in enumerate(w)] for w in arr if lo <= w[j] < hi and w[j] >= low]; ev = lambda z: z % 2 == 0
                if not pick: continue  # a line that is silent here is not drawn here
                h = [(lambda g: g and [gm[g[0]], r(g[1] + dx), g[2]])(G['h'][k]) for k in pick]
                R = dict(n=[[l['n'][k][0] - u, *l['n'][k][1:5], *l['n'][k][7:]] for k in pick], h=h, g=J(G['g'], 1, lambda z: z == 1), l=J(G['l'], 0, ev), b=J(G['b'], 0, ev), s=J(G['s'], 0, ev), p=J(G['p'], 0, ev), d=J(G['d'], 0, lambda z: z == 0), t=J(G['t'], 0, lambda z: z == 0))
                acc = {k: l['n'][k][5:7] for k in pick if l['n'][k][5] or l['n'][k][6]}
                if acc: R['x'] = {new[k]: v_ for k, v_ in acc.items()}
                if l.get('sy'):
                    S_ = {new[int(k)]: [w[0], w[1], w[2] + texts * 100, w[3]] for k, w in l['sy'].items() if int(k) in new}
                    if S_: R['sy'] = S_; R['me'] = [new[k] for k in l['me'] if k in new]; [P['text'].setdefault(w[2] // 100, None) for w in S_.values()]
                P['lines'][l['id']] = {k: w for k, w in R.items() if w or k in ('n', 'h')}
                if l['id'] not in who: who.append(l['id'])
            for t in P['text']: q = d['text'][t - texts]; P['text'][t] = dict(german=q['german'], english=q['english'], words=q['words'], ids=[w + texts * 100 for w in q['ids']])
            ks = {i: t for i, t in enumerate(e['tops'])}; ids = [l['id'] for l in d['lines']]
            if 'pianoL' in ids: P['gap'] = r((ks[ids.index('pianoL')] - ks[ids.index('pianoR')]) / 40)
            if full and full[0] - 1 <= u < full[1]: P['orch'] = 1
            pieces.append(P)
        # the coarse picture: half beats, each line on its own
        for l in d['lines']:
            seen = {}
            for w in l['n']:
                if w[0] > n or not w[8]: continue
                t = B[w[0] - 1][4] + w[1] + off - b0; k = (round(t), w[3]); seen[k] = max(seen.get(k, 1), round(w[8]))
            o = over.setdefault(l['id'], []); o += [q for (t, m), z in sorted(seen.items()) for q in (t, z, m)]
        stage += [[first + s['bar'] - 1, s['english']] for s in d['stage']]; tempo += [[first + t[0] - 1, *t[1:]] for t in d['tempo'] if t[0] <= n]; texts += len(d['text']); mom += [[first + b - 1, t] for b, t in d['moments']] if 'moments' not in sc else []
    for id_, o in over.items():  # keys struck again and again become one line
        q = sorted(zip(o[::3], o[1::3], o[2::3]), key=lambda w: (w[2], w[0])); m = []
        for t, z, p in q:
            if m and m[-1][2] == p and t <= m[-1][0] + m[-1][1] + (1 if id_.startswith('piano') else 0): m[-1][1] = max(m[-1][1], t + z - m[-1][0])
            else: m.append([t, z, p])
        m.sort(); last = 0; flat = []
        for t, z, p in m: flat += [t - last, z, p]; last = t
        over[id_] = flat
    scenes.append(dict(name=sc['name'], a=a, z=len(BARS), first=a if known else 1, **({} if ok else {'about_bars': sc['bars']}), sub=sc.get('sub', ''), about=sc.get('about'), ok=ok, read=ok and not sc.get('draft') and bool(sc.get('checked') or all(p[0]['read'] for p in parts)), moments=sorted(mom), who=who, over=over)); print(sc['name'], a, len(BARS), 'typed' if ok else 'GAP', 'read twice' if scenes[-1]['read'] else 'draft')
X0.append(r(x))
rank = {l: i for i, l in enumerate(x for g in C['groups'] for x in g[3].split())}; orch = [i for i in order if i not in rank]; PIT = [l['id'] for l in finished('score-data.js', 'engraving.json')[0]['lines']]; PIT.insert(PIT.index('cl3') + 1, 'bcl'); PIT.insert(PIT.index('tb3') + 1, 'tb4'); PIT.insert(PIT.index('timp') + 1, 'timp2'); PIT[PIT.index('timp2') + 1:PIT.index('timp2') + 1] = ['drum', 'thunder', 'hp', 'hp2']; PIT[PIT.index('tu') + 1:PIT.index('tu') + 1] = ['stp', 'stb1', 'stb2']; orch.sort(key=PIT.index); sung = sorted((i for i in order if i in rank), key=lambda i: rank[i]); keys = [i for i in sung if i.startswith(('piano', 'bell', 'thunder'))]; order = [i for i in sung if i not in keys] + orch + keys  # singers, orchestra, piano
for l in lines.values():
    if not l['hands']: del l['hands']
print('lines', len(order), 'without a group:', orch)
for i, P in enumerate(pieces): (OUT / f'{ID}-{i}.json').write_text(json.dumps({k: v for k, v in P.items()}, separators=(',', ':'), ensure_ascii=False))
A = dict(id=C['id'], name=C['name'], sub=C['sub'], bars=BARS, x=X0, xn=XN, scenes=scenes, pieces=[[P['a'], P['z']] for P in pieces], **({'orch': ORCH} if ORCH else {}), glyphs=glyphs, lines=[lines[i] for i in order], groups=[[*g[:3], ' '.join(i for i in g[3].split() if i in lines)] for g in C['groups'] if any(i in lines for i in g[3].split())], tempo=tempo, stage=stage)
(OUT / f'{ID}.js').write_text(f'const {ID.upper()}=' + json.dumps(A, separators=(',', ':'), ensure_ascii=False))
print('bars', len(BARS), 'pieces', len(pieces), ID, os.path.getsize(OUT / f'{ID}.js') // 1024, 'KB; pieces', sum(os.path.getsize(OUT / f'{ID}-{i}.json') for i in range(len(pieces))) // 1024, 'KB, largest', max(os.path.getsize(OUT / f'{ID}-{i}.json') for i in range(len(pieces))) // 1024)
