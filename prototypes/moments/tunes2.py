"""Second round of tunes, read from old printed scores. Imported by make.py: TUNES[id] = arguments of tune().
Chords and basses marked (score) were read too; the rest of the accompaniment is a plain filling-in of the printed harmony."""
from fractions import Fraction as F
IA = 'https://archive.org/details/'
FIG = IA + 'diehochzeitdesfi1910moza'
TUNES = {
# full score, Ricordi 1926, pages 328-330: women's choir, then Calaf, then the orchestra. Bass (score).
'puccini-turandot-nessun-dorma': dict(bpm=58, by='violins*', checked=IA + 'giacomopuccinitu0000vari', bar=None,
  text='r/.5 D4/.5 E4/.5 F#4/.5 E4/.5 D4/.5 E4/.75 C#4/.25 | B3/2 | B3/.5 E4/.5 F#4/.5 G4/.5 F#4/.5 E4/.5 F#4/.75 D4/.25 | C#4/1 D4/1 r/.5 E4/.5 F#4/.5 G4/.5 | A4/2 A4/.5 A4/.5 A4/.75 F#4/.25 | F#4/2 F#4/.5 F#4/.5 F#4/.75 D4/.25 | A3/1.5 A3/.5 A3/.5 A3/.5 E4/.75 C#4/.25 | D4/3 B3/.75 D4/.25 | G4/3 D4/.75 B4/.25 | A4/4 | B4/3',
  under=[
   ('violins', 'r/.5 D4/.5 E4/.5 F#4/.5 E4/.5 D4/.5 E4/.75 C#4/.25 | B3/2 | B3/.5 E4/.5 F#4/.5 G4/.5 F#4/.5 E4/.5 F#4/.75 D4/.25 | C#4/1 D4/1 r/2 | A5/2 A5/.5 A5/.5 A5/.75 F#5/.25 | F#5/2 F#5/.5 F#5/.5 F#5/.75 D5/.25 | A4/.5 F#4/.5 F#4/.5 E4/.5 D4/.5 C#4/.5 C#4/1 | r/.5 G3/.5 B3/.5 D4/.5 G4/.5 D4/.5 G4/.5 B4/.5 | D5/.5 G4/.5 B4/.5 D5/.5 G5/.5 D5/.5 G5/.75 B5/.25 | r/.5 D5/.5 E5/.5 F#5/.5 E5/.5 D5/.5 E5/.75 C#5/.25 | B4/3'),
   ('horn', 'r/4 | r/2 | r/4 | r/2.5 E4/.5 F#4/.5 G4/.5 | A4/2 A4/.5 A4/.5 A4/.75 F#4/.25 | F#4/2 F#4/.5 F#4/.5 F#4/.75 D4/.25 | A3/1.5 A3/.5 A3/.5 A3/.5 E4/.75 C#4/.25 | D4/3 B3/.75 D4/.25 | G4/3 D4/.75 B4/.25 | A4/4 | r/3'),
   ('violas', 'A3/4 | D4/2 | B3/4 | G3/3 C#4/1 | D4/4 | B3/4 | F#3/2 G3/2 | B3/4 | B3/4 | A4/3 A4/1 | G4/3'),
   ('celli', 'F#3/3 A3/1 | G3/1 F#3/1 | G3/3 B3/1 | E3/4 | A3/4 | G3/3 G3/1 | D3/2 C#3/2 | D3/4 | D3/4 | F#3/3 A3/1 | D3/3'),
   ('trombone', 'r/4 | r/2 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/.5 D4/.5 E4/.5 F#4/.5 E4/.5 D4/.5 E4/.75 C#4/.25 | B3/3'),
   ('basses', 'D2/3 F#2/1 | G2/1 F#2/1 | E2/3 G2/1 | A2/1 B2/1 C#3/1 A2/.5 G2/.5 | F#2/4 | E2/3 G2/1 | A2/4 | G2/4 | G2/4 | D2/3 F#2/1 | G2/3'),
   ('timpani', 'r/4 | r/2 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | D3/1 r/2 F#3/1 | G2/3')]),
# vocal score, Peters, pages 226-227: the Count, the Countess, everybody. Chords and bass (score).
'mozart-figaro-perdono': dict(bpm=63, by='violins*', checked=FIG, bar=4,
  text='D3/.5 B3/.5 | B3/2 A3/1 G3/1 | G3/1 F#3/1 r/1 D3/.5 C4/.5 | C4/2 B3/1 A3/1 | A#3/1 B3/1 r/1 G4/.5 D5/.5 | D5/2 E5/1.5 E5/.5 | C5/1 B4/1 r/1 G4/.5 D5/.5 | D5/2 E5/1.5 E5/.5 | C5/3 B4/1 | C5/1.25 D5/.25 E5/.25 C5/.25 B4/1 A4/1 | G4/3 G4/1 | D5/2 E5/1.5 E5/.5 | C5/1 B4/1 r/1 G4/1 | D5/2 E5/1.5 E5/.5 | C5/3 B4/1 | C5/1.25 D5/.25 E5/.25 C5/.25 B4/1 A4/1 | G4/3',
  under=[
   ('celli', 'D3/.5 B3/.5 | B3/2 A3/1 G3/1 | G3/1 F#3/1 r/1 D3/.5 C4/.5 | C4/2 B3/1 A3/1 | A#3/1 B3/1 r/2 | B3/2 C4/2 | D4/1 E4/1 r/2 | B3/2 C4/2 | D4/3 E4/1 | C4/2 D4/2 | B3/3 B3/1 | G3/2 C4/2 | A3/1 G3/1 r/1 G3/1 | G3/2 C4/2 | A3/3 G3/1 | E4/2 D4/1 C4/1 | B3/3'),
   ('oboe', 'r/1 | r/4 | r/4 | r/4 | r/3 G4/.5 D5/.5 | D5/2 E5/1.5 E5/.5 | C5/1 B4/1 r/1 G4/.5 D5/.5 | D5/2 E5/1.5 E5/.5 | C5/3 B4/1 | C5/1.25 D5/.25 E5/.25 C5/.25 B4/1 A4/1 | G4/3 r/1 | r/4 | r/4 | r/4 | r/4 | r/4 | r/3'),
   ('violins', 'r/1 | D4/4 | D4/2 r/2 | D4/4 | D4/2 r/2 | G4/4 | F#4/1 G4/1 r/2 | G4/4 | F#4/3 G4/1 | A4/2 G4/1 F#4/1 | G4/3 G4/1 | D5/2 E5/1.5 E5/.5 | C5/1 B4/1 r/1 G4/1 | D5/2 E5/1.5 E5/.5 | C5/3 B4/1 | C5/1.25 D5/.25 E5/.25 C5/.25 B4/1 A4/1 | G4/3'),
   ('clarinet', 'r/1 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/3 D4/1 | G4/2 G4/1.5 G4/.5 | F#4/1 G4/1 r/1 G4/1 | G4/2 G4/1.5 G4/.5 | F#4/3 G4/1 | A4/1.25 B4/.25 C5/.25 A4/.25 G4/1 F#4/1 | G4/3'),
   ('violas', 'r/1 | G3/2 C4/1 B3/1 | B3/1 A3/1 r/2 | A3/2 G3/1 F#3/1 | F#3/1 G3/1 r/2 | D4/2 E4/2 | A3/1 B3/1 r/2 | D4/2 E4/2 | A3/3 B3/1 | A3/2 B3/1 C4/1 | D4/3 B3/1 | G3/2 C4/1.5 C4/.5 | A3/1 G3/1 r/1 B3/1 | G3/2 C4/1.5 C4/.5 | A3/3 G3/1 | E4/2 D4/1 C4/1 | B3/3'),
   ('basses', 'r/1 | G2/4 | D3/2 r/2 | D3/4 | G2/2 r/2 | r/4 | r/4 | r/4 | r/4 | r/4 | G2/3 G2/1 | B2/2 C3/1.5 C3/.5 | D3/1 E3/1 r/1 E3/1 | B2/2 C3/1.5 C3/.5 | D3/3 E3/1 | C3/2 D3/1 D3/1 | G2/3')]),
# vocal score, Peters, pages 166-167: Susanna (oboe) and the Countess (clarinet) read the letter back. Chords and bass (score).
'mozart-figaro-sullaria': dict(bpm=76, by='oboe*', checked=FIG, bar=3,
  text='Bb4/1.5 C5/1.5 | D5/.5 Bb4/.5 F5/.5 Eb5/.5 C5/.5 A4/.5 | Bb4/1.5 Bb4/.5 D5/.5 F5/.5 | Eb5/.5 C5/.5 F5/.5 D5/.5 Bb4/.5 F5/.5 | C5/1.5 C5/.5 Eb5/.5 G5/.5 | F5/.5 D5/.5 Bb4/.5 F4/.5 G4/.5 A4/.5 | Bb4/.5 Bb4/.5 r/1 C5/.5 C5/.5 | D5/.5 Bb4/.5 F5/.5 Eb5/.5 C5/.5 F5/.5 | D5/.5 Bb4/.5 F5/.5 Eb5/.5 C5/.5 F5/.5 | D5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 C5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 | D5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 C5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 | D5/1.5 D5/.5 Eb5/.5 F5/.5 | G5/1.5 Eb5/1 D5/.5 | C5/1.5 F5/1.5 | D5/1.5 D5/.5 Eb5/.5 F5/.5 | G5/1.5 Bb5/.5 G5/.5 Eb5/.5 | C5/1.5 F5/1.5 | Bb4/2',
  under=[
   ('oboe', 'Bb4/1.5 C5/1.5 | D5/.5 Bb4/.5 F5/.5 Eb5/.5 C5/.5 A4/.5 | Bb4/.5 D5/.5 Bb4/.5 F4/1.5 | r/3 | C5/2 Eb5/.5 G5/.5 | F5/.5 D5/.5 Bb4/.5 F4/.5 G4/.5 A4/.5 | Bb4/.5 Bb4/.5 r/2 | r/2 C5/.5 C5/.5 | D5/.5 Bb4/.5 F5/.5 Eb5/.5 C5/.5 F5/.5 | D5/1 r/1.5 C5/.5 | D5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 C5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 | D5/1.5 D5/.5 Eb5/.5 F5/.5 | G5/1.5 Eb5/1 D5/.5 | C5/1.5 F5/1.5 | D5/1.5 D5/.5 Eb5/.5 F5/.5 | G5/1.5 Bb5/.5 G5/.5 Eb5/.5 | C5/1.5 F5/1.5 | Bb4/2'),
   ('clarinet', 'Bb4/.5 Bb4/.5 r/2 | r/3 | Bb4/1.5 Bb4/.5 D5/.5 F5/.5 | Eb5/.5 C5/.5 F5/.5 D5/.5 Bb4/.5 F5/.5 | F5/1 C5/.5 r/1.5 | r/3 | r/2 C5/.5 C5/.5 | D5/.5 Bb4/.5 F5/.5 Eb5/.5 C5/.5 F5/.5 | D5/1 r/1.5 C5/.5 | D5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 C5/.25 F5/.25 E5/.25 F5/.25 E5/.25 F5/.25 | D5/1 r/2 | Bb4/1.5 Bb4/.5 C5/.5 D5/.5 | Eb5/1.5 C5/1 Bb4/.5 | A4/1.5 A4/1.5 | Bb4/1.5 Bb4/.5 C5/.5 D5/.5 | Eb5/1.5 G5/.5 Eb5/.5 C5/.5 | A4/1.5 A4/1.5 | Bb4/2'),
   ('violins', 'Bb4/.5 D5/.5 Bb4/.5 F4/.5 Eb4/.5 F4/.5 | Bb3/.5 D4/.5 F4/.5 A3/.5 C4/.5 Eb4/.5 | Bb3/.5 D4/.5 F4/.5 D4/.5 F4/.5 Bb4/.5 | C4/.5 Eb4/.5 F4/.5 Bb3/.5 D4/.5 F4/.5 | A3/.5 C4/.5 F4/.5 Eb4/1.5 | D4/1.5 C4/1.5 | Bb3/.5 D4/.5 F4/.5 C4/.5 Eb4/.5 F4/.5 | Bb3/.5 D4/.5 F4/.5 A3/.5 C4/.5 F4/.5 | D4/1.5 Eb4/1.5 | D4/1.5 C4/1.5 | D4/1.5 Eb4/1.5 | D4/3 | G4/.5 Bb4/.5 Eb5/.5 C4/.5 Eb4/.5 G4/.5 | A3/.5 C4/.5 F4/.5 Eb4/.5 D4/.5 C4/.5 | Bb3/1.5 Bb4/1.5 | Bb4/.5 Bb4/.5 Eb5/.5 C4/.5 Eb4/.5 G4/.5 | A3/.5 C4/.5 F4/.5 Eb4/.5 D4/.5 C4/.5 | Bb3/2'),
   ('bassoon', 'Bb3/.5 F4/.5 D4/.5 A3/1.5 | r/3 | r/3 | r/3 | r/1.5 Eb3/.5 G3/.5 C4/.5 | F3/.5 Bb3/.5 D4/.5 F3/.5 C4/.5 Eb4/.5 | Bb3/1 r/2 | r/3 | Bb2/.5 D3/.5 F3/.5 A2/.5 Eb3/.5 F3/.5 | Bb2/.5 D3/.5 F3/.5 F2/.5 C3/.5 F3/.5 | Bb2/.5 D3/.5 F3/.5 A2/.5 Eb3/.5 F3/.5 | Bb2/.5 D3/.5 F3/.5 Bb3/.5 A3/.5 Ab3/.5 | G3/1.5 r/1.5 | r/3 | Bb2/.5 D3/.5 F3/.5 Bb3/.5 A3/.5 Ab3/.5 | G3/1.5 r/1.5 | r/3 | r/2'),
   ('celliPizz', 'r/3 | Bb2/1.5 F2/1.5 | D3/1.5 Bb2/1.5 | A2/1.5 Bb2/1.5 | F3/1.5 r/1.5 | r/3 | Bb2/1.5 A2/1.5 | Bb2/1.5 F2/1.5 | r/3 | r/3 | r/3 | Bb2/1.5 Bb2/1.5 | Eb3/1.5 Eb3/1.5 | F3/1.5 F3/1.5 | Bb2/1.5 Bb2/1.5 | Eb3/1.5 Eb3/1.5 | F3/1.5 F3/1.5 | Bb2/2')]),
# vocal score, Peters, page 5: strings and bassoon in unison, then the wind over a drumming D. (score)
'mozart-figaro-overture': dict(bpm=276, by='violins*', checked=FIG, bar=4,
  text='D4/.5 C#4/.5 D4/.5 C#4/.5 D4/1 r/1 | D4/.5 C#4/.5 D4/.5 E4/.5 F#4/.5 E4/.5 F#4/.5 G4/.5 | A4/.5 G#4/.5 A4/.5 G#4/.5 A4/1 r/1 | A4/.5 G#4/.5 A4/.5 A#4/.5 B4/.5 A4/.5 G4/.5 F#4/.5 | E4/.5 D#4/.5 E4/.5 F#4/.5 G4/.5 F#4/.5 E4/.5 D4/.5 | C#4/.5 D4/.5 E4/.5 D4/.5 C#4/.5 A3/.5 B3/.5 C#4/.5 | D4/1 r/3 | F#5/3 E5/1 | D5/1 A4/1 D5/1 F#5/1 | A5/3 G5/1 | F#5/1 D5/1 F#5/1 A5/1 | D6/4 | C#6/3 D6/.5 B5/.5 | A5/1 D6/1 C#6/1 D6/.5 B5/.5 | A5/1 D6/1 C#6/1 D6/.5 B5/.5 | A5/1 A5/.5 A5/.5 G5/1 G5/.5 G5/.5 | F#5/1 F#5/.5 F#5/.5 E5/1 E5/.5 E5/.5 | D5/2',
  under=[
   ('violins', 'D4/.5 C#4/.5 D4/.5 C#4/.5 D4/1 r/1 | D4/.5 C#4/.5 D4/.5 E4/.5 F#4/.5 E4/.5 F#4/.5 G4/.5 | A4/.5 G#4/.5 A4/.5 G#4/.5 A4/1 r/1 | A4/.5 G#4/.5 A4/.5 A#4/.5 B4/.5 A4/.5 G4/.5 F#4/.5 | E4/.5 D#4/.5 E4/.5 F#4/.5 G4/.5 F#4/.5 E4/.5 D4/.5 | C#4/.5 D4/.5 E4/.5 D4/.5 C#4/.5 A3/.5 B3/.5 C#4/.5 | D4/1 r/3 | r/4 | r/4 | r/4 | r/4 | D6/4 | C#6/3 D6/.5 B5/.5 | A5/1 D6/1 C#6/1 D6/.5 B5/.5 | A5/1 D6/1 C#6/1 D6/.5 B5/.5 | A5/1 A5/.5 A5/.5 G5/1 G5/.5 G5/.5 | F#5/1 F#5/.5 F#5/.5 E5/1 E5/.5 E5/.5 | D5/2'),
   ('bassoon', 'D3/.5 C#3/.5 D3/.5 C#3/.5 D3/1 r/1 | D3/.5 C#3/.5 D3/.5 E3/.5 F#3/.5 E3/.5 F#3/.5 G3/.5 | A3/.5 G#3/.5 A3/.5 G#3/.5 A3/1 r/1 | A3/.5 G#3/.5 A3/.5 A#3/.5 B3/.5 A3/.5 G3/.5 F#3/.5 | E3/.5 D#3/.5 E3/.5 F#3/.5 G3/.5 F#3/.5 E3/.5 D3/.5 | C#3/.5 D3/.5 E3/.5 D3/.5 C#3/.5 A2/.5 B2/.5 C#3/.5 | D3/1 r/3 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/2'),
   ('oboe', ' '.join(['r/4 |'] * 7) + ' F#5/3 E5/1 | D5/1 r/3 | r/4 | r/4 | A5/4 | E5/3 G5/.5 G5/.5 | F#5/2 E5/1 G5/1 | F#5/2 E5/1 G5/1 | F#5/2 E5/2 | D5/2 C#5/2 | D5/2'),
   ('horn', ' '.join(['r/4 |'] * 7) + ' D4/3 A3/1 | F#3/1 r/3 | r/4 | r/4 | F#4/4 | A3/4 | D4/2 A3/2 | D4/2 A3/2 | A3/2 B3/2 | D4/2 A3/2 | F#4/2'),
   ('flute', ' '.join(['r/4 |'] * 7) + ' r/4 | r/1 A4/1 D5/1 F#5/1 | A5/3 G5/1 | F#5/1 D5/1 F#5/1 A5/1 | D6/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/2'),
   ('celli', ' '.join(['r/4 |'] * 6) + ' ' + ' | '.join([' '.join(['D3/.5 D4/.5'] * 4)] * 9) + ' | D3/1 r/1 G3/1 r/1 | A3/1 r/1 A2/1 r/1 | D3/2')]),
}

