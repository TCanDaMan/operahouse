"""The Flower Maidens' waltz, Act II, 24 bars: python3 build_garden.py OUT_DIR
Writes garden-data.js here, OUT_DIR/score.js for engrave/pack.py and OUT_DIR/score.musicxml to engrave.
Source: vocal score by Joseph Rubinstein, Schott, Mainz 1882, archive.org/details/parsifaleinbhn00wage, printed pages 137-138
(images n140, n141), read by eye from the scan. Bars are counted from "Leicht bewegt" = 1. In bars 21-24 the second group and
second chorus double the first, so they are not written out again. English is a draft guide, not checked by a scholar."""
import json, pathlib, re, sys
from fractions import Fraction as F
from xml.sax.saxutils import escape
O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); here = pathlib.Path(__file__).parent
NB = 24; BPM = 126  # the print only says "light and moving"; the number is ours
# notes: length pitch[+pitch] [=syllable] ; r rest ; ~ tied from the note before ; syllable- the word goes on ; =_ same syllable
CH = dict(
 c1='r Bb4=Komm\'! C5=_|r Bb4=Komm\'! C5=_|r Bb4=Hol- C5=der|Eb5=Kna- Db5=_ Bb4=be!|r Bb4=Komm\'! C5=_|r Bb4=Komm\'! C5=_|r Db5=Lass\' Bb4=_|C5=mich Db5=dir Eb5=_|2F5=blü- Db5=hen!|r F5=Komm\'! Db5=_|r F5=Dir Db5=zur|Ab5=Wonn\' G5=_ E5=und|G5=La- F5=_ C5=be|Db5=gilt Eb5=mein F5=_|Bb4=min- C5=ni- Db5=ges|r Bb4=Mü- C5=hen!|3r|3r|3r|3r|r Bb4=Komm\'! C5=_|r Bb4=Komm\'! C5=_|r Bb4=hol- C5=der|Eb5=Kna- Db5=_ Bb4=be!',
 c2='r F4=Komm\'! G4=_|r F4=Komm\'! G4=_|r F4=Hol- Gb4=der|2Ab4=Kna- G4=be!|r F4=Komm\'! G4=_|r F4=Komm\'! G4=_|r Ab4=Lass\' G4+Bb4=_|Ab4+C5=mich Bb4+Db5=dir C5+Eb5=_|2Db5+F5=blü- G4+Db5=hen!|r Db5+F5=Komm\'! G4+Db5=_|r Db5+F5=Dir Ab4+Db5=zur|2Db5=Wonn\' Bb4=und|2Ab4=La- Gb4=be|Ab4=gilt Bb4=mein C5=_|F4=min- G4=ni- Ab4=ges|r F4=Mü- G4=hen!|3r|3r|3r|3r|r F4=Komm\'! G4=_|r F4=Komm\'! G4=_|r F4=hol- Gb4=der|2Ab4=Kna- G4=be!',
 c3='r Db4=Komm\'! Eb4=_|r Db4=Komm\'! Eb4=_|r Db4=Hol- Eb4=der|2F4=Kna- Eb4=be!|r Db4=Komm\'! Eb4=_|r Db4=Komm\'! Eb4=_|r F4=Lass\' G4=_|Ab4=mich Bb4=dir C5=_|2Db5=blü- G4=hen!|r Db5=Komm\'! G4=_|r Db5=Dir Ab4=zur|2Bb4=Wonn\' C4=und|2Db4=La- Eb4=be|F4=gilt G4=mein Ab4=_|Db4=min- Eb4=ni- F4=ges|r Db4=Mü- Eb4=hen!|3r|3r|3r|3r|r Db4=Komm\'! Eb4=_|r Db4=Komm\'! Eb4=_|r Db4=hol- Eb4=der|2F4=Kna- Eb4=be!',
 f1='3r|3r|3r|3r|3Eb5=Komm\'!|3~Eb5|2~Eb5 Eb5=Oh|F5=hol- G5=_ Ab5=der|2Bb5=Kna- F5=be!|3r|3r|3r|3r|3r|3r|3r|3Ab5=Komm\',|2~Ab5 .5~Ab5 1/6~Ab5 1/6Bb5=_ 1/6Ab5=_|2G5=hol- .5~G5 1/6~G5 1/6Ab5=_ 1/6G5=_|2F5=_ 1/3F5=der 1/3G5=_ 1/3F5=_|2Eb5=Kna- Eb4=be!|3r|3r|3r',
 f2='3r|3r|3r|3r|3r|3r|3Eb5=Hol-|F5=_ G5=_ Ab5=der|3Bb5=Kna-|2~Bb5 F5=be,|r F5=dir Db5=zur|Ab5=Wonn\' G5=_ E5=und|G5=La- F5=_ C5=be|Db5=gilt Eb5=mein F5=_|Bb4=min- C5=ni- Db5=ges|2F5=Mü- G4=hen!|3r|3r|3r|3r|3Eb5=Hol-|3~Eb5|3~Eb5|Eb5=_ Db5=_ Bb4=der',
 f3='3r|3r|3r|3r|3r|3r|3r|3r|r F5=dir Db5=zur|3Bb5=La-|2~Bb5 F5=_|Ab5=_ G5=_ E5=_|G5=_ F5=_ C5=be|Db5=gilt Eb5=mein F5=_|Bb4=min- C5=ni- Db5=ges|2F5=Mü- G4=hen!|3r|3r|3r|3r|3Eb5=Hol-|3~Eb5|3~Eb5|Eb5=_ Db5=_ Bb4=der')
