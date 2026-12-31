"""The full orchestra of one stretch, joined to its voices and piano: python3 orchestra.py STUDY_DIR NAME OUT_DIR
Reads score/orchestra/NAME.txt (and NAME-marks.txt) of the singers' branch, in the prelude's format. It may cover the whole stretch or a run of bars in it.
Writes OUT_DIR/orch.json (the lines as in ../../merged/score-data.js, with the first and last bar that have them) and OUT_DIR/joined.musicxml,
the voices, the piano and the orchestra in one score, so that Verovio gives every bar one width for all of them."""
import copy, functools, json, pathlib, re, subprocess, sys
from fractions import Fraction as F
from lxml import etree as E
ST, NAME, OUT = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], pathlib.Path(sys.argv[3]).resolve(); here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ST)); import parse
GRAIL = NAME == 'grail-nehmet-hin'  # typed first, so its files have names of their own
VOICES, SCORE = (ST / 'data/parsifal-grail-voices.json', OUT / 'score.musicxml') if GRAIL else (ST / f'data/parsifal-{NAME}.json', ST / f'musicxml/parsifal-{NAME}.musicxml')
D = json.load(open(VOICES)); D['bars'].sort(key=lambda b: b['bar']); marks = ST / f'score/orchestra/{NAME}-marks.txt'
parse.FILES = [str(ST / f'score/orchestra/{NAME}.txt')]; (OUT / 'marks.txt').write_text(re.sub(r'\btimp1\b', 'timp', marks.read_text()) if marks.exists() else ''); parse.MARKFILE = str(OUT / 'marks.txt')
# the orchestra file knows only its own bars. The rest of the stretch is rests, with the metre and key of the voices
load = parse.load; own = {}
def whole():
    b, c = load(); own.update(b); full = {}
    if any(k[0] == 'timp1' for k in c): assert not any(k[0] == 'timp1' and ('timp', *k[1:]) in c for k in c); c = {('timp' if k[0] == 'timp1' else k[0], *k[1:]): v for k, v in c.items()}  # the first of two players has one name in all scenes
    for x in D['bars']:
        q = dict(beats=F(x['time'][0] * 4, x['time'][1]), fifths=x['keyFifths']); full[x['bar']] = q
        if x['bar'] in b and b[x['bar']] != q: print(f"{NAME} bar {x['bar']}: the orchestra has {b[x['bar']]}, the voices {q}"); assert b[x['bar']]['beats'] == q['beats']; full[x['bar']] = b[x['bar']]
    for k in c:  # a drum has no pitch: its notes stand on the middle line
        if k[0] in ('drum', 'thunder'): c[k] = ([e if e[0] != 'n' else (*e[:4], [('d', 0, 3, '')], *e[5:]) for e in c[k][0]], *c[k][1:])
    # players who count four where the others count six: written out in sixes, with dotted notes
    for k, v in c.items():
        if v[1] == F(3, 2) and all(e[0] not in ('n', 'r') or e[3] in ('1', '2', '4', '8') for e in v[0]):
            c[k] = ([(e[0], e[1] * v[1], e[2] * v[1], e[3] + '.', *e[4:]) if e[0] in ('n', 'r') else (e[0], e[1] * v[1], *e[2:]) for e in v[0]], F(1), v[2], v[3], v[4] * v[1], *v[5:])
    # a double sharp is x in everything that follows
    return full, {k: ([e if e[0] != 'n' else (*e[:4], [(*h[:3], 'x' if h[3] == '##' else h[3]) for h in e[4]], *e[5:]) for e in v[0]], *v[1:]) for k, v in c.items()}
parse.load = whole
# a strong start and soft at once: the loudness that goes on is p; the start is marked on the notes below
ATONCE = ('fp', 'sfp', 'mfp'); parse.DYN.update({m: parse.DYN['p'] for m in ATONCE})
import build, musicxml
# five notes in the time of four ("32q"), which the exporter does not know: it writes them as plain notes, and five() puts the rest right
musicxml.DIV = 1440; musicxml.TYPE.update({v + 'q': v + 'q' for v in ('8', '16', '32')}, **{'64': '64th'})
# triplets inside a longer triplet are written as nine in the time of four, as in the prelude, because Verovio loses its place in a tuplet within a tuplet. Crooks stay as printed.
parse.CROOK = type('Crooks', (dict,), {'__contains__': lambda s, k: False})(parse.CROOK)
# 9/8 bars are four and a half quarters long, a number that json does not take, and their eighths are beamed in threes
json.dump = functools.partial(json.dump, default=float); groups = musicxml.groups
def threes(ev, sc, L):
    if L != F(9, 2): return groups(ev, sc, L)
    third = lambda e: (*e[:1], e[1] / F(3, 2), *e[2:]); tup = groups(ev, sc, L)[0]; return tup, groups([third(e) for e in ev], sc, L)[1]