def bars(*b): return ' | '.join(b)
def up(text, n=1):
    """the same line n octaves higher (or lower)"""
    import re
    return re.sub(r'([A-G][#b]?)(\d)', lambda m: m[1] + str(int(m[2]) + n), text)
def every(ps, d): return ' '.join(f'{p}/{d}' for p in ps.split())
def rep(p, d, n): return ' '.join([f'{p}/{d}'] * n)
def chords(rhythm, *per_bar):
    """rhythm: 'r/.5 x/1 x/1'; one entry 'low mid top' for each bar; gives three lines, one for each voice"""
    n = max(len(c.split()) for c in per_bar)
    return [bars(*[rhythm.replace('x', (c.split() + [c.split()[-1]] * n)[i]) for c in per_bar]) for i in range(n)]
def many(names, lines): return list(zip(names, lines))

# vocal score, Schirmer, page 273: the chords, then the statue. Chords and bass (score).
_p = 'x/1 x/2 x/1'
_s = 'x/1.5 x/.5 x/1.5 x/.5'
TUNES['mozart-giovanni-commendatore'] = dict(bpm=66, by='trombone*', checked=IA + 'dongiovanniopera00moza', bar=4,
  text='r/4 | r/4 | r/4 | r/2 A3/1.5 A3/.5 | D4/2 D3/2 | r/1 D3/1 F3/1 D3/1 | A3/2 A3/2 | r/2 A3/1 A3/1 | D4/2 D3/2 | r/1 F3/1 G3/1 G3/1 | A3/2 A2/2',
  under=[('trombone', 'r/4 | r/4 | r/4 | r/2 A3/1.5 A3/.5 | D4/2 D3/2 | r/1 D3/1 F3/1 D3/1 | A3/2 A3/2 | r/2 A3/1 A3/1 | D4/2 D3/2 | r/1 F3/1 G3/1 G3/1 | A3/2 A2/2')]
   + [(i, f'{a}/1 {a}/2 {a}/1 | {a}/1 r/3 | {b}/1 {b}/2 {b}/1 | {b}/1 r/3' + e) for i, a, b, e in (
      ('violins', 'D6', 'E5', ''), ('violins', 'G#5', 'C#5', ''), ('oboe', 'B4', 'G5', ''), ('clarinet', 'F5', 'A4', ''), ('trumpet', 'D5', 'E4', ''), ('horn', 'F4', 'C#4', ''), ('horn', 'D4', 'G3', ''))]
   + [('violins', 'r/4 | r/4 | r/4 | r/4 | ' + bars(*[_s.replace('x', p) for p in ('F4', 'F4', 'E4', 'E4', 'F4')]) + ' | F4/1.5 F4/.5 G4/1.5 G4/.5 | F4/2 E4/2'),
      ('violas', 'r/4 | r/4 | r/4 | r/4 | ' + bars(*[_s.replace('x', p) for p in ('A3', 'A3', 'A3', 'A3', 'D4', 'D4')]) + ' | D4/2 C#4/2'),
      ('celli', 'B2/2 B2/2 | B2/2 r/2 | C#3/2 C#3/2 | C#3/2 r/2 | D3/4 | D3/4 | C3/4 | C3/4 | Bb2/4 | Bb2/4 | A2/4'),
      ('basses', 'B1/2 B1/2 | B1/2 r/2 | C#2/2 C#2/2 | C#2/2 r/2 | D2/4 | D2/4 | C2/4 | C2/4 | Bb1/4 | Bb1/4 | A1/4'),
      ('timpani', 'r/4 | r/4 | A2/1 A2/2 A2/1 | A2/1 r/3 | D3/1.5 D3/.5 D3/1.5 D3/.5 | D3/1.5 D3/.5 D3/1.5 D3/.5')])