A = 'r Db4+F4+Bb4 Eb4+G4+C5'; B4 = 'r Db4+F4+Bb4 Eb4+Gb4+C5'
R1 = [A, A, B4, 'Eb5 Db5 Bb4', A, A, 'r F4+Ab4+Db5 G4+Bb4+Eb5', 'Ab4+C5+F5 Bb4+Db5+G5 C5+Eb5+Ab5', *['r Db5+F5+Bb5 G4+Db5+F5'] * 2, 'r Db5+F5+Bb5 Ab4+Db5+F5', 'Ab5 G5 E5', 'G5 F5 C5', 'F4+Ab4+Db5 G4+Bb4+Eb5 Ab4+C5+F5', 'Db4+F4+Bb4 Eb4+G4+C5 F4+Ab4+Db5', A,
 '3Ab5', '2~Ab5 .5~Ab5 1/6~Ab5 1/6Bb5 1/6Ab5', '2G5 .5~G5 1/6~G5 1/6Ab5 1/6G5', '2F5 .5~F5 1/6~F5 1/6G5 1/6F5', '3Eb5', '~Eb5 2r', B4, 'Eb5 Db5 Bb4']
R2 = {4: '2F4+Ab4 Eb4+G4', 12: '2Bb4+Db5 G4+Bb4', 13: 'Ab4 F4+Ab4 Gb4', 17: '2C5+Eb5 Ab4+C5', 18: '2C5+Eb5 C5+Eb5', 19: 'Bb4+Db5 G4 Bb4+Db5', 20: 'Ab4+C5 Ab4 G4+Bb4', 21: A, 22: A, 24: '2F4+Ab4 Eb4+G4'}
G = '2Ab3 Eb3'; E_ = '2Eb3 Bb2'
L1 = [G, G, G, '2Bb2 Eb3', G, G, G, 'C3 Bb2 Ab2', E_, E_, E_, '2Bb2 C3', '2Db3 Eb3', 'F3 Db3 Bb2', 'Eb3 Db3 Bb2', '2Eb3 1/3~Eb3 1/3F3 1/3G3',
 G, 'Ab3+C4+Eb4 .5~Ab3 G3 .5Gb3', 'Fb3 Bb3 Eb3', 'D3 Cb4 Db3', G, G, G, '2Bb2 Eb3']
