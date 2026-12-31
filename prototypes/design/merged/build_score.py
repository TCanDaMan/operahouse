"""Pack the Study thread's prelude data for the page: python3 build_score.py parsifal-prelude.json > score-data.js"""
import json, sys
d = json.load(open(sys.argv[1])); L = 'CDEFGAB'; A = {'': 0, 'b': 1, '=': 2, '#': 3, 'bb': 4, 'x': 5}
def dia(p):
    return int(p[-1]) * 7 + L.index(p[0])
def r(x): return round(x, 3)
def crook(n):
    p = n['written']; return n['midi'] - (12 * (int(p[-1]) + 1) + [0, 2, 4, 5, 7, 9, 11][L.index(p[0])] + {'': 0, 'b': -1, '#': 1, 'bb': -2, '##': 2, 'x': 2}[p[1:-1]])
def crooks(ns):
    # how far the player sounds from what is on the page, listed where it changes: [note index, semitones]
    o = []
    for i, n in enumerate(ns):
        if not o or o[-1][1] != crook(n): o.append([i, crook(n)])
    return o
out = {'bars': [[b['time'][0], b['time'][1], b['keyFifths'], b['quarterBpm'], b['start']] for b in d['bars']], 'lines': []}
for l in d['lines']:
    ns = []
    for n in l['notes']:
        m = n.get('marks') or []
        f = (1 if n.get('tie') else 0) | (2 if n.get('tied') else 0) | (4 if '^' in m else 0) | (8 if 'trem' in m else 0) | (16 if 'tr' in m else 0) | (32 if 'pizz' in m else 0) | (64 if n.get('in64') else 0) | ({'a': 128, 'b': 256}.get(n.get('div'), 0))
        ns.append([n['bar'], r(n['beat']), r(n['len']), n['midi'], dia(n['written']), A[n.get('acc') or ''], n['value'], f, r(n.get('sounds') or 0), n['dyn']] + ([n['dynEnd']] if n.get('dynEnd', n['dyn']) != n['dyn'] else []))
    at = {n['id']: i for i, n in enumerate(l['notes'])}
    out['lines'].append({'id': l['id'], 'name': l['name'], 'clef': l['clef'], 'shift': l['keyShift'], 'tr': crooks(l['notes']), 'n': ns,
                         'r': [[x['bar'], r(x['beat']), x['value']] for x in l['rests']], 'd': [[x['bar'], r(x['beat']), x['mark']] for x in l['dynamics']],
                         'sl': [[at[x['from']], at[x['to']]] for x in l['slurs']], 'w': [[x['bar'], r(x['beat']), x['text']] for x in l['words']],
                         'fm': [[x['bar'], r(x['beat'])] for x in l['fermatas']], 'cl': [[x['bar'], r(x['beat']), x['clef']] for x in l['clefs']]})
out['tempo'] = [[x['bar'], x['text'], x.get('equal')] for x in d['tempoWords']]
print('const SCORE=' + json.dumps(out, separators=(',', ':'), ensure_ascii=False))