# vocal score, pages 34-35. Nadir, with the flute an octave higher as in the orchestra; Zurga; the harp (score).
_nadir = 'Eb4/1.5 Eb4/.5 | D4/1.5 D4/.5 Eb4/1 Eb4/.75 Eb4/.25 | C4/1 C4/.5 r/.5 D4/1.5 D4/.5 | Eb4/1 F4/.5 G4/.5 Ab4/1.5 G4/.5 | G4/1 F4/.5 r/.5 Eb4/1.5 Eb4/.5 | D4/1.5 D4/.5 Eb4/1 Eb4/.75 Eb4/.25 | C4/1 C4/.5 r/.5 D4/1 Eb4/.5 F4/.5 | G4/.5 F4/.5 Eb4/.5 D4/.5 C4/1.5 Bb3/.5 | Bb3/2'
def _harp(*halves):
    out = []
    for h in halves:
        p = h.split(); out.append(every(' '.join(p + p[-2:0:-1]), '.25'))
    return ' '.join(out)
TUNES['bizet-pearlfishers-duet'] = dict(bpm=60, by='flute*', checked=IA + 'lespcheursdeperl1890bize', bar=4, text=up(_nadir),
  under=[('flute', up(_nadir)), ('clarinet', _nadir),
   ('horn', 'Eb4/1.5 G3/.5 | Bb3/1.5 Bb3/.5 G3/1 G3/.75 G3/.25 | Ab3/1 Ab3/.5 r/.5 B3/1.5 B3/.5 | C4/2 C4/1.5 C4/.5 | D4/1.5 r/.5 Eb4/1.5 G3/.5 | Bb3/1.5 Bb3/.5 G3/1 G3/.75 G3/.25 | A3/1 A3/.5 r/.5 F3/1.5 F3/.5 | Eb3/1 G3/1 A3/1.5 Bb3/.5 | Bb3/2'),
   ('harp', 'r/2 | ' + bars(_harp('Bb1 Bb2 D3 F3 Bb3', 'Eb2 Bb2 Eb3 G3 Bb3'), _harp('Ab2 C3 Eb3 Ab3 C4', 'G2 G3 B3 D4 G4'), _harp('C3 G3 C4 Eb4 G4', 'F3 Ab3 C4 F4 Ab4'), _harp('Bb2 F3 Ab3 Bb3 D4', 'Eb2 Bb2 Eb3 G3 Bb3'),
     _harp('G2 Bb2 D3 G3 Bb3', 'C2 C3 Eb3 G3 C4'), _harp('F2 C3 F3 A3 C4', 'D2 D3 F3 A3 D4'), _harp('C2 Eb3 G3 C4 Eb4', 'F2 Eb3 F3 A3 Eb4')) + ' | ' + _harp('Bb2 D3 F3 Bb3 D4')),
   ('violas', 'r/2 | D4/2 Eb4/2 | C4/2 D4/2 | Eb4/2 F4/2 | D4/2 Eb4/2 | D4/2 Eb4/2 | C4/2 D4/2 | Eb4/2 Eb4/2 | D4/2'),
   ('basses', 'r/2 | Bb1/2 Eb2/2 | Ab1/2 G1/2 | C2/2 F2/2 | Bb1/2 Eb2/2 | G1/2 C2/2 | F2/2 D2/2 | C2/2 F2/2 | Bb1/2')])

