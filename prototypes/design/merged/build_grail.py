"""The Grail scene of Act I, bars 1-135, for the viewer: python3 build_grail.py parsifal-grail-voices.json parsifal-grail-whole.musicxml OUT_DIR vowels.json
Writes grail-data.js here; OUT_DIR/score.js is the note file engrave/pack.py matches against, OUT_DIR/score.musicxml the file to engrave."""
import json, sys, pathlib
from lxml import etree as E
d = json.load(open(sys.argv[1])); X = E.parse(sys.argv[2]); O = pathlib.Path(sys.argv[3]); here = pathlib.Path(__file__).parent; O.mkdir(exist_ok=True)
dia = lambda p: int(p[-1]) * 7 + 'CDEFGAB'.index(p[0]); r = lambda x: round(x, 3)
VOW = {'Oh,': 'o', 'hei': 'aI', 'li': 'I', 'Won': 'O', 'ne,': '@', 'wie': 'i', 'hell': 'E', 'grüsst': 'y', 'uns': 'U', 'heu': 'OI', 'te': '@', 'der': 'e', 'Herr!': 'E', 'Neh': 'e', 'neh': 'e', 'met': 'E', 'hin': 'I', 'mei': 'aI', 'nen': '@', 'Leib,': 'aI', 'mein': 'aI', "mein'": 'aI', 'Blut': 'u', 'Blut,': 'u', 'um': 'U', "uns'": 'U', 'rer': '@', 'Lie': 'i', 'be': '@', 'Wil': 'I', 'len!': '@', 'auf': 'aU', 'dass': 'a', 'ihr': 'i', 'ge': '@', 'denkt!': 'E',
       'Wein': 'aI', 'und': 'U', 'Brod': 'o', 'des': 'E', 'letz': 'E', 'ten': '@', 'Mah': 'a', 'les': '@', 'les,': '@', 'wan': 'a', "delt'": '@', 'einst': 'aI', 'Herr': 'E', 'Gra': 'a', 'durch': 'U', 'Mit': 'I', "leid's": 'aI', 'bes': '@', 'macht,': 'a', 'in': 'I', 'das': 'a', 'er': 'e', 'ver': '@', 'goss,': 'O', 'den': 'e', 'dar': 'a', "bracht'.": 'a'}
VOW.update(json.load(open(sys.argv[4])))
bars = sorted(d['bars'], key=lambda b: b['bar']); assert [b['bar'] for b in bars] == list(range(1, len(bars) + 1))
S = 0; B = []
for b in bars: B.append([*b['time'], b['keyFifths'], b['quarterBpm'], S]); S += b['time'][0]
start = lambda n: B[n['bar'] - 1][4] + n['beat']
# clefs as printed, and the piano's loudness marks (level, and whether a hairpin or cresc./dim. leads on from there)
clefs = {}; marks = []; LEV = dict(ppp=.14, pp=.22, p=.32, mp=.42, mf=.52, f=.68, ff=.85, sf=.6, fp=.5)
parts = X.getroot().findall('part'); div = int(X.find('.//divisions').text)
for pi, part in enumerate(parts):
    for m in part.findall('measure'):
        t = 0; b = int(m.get('number'))
        for e in m:
            if e.tag == 'attributes':
                for c in e.findall('clef'):
                    k = {'G': 'treble', 'F': 'bass'}[c.findtext('sign')] + ('8' if c.findtext('clef-octave-change') == '-1' else '')
                    clefs.setdefault((pi, int(c.get('number', 1))), []).append([b, t / div, k])
            elif e.tag == 'direction' and pi == len(parts) - 1:
                at = B[b - 1][4] + t / div
                for y in e.iter('dynamics'): marks += [(at, LEV[q.tag], 0) for q in y if q.tag in LEV]
                if e.find('.//wedge') is not None and e.find('.//wedge').get('type') != 'stop' or any(w.text.split()[0] in ('cresc.', 'dim.') for w in e.iter('words')): marks.append((at, None, 1))
            elif e.tag == 'backup': t -= int(e.findtext('duration'))
            elif e.tag == 'forward' or (e.tag == 'note' and e.find('chord') is None): t += int(e.findtext('duration'))
marks.sort(key=lambda m: (m[0], m[2])); print('piano marks', marks)
def loud(t):
    before = [m for m in marks if m[0] <= t + .01]; lev = next((m[1] for m in reversed(before) if m[1]), .22)
    nxt = next((m for m in marks if m[0] > t + .01 and m[1]), None)
    if before and before[-1][2] and nxt: a = before[-1][0]; return round(lev + (nxt[1] - lev) * (t - a) / (nxt[0] - a), 2)
    return lev