musicxml.groups = threes
def wide(m):  # a player in 3/4 while the bar is in 9/8: two in the time of three, where the exporter only knows three in the time of two. With triplets inside, the lengths are plain 9/8 ones
    for n in m.findall('note'):
        t = n.find('time-modification')
        if t is None: continue
        v = {'whole': 4, 'half': 2, 'quarter': 1, 'eighth': F(1, 2), '16th': F(1, 4), '32nd': F(1, 8), '64th': F(1, 16)}[n.findtext('type')]; r = F(int(n.findtext('duration')), musicxml.DIV) / (v * (2 - F(1, 2 ** len(n.findall('dot')))))
        if r < 1: continue
        assert r in (1, F(3, 2)), r
        if r == 1: n.remove(t); [y.remove(q) for y in n.findall('notations') for q in y.findall('tuplet')]; continue
        t.find('actual-notes').text = '2'; t.find('normal-notes').text = '3'
        for q in n.iter('tuplet-actual'): q.find('tuplet-number').text = '2'
        for q in n.iter('tuplet-normal'): q.find('tuplet-number').text = '3'
def once(m):  # a tremolo written out in 32nds carries its sign on every note in the source; in print the first one holds for the bar
    seen = {}
    for n in m.findall('note'):
        if n.find('pitch') is None: continue
        at = (n.findtext('voice'), n.findtext('pitch/step'), n.findtext('pitch/octave')); a = n.find('accidental'); alter = n.findtext('pitch/alter') or '0'
        if a is None: continue
        if n.findtext('type') == '32nd' and seen.get(at) == alter: n.remove(a)
        seen[at] = alter
def tails(m):  # the quick notes that end a trill (64ths): the exporter leaves them unbeamed
    run = []
    for n in m.findall('note') + [None]:
        if n is not None and n.find('chord') is not None: continue
        if n is not None and n.findtext('type') == '64th' and n.find('pitch') is not None: run.append(n); continue
        for i, k in enumerate(run if len(run) > 1 else []):
            at = next(k.find(t) for t in ('stem', 'time-modification', 'accidental', 'type') if k.find(t) is not None)
            for q in (4, 3, 2, 1): x = E.Element('beam', number=str(q)); x.text = 'begin' if i == 0 else 'end' if i == len(run) - 1 else 'continue'; at.addnext(x)
        run = []
def five(m):
    run = []
    for n in m.findall('note'):
        t = n.find('type')
        if t is None or not t.text.endswith('q') or n.find('chord') is not None: assert t is None or not t.text.endswith('q'), 'a chord among five notes'; continue
        v = t.text[:-1]; t.text = musicxml.TYPE[v]; run.append(n); i = len(run) - 1; new = E.Element('time-modification'); E.SubElement(new, 'actual-notes').text = '5'; E.SubElement(new, 'normal-notes').text = '4'
        k = n.find('accidental'); (t if k is None else k).addnext(new); s = n.find('stem'); at = new if s is None else s
        if n.find('pitch') is not None:
            for q in range(dict([('8', 1), ('16', 2), ('32', 3)])[v], 0, -1): x = E.Element('beam', number=str(q)); x.text = 'begin' if i == 0 else 'end' if i == 4 else 'continue'; at.addnext(x)
        if i in (0, 4):
            y = n.find('notations'); y = E.SubElement(n, 'notations') if y is None else y; E.SubElement(y, 'tuplet', type='stop' if i else 'start', number='1', bracket='no')
        if i == 4: run = []
    assert not run, 'five notes that do not make a group'
# players the prelude does not have: name, and the line they stand after in the score
for p, name, after in [('bcl', 'Bass clarinet', 'cl3'), ('tb4', 'Trombone 4', 'tb3'), ('timp2', 'Timpani 2', 'timp'), ('stp', 'Stage trumpets', 'tu'), ('stb1', 'Stage trombones 1', 'stp'), ('stb2', 'Stage trombones 2', 'stb1'), ('drum', 'Side drum', 'timp2'), ('thunder', 'Thunder machine', 'drum'), ('hp', 'Harp', 'thunder'), ('hp2', 'Harp 2', 'hp'), ('bell1', 'Stage bells 1', 'hp2'), ('bell2', 'Stage bells 2', 'bell1')]:
    build.NAMES.insert([n[0] for n in build.NAMES].index(after) + 1, (p, name, 0))