# vocal score, Ricordi, pages 290-291, from "Oh! dolci baci" to the end of "e muoio disperato". Chords and bass (score).
_dolci = 'r/.5 F#3/.5 C#4/.5 D4/.5 E4/.5 F#4/.5 E4/.25 D4/.25 C#4/.375 F#3/.125 | B3/.5 B3/1 B3/.5 C#4/.5 D4/.5 | G3/1 G3/.75 G3/.25 A3/.25 B3/.25 C#4/.25 D4/.25 | E4/.5 F#4/.5 G4/.5 A4/.5 G4/.75 E4/.25 | F#4/1 F#4/2 | r/.25 F#3/.25 C#4/.25 D4/.25 E4/.25 F#4/.25 E4/.25 D4/.25 C#4/.75 F#3/.25 | B3/.5 B3/1 B3/.5 C#4/.5 D4/.5 | G4/1 G4/2 | G4/.5 G4/.5 G4/.5 G4/.5 E4/2/3 C#4/1/3 | F#4/1 F#4/2 | r/.5 E4/.5 E4/.5 E4/.5 C#4/.75 A#3/.25 | D4/1 D4/2'
_off = lambda k: bars('r/4', *['r/.5 {0}/1 {0}/1 {0}/.5'.format(c.split()[k]) for c in ('F#3 B3 D4', 'G3 B3 D4', 'G3 B3 E4', 'F#3 B3 D4', 'F#3 A#3 C#4', 'F#3 B3 D4', 'B3 D4 G4', 'A3 C#4 G4', 'G3 B3 F#4', 'G3 B3 E4', 'F#3 B3 D4')])
TUNES['puccini-tosca-lucevan'] = dict(bpm=46, by='celli*', checked=IA + 'tosca0000pucc', bar=None, text=_dolci,
  under=[('celli', _dolci), ('violins', 'r/4 | r/3 | r/3 | r/3 | r/3 | ' + up(' | '.join(_dolci.split(' | ')[5:]))), ('clarinet', ' | '.join(_dolci.split(' | ')[:5])),
   ('horn', _off(0)), ('violas', _off(1)), ('violas', _off(2)),
   ('basses', 'F#2/4 | B1/3 | B1/3 | B1/3 | B1/3 | F#2/3 | B1/3 | B1/3 | A1/3 | G1/3 | C#2/2 F#2/1 | B1/3')])

# vocal score, Ricordi, pages 143-144: bells, then the choir and brass in unison, then the police chief's chords. (score)
_te = 'Eb4/4 | D4/2 C4/2 | D4/2 Eb4/1 D4/1 | C4/4 | C4/2 C4/2 | C4/2 C4/.5 D4/1.5 | Bb3/2 Eb4/2 | D4/2 C4/2'
def _end(a, b, c, d): return f'{a}/.65 {b}/.65 {c}/.7 | {d}/3'
TUNES['puccini-tosca-tedeum'] = dict(bpm=72, by='trombone*', checked=IA + 'tosca0000pucc', bar=None, text='r/3 Bb3/1 | ' + _te + ' | ' + _end('Bb3', 'Bb3', 'C4', 'B3'),
  under=[('trombone', 'r/3 Bb3/1 | ' + _te + ' | ' + _end('Bb3', 'Bb3', 'C4', 'B3')), ('trumpet', 'r/3 Bb4/1 | ' + up(_te) + ' | ' + _end('Bb4', 'Bb4', 'C5', 'E5')),
   ('horn', 'r/3 Bb3/1 | ' + _te + ' | ' + _end('F3', 'F4', 'Eb4', 'G#4')), ('celli', 'r/3 Bb2/1 | ' + up(_te, -1) + ' | ' + _end('Bb2', 'D3', 'Ab3', 'E3')),
   ('violins', 'r/4 | ' + bars(*['r/4'] * 8) + ' | ' + _end('Bb4', 'D5', 'Eb5', 'G#5')), ('violins', 'r/4 | ' + bars(*['r/4'] * 8) + ' | ' + _end('Bb4', 'Bb5', 'C6', 'B5')),
   ('harp', bars(*[every('Ab4 Bb4 Ab4 Bb4 Ab4 Bb4', '2/3')] * 9)), ('timpani', 'r/4 | Eb3/1 r/3 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | r/4 | F2/.65 r/1.35 | E3/3'),
   ('basses', 'Bb1/4 | ' + bars(*['Eb2/4', 'Bb1/4', 'Bb1/4', 'Ab1/4', 'Ab1/4', 'Ab1/4', 'G1/4', 'F1/4']) + ' | ' + _end('Bb1', 'Bb1', 'Ab1', 'E2'))])

