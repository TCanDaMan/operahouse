"""python3 prototypes/finder/build.py [OUT_DIR]
Reads pieces.txt and moments.json, a copy of prototypes/moments/moments.json from the famous moments branch, whose checked facts win, writes pieces.json, and with OUT_DIR the folder to publish."""
import json, pathlib, re, shutil, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
STEP = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
def notes(s):
    bpm, *toks = s.split(); d = 1.0; out = []
    for t in toks:
        m = re.fullmatch(r'(r|([a-g])([#b]?)(\d))(?:/([\d.]+))?', t); assert m, t
        if m[5]: d = float(m[5])
        out.append([None if m[1] == 'r' else 12 * (int(m[4]) + 1) + STEP[m[2]] + {'#': 1, 'b': -1, '': 0}[m[3]], d])
    return {'bpm': int(bpm), 'notes': out, 'checked': ''}
cs = lambda s: [x.strip() for x in s.split(',') if x.strip()]
P = []
for line in (here / 'pieces.txt').read_text().splitlines():
    if not line or line[0] == '#': continue
    k, rest = line[:2], line[2:]
    if ';' in line and re.match(r'[a-z0-9]+-[a-z0-9-]+;', line):
        i, name, comp, work, year, where = line.split(';')
        P.append(dict(id=i, name=name, composer=comp, work=work, year=int(year), where=where, aka=[], sung=[], lang=[], words='', seen=[], about='', checked=False)); continue
    p = P[-1]
    if k == 'a ': p['aka'] = cs(rest)
    elif k == 'v ':
        who, lang, *w = rest.split(' ', 2); p['sung'] = cs(who); p['lang'] = [] if lang == 'none' else cs(lang); p['words'] = w[0] if w else ''
    elif k == 't ':
        a, mood, lead, pic = rest.split('/'); p['speed'], p['loud'], p['beat'], p['era'] = a.split(); p.update(mood=cs(mood), lead=cs(lead), pic=cs(pic))
    elif k == 's ':
        for s in rest.split(';'):
            t, y, m = s.split('~'); p['seen'].append(dict(title=t, year=int(y), medium=m, src=[]))
    elif k == 'n ': p['tune'] = notes(rest)
    elif k == 'b ': p['about'] = rest
    else: raise SystemExit('? ' + line)
ids = [p['id'] for p in P]; assert len(ids) == len(set(ids)), 'double id'
for p in P: assert p['about'] and p.get('mood') and p.get('pic'), p['id']
# the checked collection: same passage, its facts win; a new passage joins once it has traits in moments-traits.json (id -> speed, loud, beat, era, mood, lead, pic, same)
mf = here / 'moments.json'; tf = here / 'moments-traits.json'
if mf.exists():
    T = json.loads(tf.read_text()) if tf.exists() else {}; by = {p['id']: p for p in P}; left = []
    for m in json.loads(mf.read_text()):
        t = T.get(m['id'], {}); p = by.get(t.get('same', m['id']))
        if not p:
            if 'mood' not in t: left.append(m['id']); continue
            p = dict(id=m['id'], aka=[], sung=[], lang=[], words='', seen=[], about='', pic=[], lead=[]); P.append(p); by[p['id']] = p
        p.update({k: v for k, v in t.items() if k not in ('same', 'covers')})
        for a, b in (('name', 'name'), ('composer', 'composer'), ('work', 'work'), ('year', 'year'), ('where', 'where'), ('about', 'about'), ('words', 'words'), ('open', 'open')):
            if m.get(a): p[b] = m[a]
        if m.get('workEn') and m['workEn'] != m.get('work'): p['workEn'] = m['workEn']
        p['aka'] = list(dict.fromkeys(p['aka'] + m.get('aka', [])))
        flat = lambda t: re.sub(r'[^a-z0-9]', '', t.lower()); src = [flat(s['title']) for s in m.get('seen', [])] + t.get('covers', [])
        p['seen'] = m.get('seen', []) + [s for s in p['seen'] if not any(flat(s['title']) in x or x in flat(s['title']) for x in src)]
        if m.get('tune', {}).get('notes'): n = m['tune']['notes'][:]
        if m.get('tune', {}).get('notes'):
            while n[0][0] is None: n.pop(0)  # only the tune is played here, so no waiting for the accompaniment
            while n[-1][0] is None: n.pop()
            p['tune'] = dict(bpm=m['tune']['bpm'], notes=n, checked=m['tune'].get('checked', ''))
        p['checked'] = True
    if left: print('no traits yet:', *left)
(here / 'pieces.json').write_text('[\n' + ',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in P) + '\n]\n')
print(len(P), 'pieces,', sum('tune' in p for p in P), 'with a tune,', sum(any(s['src'] for s in p['seen']) for p in P), 'with checked places')
if len(sys.argv) > 1:
    out = pathlib.Path(sys.argv[1]).resolve(); shutil.rmtree(out, ignore_errors=True); (out / 'piano').mkdir(parents=True)
    for n in ('index.html', 'finder.js', 'engine.js', 'icons.js', 'pieces.json'): shutil.copy(here / n, out)
    for n in 'A1 A2 Ds3 A3 Ds4 A4 Ds5 A5 Ds6'.split():
        raw = subprocess.run(['git', 'show', f'69e3225:prototypes/study-mode/player/samples/piano/{n}.mp3'], cwd=here, capture_output=True, check=True).stdout
        subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-t', '5', '-af', 'afade=t=out:st=3.5:d=1.5', '-b:a', '96k', str(out / f'piano/{n}.mp3')], input=raw, check=True)
