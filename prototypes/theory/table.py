import pathlib
from chord import read
def table(f=pathlib.Path(__file__).parent/'prelude.txt'):
    keys,ch,free=[],[],False # free: under "key B T -" chords have no numeral
    for l in open(f):
        l=l.split('#  ')[0].strip()
        if not l or l[0]=='#':continue
        w=l.split()
        if w[0]=='key':keys.append((int(w[1]),float(w[2]),w[3]));free=w[3]=='-';continue
        if w[2] not in '-.':read(w[2]);assert len(w)==(3 if free else 4),l
        ch.append((int(w[0]),float(w[1]),w[2],w[3] if len(w)>3 else ''))
    assert [c[:2] for c in ch]==sorted(c[:2] for c in ch);assert len({c[:2] for c in ch})==len(ch);return keys,ch