# vocal score, page 170. The tenor's line, sounding an octave below the printed notes; broken chords and bass (score).
_map = 'A4/1 C5/.75 D5/.25 | C5/2 | A4/.5 C5/.5 F5/.5 G5/.5 | F5/2 | F5/.75 E5/.25 G5/1 | D5/.75 C5/.25 E5/1 | Bb4/.75 A4/.25 D5/.75 C5/.25 | C5/2 | A4/1 C5/.75 D5/.25 | C5/2 | A4/.5 C5/.5 F5/.5 G5/.5 | F5/2 | E5/.75 A4/.25 A4/1 | A4/.5 E5/.5 F5/.75 E5/.25 | D5/2 | D5/.5 r/.5 D5/.75 C5/.25 | Bb4/.5 r/.5 Bb4/.5 C5/.5 | D5/.5 r/.5 D5/.5 E5/.5 | F5/.5 C5/.5 A4/.5 D5/.5 | C5/1'
_f, _c, _a = every('A3 C4 F4 C4', '.5'), every('Bb3 C4 E4 C4', '.5'), every('C#4 A3 E4 A3', '.5')
TUNES['flotow-martha-mappari'] = dict(bpm=80, by='celli*', checked=IA + 'theoperaofmartha00flot', bar=2, text=up(_map, -1),
  under=[('celli', up(_map, -1)), ('clarinet', up(_map, -1)), ('violas', bars(_f, _f, _f, _f, _c, _c, _f, _f, _f, _f, _f, _f, _a, _a, 'D4/.5 A3/.5 F4/.5 E4/.5', 'D4/.5 r/1.5', *['r/.5 ' + rep(p, '.5', 3) for p in ('E4', 'E4', 'F4')], 'F4/1')),
   ('horn', bars(*['r/2'] * 16, *['r/.5 ' + rep(p, '.5', 3) for p in ('Bb3', 'Bb3', 'A3')], 'A3/1')),
   ('basses', bars(*['F2/2'] * 4, 'C2/2', 'C2/2', 'F2/2', 'F2/2', *['F2/2'] * 4, 'A2/2', 'A2/2', 'D3/2', 'D2/.5 r/1.5', 'C2/.5 r/1.5', 'C2/.5 r/1.5', 'F2/.5 r/1.5', 'F2/1'))])

# piano score, page 259. Melody and bass (score).
def _pairs(s):
    """'B4 C#5 - - C#5 E5': two short notes on a beat, or nothing for half a beat"""
    t = s.split(); r = []; i = 0
    while i < len(t):
        if t[i] == '-': r.append('r/.5'); i += 1
        else: r.append(f'{t[i]}/.25 {t[i+1]}/.125 r/.125'); i += 2
    return ' '.join(r)
_hours = bars(*map(_pairs, ['B4 C#5 - - C#5 E5', 'E5 D#5 - - B4 C#5', 'C#5 D#5 - - D#5 A5', 'A5 G#5 - - G#5 E6', 'E6 D#6 - - D#5 C#6', 'C#6 B5 - - B4 G#5', 'G#5 F#5 F#4 D#5 D#5 C#5 E4 C#5', 'C#5 C5 C#5 B4 - G#4 B4',
  'B4 C#5 - - C#5 E5', 'E5 D#5 - - B4 C#5', 'C#5 D#5 - - D#5 A5', 'A5 G#5 - - G#5 G#6', 'G#6 F#6 - - F#6 D#6', 'D#6 C#6 - - C#6 A5', 'A5 G#5 G#5 E5 E5 C#5 C#5 D#5'])) + ' | E5/.5'
_o = lambda a, b, c, d='r': f'{a}/.5 {b}/.5 {c}/.5 {d}/.5'
TUNES['ponchielli-gioconda-hours'] = dict(bpm=84, by='flute*', checked=IA + 'lagiocondaoperai1910ponc', bar=2, text=_hours,
  under=[('flute', _hours.replace('F#4', 'r').replace('E4', 'r').replace('G#4', 'r')), ('violins', _hours.replace('G#6', 'G#5').replace('F#6', 'F#5').replace('D#6', 'D#5').replace('E6', 'E5')),
   ('celliPizz', bars(_o('E3', 'G#3', 'B3'), _o('F#2', 'F#3', 'A3'), _o('B2', 'F#3', 'A3'), _o('E3', 'G#3', 'B3'), _o('A#2', 'A#3', 'D#4'), _o('G#2', 'D#3', 'G#3', 'E#3'), _o('F#3', 'B3', 'F#2', 'F#3'), _o('B2', 'F#3', 'B2'),
     _o('E3', 'G#3', 'B3'), _o('F#2', 'F#3', 'A3'), _o('B2', 'F#3', 'A3'), _o('E3', 'G#3', 'B3'), _o('G#2', 'G#3', 'B#3'), _o('A2', 'E3', 'A3'), _o('B2', 'E3', 'B2', 'F#3')) + ' | E2/.5'),
   ('celliPizz', bars(_o('r', 'r', 'E4'), _o('r', 'r', 'D#4'), _o('r', 'r', 'D#4'), _o('r', 'r', 'E4'), _o('r', 'r', 'G4'), _o('r', 'r', 'B3'), _o('r', 'D#4', 'r', 'A#3'), _o('r', 'A3', 'r'),
     _o('r', 'r', 'E4'), _o('r', 'r', 'D#4'), _o('r', 'r', 'D#4'), _o('r', 'r', 'E4'), _o('r', 'r', 'F#4'), _o('r', 'r', 'C#4'), _o('r', 'B3', 'r', 'B3')) + ' | E3/.5')])

# piano score, page 5: wind and horns, every voice (score). It stops where the second phrase opens.
_pil = 'B3/1 | E4/2 B3/1 | G#3/2 G#3/1/3 A3/1/3 B3/1/3 | B3/1 C#4/1 B3/1 | B3/1 A3/1 C#4/1 | F#4/2 E4/1 | D#4/2 B3/1/3 C#4/1/3 D#4/1/3 | E4/1 C#4/1 B3/.75 G#3/.25 | G#3/1 F#3/2'
_pi2 = 'r/1 | B3/2 E3/1 | E3/2 E3/2/3 E3/1/3 | E3/1 A3/1 E3/1 | F#3/2 A3/1 | A#3/2 A3/1 | B3/2 F#3/1 | B3/1 G#3/1 E3/1 | D#3/3'
_pi3 = 'r/1 | G#3/2 E3/1 | E3/3 | E3/3 | F#3/2 F#3/1 | F#3/2 A3/1 | F#3/2 F#3/1 | G#3/1 E3/1 E3/1 | D#3/3'
_pib = 'r/1 | E3/2 G#2/1 | C#3/2 B2/1/3 C#3/1/3 G#2/1/3 | G#2/1 A2/1 G#2/1 | F#2/2 F#2/1 | F#2/2 F#2/1 | A2/2 A2/1 | G#2/1 E2/1 G#2/.75 E2/.25 | B2/3'
TUNES['wagner-tannhauser-pilgrims'] = dict(bpm=52, by='clarinet*', checked=IA + 'tannhuserundders00wagn', bar=3, text=_pil,
  under=[('clarinet', _pil), ('horn', _pil), ('horn', _pi2), ('bassoon', _pi3), ('bassoon', _pib), ('horn', 'r/1 | E3/2 E3/1 | C#3/2 B2/1 | E3/3 | C#3/3 | C#3/2 C#3/1 | F#3/2 D#3/1/3 E3/1/3 F#3/1/3 | E3/2 E3/1 | B2/3')])

