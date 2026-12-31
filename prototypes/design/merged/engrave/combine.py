"""Verovio can't time a tuplet inside a tuplet, so bars come from the MuseScore export, except where that one respells the horns and trumpets.
python3 combine.py SCORE.musicxml SCORE-musescore.musicxml > both.musicxml"""
import sys
from lxml import etree as E
a, b = (E.parse(p) for p in sys.argv[1:3]); A = {p.get('id'): p for p in a.getroot().findall('part')}; n = 0
sig = lambda m: [(x.findtext('pitch/step'), x.findtext('pitch/octave')) for x in m.findall('note')]
for p in b.getroot().findall('part'):
    if p.get('id')[:2] not in ('hn', 'tp'): continue
    for m, k in zip(list(p.findall('measure')), A[p.get('id')].findall('measure')):
        if sig(m) != sig(k) or E.tostring(m.find('attributes') if m.find('attributes') is not None else E.Element('x')) != E.tostring(k.find('attributes') if k.find('attributes') is not None else E.Element('x')):
            n += 1; print(p.get('id'), m.get('number'), end='; ', file=sys.stderr); p.replace(m, E.fromstring(E.tostring(k)))
print(n, 'bars swapped', file=sys.stderr)
b.write(sys.stdout.buffer, encoding='utf-8', xml_declaration=True)