L2 = {1: '3Ab2', 2: '3~Ab2', 3: '2~Ab2 r', 5: '3Ab2', 6: '3~Ab2', 7: '3Ab2', 8: '~Ab2 2r', 9: '3Eb2', 10: '3~Eb2', 11: '3Eb2', 12: '3~Eb2', 13: '3Eb2', 14: '3~Eb2', 15: '3Eb2', 16: '~Eb2 2r', 17: '3Ab2', 18: '3~Ab2', 19: '3Ab2', 20: '3~Ab2', 21: 'Ab2+C3 2Ab2', 22: '3~Ab2', 23: '~Ab2 2r'}
L3 = {17: 'r 2C4+Eb4', 18: 'r 2C4+Eb4', 19: '2Fb3 r', 20: '2D3 r'}  # the repeated chord of bar 18 is written plainly
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); KEY = {'B', 'E', 'A', 'D'}
midi = lambda p: 12 * (int(p[-1]) + 1) + PC[p[0]] - p.count('b'); dia = lambda p: int(p[-1]) * 7 + 'CDEFGAB'.index(p[0])
def parse(s, where):
    t = F(0); out = []
    for k in s.split():
        m = re.match(r"(1/\d+|\d*\.\d+|\d(?=[A-Gr~]))?(~)?(r|[A-G][^=]*)(?:=(.+))?$", k); assert m, (where, k)
        L = F(m[1]) if m[1] else F(1); out.append(dict(t=t, len=L, tied=bool(m[2]), p=[] if m[3] == 'r' else m[3].split('+'), syl=m[4])); t += L
    assert t == 3, (where, s, t); return out
W = "Komm'! holder Knabe! Lass' mich dir blühen! Dir zur Wonn' und Labe gilt mein minniges Mühen!".split()
TEXT = dict(german=' '.join(W), english='Come, fair boy! Let me bloom for you! My loving care is meant for your delight and refreshment!',
 words=[["Komm'!", 'come! (sung again and again)'], ['holder', 'fair, lovely, sweet: an old poetic word'], ['Knabe', 'boy, youth'], ["Lass'", 'let'], ['mich', 'me'], ['dir', 'for you'], ['blühen', 'bloom, blossom'], ['Dir', 'for you'], ['zur', 'to the, for the'], ["Wonn'", 'delight, bliss (short for Wonne)'], ['und', 'and'], ['Labe', 'refreshment, comfort'], ['gilt', 'is meant for'], ['mein', 'my'], ['minniges', 'loving, tender: a deliberately antique word, from the courtly love poets’ “Minne”'], ['Mühen', 'effort, care']], older={}, notes=[], ids=list(range(len(W))))
norm = lambda w: re.sub(r"[^a-zäöüß]", '', w.lower()); IDX = {}
for i, w in enumerate(W): IDX.setdefault(norm(w), i)
IDX['oh'] = 0
VOW = dict(zip("komm hol der kna be lass mich dir blü hen zur wonn und la gilt mein min ni ges mü oh".split(), "O O @ a @ a I i y @ U O U a I aI I I @ y o".split()))
B = [[3, 4, -4, BPM, i * 3.0] for i in range(NB)]
def level(b, solo): return (.5 if solo else .36) + (.12 if 8 <= b <= 14 else 0)
def voice(id_, name, s, solo):
    bars = [parse(x, (id_, i + 1)) for i, x in enumerate(s.split('|'))]; assert len(bars) == NB, (id_, len(bars)); return id_, name, bars