# piano score printed in D: the flute's introduction, before the voice. The broken chords are the printed ones.
_cas = 'F#5/3 F#5/.75 G5/.125 F#5/.125 E5/.25 F#5/.25 A5/.75 G5/.25 F#5/.25 E5/.25 | E5/2.25 D5/.25 F#5/.25 E5/.25 D5/.5 r/1 D5/1.25 E5/.25 | F#5/1.5 D5/1.25 E5/.25 F#5/1 r/.5 B5/1 A5/.5 | B5/1.25 A5/.25 A5/.5 G5/.5 F#5/.5 G5/1.5 r/1.5 | G5/3 G5/.75 A5/.125 G5/.125 F#5/.25 G5/.25 B5/.75 A5/.25 G5/.25 F#5/.25 | F#5/2.25 A5/.25 G5/.25 D#5/.25 E5/.5 r/1 E5/1.25 F#5/.25 | G5/1 E5/.5 B5/1 A5/.5 B5/.5 A5/.5 G5/.5 G5/.5 F#5/.5 E#5/.5 | F#5/3'
_ar = lambda *h: ' '.join(every(x, '.5') for x in h)
TUNES['bellini-norma-casta'] = dict(bpm=66, by='flute', checked=IA + 'b10200745', bar=6, text=_cas,
  under=[('celli', bars(_ar('D3 A3 D4 F#4 D4 A3', 'A2 G3 A3 C#4 A3 G3'), _ar('D3 G3 A3 C#4 A3 G3', 'D3 F#3 A3 D4 A3 F#3'), _ar('D3 F#3 A3 D4 A3 F#3', 'B2 F#3 A3 D#4 A3 F#3'), _ar('E3 G3 B3 E4 B3 G3', 'E3 G3 B3 E4 B3 G3'),
     _ar('E3 G3 B3 E4 B3 G3', 'B2 F#3 A3 D#4 B3 A3'), _ar('E3 A3 B3 D#4 B3 A3', 'E3 G3 B3 E4 B3 G3'), _ar('A2 C#3 E3 G3 E3 C#3', 'A2 C#3 E3 G3 E3 C#3')) + ' | D3/3'),
   ('basses', 'D2/3 A1/3 | D2/6 | D2/3 B1/3 | E2/6 | E2/3 B1/3 | E2/6 | A1/6 | D2/3'), ('violas', 'F#4/3 E4/3 | E4/3 D4/3 | D4/3 D#4/3 | E4/6 | E4/3 D#4/3 | D#4/3 E4/3 | C#4/6 | D4/3')])

# piano score, pages 2-3: the first tune of the fast part, in E minor. Chords and bass (score).
_bar = 'r/2.5 B5/.5 B5/.5 B5/.5 | C6/.5 B5/.5 r/2 B5/.5 B5/.5 | C6/.5 B5/.5 r/1.5 B5/.5 B5/.5 B5/.5 | C6/.5 D6/.125 C6/.125 B5/.25 r/.5 A5/.5 A5/.5 B5/.125 A5/.125 G5/.25 r/.5 F#5/.5 | F#5/.5 E5/.5 E5/1.5 G5/.5 G5/.5 G5/.5 | F#5/.5 E5/.5 r/.5 G5/.5 F#5/.5 E5/.5 r/.5 G5/.5 | B5/.5 F#5/.5 F#5/1.5 F#5/.5 G5/.5 A5/.5 | A5/.5 G5/.5 G5/.25 F#5/.25 E5/.5 E5/.25 D5/.25 C5/.5 C5/.25 B4/.25 A#4/.5 | B4/.5 r/.5 B4/1.5 E5/.5 D5/.5 C5/.5 | B4/.5 r/.5 B4/1.5 E5/.5 D5/.5 C5/.5 | B4/.5'
_om = lambda p: f'r/1 {p}/.5 r/.5 {p}/.5 r/.5 {p}/.5 r/.5'
_on = lambda a, b: f'{a}/.5 r/.5 {a}/.5 r/.5 {b}/.5 r/.5 {b}/.5 r/.5'
_lo = lambda t: up(t, -1)
_tail = 'B3/.5 r/.5 B3/1.5 E4/.5 D4/.5 C4/.5 | B3/.5 r/.5 B3/1.5 E4/.5 D4/.5 C4/.5 | B3/.5'
TUNES['rossini-barbiere-overture'] = dict(bpm=200, by='violins', checked=IA + 'ilbarbieredisiviross', bar=4, text=_bar,
  under=[('violas', bars(*[_om('B3')] * 6, _om('B3'), _on('B3', 'C4'), 'B3/.5 r/3.5', 'r/4', 'r/.5')), ('violas', bars(*[_om('G3')] * 6, _om('A3'), _on('G3', 'G3'), 'D#4/.5 r/3.5', 'r/4', 'r/.5')),
   ('celli', bars(*[_om('E3')] * 6, _om('F#3'), _on('E3', 'E3')) + ' | ' + _tail), ('bassoon', bars(*['r/4'] * 8) + ' | ' + _tail),
   ('basses', bars(*['E2/.5 r/3.5'] * 6, 'D#2/.5 r/3.5', _on('E2', 'C2'), 'B1/.5 r/3.5', 'r/4', 'r/.5'))])