# a clef change at the start of a bar on the lower staff is lost by Verovio: print it at the end of the bar before
for p in parts:
    ms = p.findall('measure')
    for a, b in zip(ms, ms[1:]):
        x = b.find('attributes')
        if x is not None and x.find('clef') is not None and b.index(x) < 2: a.append(x)
X.write(str(O / 'score.musicxml'), encoding='utf-8', xml_declaration=True)
piano = sorted((n for l in d['lines'] if l['kind'] == 'piano' for n in l['notes']), key=lambda n: (start(n), n['midi']))
held = {}  # tied piano notes: the first one sounds for all of them
for n in piano:
    k = n['midi']; n['snd'] = n['len']
    if n.get('tied'):
        h = held.get(k); h = h if h and abs(start(h) + h['snd'] - start(n)) < .02 else None
        if h: h['snd'] += n['len']; n['snd'] = 0; continue
        print('tie without a start', n['id'])
    held[k] = n
NAMES = {'boyS': 'Boy sopranos', 'boyA': 'Boy altos', 'boyU': 'All the boys', 'ten1': 'Tenors', 'youth': 'Youths', 'jT': 'Youths, tenors', 'kS': 'Boy sopranos', 'kA': 'Boy altos',
         'rit1T': 'Knights 1, tenors', 'rit1B': 'Knights 1, basses', 'rit2T': 'Knights 2, tenors', 'rit2B': 'Knights 2, basses'}
voices = [l for l in d['lines'] if l['kind'] == 'voice']
order = [(l['id'], NAMES.get(l['id'], l['name']), l['notes'], (i, 1), True) for i, l in enumerate(voices)]
order += [(i, nm, [n for n in piano if n['staff'] == s], (len(voices), s), None) for i, nm, s in (('pianoR', 'Piano, right', 1), ('pianoL', 'Piano, left', 2))]
lines = []
for id_, name, src, key, st in order:
    ns = []; sy = {}; me = []
    for i, n in enumerate(src):
        snd = n.get('snd', 0 if n.get('tied') else n['len']); j = i + 1
        while st is not None and not n.get('tied') and j < len(src) and src[j].get('tied'): snd += src[j]['len']; j += 1
        f = (0 if snd else 2) | (1 if snd > n['len'] + .01 else 0) | (8 if 'trem' in n.get('marks', []) else 0) | ((128 if n['voice'] == 'A' else 256) if st is None else 0)
        dy = n['dyn'] if st is not None else loud(start(n)); ns.append([n['bar'], r(n['beat']), r(n['len']), n['midi'], dia(n['pitch']), 0, '', f, r(snd), dy] + ([n['dynEnd']] if n.get('dynEnd', dy) != dy else []))
        if 'syllable' in n: sy[i] = [n['syllable'], int(n['wordGoesOn']), n['statement'] * 100 + n['word'], VOW[n['syllable']]]
        elif n.get('melisma'): me.append(i)
    c = clefs[key]; lines.append(dict(id=id_, name=name, clef=c[0][2], shift=0, tr=[[0, 0]], n=ns, r=[], d=[], sl=[], w=[], fm=[], cl=[[b, r(t), k] for b, t, k in c[1:]], **({'sy': sy, 'me': me} if sy else {})))
s = dict(bars=B, lines=lines, tempo=[[1, 'Sehr langsam.', None]], first=1, prelude=max(b['bar'] for b in bars if b['preludeBar']), stage=d['stage'],
         text=[{**{k: q[k] for k in ('german', 'english', 'words', 'older')}, 'notes': [d['text']['notes'][k] for k in q['notes']]} for q in d['text']['statements']])
for i, q in enumerate(s['text']):  # every printed word knows its meaning
    who = d['text']['statements'][i].get('lines')  # some singers have only part of the words
    l = next(l for l in lines if any(v[2] // 100 == i for v in l.get('sy', {}).values()) and (not who or who.get(l['id'], 1) is None)); q['ids'] = [v[2] for v in l['sy'].values() if not v[1] and v[2] // 100 == i]; assert len(q['ids']) == len(q['german'].split(' ')), q
(O / 'score.js').write_text('const SCORE=' + json.dumps(s, ensure_ascii=False)); (here / 'grail-data.js').write_text('const GRAIL=' + json.dumps(s, separators=(',', ':'), ensure_ascii=False))
print([(l['id'], len(l['n']), l['clef'], l['cl']) for l in lines])