V = [voice(i, n, CH[i], i[0] == 'f') for i, n in (('f1', 'Flower 1'), ('f2', 'Flower 2'), ('f3', 'Flower 3'), ('c1', 'Chorus, high'), ('c2', 'Chorus, middle'), ('c3', 'Chorus, low'))]
P = {}
for hand, layers in (('pianoR', (dict(enumerate(R1, 1)), R2)), ('pianoL', (dict(enumerate(L1, 1)), L2, L3))): P[hand] = [[parse(l[b], (hand, b)) if b in l else None for b in range(1, NB + 1)] for l in layers]
r3 = lambda x: round(float(x), 3); lines = []
def pack(layers, sung, solo):
    """one line's notes: ties sound from their first note"""
    ns = []; last = {}
    for b in range(NB):
        for v, bars in enumerate(layers):
            for e in bars[b] or []:
                for p in e['p']:
                    at = b * 3 + e['t']; n = [b + 1, r3(e['t']), r3(e['len']), midi(p), dia(p), 0, '', (0 if sung else 128 if v else 256), r3(e['len']), round(level(b + 1, solo) if sung else .3, 2)]
                    k = (v, n[3]); q = last.get(k)
                    if e['tied']:
                        o, end, src = q; assert end == at, ('tie', b + 1, p); o[8] = r3(o[8] + float(e['len'])); o[7] |= 1; n[8] = 0; n[7] |= 2; last[k] = (o, at + e['len'], src)
                    else: last[k] = (n, at + e['len'], e)
                    ns.append((at, n, e, p))
    ns.sort(key=lambda x: (x[0], x[1][3])); return ns
for id_, name, bars in V:
    ns = pack([bars], True, id_[0] == 'f'); sy = {}; me = []; pend = []; seen = None
    for i, (at, n, e, p) in enumerate(ns):
        if not e['syl'] or seen is e: continue
        seen = e
        if e['syl'] == '_': me.append(i); continue
        w = e['syl']; pend.append((i, w))
        if w[-1] != '-':
            word = IDX[norm(''.join(x.rstrip('-') for _, x in pend))]
            for j, (k, x) in enumerate(pend): sy[k] = [x.rstrip('-'), int(x[-1] == '-'), word, VOW[norm(x)]]
            pend = []
    assert not pend, (id_, pend)
    lines.append(dict(id=id_, name=name, clef='treble', shift=0, tr=[[0, 0]], n=[n for _, n, _, _ in ns], r=[], d=[], sl=[], w=[], fm=[], cl=[], sy=sy, me=me))
for id_, name, clef in (('pianoR', 'Piano, right', 'treble'), ('pianoL', 'Piano, left', 'bass')):
    lines.append(dict(id=id_, name=name, clef=clef, shift=0, tr=[[0, 0]], n=[n for _, n, _, _ in pack(P[id_], False, False)], r=[], d=[], sl=[], w=[], fm=[], cl=[]))
