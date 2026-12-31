"""The sung statements of "Nehmet hin" for the viewer: python3 build_grail.py parsifal-grail-voices.json XML_DIR OUT_DIR
Writes grail-data.js here, and OUT_DIR/{first,second}.js as the note file that engrave/pack.py matches against."""
import json, re, sys, pathlib
from lxml import etree as E
d = json.load(open(sys.argv[1])); X = pathlib.Path(sys.argv[2]); O = pathlib.Path(sys.argv[3]); here = pathlib.Path(__file__).parent
dia = lambda p: int(p[-1]) * 7 + 'CDEFGAB'.index(p[0]); r = lambda x: round(x, 3)
VOW = {'Neh': 'e', 'neh': 'e', 'met': 'E', 'hin': 'I', 'mei': 'aI', 'nen': '@', 'Leib,': 'aI', 'mein': 'aI', "mein'": 'aI', 'Blut': 'u', 'Blut,': 'u', 'um': 'U', "uns'": 'U', 'rer': '@', 'Lie': 'i', 'be': '@', 'Wil': 'I', 'len!': '@', 'auf': 'aU', 'dass': 'a', 'ihr': 'i', 'ge': '@', 'denkt!': 'E'}
WHICH = {'first': [0, 0, 1, 1, 2, 2, 3, 3, 4, 5, 6, 4], 'second': [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 6, 7]}  # each sung word -> its entry in text.words
out = []
for st in d['text']['statements']:
    p = st['passage']; bars = [b for b in d['bars'] if b['passage'] == p]; b0 = bars[0]['bar']; S = 0; B = []
    for b in bars: B.append([*b['time'], b['keyFifths'], b['quarterBpm'], S]); S += b['time'][0]
    clefs = {}; where = {}  # where: (bar, midi) -> [(beat, staff)] as printed, since the hands sometimes share a staff
    for part in E.parse(str(X / f'parsifal-grail-{p}.musicxml')).getroot().findall('part'):
        for m in part.findall('measure'):
            t = 0
            for e in m:
                if e.tag == 'attributes':
                    for c in e.findall('clef'):
                        k = {'G': 'treble', 'F': 'bass'}[c.findtext('sign')] + ('8' if c.findtext('clef-octave-change') == '-1' else '')
                        clefs.setdefault((part.get('id'), int(c.get('number', 1))), []).append([int(m.get('number')), t / 480, k])
                elif e.tag == 'backup': t -= int(e.findtext('duration'))
                elif e.tag == 'note' and part.get('id') == 'P3' and e.find('pitch') is not None:
                    ch = e.find('chord') is not None; t0 = last if ch else t; q = e.find('pitch')
                    k = 12 * (int(q.findtext('octave')) + 1) + [0, 2, 4, 5, 7, 9, 11]['CDEFGAB'.index(q.findtext('step'))] + int(q.findtext('alter') or 0)
                    where.setdefault((int(m.get('number')), k), []).append((t0 / 480, int(e.findtext('staff')))); last = t0
                    if not ch: t += int(e.findtext('duration'))
                elif e.tag == 'forward' or (e.tag == 'note' and e.find('chord') is None): t += int(e.findtext('duration'))
    pno = {'pianoR': [], 'pianoL': []}; o0 = min(b for b, _ in where) - b0
    for l in d['lines']:
        if l['kind'] == 'piano':
            for n in l['notes']:
                if n['passage'] != p: continue
                w = where[n['bar'] + o0, n['midi']]; near = min(w, key=lambda v: (abs(v[0] - n['beat']), v[1] != (1 if l['id'] == 'pianoR' else 2)))
                assert abs(near[0] - n['beat']) < (n['len'] if n.get('marks') else .01), (n, w); pno['pianoR' if near[1] == 1 else 'pianoL'].append(n)
    for v in pno.values(): v.sort(key=lambda n: (n['bar'], n['beat'], n['midi']))
    order = [l for l in d['lines'] if l['kind'] == 'voice' and l['passage'] == p] + [l for l in d['lines'] if l['kind'] == 'piano']
    first = min(c[0][0] for c in clefs.values()); lines = []
    for l, key in zip(order, [('P1', 1), ('P2', 1), ('P3', 1), ('P3', 2)]):
        src = pno[l['id']] if l['kind'] == 'piano' else l['notes']; ns = []; sy = {}; me = []; word = 0
        for i, n in enumerate(src):
            tied = n.get('tied'); snd = 0 if tied else n['len']; j = i + 1
            while not tied and l['kind'] == 'voice' and j < len(src) and src[j].get('tied'): snd += src[j]['len']; j += 1
            f = (2 if tied else 0) | (8 if 'trem' in n.get('marks', []) else 0) | (1 if j > i + 1 else 0); dy = n.get('dyn', .3)
            ns.append([n['bar'] - b0 + 1, r(n['beat']), r(n['len']), n['midi'], dia(n['pitch']), 0, '', f, r(snd), dy] + ([n['dynEnd']] if n.get('dynEnd', dy) != dy else []))
            if 'syllable' in n:
                s = n['syllable']; sy[i] = [s, int(n['wordGoesOn']), WHICH[p][word], VOW[s]]
                if not n['wordGoesOn']: word += 1
            elif n.get('melisma'): me.append(i)
        if l['kind'] == 'voice': assert word == len(WHICH[p]), (l['id'], word)
        cl = [[c[0] - first + 1, r(c[1]), c[2]] for c in clefs[key]]
        lines.append(dict(id=l['id'], name={'pianoR': 'Piano, right', 'pianoL': 'Piano, left', 'boyS': 'Boy sopranos', 'boyA': 'Boy altos'}.get(l['id'], l['name']), clef=cl[0][2], shift=0, tr=[[0, 0]], n=ns, r=[], d=[], sl=[], w=[], fm=[], cl=cl[1:], **({'sy': sy, 'me': me} if sy else {})))
    s = dict(bars=B, lines=lines, tempo=[[1, 'Sehr langsam.' if p == 'first' else None, None]] if p == 'first' else [], first=b0,
             text={**{k: st[k] for k in ('singers', 'german', 'english', 'words', 'older')}, 'notes': [d['text']['notes'][k] for k in st['notes']]})
    out.append(s); (O / f'{p}.js').write_text('const SCORE=' + json.dumps(s, ensure_ascii=False))
    print(p, [(l['id'], len(l['n']), l['clef'], l['cl']) for l in lines])
(here / 'grail-data.js').write_text('const GRAIL=' + json.dumps(out, separators=(',', ':'), ensure_ascii=False))