if any(n['part'] == 'bcl' for n in build.ns) and 'bcl' not in parse.TR: sys.exit(f'{NAME}: parse.py does not say how far the bass clarinet sounds from its written note (TR, CROOK, CROOKKEY)')
build.CLEF.update(stp='treble')
gap = [b for b in range(min(own), max(own)) if b not in own]
if gap: sys.exit(f'{NAME}: the orchestra is missing in bars {gap[0]} to {gap[-1]}, in between bars that have it')  # the piano would be left out there too
known = [n[0] for n in build.NAMES]; parts = {n['part'] for n in build.ns}; new = sorted(parts - set(known))
if new: sys.exit(f'{NAME}: lines the page does not know yet: {new}. Give them a name and clef in build.py, and a seat and a sound in ../surface.js and sound.js')
build.NAMES[:] = [n for n in build.NAMES if n[0] in parts]; speed = {b['bar']: b['quarterBpm'] for b in D['bars']}
for b in build.bars: build.bars[b]['tempo'] = speed[b]
build.HERE = str(OUT); build.midi = lambda: None; build.main()
j = json.loads(subprocess.run([sys.executable, str(here / '../../merged/build_score.py'), str(OUT / 'data/parsifal-prelude.json')], capture_output=True, text=True, check=True).stdout.split('=', 1)[1])
# which key a player reads, and how far the sound lies from it, bar by bar: a clarinet in A or a horn in E changes both
def hands(p):
    o = []; now = None; key = {x['bar']: x['keyFifths'] for x in D['bars']}  # the page counts from the key of the voices, which the full score does not always share
    for b in sorted(build.bars):
        c = next((build.cells[p, h, b] for h in ('', 'a', 'b') if (p, h, b) in build.cells and musicxml.has(build.cells[p, h, b][0])), None)
        if c: now = [c[2], None if c[5] is None else c[5] - build.bars[b]['fifths']]
        if now: w = [b, now[0], None if now[1] is None else now[1] + build.bars[b]['fifths'] - key[b]]; o += [w] if not o or o[-1][1:] != w[1:] else []
    return o
for l in j['lines']: l['clef'] = 'drum' if l['id'] in ('drum', 'thunder') else l['clef']
for l in j['lines']: l['hands'] = hands(l['id']); l['tr'] = [[0, l['hands'][0][1]]]; l['shift'] = l['hands'][0][2]
for l in j['lines']:
    hit = {(d[0], d[1]) for d in l['d'] if d[2] in ATONCE}
    for n in l['n']: n[7] |= 4096 if (n[0], n[1]) in hit else 0
(OUT / 'orch.json').write_text(json.dumps(dict(a=min(own), z=max(own), lines=j['lines']), ensure_ascii=False))
X = E.parse(str(SCORE)); root = X.getroot(); pl = root.find('part-list'); voices = root.findall('part'); time = [m.find('attributes/time') for m in voices[0].findall('measure')]
for p, name, _ in build.NAMES:
    s = E.SubElement(pl, 'score-part', id=p); E.SubElement(s, 'part-name').text = name
    musicxml.part(root, p, True); P = root[-1]; ms = P.findall('measure'); assert len(ms) == len(time) == len(D['bars']); way = next(l['hands'] for l in j['lines'] if l['id'] == p); last = None
    for i, m in enumerate(ms):
        five(m); tails(m); wide(m); once(m)
        for x in m.iter('mfp'): x.tag = 'other-dynamics'; x.text = 'mfp'
        for a in m.findall('attributes'):
            for k in a.findall('key'): a.remove(k)
            t = a.find('time')
            if t is not None and time[i] is not None: a.replace(t, copy.deepcopy(time[i]))
        s = next((w[2] for w in reversed(way) if w[0] <= i + 1), way[0][2]); key = 0 if s is None else D['bars'][i]['keyFifths'] + s
        if key != last:
            a = m.find('attributes'); a = a if a is not None else m.makeelement('attributes', {}); m.insert(0, a) if a.getparent() is None else None
            k = E.Element('key'); E.SubElement(k, 'fifths').text = str(key); a.insert(1 if a.find('divisions') is not None else 0, k); last = key
        for q in m.findall('sound'): m.remove(q)
for d in list(root.iter('direction')):  # notes the typist left for the reader ("kun: 3/4 over 9/8") are not in the print
    if re.fullmatch(r'[a-z0-9, ]+: \d/\d (over|with) .*', ''.join(d.itertext()).strip()): d.getparent().remove(d)
X.write(str(OUT / 'joined.musicxml'), xml_declaration=True, encoding='UTF-8')
print(NAME, 'orchestra', len(j['lines']), 'lines, bars', min(own), 'to', max(own), 'of', len(D['bars']), '; problems', parse.problems)