s = dict(bars=B, lines=lines, tempo=[[1, 'Leicht bewegt.', None]], first=1, stage=[], text=[TEXT])
(O / 'score.js').write_text('const SCORE=' + json.dumps(s, ensure_ascii=False)); (here / 'garden-data.js').write_text('const GARDEN=' + json.dumps(s, separators=(',', ':'), ensure_ascii=False))
# ---------- MusicXML
DIV = 24; TY = {F(3): ('half', 1), F(2): ('half', 0), F(1): ('quarter', 0), F(1, 2): ('eighth', 0), F(1, 3): ('eighth', 0), F(1, 6): ('16th', 0)}
ALT = lambda p: -1 if 'b' in p else 0
def bar_xml(layers, b, staff=None, sung=False):
    x = []; first = True
    for v, bars in enumerate(layers):
        evs = bars[b]
        if evs is None: continue
        if not first: x.append(f'<backup><duration>{3*DIV}</duration></backup>')
        first = False; whole = len(evs) == 1 and not evs[0]['p']
        for k, e in enumerate(evs):
            d = int(e['len'] * DIV); ty, dot = TY[e['len']]; tr = e['len'] in (F(1, 3), F(1, 6)); st = f'<staff>{staff}</staff>' if staff else ''; vo = f'<voice>{(staff or 1)*4-3+v}</voice>'
            stem = f'<stem>{"up" if v == 0 else "down"}</stem>' if any(l[b] for l in layers[1:]) else ''
            if not e['p']:
                if v: x.append(f'<forward><duration>{d}</duration>{vo}{st}</forward>'); continue
                x.append(f'<note><rest{" measure=\"yes\"" if whole else ""}/><duration>{d}</duration>{vo}' + ('' if whole else f'<type>{ty}</type>') + st + '</note>'); continue
            after = [y for y in (evs[k + 1:] or (bars[b + 1] if b + 1 < NB and bars[b + 1] else []))][:1]
            for c, p in enumerate(e['p']):
                on = after and after[0]['tied'] and p in after[0]['p']; off = e['tied']
                ties = ('<tie type="stop"/>' if off else '') + ('<tie type="start"/>' if on else ''); td = ('<tied type="stop"/>' if off else '') + ('<tied type="start"/>' if on else '')
                q = [f'<note>{"<chord/>" if c else ""}<pitch><step>{p[0]}</step>' + (f'<alter>{ALT(p)}</alter>' if ALT(p) else '') + f'<octave>{p[-1]}</octave></pitch><duration>{d}</duration>{ties}{vo}<type>{ty}</type>' + '<dot/>' * dot]
                if tr: q.append('<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification>')
                q.append(stem + st)
                if not c and e['len'] < 1:
                    grp = [j for j, y in enumerate(evs) if y['len'] < 1 and y['p']]; run = [j for j in grp if evs[j]['t'] // 1 == e['t'] // 1]
                    if len(run) > 1: q.append(f'<beam number="1">{"begin" if k == run[0] else "end" if k == run[-1] else "continue"}</beam>')
                if tr and not c:
                    run = [j for j, y in enumerate(evs) if y['len'] == e['len']]; td += '<tuplet type="start" bracket="no"/>' if k == run[0] else '<tuplet type="stop"/>' if k == run[-1] else ''
                if td: q.append(f'<notations>{td}</notations>')
                if sung and not c and e['syl'] and e['syl'] != '_': q.append(f'<lyric><syllabic>{"begin" if e["syl"][-1] == "-" else "single"}</syllabic><text>{escape(e["syl"].rstrip("-"))}</text></lyric>')
                x.append(''.join(q) + '</note>')
    return ''.join(x)
att = lambda cl: f'<attributes><divisions>{DIV}</divisions><key><fifths>-4</fifths></key><time><beats>3</beats><beat-type>4</beat-type></time>{cl}</attributes>'
cl = lambda k, n='': f'<clef{n}><sign>{"G" if k == "t" else "F"}</sign><line>{2 if k == "t" else 4}</line></clef>'
x = ['<?xml version="1.0" encoding="UTF-8"?><score-partwise version="4.0"><part-list>'] + [f'<score-part id="{i}"><part-name>{n}</part-name></score-part>' for i, n, _ in V] + ['<score-part id="pf"><part-name>Piano</part-name></score-part></part-list>']
for id_, n, bars in V: x += [f'<part id="{id_}">'] + [f'<measure number="{b+1}">{att(cl("t")) if not b else ""}{bar_xml([bars], b, None, True)}</measure>' for b in range(NB)] + ['</part>']
x += ['<part id="pf">'] + [f'<measure number="{b+1}">{att("<staves>2</staves>" + cl("t", " number=\"1\"") + cl("b", " number=\"2\"")) if not b else ""}{bar_xml(P["pianoR"], b, 1)}<backup><duration>{3*DIV}</duration></backup>{bar_xml(P["pianoL"], b, 2)}</measure>' for b in range(NB)] + ['</part></score-partwise>']
(O / 'score.musicxml').write_text(''.join(x)); print([(l['id'], len(l['n'])) for l in lines])
# the chorus and the piano are the same music: every beat of the chorus must be in the piano's chord
for b in list(range(1, 17)) + [21, 22, 23, 24]:
    for l in lines[3:6]:
        for n in l['n']:
            if n[0] == b:
                pf = {m[3] % 12 for q in lines[6:] for m in q['n'] if m[0] == b and m[1] <= n[1] + .01 < m[1] + m[2]}
                if n[3] % 12 not in pf: print('not in the piano:', b, l['id'], n[1], n[3], sorted(pf))
