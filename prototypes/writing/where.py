"""Where am I: Neon's texts (neon-output-4-act1..3.json, after the corrections in where-fixes.json) and the places where a
tune was found, note for note, in our own data -> surface/where.js. Run: python3 prototypes/writing/where.py"""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent
# scene: [first bar, last bar, tune]. Found by exact steps and rhythm (piano's outer voices, singers, bells), each at its first length
# or evenly longer. Only sure places are listed, so a tune can also sound where nothing is named.
T = {'act1': {
 'Prelude': [[1,6,'open'],[9,15,'open'],[20,25,'open'],[28,34,'open'],[39,43,'grail'],[44,55,'faith'],[56,59,'grail'],[60,77,'faith'],[80,94,'open']],
 'Morning in the forest': [[6,7,'grail'],[11,23,'faith'],[26,29,'grail'],[202,208,'fool']],
 'Gurnemanz’s story': [[186,187,'grail'],[188,194,'open'],[328,329,'grail'],[330,331,'open'],[335,346,'fool']],
 'The walk to the Grail castle': [[13,14,'grail'],[79,85,'bells'],[89,90,'grail'],[91,95,'bells'],[101,104,'bells'],[109,112,'bells'],[129,132,'bells'],[158,171,'faith']],
 'Amfortas’s lament': [[88,89,'grail'],[91,97,'open'],[149,154,'fool'],[161,162,'grail']],
 'The Grail is uncovered': [[1,6,'open'],[9,15,'open'],[20,25,'open'],[28,30,'open'],[132,134,'grail'],[135,135,'faith']],
 'Everyone leaves': [[2,13,'faith'],[39,42,'grail'],[43,61,'bells'],[80,83,'fool'],[88,92,'bells']]},
 'act2': {'Klingsor’s castle': [[261,262,'grail']], 'The maidens’ waltz': [[46,55,'waltz'],[66,73,'waltz']], 'The maidens quarrel': [[1,16,'waltz'],[111,114,'waltz']], 'After the kiss': [[55,57,'open']]},
 'act3': {'Parsifal comes back': [[14,15,'open'],[22,23,'open'],[90,91,'grail'],[94,95,'open']],
 'Good Friday': [[50,53,'faith'],[81,86,'meadow'],[109,110,'open'],[241,242,'bells']],
 'Titurel’s funeral': [[11,26,'bells'],[85,94,'bells'],[141,142,'open']],
 'Parsifal heals Amfortas': [[73,74,'open'],[96,99,'open'],[107,109,'faith'],[118,119,'open']]}}
# name, then its first notes for the little drawing: [start, length, pitch]
N = {'open': ('Opening tune', [[0,1.5,56],[1.5,1,60],[2.5,1.25,63],[3.75,1.75,65],[5.5,1,67],[6.5,.5,68],[7,1,67]]),
 'grail': ('Grail tune', [[0,2,63],[2,1.5,65],[3.5,2.5,68],[6,.5,70],[6.5,.5,72],[7,.5,73],[7.5,2.5,75]]),
 'faith': ('Faith tune', [[0,1,63],[1,1,68],[2,1,67],[3,1,65],[4,2,63],[6,1,65],[7,2,67]]),
 'fool': ('Pure fool tune', [[0,1,69],[1,2,70],[3,2,64],[5,1,72],[6,2,65]]),
 'bells': ('Bells', [[0,1,60],[1,1,55],[2,1,57],[3,1,52]]),
 'waltz': ('Waltz tune', [[0,1,70],[1,2,72],[3,1,70],[4,2,72],[6,1,70],[7,1,72],[8,1,75],[9,1,73],[10,2,70]]),
 'meadow': ('Meadow tune', [[0,1,83],[1,1.5,78],[2.5,.5,75],[3,1,80],[4,1,75],[5,.5,83]])}
W, words = {}, {}
fix = json.loads((H / 'where-fixes.json').read_text())
for a in ('act1', 'act2', 'act3'):
    f = H / f'neon-output-4-{a}.json'; d = json.loads(f.read_text()) if f.exists() else {}
    for k, v in fix.get(a, {}).items():
        for b, t in v.items():
            if b == 'scene': d.setdefault(k, {})['scene'] = t
            else: d.setdefault(k, {}).setdefault(b, {}).update(t)
    words |= d.pop('TUNES', {})
    W[a] = {k: {'t': v.get('scene', ''), 'm': {b: [x['who'], x.get('now', '')] for b, x in v.items() if b != 'scene'}} for k, v in d.items()}
    for k, u in T[a].items(): W[a].setdefault(k, {'t': '', 'm': {}})['u'] = u
words |= fix.get('TUNES', {})
import re
curl = lambda t: re.sub(r'"([^"]*)"', '“\\1”', t).replace("'", '’')
words = {k: curl(v) for k, v in words.items()}
for d in W.values():
    for v in d.values(): v['t'] = curl(v['t']); v['m'] = {b: [curl(x) for x in m] for b, m in v['m'].items()}
(H.parent / 'design/surface/where.js').write_text('/* Who is on stage, what happens and which tune sounds, scene by scene. Texts by Gemini 4 Neon, checked against the score. Made by prototypes/writing/where.py */\n'
 + 'const TUNES=' + json.dumps({k: [n, words.get(k, ''), s] for k, (n, s) in N.items()}, ensure_ascii=False, separators=(',', ':')) + '\nconst WHERE=' + json.dumps(W, ensure_ascii=False, separators=(',', ':')) + '\n')