# vocal score, pages 76-77 (printed with French words). Chords and bass (score), the middle stretch filled in by us.
_sem = 'C5/.5 Db5/.5 | F5/1 Eb5/.5 Db5/.25 C5/.25 Bb4/.5 Ab4/.5 | G4/1 F4/.5 G4/1 F4/.5 | F4/1 Eb4/.5 G4/.5 Ab4/.5 Bb4/.5 | Db5/1.5 C5/.5 C5/.5 Db5/.5 | F5/1 Eb5/.5 Db5/.25 C5/.25 Bb4/.5 Ab4/.5 | G4/1 F4/.5 G4/1 F4/.5 | F4/1 Eb4/.5 Db5/1/6 Eb5/1/6 Db5/1/6 C5/.5 Bb4/.5 | Ab4/1 r/1 C5/.5 C5/.5 | C5/.25 Bb4/.25 G4/.5 Bb4/.5 Bb4/.25 Ab4/.25 F4/.5 Ab4/.5 | G4/.5 C4/1 r/.5 C5/.5 C5/.5 | C5/.25 Bb4/.25 G4/1 Bb4/.25 Ab4/.25 F4/.5 F5/.5 | E5/1.5 G5/1.5 | C6/3 | C6/2 C5/.5 Db5/.5 | F5/1 Eb5/.5 Db5/.25 C5/.25 Bb4/.5 Ab4/.5 | G4/1 F4/.5 G4/1 F4/.5 | F4/1 Eb4/.5 Db5/1/6 Eb5/1/6 Db5/1/6 C5/.5 Bb4/.5 | Ab4/.25 r/.25 Ab5/1.5 G5/.5 Gb5/.5 | F5/.25 F5/.25 G5/1.5 F5/.5 Fb5/.5 | Eb5/.25 Eb5/.25 F5/1.5 Eb5/.5 Db5/.5 | C5/.5 Bb4/.25 A4/.25 Bb4/.5 Db5/.5 C5/.5 Bb4/.5 | Ab4/1.5'
_AB, _DM, _E7 = 'Eb3 Ab3 C4', 'Ab3 B3 D4', 'G3 Bb3 Db4'
_hv = [_AB, _DM, _E7, _AB, _AB, _DM, _E7, _AB, 'E3 G3 Bb3', 'E3 G3 C4', 'E3 G3 Bb3', None, None, None, _AB, _DM, _E7, _AB, 'F3 Ab3 Bb3', _AB, _E7]
_bv = 'Ab2 Ab2 Eb2 Ab2 Ab2 Ab2 Eb2 Ab2 C2 C2 C2 - - - Ab2 Ab2 Eb2 Ab2 Db2 Eb2 Eb2'.split()
_sp = {11: ('r/.5 G3/.5 G3/.5 r/.5 G3/.5 G3/.5', 'r/.5 C4/.5 C4/.5 r/.5 B3/.5 B3/.5', 'r/.5 E4/.5 E4/.5 r/.5 F4/.5 F4/.5'), 12: ('r/.5 G3/.5 G3/.5 r/.5 Ab3/.5 Ab3/.5', 'r/.5 C4/.5 C4/.5 r/.5 C4/.5 C4/.5', 'r/.5 C4/.5 C4/.5 r/.5 F4/.5 F4/.5'), 13: ('E3/.5 r/2.5', 'G3/.5 r/2.5', 'C4/.5 r/2.5')}
_vc = lambda k: 'r/1 | ' + bars(*[_sp[i][k] if i in _sp else 'r/.5 ' + rep(c.split()[k], '.5', 5) for i, c in enumerate(_hv)], 'r/1.5')
TUNES['verdi-traviata-sempre'] = dict(bpm=126, by='violins', checked=IA + 'violettalatravia1886verd', bar=3, text=_sem,
  under=[('flute', _sem), ('celli', _vc(0)), ('violas', _vc(1)), ('violas', _vc(2)),
   ('basses', 'r/1 | ' + bars(*[{11: 'C2/1.5 D2/1.5', 12: 'E2/1.5 F2/1.5', 13: 'C2/2 r/1'}.get(i) or f'{b}/1 r/2' for i, b in enumerate(_bv)], 'Ab2/1.5'))])

# vocal score, page 134 (printed with French words). Harmony and bass (score).
_ama = 'F5/4 | E5/3 D5/1 | C5/3 Bb4/1 | G4/2 r/2 | F5/2 F5/1.5 F5/.5 | E5/3 D5/1 | C5/3 Bb4/1 | G4/2 r/2 | A5/4 | Bb5/3.5 A5/.5 | G5/3.5 F5/.5 | G5/3.5 F5/.5 | E5/3.5 D5/.5 | E5/3.5 D5/.5 | D5/4 | C5/2 r/1.5 C5/.5 | Db5/1.5 r/1 C5/.5 C5/1 | F4/3'
_hh = ['A3 C4 F4', 'A3 C4 F4', 'Bb3 C4 E4', 'Bb3 C4 E4'] * 2 + ['A3 C4 F4', 'Bb3 C#4 G4', 'A3 D4 F4', 'A3 D4 F4', 'B3 F4 Ab4', 'B3 F4 Ab4', 'A3 C4 F4', 'A3 C4 F4']
_tr = lambda k: bars(*[rep(h.split()[k], '.5', 8) for h in _hh], ['Bb3', 'E4', 'G4'][k] + '/1 r/3', ['A3', 'C4', 'F4'][k] + '/3')
TUNES['verdi-traviata-amami'] = dict(bpm=88, by='violins', checked=IA + 'violettalatravia1886verd', bar=4, text=_ama,
  under=[('violas', _tr(0)), ('violas', _tr(1)), ('violins', _tr(2)),
   ('oboe', bars(*['r/4'] * 8) + ' | ' + ' | '.join(_ama.split(' | ')[8:15]) + ' | C5/2 r/2'), ('trumpet', bars(*['r/4'] * 8) + ' | ' + ' | '.join(_ama.split(' | ')[8:12])),
   ('horn', bars(*['A3/4', 'A3/4', 'G3/4', 'G3/4'] * 2, 'F3/4', 'G3/4', 'F3/4', 'F3/4', 'F3/4', 'F3/4', 'F3/4', 'F3/4')),
   ('celli', bars('F3/4', 'F3/4', 'G3/4', 'G3/4', 'F3/4', 'F3/4', 'G3/4', 'G3/4', 'F3/4', 'E3/4', 'D3/4', 'D3/4', 'B2/4', 'B2/4', 'C3/4', 'C3/4', 'C3/1 r/3', 'F2/3')),
   ('basses', bars('F2/4', 'F2/4', 'G2/4', 'G2/4', 'F2/4', 'F2/4', 'G2/4', 'G2/4', 'F2/4', 'E2/4', 'D2/4', 'D2/4', 'B1/4', 'B1/4', 'C2/4', 'C2/4', 'C2/1 r/3', 'F1/3')),
   ('timpani', bars(*['r/4'] * 8, 'F2/4', 'r/4'))])

# piano score for four hands, Peters, pages 26-27: the cellos' first twelve bars and the bass (score); the moving middle is simplified.
_br = 'C4/.375 D4/.125 | Eb4/1.5 | G4/.375 F4/.125 D4/.5 C4/.375 D4/.125 | Eb4/1.5 | Bb4/.375 Ab4/.125 D4/.5 D4/.375 Eb4/.125 | F4/1 Ab4/.375 G4/.125 | Eb4/1 G4/.375 F4/.125 | C4/.75 D4/.125 C4/.125 B3/.25 C4/.25 | D4/.5 Eb4/.5 E4/.5 | F4/.5 Bb4/.75 Ab4/.25 | D4/.5 G4/.75 F4/.25 | C4/.1 D4/.1 C4/.1 B3/.1 C4/.1 Eb4/.5 D4/.5 | G4/1.25 F4/.25'
_six = lambda *t: ' '.join(every(x, '1/6') for x in t)
_vio = _br.split(' | ')
TUNES['brahms-sym3-3'] = dict(bpm=44, by='celli*', checked=IA + 'imslp-no3-op90-brahms-johannes', bar=F(3, 2),
  text=_br + ' | Eb4/1 C5/.375 D5/.125 | ' + up(' | '.join(_vio[1:])) + ' | C5/1.5',
  under=[('celli', _br + ' | Eb4/1.5'), ('violins', 'r/.5 | ' + bars(*['r/1.5'] * 12) + ' | r/1 C5/.375 D5/.125 | ' + up(' | '.join(_vio[1:])) + ' | C5/1.5'),
   ('violas', 'r/.5 | ' + bars(*([_six('C3 G3 Eb4', 'G3 C4 G3', 'Eb4 C4 G3'), _six('D3 Ab3 F3', 'Ab3 D4 Ab3', 'F4 D4 Ab3'), _six('C3 G3 Eb4', 'G3 C4 G3', 'Eb4 C4 G3'), _six('D3 Ab3 F3', 'Ab3 D4 Ab3', 'F4 D4 Ab3'),
      _six('D3 F3 Ab3', 'D4 Ab3 F3', 'B3 F3 D3'), _six('C3 Eb3 G3', 'C4 G3 Eb3', 'C4 G3 Eb3'), _six('C3 F3 Ab3', 'C4 Ab3 F3', 'C4 F#3 Eb3'), _six('D3 G3 B3', 'C3 G3 C4', 'E3 G3 C4'),
      _six('F3 C4 Ab3', 'Bb3 D4 Bb3', 'F3 Ab3 D4'), _six('D3 G3 Bb3', 'Eb3 G3 Bb3', 'D3 F3 Bb3'), _six('Eb3 Ab3 C4', 'G3 C4 Eb4', 'F#3 C4 D4'), _six('D3 G3 B3', 'C4 G3 Eb3', 'B3 G3 D3')] * 2), 'C4/1.5')),
   ('basses', 'r/.5 | ' + bars(*(['C2/1.5', 'F2/1.5', 'C2/1.5', 'F2/1.5', 'B1/1.5', 'C2/1.5', 'Ab1/1.5', 'G2/.5 C2/.5 Bb1/.5', 'Ab2/.5 F2/.5 Ab2/.5', 'Bb2/.5 Eb2/.5 F2/.5', 'Ab2/.5 G2/.5 F#2/.5', 'F2/.5 Eb2/.5 D2/.5'] * 2), 'C2/1.5')),
   ('horn', 'r/.5 | ' + bars(*['r/1.5'] * 12, *[p + '/1.5' for p in 'G3 Ab3 G3 Ab3 Ab3 G3 Ab3 G3 Bb3 G3 Ab3 G3 G3'.split()]))])

# piano score for four hands, Universal, pages 2-3, the whole sunrise except its long first drone. (score)
_dr = every('C3 G2 C3 G2 C3 G2 C3 G2 C3 G2 C3 G2', '1/3')
def _sun(a, b, c, e, f): return f'r/4 | r/3.75 {a[0]}/.25 | {a[1]}/4 | r/4 | r/4 | r/3.75 {b[0]}/.25 | {b[1]}/4 | r/4 | r/4 | r/3.75 {c}/.25 | ' + e + ' | ' + f
_sunT = 'A5/4 | A5/.25 B5/.25 C6/2.5 D6/1 | E6/.5 F6/.5 G6/2.5 E6/.25 F6/.25 | G6/2 A6/1 B6/1 | C7/4 | C7/3'
_sunX = up(_sunT, -1)
_bs = 'C4/2 G4/2 | C5/3.75 '
_tp = _bs + 'E5/.25 | Eb5/4 | r/4 | ' + _bs + 'Eb5/.25 | E5/4 | r/4 | ' + _bs + 'E5/.25 | '
TUNES['strauss-zarathustra'] = dict(bpm=72, by='trumpet*', checked=IA + 'alsosprachzarath00stra_0', bar=4,
  text=_bs + 'E5/.25 | Eb5/4 | r/4 | ' + _bs + 'Eb5/.25 | E5/4 | r/4 | ' + _bs + 'E5/.25 | ' + _sunT,
  under=[('trumpet', _tp + _sunX),
   ('horn', _sun(('G4', 'G4'), ('G4', 'G4'), 'G4', 'F4/4', 'F4/.25 G4/.25 A4/2.5 Ab4/1 | G4/3 E4/.5 F4/.5 | G4/2 E4/1 D4/1 | G4/4 | G4/3')),
   ('horn', _sun(('E4', 'Eb4'), ('Eb4', 'E4'), 'E4', 'C4/4', 'C4/.25 D4/.25 C4/2.5 C4/1 | C4/3 C4/.5 D4/.5 | E4/2 C4/1 B3/1 | E4/4 | E4/3')),
   ('trombone', _sun(('C4', 'C4'), ('C4', 'C4'), 'C4', 'A3/4', 'A3/.25 B3/.25 A3/2.5 F3/1 | G3/3 G3/.5 A3/.5 | C4/2 A3/1 G3/1 | C4/4 | C4/3')),
   ('trombone', _sun(('C3', 'C3'), ('C3', 'C3'), 'C3', 'F3/4', 'F3/3 Ab3/1 | E3/3 E3/.5 F3/.5 | G3/2 E3/1 D3/1 | G3/4 | G3/3')),
   ('violins', _sun(('C5', 'C5'), ('G5', 'G5'), 'E5', 'A5/4', 'A5/.25 B5/.25 C6/2.5 D6/1 | C6/3 C6/.5 D6/.5 | C6/2 C6/1 D6/1 | C6/4 | C6/3')),
   ('violins', _sun(('E5', 'Eb5'), ('Eb5', 'C6'), 'E5', 'F5/4', 'F5/.25 G5/.25 A5/2.5 Ab5/1 | G5/3 G5/.5 A5/.5 | G5/2 E5/1 G5/1 | G5/4 | G5/3')),
   ('flute', _sun(('G5', 'G5'), ('G5', 'C6'), 'E5', 'A5/4', 'A5/.25 B5/.25 C6/2.5 D6/1 | E6/.5 F6/.5 G6/2.5 E6/.25 F6/.25 | G6/2 A6/1 G6/1 | G6/4 | G6/3')),
   ('basses', bars(*['C2/4'] * 10, 'F1/4', 'F1/4', 'G1/4', 'G1/2 A1/1 G1/1', 'C2/4', 'C2/3')), ('celli', bars(*['C2/4'] * 10, 'F2/4', 'F2/4', 'G2/4', 'G2/2 A2/1 G2/1', 'C3/4', 'C3/3')),
   ('tuba', bars(*['C2/4'] * 10, 'F2/4', 'F2/4', 'G2/4', 'G2/2 A2/1 G2/1', 'C2/4', 'C2/3')),
   ('timpani', bars('r/4', 'r/4', 'r/4', _dr, 'C3/.5 r/3.5', 'r/4', 'r/4', _dr, 'C3/.5 r/3.5', 'r/4', 'r/4', 'r/4', 'r/4', 'r/4', 'C3/4', 'C3/3'))])

# piano score, page 3: the horns one after another over the held E flat, entries four bars apart, then two. (score)
_rh = 'Eb2/2.5 Bb2/.5 | Eb3/2.5 G3/.5 | Bb3/2.5 Eb4/.5 | G4/4'
_ent = lambda n: (bars(*['r/3'] * n) + ' | ' if n else '') + _rh
TUNES['wagner-rheingold-prelude'] = dict(bpm=92, by='horn*', checked=IA + 'dasrheingoldfrpi00wagn', bar=None, text='r/3 | r/3 | ' + _rh + ' r/1.5 Bb2/.5 | Eb3/2.5 G3/.5 | Bb3/2.5 Eb4/.5 | G4/4 r/1.5 Bb2/.5 | Eb3/2.5 G3/.5 | Bb3/2.5 Eb4/.5 | G4/2.5 G3/.5 | Bb3/2.5 Eb4/.5 | G4/2.5 G3/.5 | Bb3/2.5 Eb4/.5 | G4/3',
  under=[('horn', _ent(k)) for k in (2, 6, 10, 12, 14)] + [('basses', bars(*['Eb2/3'] * 18)), ('bassoon', bars(*['Bb2/3'] * 18)), ('tuba', bars(*['r/3'] * 6, *['Eb2/3'] * 12)), ('celli', bars(*['Eb2/3'] * 18))])
