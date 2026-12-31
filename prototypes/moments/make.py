#!/usr/bin/env python3
"""Writes moments.json from the list below, and checks it. Run: python3 make.py

A tune is text: "D5/.5 r/1 C5/1/3 |" = pitch / length in quarter notes; | marks a bar line and every bar is added up.
Every film, programme or event needs a source that was read. Tunes with an empty `checked` are from memory."""
import json, re, sys
from tunes2 import TUNES
from fractions import Fraction as F
W = 'https://en.wikipedia.org/wiki/'
ENO = 'https://www.eno.org/discover-opera/10-famous-opera-songs-in-movies/'
GLY = 'https://www.glyndebourne.com/tour/10-times-opera-stole-the-scene-at-the-movies/'
EBERT = 'https://www.rogerebert.com/features/five-popular-opera-arias-at-the-movies'
FLOSS = 'https://www.mentalfloss.com/article/66672/15-pieces-classical-music-showed-looney-tunes'
MN = 'https://mnopera.org/season/2024-2025/the-barber-of-seville/blog-pop-culture/'
CARNEGIE = 'https://carnegiehall.org/Explore/Articles/2020/04/01/Beethoven-at-the-Movies'
CM = 'https://www.classical-music.com/features/tv-and-film-music/classical-music-in-movies'
DVO = 'https://www.dvorakovapraha.cz/en/novinky/dvoraks-music-on-screen-from-hollywood-to-tv-and-advertising'
SEA = 'https://www.seattleoperablog.com/2019/04/carmen-in-pop-culture.html'
OA = 'https://features.opera.org.au/la-traviata-in-pop-culture'
HOU = 'https://houstonsymphony.org/?p=45852'
YC = 'https://www.yourclassical.org/story/2024/07/18/10-best-classical-tv-theme-songs'
WAG = W + 'List_of_films_using_the_music_of_Richard_Wagner'
OPERA, SYM, ORCH, OTHER = 'opera', 'symphony', 'orchestral', 'other'
WGN, PUC, VER, MOZ, ROS, BIZ, BEE, DV, MAH = ('Richard Wagner', 'Giacomo Puccini', 'Giuseppe Verdi', 'Wolfgang Amadeus Mozart',
  'Gioachino Rossini', 'Georges Bizet', 'Ludwig van Beethoven', 'Antonín Dvořák', 'Gustav Mahler')
out = []
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)

def pitch(s):
    if s == 'r': return None
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', s)
    if not m: sys.exit('bad pitch ' + s)
    return 12 * (int(m[3]) + 1) + STEP[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]

def notes(text, bar=None, who=''):
    res, bars, cur = [], [], F(0)
    for tok in text.split():
        if tok == '|': bars.append(cur); cur = F(0); continue
        p, _, d = tok.partition('/')
        d = F(d) if '/' in d else F(d or '1')
        cur += d; res.append([pitch(p), round(float(d), 4)])
    bars.append(cur)
    if bar:
        for i, b in enumerate(bars[1:-1]):
            if b != F(bar): print(f'  {who}: bar {i+2} holds {b}, wanted {bar}')
        if bars[0] > F(bar) or bars[-1] > F(bar): print(f'  {who}: first or last bar too long', bars[0], bars[-1])
    return res

def tune(bpm, text, by, checked='', bar=None, under=()):
    return dict(bpm=bpm, text=text, by=by, checked=checked, bar=bar, under=under)

def add(id, name, composer, work, year, kind, where, place, about, seen, workEn='', aka=(), lang='', words='', means='', sung=(), lead=(), speed='walking', meter='', mood=(), t=None, open=None, more=''):
    """place = (what the work is divided into, how many, which one, roughly how far through it 0-1), or None"""
    if id in TUNES: t = tune(**TUNES[id])
    e = dict(id=id, name=name, aka=list(aka), kind=kind, work=work, workEn=workEn, composer=composer, year=year, lang=lang, where=where,
             place=dict(zip(('unit', 'of', 'n', 'spot'), place)) if place else None,
             words=words, means=means, sung=list(sung), lead=list(lead), speed=speed, meter=meter, mood=list(mood), about=about, more=more, seen=[])
    if t:
        e['tune'] = dict(bpm=t['bpm'], by=t['by'].strip('*'), notes=notes(t['text'], t['bar'], id), checked=t['checked'])
        if t['by'].endswith('*'): e['tune']['drawOnly'] = True  # `notes` is the line you follow; the sound is all in `under`
        if t['under']: e['tune']['under'] = [dict(by=b, notes=notes(x, t['bar'], id + ' under ' + b)) for b, x in t['under']]
    for title, yr, medium, what, *src in seen:
        e['seen'].append(dict(title=title, year=yr, medium=medium, what=what, src=src))
    if open: e['open'] = open
    out.append(e)

# ---------------------------------------------------------------- opera
add('wagner-walkure-ride', 'Ride of the Valkyries', WGN, 'Die Walküre', 1870, OPERA, 'Act III, the opening', ('Act', 3, 3, .03),
    'Eight warrior sisters ride in over a mountaintop on flying horses, carrying dead heroes home. They laugh and shout to each other across the storm.',
    [('Apocalypse Now', 1979, 'film', 'Helicopters attack a village in Vietnam, playing it from loudspeakers.', W+'Ride_of_the_Valkyries'),
     ("What's Opera, Doc?", 1957, 'cartoon', 'Elmer Fudd sings “Kill the wabbit” to it while hunting Bugs Bunny.', W+"What%27s_Opera,_Doc%3F"),
     ('The Blues Brothers', 1980, 'film', 'The chase led by the leader of the neo-Nazis.', EBERT),
     ('8½', 1963, 'film', 'Heard in Fellini’s film.', W+'Ride_of_the_Valkyries')],
    workEn='The Valkyrie', aka=['Kill the wabbit', 'Flight of the Valkyries', 'Walkürenritt', 'the helicopter music'], lang='de', words='Hojotoho! Heiaha!', means='War cries. They mean nothing but noise.', sung=['women'], lead=['brass'], speed='fast', meter='9/8', mood=['triumphant', 'scary', 'grand'],
    t=tune(132, 'F#3/.5 | B3/.75 F#3/.25 B3/.5 D4/1.5 B3/1.5 | D4/.75 B3/.25 D4/.5 F#4/1.5 D4/1.5 | F#4/.75 D4/.25 F#4/.5 A4/1.5 A3/1.5 | D4/.75 A3/.25 D4/.5 F#4/3', 'horn', 'https://archive.org/details/diewalkre00wagn_3', bar=F(9,2),
      under=[('trombone', 'r/.5 | B2/4.5 | B2/4.5 | D3/4.5 | D3/4.5')]))
add('puccini-turandot-nessun-dorma', 'Nessun dorma', PUC, 'Turandot', 1926, OPERA, 'Act III, near the start, Calaf alone', ('Act', 3, 3, .1),
    'A princess has ordered that nobody in Peking may sleep until someone finds out the stranger’s name. If they fail by dawn, she must marry him. He stands in the dark, sure that he will win.',
    [('World Cup, BBC', 1990, 'sport', 'Pavarotti’s 1972 recording was the BBC’s theme for the tournament in Italy.', W+'Nessun_dorma'),
     ('The Three Tenors', 1994, 'event', 'Sung by all three together at their concerts, again in 1998 and 2002.', W+'Nessun_dorma'),
     ('Grammy Awards', 1998, 'event', 'Pavarotti could not sing that night, and Aretha Franklin sang it in his place.', W+'Nessun_dorma'),
     ('Mission: Impossible – Rogue Nation', 2015, 'film', 'An assassination is planned for the high note at the Vienna State Opera.', ENO, GLY, EBERT),
     ('Bend It Like Beckham', 2002, 'film', 'Heard in the film.', W+'Nessun_dorma'),
     ('Winter Olympics opening', 2006, 'sport', 'Pavarotti sang it in Turin.', W+'Nessun_dorma'),
     ('Winter Olympics opening', 2026, 'sport', 'Andrea Bocelli sang it in Milan.', W+'Nessun_dorma')],
    aka=['Vincerò', 'None shall sleep', 'the football opera song', 'the World Cup song'], lang='it', words='Nessun dorma', means='Nobody shall sleep', sung=['man'], lead=['voice', 'strings'], speed='slow', meter='4/4', mood=['triumphant', 'longing', 'grand'])
add('delibes-lakme-flower', 'Flower Duet', 'Léo Delibes', 'Lakmé', 1883, OPERA, 'Act I, Lakmé and Mallika', ('Act', 3, 1, .25),
    'Two young women go down to the river to gather flowers, and their voices move side by side like the two of them walking.',
    [('British Airways', 1989, 'advert', 'The long-running “face” adverts, in an arrangement by Yanni and Malcolm McLaren.', W+'Lakm%C3%A9'),
     ('The Hunger', 1983, 'film', 'Catherine Deneuve’s vampire plays it on the piano.', W+'Lakm%C3%A9')],
    aka=['the airline music', 'Sous le dôme épais', 'Dôme épais le jasmin'], lang='fr', words='Dôme épais le jasmin', means='Thick dome of jasmine', sung=['woman', 'women'], lead=['voice', 'strings'], speed='slow', meter='6/8', mood=['peaceful', 'dreamy', 'tender'],
    t=tune(68, 'r/.5 D#5/1.5 C#5/.25 D#5/.25 E5/.5 | r/.5 D#5/1.5 C#5/.25 D#5/.25 E5/.5 | r/.5 D#5/.25 E5/.25 D#5/.25 E5/.25 F#5/.25 G#5/.25 F#5/.25 E5/.25 D#5/.25 C#5/.25 | D#5/.25 C#5/.25 B4/.25 C#5/.25 B4/.25 C#5/.25 A#4/1.5', 'flute', W+'D%C3%B4me_%C3%A9pais_le_jasmin', 3,
      under=[('violins', 'r/.5 B4/.25 A#4/.25 B4/.25 A#4/.25 G#4/.5 A#4/.25 B4/.25 C#5/.5 | r/.5 B4/.25 A#4/.25 B4/.25 A#4/.25 G#4/.5 A#4/.25 B4/.25 C#5/.5 | r/.5 B4/.25 C#5/.25 B4/.25 C#5/.25 D#5/.25 E5/.25 D#5/.25 C#5/.25 B4/.25 A#4/.25 | B4/.25 A#4/.25 G#4/.25 A#4/.25 G#4/.25 A#4/.25 F#4/1.5')]))
add('puccini-schicchi-babbino', 'O mio babbino caro', PUC, 'Gianni Schicchi', 1918, OPERA, 'The only act, Lauretta to her father', ('Act', 1, 1, .5),
    'It sounds like a love song. It is a daughter working on her father: let me marry him, or I will throw myself off the Ponte Vecchio. The opera around it is a comedy about cheating a family out of a will.',
    [('A Room with a View', 1985, 'film', 'Kiri Te Kanawa sings it over the opening credits.', 'https://www.criterion.com/current/posts/3724-a-room-with-a-view-english-hearts-and-italian-sunshine'),
     ("Mr. Bean's Holiday", 2007, 'film', 'Mr. Bean lip-syncs to it at a market to earn some money.', GLY),
     ('Luca', 2021, 'film', 'Playing near the start, on the fishermen’s boat.', ENO)],
    aka=['Oh my beloved father', 'O mio bambino caro'], lang='it', words='O mio babbino caro', means='Oh my dear daddy', sung=['woman'], lead=['voice', 'strings'], speed='slow', meter='6/8', mood=['tender', 'longing'],
    t=tune(56, 'Ab4/.5 Ab4/.5 Ab4/.5 C5/1 G4/.5 | F4/1.5 Eb4/1.5 | Ab4/.5 Bb4/.5 C5/.5 Ab4/1 Ab5/.5 | Eb5/2.5 C5/.5 | Eb5/1 Bb4/.5 Db5/1 C5/.5 | Ab4/1.5 Ab4/1.5', 'violins', 'https://archive.org/details/imslp-schicchi-puccini-giacomo', 3))
add('mozart-figaro-sullaria', 'Sull’aria', MOZ, 'Le nozze di Figaro', 1786, OPERA, 'Act III, Susanna and the Countess', ('Act', 4, 3, .7),
    'A Countess dictates a letter and her maid writes it down, repeating the ends of the lines. The letter is bait: it invites the Count to a meeting in the garden so his wife can catch him.',
    [('The Shawshank Redemption', 1994, 'film', 'Andy locks himself in and plays it over the prison loudspeakers, and the whole yard stands still. Red says he never learned what the two ladies were singing about. It was the letter.', W+'Sull%27aria...che_soave_zeffiretto')],
    workEn='The Marriage of Figaro', aka=['Letter Duet', 'Canzonetta sull’aria', 'the prison yard song'], lang='it', words='Sull’aria… che soave zeffiretto', means='On the breeze… what a gentle little breeze', sung=['woman', 'women'], lead=['voice', 'woodwind'], speed='slow', meter='6/8', mood=['peaceful', 'tender'])
add('mozart-figaro-overture', 'The Marriage of Figaro, overture', MOZ, 'Le nozze di Figaro', 1786, OPERA, 'Before the curtain goes up', ('Act', 4, 1, 0),
    'It whispers, then runs. The opera happens in one mad day, and this is the day being wound up.',
    [('Trading Places', 1983, 'film', 'Opening credits, over Philadelphia going to work.', W+'Trading_Places')],
    workEn='The Marriage of Figaro', lead=['strings'], speed='fast', meter='4/4', mood=['playful', 'happy'])
add('mozart-figaro-perdono', 'The Count’s apology', MOZ, 'Le nozze di Figaro', 1786, OPERA, 'Act IV, the last minutes', ('Act', 4, 4, .95),
    'The Count has spent the day chasing his wife’s maid. Caught in front of everyone, he kneels and asks his wife to forgive him, and she does.',
    [('Amadeus', 1984, 'film', 'Salieri watches it from a box and calls it the music of true forgiveness.', 'https://www.filmsite.org/amadeus3.html', W+'Amadeus_(film)')],
    workEn='The Marriage of Figaro', aka=['Contessa, perdono', 'Ah, tutti contenti'], lang='it', words='Contessa, perdono', means='Countess, forgive me', sung=['man', 'woman', 'choir'], lead=['voice'], speed='slow', mood=['tender', 'peaceful'])
add('mozart-giovanni-commendatore', 'The stone guest', MOZ, 'Don Giovanni', 1787, OPERA, 'Act II, the supper scene', ('Act', 2, 2, .85),
    'Don Giovanni killed a man in the first scene and later asked his statue to dinner as a joke. The statue comes. It takes him by the hand and pulls him down to hell.',
    [('Amadeus', 1984, 'film', 'Salieri sees the statue walk in and hears Mozart’s dead father.', W+'Amadeus_(film)')],
    aka=['Commendatore scene', 'Don Giovanni, a cenar teco'], lang='it', words='Don Giovanni, a cenar teco m’invitasti', means='Don Giovanni, you invited me to dine with you', sung=['man', 'men'], lead=['voice', 'brass'], speed='slow', meter='4/4', mood=['scary', 'grand'])
add('mozart-zauberflote-rache', 'Queen of the Night', MOZ, 'Die Zauberflöte', 1791, OPERA, 'Act II, the Queen’s second aria', ('Act', 2, 2, .35),
    'A mother puts a knife in her daughter’s hand and tells her to kill a man, or be disowned. The high notes are her temper.',
    [('Amadeus', 1984, 'film', 'Mozart hears it in his mother-in-law’s scolding, and the film cuts to the stage.', W+'Amadeus_(film)'),
     ('Eat Pray Love', 2010, 'film', 'Julia Roberts eats a plate of spaghetti to it in Rome.', ENO)],
    workEn='The Magic Flute', aka=['Der Hölle Rache', 'the really high opera song', 'ha ha ha ha'], lang='de', words='Der Hölle Rache kocht in meinem Herzen', means='Hell’s revenge is boiling in my heart', sung=['woman'], lead=['voice'], speed='fast', meter='4/4', mood=['angry', 'scary'],
    t=tune(140, 'F5/1.5 F5/.5 G5/1.5 G5/.5 | A5/2 r/1 A5/.25 G5/.25 A5/.25 Bb5/.25 | C6/.5 C6/.5 C6/.5 C6/.5 C6/.5 C6/.5 C6/.5 C6/.5 | F5/2 r/1 F5/.25 E5/.25 F5/.25 G5/.25 | A5/.5 A5/.5 A5/.5 A5/.5 A5/.5 A5/.5 A5/.5 A5/.5 | D5/2 r/1 D5/.25 C5/.25 D5/.25 E5/.25 | F5/.5 F5/.5 F5/.5 C5/.5 G5/.5 G5/.5 G5/.5 C5/.5 | A5/.5 F5/.5 A5/.5 C6/.5 F6/.5 C6/.5 D6/.5 Bb5/.5 | A5/.5 F5/.5 A5/.5 C6/.5 F6/.5 C6/.5 D6/.5 Bb5/.5 | C6/1', 'flute', 'https://www.mutopiaproject.org/', 4))
add('rossini-tell-finale', 'William Tell, the gallop', ROS, 'Guillaume Tell', 1829, OPERA, 'The end of the overture, before the curtain goes up', ('Act', 4, 1, 0),
    'The Swiss cavalry arrives. The overture comes in four pictures: a cello dawn, a storm, a shepherd’s call, and this. The opera that follows is long, serious and rarely staged.',
    [('The Lone Ranger', 1949, 'tv', 'The theme tune, on radio before that and in the films after.', W+'William_Tell_Overture', YC),
     ('A Clockwork Orange', 1971, 'film', 'Played at great speed.', W+'William_Tell_Overture'),
     ('Bugs Bunny Rides Again', 1948, 'cartoon', 'A chase on horseback.', FLOSS),
     ('The Band Concert', 1935, 'cartoon', 'Mickey Mouse conducts it through a tornado.', W+'William_Tell_Overture')],
    workEn='William Tell', aka=['Lone Ranger theme', 'the horse racing music'], lead=['trumpet', 'brass', 'strings'], speed='fast', meter='2/4', mood=['triumphant', 'happy'],
    t=tune(152, 'B4/.25 B4/.25 | B4/.5 B4/.25 B4/.25 B4/.5 B4/.25 B4/.25 | E5/.5 F#5/.5 G#5/.5 B4/.25 B4/.25 | B4/.5 B4/.25 B4/.25 E5/.5 G#5/.25 G#5/.25 | F#5/.5 D#5/.5 B4/.5 B4/.25 B4/.25 | B4/.5 B4/.25 B4/.25 B4/.5 B4/.25 B4/.25 | E5/.5 F#5/.5 G#5/.5 E5/.25 G#5/.25 | B5/1.25 A5/.25 G#5/.25 F#5/.25 | E5/.5 G#5/.5 E5/.5', 'trumpet', 'https://archive.org/details/guglielmotellwil00ross_0', bar=2,
      under=[('horn', 'r/.5 | E3/.5 B3/.5 E3/.5 B3/.5 | E3/.5 B3/.5 E3/.5 B3/.5 | E3/.5 B3/.5 E3/.5 B3/.5 | B3/.5 F#3/.5 B3/.5 F#3/.5 | E3/.5 B3/.5 E3/.5 B3/.5 | E3/.5 B3/.5 E3/.5 B3/.5 | B3/.5 F#3/.5 B3/.5 F#3/.5 | E3/.5 B3/.5 E3/.5')]))
add('rossini-barbiere-largo', 'Largo al factotum', ROS, 'Il barbiere di Siviglia', 1816, OPERA, 'Act I, Figaro’s entrance', ('Act', 2, 1, .15),
    'Figaro walks in and tells the whole street how busy, clever and wanted he is. Everybody is calling his name, and he does the calling himself.',
    [('Mrs. Doubtfire', 1993, 'film', 'Robin Williams’s character is recording it for a cartoon in the first scene.', MN),
     ('Long-Haired Hare', 1949, 'cartoon', 'The opera singer Bugs Bunny goes to war with.', MN),
     ('Hopscotch', 1980, 'film', 'Walter Matthau’s spy sings along.', GLY)],
    workEn='The Barber of Seville', aka=['Figaro Figaro Figaro'], lang='it', words='Largo al factotum della città', means='Make way for the man who does everything in town', sung=['man'], lead=['voice'], speed='fast', meter='6/8', mood=['happy', 'playful'],
    t=tune(150, 'C4/1.5 C4/.5 D4/.5 B3/.5 | C4/.5 D4/.5 B3/.5 C4/.5 D4/.5 B3/.5 | C4/.5 r/1 E4/1.5 | E4/.5', 'bassoon', W+'Largo_al_factotum', 3))
add('rossini-barbiere-overture', 'The Barber of Seville, overture', ROS, 'Il barbiere di Siviglia', 1816, OPERA, 'Before the curtain goes up', ('Act', 2, 1, 0),
    'Nothing in it is about a barber. Rossini had already used it for two earlier operas.',
    [('Rabbit of Seville', 1950, 'cartoon', 'Bugs Bunny shaves Elmer Fudd in time to the whole overture.', MN, 'https://www.houstongrandopera.org/backstage-pass/operas-cartoon-composer'),
     ('Seinfeld, “The Barber”', 1993, 'tv', 'Runs through the episode.', MN)],
    workEn='The Barber of Seville', aka=['the Bugs Bunny barber music'], lead=['strings', 'woodwind'], speed='fast', meter='4/4', mood=['playful', 'happy'])
add('bizet-carmen-habanera', 'Habanera', BIZ, 'Carmen', 1875, OPERA, 'Act I, Carmen’s entrance', ('Act', 4, 1, .35),
    'The factory bell rings and Carmen comes out into the square. She tells every man watching that love is a bird nobody can tame, then throws a flower at the one who isn’t looking.',
    [('Up', 2009, 'film', 'Carl’s slow morning: the alarm clock, the stairlift, the locks on the door.', ENO, GLY, EBERT),
     ('Magnolia', 1999, 'film', 'Heard in the film.', SEA), ('Bad Santa', 2003, 'film', 'Heard in the film.', SEA),
     ('Doritos, Super Bowl', 2007, 'advert', 'Heard in the advert.', SEA),
     ('The Muppets', None, 'tv', 'Beaker sings it.', SEA)],
    aka=['L’amour est un oiseau rebelle', 'Love is a rebellious bird'], lang='fr', words='L’amour est un oiseau rebelle', means='Love is a rebellious bird', sung=['woman'], lead=['voice', 'cello'], speed='walking', meter='2/4', mood=['playful', 'seductive'],
    t=tune(66, 'r/2 | r/1 D5/.5 C#5/.5 | C5/1/3 C5/1/3 C5/1/3 B4/.5 Bb4/.5 | A4/.5 A4/.25 A4/.25 G#4/.5 G4/.5 | F4/1/6 G4/1/6 F4/1/6 E4/.25 F4/.25 G4/.5 F4/.5 | E4/1', 'oboe', W+'Habanera_(aria)', 2,
      under=[('celliPizz', ' | '.join(['D3/.75 A2/.25 F3/.5 A2/.5'] * 5) + ' | D3/.75')]))
add('bizet-carmen-toreador', 'Toreador', BIZ, 'Carmen', 1875, OPERA, 'In the prelude, then sung in Act II', ('Act', 4, 2, .3),
    'A bullfighter walks into a tavern and tells everyone what his job feels like. The tune comes back at the very end, cheering from inside the arena while Carmen is killed outside it.',
    [('The Bad News Bears', 1976, 'film', 'Music from Carmen follows the worst baseball team in the league.', SEA)],
    aka=['Votre toast', 'Toreador Song', 'the bullfighter song'], lang='fr', words='Toréador, en garde!', means='Bullfighter, on your guard!', sung=['man', 'choir'], lead=['voice', 'strings', 'brass'], speed='walking', meter='2/4', mood=['triumphant', 'happy'],
    t=tune(104, 'C5/1 D5/.75 C5/.25 | A4/1 A4/1 | A4/.75 G4/.25 A4/.75 Bb4/.25 | A4/1.5 r/.5 | Bb4/1 G4/.75 C5/.25 | A4/1.5 r/.5 | F4/1 D4/.75 G4/.25 | C4/1.5', 'trumpet', 'https://www.mutopiaproject.org/', 2,
      under=[('trombone', 'F3/.5 r/.5 C3/.5 r/.5 | F3/.5 r/.5 C3/.5 r/.5 | F3/.5 r/.5 C3/.5 r/.5 | F3/.5 r/.5 F3/.5 r/.5 | C3/.5 r/.5 C3/.5 r/.5 | F3/.5 r/.5 F3/.5 r/.5 | D3/.5 r/.5 G3/.5 r/.5 | C3/1')]))
add('verdi-traviata-libiamo', 'The drinking song', VER, 'La traviata', 1853, OPERA, 'Act I, at the party', ('Act', 3, 1, .2),
    'A party in Paris. A shy man who loves the hostess is made to give the toast, and she answers him. The two of them are falling in love in front of everyone, and she knows she is ill.',
    [], aka=['Brindisi', 'Libiamo ne’ lieti calici'], lang='it', words='Libiamo ne’ lieti calici', means='Let’s drink from the joyful cups', sung=['man', 'woman', 'choir'], lead=['voice', 'strings'], speed='fast', meter='3/8', mood=['happy', 'triumphant'],
    t=tune(104, 'F4/.5 | D5/1.5 | D5/.5 F4/.5 D5/.5 | D5/.5 F4/.5 D5/.5 | D5/.5 C#5/.5 D5/.5 | F5/1.5 | F5/.5 Eb5/.5 D5/.5 | C5/.5 C5/.25 B4/.25 C5/.25 D5/.25 | C5/.5 C5/.25 B4/.25 C5/.25 D5/.25 | C5/1 Bb4/.5 | F4/.5', 'clarinet', 'https://www.mutopiaproject.org/', F(3,2),
      under=[('celliPizz', 'r/.5 | ' + ' | '.join(['Bb2/.5 F3/.5 F3/.5'] * 6 + ['F2/.5 F3/.5 F3/.5'] * 3) + ' | Bb2/.5')]))
add('verdi-traviata-sempre', 'Sempre libera', VER, 'La traviata', 1853, OPERA, 'Act I, the end, Violetta alone', ('Act', 3, 1, .97),
    'The guests have gone. Violetta nearly lets herself believe in love, then talks herself out of it at the top of her voice: always free, party to party. His voice comes in from the street anyway.',
    [('The Adventures of Priscilla, Queen of the Desert', 1994, 'film', 'Mimed on the roof of the bus, a silver train flying behind.', OA),
     ('Pretty Woman', 1990, 'film', 'He flies her to San Francisco for her first opera. It is this one, about a woman like her.', ENO, GLY)],    lang='it', words='Sempre libera', means='Always free', sung=['woman', 'man'], lead=['voice'], speed='fast', meter='6/8', mood=['happy', 'restless'])
add('verdi-traviata-amami', 'Amami, Alfredo', VER, 'La traviata', 1853, OPERA, 'Act II, first scene, Violetta’s goodbye', ('Act', 3, 2, .45),
    'She has promised his father that she will leave him, and can’t tell him why. She only says: love me as much as I love you. Then she goes.',
    [('Pretty Woman', 1990, 'film', 'It comes back at the end, from the car, as he climbs the fire escape.', ENO, GLY)],
    lang='it', words='Amami, Alfredo, quant’io t’amo', means='Love me, Alfredo, as much as I love you', sung=['woman'], lead=['voice', 'strings'], speed='slow', meter='4/4', mood=['longing', 'sad'])
add('verdi-rigoletto-donna', 'La donna è mobile', VER, 'Rigoletto', 1851, OPERA, 'Act III, the Duke at the inn', ('Act', 3, 3, .1),
    'The most cheerful tune in the opera belongs to its worst man. Later, Rigoletto stands over a sack he believes holds the Duke’s body, and hears this song start up in the distance.',
    [('Football crowds', None, 'sport', 'Sung from the stands, with new words for each player.', W+'La_donna_%C3%A8_mobile'),
     ('The Family Man', 2000, 'film', 'Nicolas Cage sings it in his apartment.', EBERT)],
    aka=['the pizza advert song', 'Woman is fickle'], lang='it', words='La donna è mobile', means='Woman is changeable. He should know: he means himself.', sung=['man'], lead=['voice'], speed='fast', meter='3/8', mood=['happy', 'playful'],
    t=tune(108, 'D#5/.5 D#5/.5 D#5/.5 | F#5/.75 E5/.25 C#5/.5 | C#5/.5 C#5/.5 C#5/.5 | E5/.75 D#5/.25 B4/.5', 'clarinet', 'https://archive.org/details/rigolettooperain00verd_1', F(3,2),
      under=[('celliPizz', 'B2/.5 F#3/.5 F#3/.5 | F#2/.5 F#3/.5 F#3/.5 | F#2/.5 F#3/.5 F#3/.5 | B2/.5 F#3/.5 F#3/.5')]))
add('verdi-trovatore-anvil', 'Anvil Chorus', VER, 'Il trovatore', 1853, OPERA, 'Act II, the opening', ('Act', 4, 2, .02),
    'Dawn in the mountains. A camp of Romani metalworkers starts the day by swinging hammers at real anvils, in tune and in time.',
    [('Glenn Miller', 1941, 'song', 'His swing version reached number three in the US.', W+'Anvil_Chorus'),
     ('Hail, Hail, the Gang’s All Here', None, 'song', 'By way of a parody in The Pirates of Penzance (1879).', W+'Anvil_Chorus')],
    workEn='The Troubadour', aka=['Vedi! le fosche', 'Hail hail the gang’s all here'], lang='it', words='Chi del gitano i giorni abbella?', means='Who brightens the gypsy’s days?', sung=['choir'], lead=['choir', 'drums'], speed='walking', meter='4/4', mood=['triumphant', 'happy'],
    t=tune(138, 'E4/2 E4/1.5 E4/.5 | E4/1.5 D4/.5 C4/1.5 A3/.5 | G3/1.5 B3/.5 D4/1.5 F4/.5 | E4/1 C4/1', 'horn', 'https://hu.wikipedia.org/', 4,
      under=[('triangle', 'C4/1 C4/1 C4/1 C4/1 | C4/1 C4/1 C4/1 C4/1 | C4/1 C4/1 C4/1 C4/1 | C4/1 C4/1')]))
add('leoncavallo-pagliacci-vesti', 'Vesti la giubba', 'Ruggero Leoncavallo', 'Pagliacci', 1892, OPERA, 'The end of Act I, Canio alone', ('Act', 2, 1, .97),
    'A travelling clown has just learned that his wife loves someone else. The crowd is waiting. He puts the white paint on and tells himself to laugh.',
    [('The Untouchables', 1987, 'film', 'Al Capone weeps in his box at the opera while a murder he ordered is whispered in his ear.', EBERT, W+'Vesti_la_giubba'),
     ('Seinfeld, “The Opera”', 1992, 'tv', 'The gang goes to Pagliacci, and so does Crazy Joe Davola, as a clown.', W+'Vesti_la_giubba'),
     ('Queen, “It’s a Hard Life”', 1984, 'song', 'The first line is this tune.', W+'Vesti_la_giubba'),
     ('The Simpsons, “The Italian Bob”', 2005, 'tv', 'Sung by Sideshow Bob.', W+'Vesti_la_giubba'),
     ('Rice Krispies', 1970, 'advert', 'A father sings that there are no more Rice Krispies. About 1970.', W+'Vesti_la_giubba')],
    workEn='Clowns', aka=['Ridi, Pagliaccio', 'the sad clown song', 'Laugh, clown, laugh'], lang='it', words='Ridi, Pagliaccio', means='Laugh, clown', sung=['man'], lead=['voice'], speed='slow', meter='2/4', mood=['sad', 'angry'], more='Enrico Caruso’s recordings of it, made in 1902, 1904 and 1907, are among the best-selling records of their time.',
    t=tune(46, 'G5/1 F#5/.75 E5/.25 | G5/1 F#5/1 | r/1/3 F#5/1/3 G5/1/3 A5/1/3 G5/.5 F#5/1/6 | A5/1 G5/1', 'violins', 'https://archive.org/details/pagliaccipunchin00leon_0', 2,
      under=[('celli', 'G4/1 F#4/.75 E4/.25 | G4/1 F#4/1 | r/1/3 F#4/1/3 G4/1/3 A4/1/3 G4/.5 F#4/1/6 | A4/1 G4/1')]))
add('puccini-butterfly-unbeldi', 'Un bel dì', PUC, 'Madama Butterfly', 1904, OPERA, 'Act II, near the start', ('Act', 3, 2, .1),
    'Three years ago an American sailor married her and left. Butterfly tells her maid exactly how it will be: a thread of smoke on the sea, a white ship, a man climbing the hill. He does come back, with an American wife.',
    [('Malcolm McLaren, “Madam Butterfly”', 1984, 'song', 'The aria over a drum machine, a UK hit.', W+'Un_bel_d%C3%AC,_vedremo'),
     ('First Love', 1939, 'film', 'Sung by Deanna Durbin.', W+'Un_bel_d%C3%AC,_vedremo'),
     ('Miss Saigon', None, 'event', 'The musical moves Butterfly’s story to the Vietnam War.', 'https://blogs.loc.gov/copyright/2022/01/musicals-based-on-public-domain-works/')],
    workEn='Madame Butterfly', aka=['One fine day', 'Un bel dì vedremo'], lang='it', words='Un bel dì, vedremo', means='One fine day we will see', sung=['woman'], lead=['voice', 'violin'], speed='slow', meter='3/4', mood=['longing', 'tender'],
    t=tune(44, 'Gb5/1.5 Eb5/.5 Gb5/.5 Eb5/.5 | F5/1.5 Db5/.25 Eb5/.25 F5/.5 Db5/.5 | Eb5/1.5 Bb4/.5 Eb5/.5 Bb4/.5 | Db5/2 Eb5/.5 Db5/.5 | Ab4/1.5', 'violins', 'https://archive.org/details/madamabutterflyo00pucc', 3,
      under=[('clarinet', 'Gb4/1.5 Eb4/.5 Gb4/.5 Eb4/.5 | F4/1.5 Db4/.25 Eb4/.25 F4/.5 Db4/.5 | Eb4/1.5 Bb3/.5 Eb4/.5 Bb3/.5 | Db4/2 Eb4/.5 Db4/.5 | Ab3/1.5')]))
add('bellini-norma-casta', 'Casta diva', 'Vincenzo Bellini', 'Norma', 1831, OPERA, 'Act I, Norma’s prayer', ('Act', 2, 1, .35),
    'A priestess calms a crowd that wants war by singing to the moon. She has her own reason: she secretly loves the enemy commander.',
    [('Avengers: Age of Ultron', 2015, 'film', 'Bruce Banner listens to it on headphones to calm down.', ENO)],
    aka=['Chaste goddess'], lang='it', words='Casta diva', means='Pure goddess (she means the moon)', sung=['woman', 'choir'], lead=['voice', 'flute'], speed='slow', meter='12/8', mood=['peaceful', 'dreamy'])
add('giordano-chenier-mamma', 'La mamma morta', 'Umberto Giordano', 'Andrea Chénier', 1896, OPERA, 'Act III, Maddalena', ('Act', 4, 3, .6),
    'The French Revolution burned her house and killed her mother. She tells a man how she kept living, and halfway through the music turns to light.',
    [('Philadelphia', 1993, 'film', 'Tom Hanks’s character explains it to his lawyer, line by line, while Maria Callas sings.', W+'La_mamma_morta', GLY)],
    aka=['the Philadelphia aria'], lang='it', words='La mamma morta', means='My dead mother', sung=['woman'], lead=['voice', 'cello'], speed='slow', mood=['sad', 'longing'])
add('mascagni-cavalleria-intermezzo', 'Intermezzo', 'Pietro Mascagni', 'Cavalleria rusticana', 1890, OPERA, 'Two thirds of the way in, with the stage empty', ('Act', 1, 1, .68),
    'Everyone is in church for Easter. A secret has just been told and a man is going to die for it, but for three minutes the village square is empty and the orchestra plays.',
    [('Raging Bull', 1980, 'film', 'Opening credits: a boxer alone in the ring, in slow motion.', W+'Cavalleria_rusticana', HOU),
     ('The Godfather Part III', 1990, 'film', 'The whole ending is set at a performance of this opera, and the Intermezzo plays on the steps.', W+'Cavalleria_rusticana', HOU)],
    workEn='Rustic Chivalry', aka=['the Raging Bull music', 'the Godfather III music'], lead=['strings', 'organ', 'harp'], speed='slow', meter='3/4', mood=['longing', 'sad', 'peaceful'],
    t=tune(58, 'A5/2 C6/1 | F5/2 A5/1 | D5/1 D6/.5 C6/.5 Bb5/.5 F5/.5 | A5/2 G5/1 | Bb5/2 D5/1 | A5/1 C6/1 F5/1 | A5/2 G5/1 | F5/3', 'violins', 'https://archive.org/details/intermezzosinfon01masc', 3,
      under=[('violas', 'A4/2 C5/1 | F4/2 A4/1 | D4/1 D5/.5 C5/.5 Bb4/.5 F4/.5 | A4/2 G4/1 | Bb4/2 D4/1 | A4/1 C5/1 F4/1 | A4/2 G4/1 | F4/3'),
             ('harp', 'F2/.5 C3/.5 F3/.5 A3/.5 E2/.5 C3/.5 | D2/.5 A2/.5 D3/.5 F3/.5 C3/.5 A3/.5 | Bb2/.5 F3/.5 Bb3/.5 D4/.5 G2/.5 D3/.5 | C3/.5 F3/.5 A3/.5 C4/.5 C3/.5 E3/.5 | G2/.5 D3/.5 G3/.5 Bb3/.5 Bb2/.5 F3/.5 | F2/.5 C3/.5 F3/.5 A3/.5 D2/.5 A3/.5 | C2/.5 F3/.5 A3/.5 C4/.5 C2/.5 E3/.5 | F2/.5 C3/.5 F3/.5 A3/1.5')]))
add('offenbach-hoffmann-barcarolle', 'Barcarolle', 'Jacques Offenbach', 'Les contes d’Hoffmann', 1881, OPERA, 'The start of the Venice act', None,
    'Night on a canal in Venice, and the music rocks like the boat. The poet Hoffmann is about to lose his reflection to the woman singing.',
    [('Life Is Beautiful', 1997, 'film', 'Heard at the opera, and again when he plays the record out into the camp so that his wife will hear it.', W+'Belle_nuit,_%C3%B4_nuit_d%27amour'),
     ('Titanic', 1997, 'film', 'Played by the ship’s band.', W+'Belle_nuit,_%C3%B4_nuit_d%27amour'),
     ('Midnight in Paris', 2011, 'film', 'Heard in the film.', W+'Belle_nuit,_%C3%B4_nuit_d%27amour'),
     ('G.I. Blues', 1960, 'film', 'Elvis Presley’s “Tonight Is So Right for Love” is this tune.', W+'Belle_nuit,_%C3%B4_nuit_d%27amour')],
    workEn='The Tales of Hoffmann', aka=['Belle nuit, ô nuit d’amour'], lang='fr', words='Belle nuit, ô nuit d’amour', means='Lovely night, oh night of love', sung=['women', 'woman'], lead=['voice', 'harp'], speed='slow', meter='6/8', mood=['dreamy', 'peaceful', 'tender'],
    t=tune(66, 'F#4/1 G4/.5 G4/1 F#4/.5 | F#4/.5 E4/.5 G4/.5 G4/1 F#4/.5 | F#4/.5 E4/.5 G4/.5 G4/1 F#4/.5 | F#4/1.5 F#4/1 r/.5 | A4/1 B4/.5 B4/1 C#5/.5 | C#5/1 D5/.5 D5/1 C#5/.5 | C#5/1 B4/.5 B4/1 A4/.5 | A4/1.5 A4/1', 'violins', 'https://archive.org/details/31761104096755', 3,
      under=[('harp', ' | '.join(['D3/.5 A3/.5 D4/.5 F#4/.5 D4/.5 A3/.5', 'A2/.5 A3/.5 C#4/.5 G4/.5 C#4/.5 A3/.5', 'A2/.5 A3/.5 C#4/.5 G4/.5 C#4/.5 A3/.5', 'D3/.5 A3/.5 D4/.5 F#4/.5 D4/.5 A3/.5', 'D3/.5 A3/.5 D4/.5 F#4/.5 D4/.5 A3/.5', 'A2/.5 A3/.5 C#4/.5 G4/.5 C#4/.5 A3/.5', 'A2/.5 A3/.5 C#4/.5 G4/.5 C#4/.5 A3/.5', 'D3/.5 A3/.5 D4/.5 F#4/1'])),
             ('violas', 'r/3 | r/3 | r/3 | r/3 | A4/1 B4/.5 B4/1 A4/.5 | A4/1 B4/.5 B4/1 A4/.5 | A4/1 G4/.5 G4/1 F#4/.5 | F#4/1.5 F#4/1')]))
add('bizet-pearlfishers-duet', 'The Pearl Fishers duet', BIZ, 'Les pêcheurs de perles', 1863, OPERA, 'Act I, Nadir and Zurga', ('Act', 3, 1, .3),
    'Two old friends remember the evening they both fell for the same woman in a temple, and swear she will never come between them.',
    [('Gallipoli', 1981, 'film', 'The officer plays the record in his dugout the night before the attack.', W+'Au_fond_du_temple_saint')],
    workEn='The Pearl Fishers', aka=['Au fond du temple saint'], lang='fr', words='Au fond du temple saint', means='At the back of the holy temple', sung=['men', 'man'], lead=['voice', 'flute', 'harp'], speed='slow', mood=['longing', 'peaceful'])
add('puccini-tosca-tedeum', 'Te Deum', PUC, 'Tosca', 1900, OPERA, 'The end of Act I', ('Act', 3, 1, .95),
    'A chief of police plots a murder and a rape in the middle of a church service. Bells, organ, cannon and choir pile up behind him until he remembers where he is and joins in the prayer.',
    [('Quantum of Solace', 2008, 'film', 'James Bond listens in on the villains at an open-air Tosca on the lake at Bregenz.', 'https://eno.org/?p=138055')],
    aka=['Va, Tosca'], lang='it', words='Va, Tosca!', means='Go, Tosca!', sung=['man', 'choir'], lead=['voice', 'choir', 'organ'], speed='slow', mood=['grand', 'scary'])
add('puccini-tosca-lucevan', 'E lucevan le stelle', PUC, 'Tosca', 1900, OPERA, 'Act III, before dawn', ('Act', 3, 3, .3),
    'A painter has an hour before he is shot. He tries to write to Tosca, and remembers one night instead.',
    [('Happy Feet Two', 2011, 'film', 'Sung with new words by a baby penguin.', ENO)],
    aka=['And the stars were shining'], lang='it', words='E lucevan le stelle', means='And the stars were shining', sung=['man'], lead=['voice', 'clarinet'], speed='slow', mood=['sad', 'longing'])
add('offenbach-orphee-cancan', 'The Can-can', 'Jacques Offenbach', 'Orphée aux enfers', 1858, OPERA, 'The party in hell, near the end', ('Act', 2, 2, .9),
    'The gods are bored with heaven, so they go to a party in hell. Offenbach called it an infernal gallop. The famous dance took the tune over later.',
    [('Moulin Rouge!', 2001, 'film', 'Turns up in the pitch for the show.', 'https://eno.org/?p=114086'),
     ('The Little Mermaid', 1989, 'cartoon', 'The chef chases Sebastian the crab around the kitchen.', 'https://eno.org/?p=114086')],
    workEn='Orpheus in the Underworld', aka=['Galop infernal', 'cancan'], lead=['strings', 'brass'], speed='fast', meter='2/4', mood=['happy', 'playful'],
    t=tune(150, 'C5/2 | D5/.5 F5/.5 E5/.5 D5/.5 | G5/1 G5/1 | G5/.5 A5/.5 E5/.5 F5/.5 | D5/1 D5/1 | D5/.5 F5/.5 E5/.5 D5/.5 | C5/.5 C6/.5 B5/.5 A5/.5 | G5/.5 F5/.5 E5/.5 D5/.5 | C5/2', 'violins', 'https://archive.org/details/orpheauxenfers00offe', bar=2,
      under=[('celliPizz', 'C3/.5 G3/.5 C3/.5 G3/.5 | G2/.5 G3/.5 G2/.5 G3/.5 | C3/.5 G3/.5 C3/.5 G3/.5 | C3/.5 G3/.5 C3/.5 G3/.5 | G2/.5 G3/.5 G2/.5 G3/.5 | G2/.5 G3/.5 G2/.5 G3/.5 | C3/.5 G3/.5 C3/.5 G3/.5 | G2/.5 G3/.5 G2/.5 G3/.5 | C3/1')]))
add('rimsky-bumblebee', 'Flight of the Bumblebee', 'Nikolai Rimsky-Korsakov', 'The Tale of Tsar Saltan', 1900, OPERA, 'Act III, between two scenes', ('Act', 4, 3, .3),
    'A swan turns a prince into a bee so that he can fly across the sea, spy on the father who threw him away, and sting his aunts.',
    [('The Green Hornet', 1966, 'tv', 'The theme tune, on a racing trumpet.', YC)],
    aka=['the bee music'], lead=['violin', 'flute'], speed='fast', meter='2/4', mood=['restless', 'playful'],
    t=tune(150, 'E6/.25 D#6/.25 D6/.25 C#6/.25 D6/.25 C#6/.25 C6/.25 B5/.25 | C6/.25 B5/.25 Bb5/.25 A5/.25 G#5/.25 G5/.25 F#5/.25 F5/.25 | E5/.25 D#5/.25 D5/.25 C#5/.25 D5/.25 C#5/.25 C5/.25 B4/.25 | C5/.25 B4/.25 Bb4/.25 A4/.25 G#4/.25 G4/.25 F#4/.25 F4/.25 | E4/.25 D#4/.25 D4/.25 C#4/.25 C4/.25 F4/.25 E4/.25 D#4/.25 | E4/.25 D#4/.25 D4/.25 C#4/.25 C4/.25 C#4/.25 D4/.25 D#4/.25 | E4/.25 D#4/.25 D4/.25 C#4/.25 C4/.25 F4/.25 E4/.25 D#4/.25 | E4/.25 D#4/.25 D4/.25 C#4/.25 C4/.25 C#4/.25 D4/.25 D#4/.25 | E4/.5', 'flute', bar=2))
add('wagner-lohengrin-bridal', 'Here Comes the Bride', WGN, 'Lohengrin', 1850, OPERA, 'Act III, the opening scene', ('Act', 3, 3, .06),
    'In the opera it comes after the wedding, not before: friends sing the couple to their bedroom. By the end of that night the marriage is over.',
    [('Weddings', 1858, 'event', 'Queen Victoria’s daughter had it played at her wedding in 1858, and it caught on.', W+'Bridal_Chorus')],
    aka=['Bridal Chorus', 'Wedding March', 'Treulich geführt'], lang='de', words='Treulich geführt', means='Faithfully led', sung=['choir'], lead=['choir', 'organ', 'harp'], speed='walking', meter='2/4', mood=['tender', 'grand'],
    t=tune(66, 'F4/1 Bb4/.75 Bb4/.25 | Bb4/1.5 r/.5 | F4/1 C5/.75 A4/.25 | Bb4/1.5 r/.5 | F4/1 Bb4/.75 Eb5/.25 | Eb5/1 D5/.5 r/.25 Bb4/.25 | Bb4/1 A4/.75 Bb4/.25 | C5/1.5', 'clarinet', 'https://hu.wikipedia.org/', 2,
      under=[('harp', 'Bb2/1 F3/.5 D4/.5 | Bb2/.5 F3/.5 D4/1 | F2/1 F3/.5 Eb4/.5 | Bb2/.5 F3/.5 D4/1 | Bb2/1 F3/.5 D4/.5 | Eb3/1 Bb3/1 | F2/1 F3/1 | F2/.5 C3/.5 F3/.5')]))
add('borodin-igor-polovtsian', 'Polovtsian Dances', 'Alexander Borodin', 'Prince Igor', 1890, OPERA, 'The end of Act II in most versions', ('Act', 4, 2, .85),
    'A captured Russian prince is entertained by the enemy khan. The first dancers are young women, homesick captives too.',
    [('Kismet', 1953, 'event', 'The Broadway song “Stranger in Paradise” is this tune.', W+'Polovtsian_Dances'),
     ('Winter Olympics opening', 2014, 'sport', 'Played at the ceremony in Sochi.', W+'Polovtsian_Dances')],
    aka=['Stranger in Paradise', 'Gliding Dance of the Maidens'], lang='ru', words='Uletay na krylyakh vetra', means='Fly away on the wings of the wind', sung=['women', 'choir'], lead=['oboe', 'choir'], speed='walking', meter='4/4', mood=['longing', 'dreamy'],
    t=tune(80, 'B4/.5 B4/.5 F#5/1.5 E5/.25 F#5/.25 D5/.5 C#5/.25 B4/.25 | C#5/.25 D5/.25 E5/1.5 E5/.5 F#5/.5 C#5/.5 B4/.25 A4/.25 | F#4/.5 F#4/.5 B4/1.5 C#5/.5 B4/.5 A4/.25 G#4/.25 | A4/.25 G#4/.25 F#4/1.5', 'oboe', W+'Polovtsian_Dances', 4,
      under=[('harp', 'B2/.5 F#3/.5 B3/.5 D4/.5 F#4/.5 D4/.5 B3/.5 F#3/.5 | A2/.5 E3/.5 A3/.5 C#4/.5 E4/.5 C#4/.5 A3/.5 E3/.5 | B2/.5 F#3/.5 B3/.5 D4/.5 E3/.5 B3/.5 D4/.5 E4/.5 | F#2/.5 C#3/.5 F#3/.5 A3/.5')]))
add('ponchielli-gioconda-hours', 'Dance of the Hours', 'Amilcare Ponchielli', 'La Gioconda', 1876, OPERA, 'Act III, a ballet at a party', ('Act', 4, 3, .7),
    'A nobleman puts on a ballet for his guests: the hours of dawn, day, evening and night. Then he pulls back a curtain to show them his wife’s body.',
    [('Fantasia', 1940, 'cartoon', 'Danced by ostriches, hippos, elephants and alligators.', W+'Dance_of_the_Hours'),
     ('Hello Muddah, Hello Fadduh', 1963, 'song', 'Allan Sherman’s letter home from summer camp.', W+'Dance_of_the_Hours')],
    aka=['the dancing hippos', 'Hello Muddah Hello Fadduh'], lead=['strings', 'flute'], speed='walking', mood=['playful', 'happy'])
add('dvorak-rusalka-moon', 'Song to the Moon', DV, 'Rusalka', 1901, OPERA, 'Act I, Rusalka at the lake', ('Act', 3, 1, .3),
    'A water spirit has fallen in love with a human who can’t see her. She asks the moon to tell him. It is the same old story as The Little Mermaid, and it ends worse.',
    [('Driving Miss Daisy', 1989, 'film', 'Playing on the car radio.', DVO)],
    aka=['Měsíčku na nebi hlubokém'], lang='cs', words='Měsíčku na nebi hlubokém', means='Little moon in the deep sky', sung=['woman'], lead=['voice', 'harp'], speed='slow', meter='3/8', mood=['longing', 'dreamy', 'tender'])
add('wagner-rheingold-prelude', 'Das Rheingold, the opening', WGN, 'Das Rheingold', 1869, OPERA, 'The first four minutes', ('Scene', 4, 1, .0),
    'The bottom of the river Rhine, before anything has happened. One chord, starting from almost nothing, for more than four minutes.',
    [('The New World', 2005, 'film', 'English ships arrive in Virginia.', WAG),
     ('Nosferatu the Vampyre', 1979, 'film', 'The journey to the castle.', WAG)],
    workEn='The Rhinegold', aka=['one long chord'], lead=['horn', 'strings'], speed='slow', meter='6/8', mood=['dreamy', 'peaceful', 'grand'],
    t=tune(76, 'Eb3/1 G3/.5 Bb3/1 Eb4/.5 | G4/1 Bb4/.5 Eb5/1 G4/.5 | Bb4/3', 'horn', bar=3, under=[('basses', 'Eb2/3 | Eb2/3 | Eb2/3'), ('bassoon', 'Bb2/3 | Bb2/3 | Bb2/3'),
      ('horn', 'r/3 | Eb3/1 G3/.5 Bb3/1 Eb4/.5 | G4/1 Bb4/.5 Eb4/1.5')]))
add('wagner-tristan-prelude', 'Tristan und Isolde, the opening', WGN, 'Tristan und Isolde', 1865, OPERA, 'Before the curtain goes up', ('Act', 3, 1, 0),
    'Wanting, set to music. Each phrase climbs to a chord that asks for an answer and doesn’t get one. The answer comes four hours later, on the last page.',
    [('Melancholia', 2011, 'film', 'A planet drifts towards the Earth in slow motion.', CM),
     ('Excalibur', 1981, 'film', 'Heard for Lancelot and Guinevere.', WAG),
     ('Un Chien Andalou', 1929, 'film', 'Buñuel and Dalí’s short film. The ending of the opera.', WAG),
     ('Romeo + Juliet', 1996, 'film', 'The tomb scene, with the ending of the opera.', WAG)],
    workEn='Tristan and Isolde', aka=['the Tristan chord'], lead=['cello', 'oboe'], speed='slow', meter='6/8', mood=['longing', 'sad', 'restless'],
    t=tune(44, 'A3/.5 | F4/2.5 E4/.5 | G#4/2.5 A4/.5 | A#4/.5 B4/1.5', 'oboe*', W+'Tristan_und_Isolde', 3,
      under=[('celli', 'A3/.5 | F4/2.5 E4/.5 | D#4/3 | D4/2'), ('bassoon', 'r/.5 | r/3 | B3/3 | G#3/2'), ('celli', 'r/.5 | r/3 | F3/3 | E3/2'), ('oboe', 'r/.5 | r/3 | G#4/2.5 A4/.5 | A#4/.5 B4/1.5')]))
add('wagner-parsifal-prelude', 'Parsifal, the opening', WGN, 'Parsifal', 1882, OPERA, 'Before the curtain goes up', ('Act', 3, 1, 0),
    'One line, nobody under it, no beat you can find. The next voices join as light rather than as harmony.',
    [('Excalibur', 1981, 'film', 'Heard with the search for the Grail.', WAG)],
    lead=['strings', 'trumpet'], speed='slow', meter='4/4', mood=['peaceful', 'grand'], open=dict(piece='act1', bar=1))
add('wagner-tannhauser-pilgrims', 'Pilgrims’ Chorus', WGN, 'Tannhäuser', 1845, OPERA, 'In the overture, then Act III', ('Act', 3, 3, .12),
    'Pilgrims come home from Rome, forgiven. The hero should be with them, and he isn’t.',
    [("What's Opera, Doc?", 1957, 'cartoon', 'Bugs and Elmer’s love song, “Return My Love”.', FLOSS)],
    aka=['Return my love'], lang='de', words='Beglückt darf nun dich, o Heimat, ich schauen', means='Happy, I may see you now, my home', sung=['choir', 'men'], lead=['horn', 'choir', 'brass'], speed='slow', meter='3/4', mood=['grand', 'peaceful'])
add('flotow-martha-mappari', 'M’apparì', 'Friedrich von Flotow', 'Martha', 1847, OPERA, 'Act III, Lyonel alone', ('Act', 4, 3, .5),
    'A lady dressed up as a servant girl for a joke, and a farmer fell in love with someone who doesn’t exist.',
    [('Breaking Away', 1979, 'film', 'A cyclist from Indiana, pretending to be Italian, serenades a student with it.', W+'Breaking_Away')],
    aka=['Ach! so fromm'], lang='it', words='M’apparì tutt’amor', means='She appeared to me, all love', sung=['man'], lead=['voice'], speed='slow', mood=['longing', 'tender'], more='The opera is German. Tenors made the Italian version famous.')

# ---------------------------------------------------------------- symphonies and orchestra
MV = 'Movement'
add('beethoven-sym5-1', 'Beethoven’s Fifth', BEE, 'Symphony No. 5', 1808, SYM, 'First movement, the first notes', (MV, 4, 1, 0),
    'Four notes, and nearly everything in the movement is built from them. The symphony starts here in the dark and ends in a blaze of brass.',
    [('BBC broadcasts to occupied Europe', 1941, 'event', 'Short short short long is V in Morse code, V for Victory, so a drum tapped it before the news.', W+'Symphony_No._5_(Beethoven)'),
     ('Saturday Night Fever', 1977, 'film', 'As “A Fifth of Beethoven”, a disco number one.', W+'A_Fifth_of_Beethoven'),
     ('The Breakfast Club', 1985, 'film', 'Heard in the film.', CARNEGIE)],
    aka=['da da da dum', 'fate knocking at the door'], lead=['strings'], speed='fast', meter='2/4', mood=['angry', 'restless', 'grand'],
    t=tune(200, 'r/.5 G4/.5 G4/.5 G4/.5 | Eb4/5 | r/.5 F4/.5 F4/.5 F4/.5 | D4/6', 'violas', W+'Symphony_No._5_(Beethoven)', under=[('celli', 'r/.5 G3/.5 G3/.5 G3/.5 | Eb3/5 | r/.5 F3/.5 F3/.5 F3/.5 | D3/6'), ('clarinet', 'r/.5 G4/.5 G4/.5 G4/.5 | Eb4/5 | r/.5 F4/.5 F4/.5 F4/.5 | D4/6')]))
add('beethoven-sym6-1', 'The Pastoral Symphony', BEE, 'Symphony No. 6', 1808, SYM, 'First movement, the opening', (MV, 5, 1, 0),
    'Beethoven wrote what it is about himself: cheerful feelings on arriving in the country. Later there is a brook, a village dance and a storm.',
    [('Fantasia', 1940, 'cartoon', 'Centaurs, cupids and a drunk Bacchus.', 'https://chicagosymphony.org/inside-the-music/article/9859/take-6-beethovens-pastoral-symphony-in-popula'),
     ('Soylent Green', 1973, 'film', 'An old man chooses to die watching films of the green world that is gone.', 'https://chicagosymphony.org/inside-the-music/article/9859/take-6-beethovens-pastoral-symphony-in-popula')],
    lead=['violin', 'strings'], speed='walking', meter='2/4', mood=['happy', 'peaceful'],
    t=tune(108, 'r/.5 A4/.5 Bb4/.5 D5/.5 | C5/.5 Bb4/.25 A4/.25 G4/.5 C4/.5 | F4/.5 G4/.5 A4/.5 Bb4/.25 A4/.25 | G4/2', 'violins', W+'Symphony_No._6_(Beethoven)', 2, under=[('celli', 'F3/2 | F3/2 | F3/2 | C3/2')]))
add('beethoven-sym7-2', 'Beethoven’s Seventh, the slow movement', BEE, 'Symphony No. 7', 1813, SYM, 'Second movement', (MV, 4, 2, .02),
    'Long, short short, long, long: a step that never stops, with more and more instruments walking on it. At the first performance the audience asked to hear it again on the spot.',
    [('The King’s Speech', 2010, 'film', 'The king’s wartime radio speech, word by word.', CARNEGIE),
     ('Mr. Holland’s Opus', 1995, 'film', 'The teacher tells his class about Beethoven’s deafness.', CARNEGIE)],
    aka=['Allegretto', 'the King’s Speech music'], lead=['cello', 'strings'], speed='walking', meter='2/4', mood=['sad', 'grand'],
    t=tune(72, 'E4/1 E4/.5 E4/.5 | E4/1 E4/1 | E4/1 E4/.5 E4/.5 | E4/1 E4/1 | E4/1 E4/.5 F#4/.5 | G4/1 G4/1 | G4/1 G4/.5 G4/.5 | G4/1 r/1 | G4/1 G4/.5 A4/.5 | B4/1 B4/1 | F#4/1 F#4/.5 G#4/.5 | A4/1 A4/1 | E4/1 E4/.5 E4/.5 | E4/1 E4/1 | E4/1 F#4/.5 G#4/.5 | A4/1', 'violas', 'https://www.mutopiaproject.org/', 2))
add('beethoven-sym9-ode', 'Ode to Joy', BEE, 'Symphony No. 9', 1824, SYM, 'Fourth movement', (MV, 4, 4, .15),
    'The orchestra tries the first three movements again and turns each one down. Then the cellos and basses, very quietly, find this. A symphony had never had singers in it before.',
    [('Die Hard', 1988, 'film', 'The vault opens.', CARNEGIE, CM), ('A Clockwork Orange', 1971, 'film', 'The hero’s favourite, used against him.', CARNEGIE, CM),
     ('European anthem', 1972, 'event', 'Without words, so that it belongs to every language.', W+'Symphony_No._9_(Beethoven)'),
     ('Berlin, after the Wall', 1989, 'event', 'Leonard Bernstein changed the word joy to freedom.', W+'Symphony_No._9_(Beethoven)')],
    aka=['An die Freude', 'Joyful joyful', 'the European anthem'], lang='de', words='Freude, schöner Götterfunken', means='Joy, beautiful spark of the gods', sung=['choir', 'man', 'woman'], lead=['cello', 'choir'], speed='walking', meter='4/4', mood=['happy', 'triumphant', 'grand'],
    t=tune(132, 'F#3/2 G3/1 A3/1 | A3/1 G3/1 F#3/1 E3/1 | D3/2 E3/1 F#3/1 | F#3/1.5 E3/.5 E3/2 | F#3/2 G3/1 A3/1 | A3/1 G3/1 F#3/1 E3/1 | D3/2 E3/1 F#3/1 | E3/1.5 D3/.5 D3/2', 'celli', W+'Symphony_No._9_(Beethoven)', 4))
add('beethoven-sym9-scherzo', 'Beethoven’s Ninth, the scherzo', BEE, 'Symphony No. 9', 1824, SYM, 'Second movement', (MV, 4, 2, .01),
    'The kettledrums get to play the tune. Early audiences clapped in the middle of it.',
    [('The Huntley-Brinkley Report', 1956, 'tv', 'The closing theme of NBC’s evening news until 1970.', W+'Symphony_No._9_(Beethoven)')],
    aka=['the NBC news music'], lead=['strings', 'drums'], speed='fast', meter='3/4', mood=['restless', 'playful'],
    t=tune(300, 'A5/1.5 A4/.5 A5/1 | D5/1 E5/1 F5/1 | E5/1 F5/1 G5/1 | F5/1 E5/1 D5/1 | F5/1 E5/1 D5/1 | C5/1 B4/1 A4/1 | G#4/1 A4/1 B4/1 | A4/1 G#4/1 A4/1', 'violins', W+'Symphony_No._9_(Beethoven)', 3))
add('mozart-sym40-1', 'Mozart’s 40th', MOZ, 'Symphony No. 40', 1788, SYM, 'First movement, the opening', (MV, 4, 1, 0),
    'The accompaniment starts first, as if you had opened a door on it. One of only two symphonies Mozart wrote in a minor key.',
    [('Waldo de los Ríos', 1971, 'song', 'A pop version with a drum kit, number one in the Netherlands.', W+'Waldo_de_los_R%C3%ADos')],
    aka=['the ringtone Mozart'], lead=['violin', 'strings'], speed='fast', meter='2/2', mood=['restless', 'sad'],
    t=tune(210, 'Eb5/.5 D5/.5 | D5/1 Eb5/.5 D5/.5 D5/1 Eb5/.5 D5/.5 | D5/1 Bb5/1 r/1 Bb5/.5 A5/.5 | G5/1 G5/.5 F5/.5 Eb5/1 Eb5/.5 D5/.5 | C5/1 C5/1', 'violins', W+'Symphony_No._40_(Mozart)', 4,
      under=[('violas', 'r/1 | Bb3/.5 G4/.5 Bb3/.5 G4/.5 Bb3/.5 G4/.5 Bb3/.5 G4/.5 | Bb3/.5 G4/.5 Bb3/.5 G4/.5 Bb3/.5 G4/.5 Bb3/.5 G4/.5 | Bb3/.5 G4/.5 Bb3/.5 G4/.5 Bb3/.5 G4/.5 Bb3/.5 G4/.5 | C4/.5 G4/.5 C4/.5 G4/.5')]))
add('mozart-sym25-1', 'Mozart’s 25th', MOZ, 'Symphony No. 25', 1773, SYM, 'First movement, the opening', (MV, 4, 1, 0),
    'Mozart was seventeen. The strings play off the beat, so that the ground seems to be shaking.',
    [('Amadeus', 1984, 'film', 'On the film’s soundtrack.', W+'Amadeus_(film)')],
    aka=['the little G minor', 'the Amadeus music'], lead=['strings', 'oboe'], speed='fast', meter='4/4', mood=['angry', 'restless'],
    t=tune(190, 'G5/.5 G5/1 G5/1 G5/1 G5/.5 | D5/.5 D5/1 D5/1 D5/1 D5/.5 | Eb5/.5 Eb5/1 Eb5/1 Eb5/1 Eb5/.5 | F#4/.5 F#4/1 F#4/1 F#4/1 F#4/.5 | G4/.5 Bb4/.5 D5/.5 G5/.5 Bb5/.25 A5/.25 G5/.25 F#5/.25 G5/1', 'violins', 'https://www.mutopiaproject.org/', 4,
      under=[('oboe', 'G5/4 | D5/4 | Eb5/4 | F#4/4 | G4/1')]))
add('schubert-sym8-1', 'The Unfinished Symphony', 'Franz Schubert', 'Symphony No. 8', 1822, SYM, 'First movement, the cellos', (MV, 2, 1, .12),
    'Schubert finished two movements, began a third, and lived six more years without going back. The cellos sing this one, and it breaks off without finishing.',
    [('Minority Report', 2002, 'film', 'Tom Cruise conducts it with his hands while he sorts images of a murder.', W+'Minority_Report_(soundtrack)')],
    lead=['cello'], speed='walking', meter='3/4', mood=['tender', 'longing'],
    t=tune(96, 'G3/1 D3/1.5 G3/.5 | F#3/.75 G3/.25 A3/1.5 G3/.5 | F#3/.75 G3/.25 A3/.5 D3/.5 E3/.5 F#3/.5 | G3/1 D3/2 | G3/1 D3/1.5 G3/.5 | G#3/.75 A3/.25 B3/1.5 A3/.5 | G#3/.75 A3/.25 B3/.5 E3/.5 F#3/.5 G#3/.5 | A3/1 E3/1.5 G#3/.5 | A3/1 D3/1 E3/.5 F#3/.5 | G3/1', 'celli', W+'Symphony_No._8_(Schubert)', 3))
add('berlioz-fantastique-5', 'Dies irae', 'Hector Berlioz', 'Symphonie fantastique', 1830, SYM, 'Fifth movement, the witches’ party', (MV, 5, 5, .33),
    'A man dreams that he has died and that witches are dancing at his funeral. Church bells ring and the low brass play a chant that is centuries older than the symphony.',
    [('The Shining', 1980, 'film', 'The car climbs the mountain road to a synthesizer version of the chant.', HOU)],
    workEn='Fantastic Symphony', aka=['Day of wrath', 'the Shining music'], lead=['brass', 'bells'], speed='walking', meter='6/8', mood=['scary', 'grand'],
    t=tune(200, 'Eb3/3 D3/3 Eb3/3 C3/3 D3/3 Bb2/3 C3/3 C3/3', 'tuba', W+'Symphonie_fantastique', under=[('bassoon', 'Eb3/3 D3/3 Eb3/3 C3/3 D3/3 Bb2/3 C3/3 C3/3')]), more='The chant itself, Dies irae, is a medieval church song about the Day of Judgement.')
add('brahms-sym3-3', 'Brahms’s Third, the third movement', 'Johannes Brahms', 'Symphony No. 3', 1883, SYM, 'Third movement', (MV, 4, 3, 0),
    'Where most symphonies put a dance, Brahms put this. The cellos have it first, high up where they sound close to breaking.',
    [('Goodbye Again', 1961, 'film', 'The love theme of the film, from the novel Do You Like Brahms?', W+'Brahms%27s_Third_Symphony_in_popular_culture'),
     ('Santana, “Love of My Life”', 1999, 'song', 'Opens with it on the guitar.', W+'Brahms%27s_Third_Symphony_in_popular_culture'),
     ('Frank Sinatra, “Take My Love”', 1951, 'song', 'Words set to it.', W+'Brahms%27s_Third_Symphony_in_popular_culture'),
     ('Jane Birkin, “Baby Alone in Babylone”', 1983, 'song', 'By Serge Gainsbourg.', W+'Brahms%27s_Third_Symphony_in_popular_culture')],
    aka=['Poco allegretto'], lead=['cello', 'horn'], speed='walking', meter='3/8', mood=['longing', 'sad'])
add('saintsaens-organ', 'The Organ Symphony', 'Camille Saint-Saëns', 'Symphony No. 3', 1886, SYM, 'The finale, when the organ comes in', (MV, 2, 2, .55),
    'The organ has been humming under the orchestra where you could hardly tell. Then it comes in with everything it has.',
    [('Babe', 1995, 'film', 'The farmer sings “If I Had Words” to the pig, and dances.', 'https://www.yourclassical.org/story/2014/11/24/babe-saint-saens', W+'Symphony_No._3_(Saint-Sa%C3%ABns)'),
     ('“If I Had Words”', 1977, 'song', 'The pop song the film borrowed.', 'https://www.yourclassical.org/story/2014/11/24/babe-saint-saens')],
    aka=['the Babe song', 'If I had words'], lead=['organ', 'strings'], speed='walking', mood=['grand', 'triumphant', 'happy'])
add('dvorak-sym9-largo', 'The New World, the slow movement', DV, 'Symphony No. 9', 1893, SYM, 'Second movement', (MV, 4, 2, .05),
    'A Czech composer in New York, homesick. He gave the tune to the cor anglais, an oboe with a lower, darker voice.',
    [('Hovis bread', 1973, 'advert', 'A boy pushes his bicycle up a cobbled hill. Ridley Scott directed it.', W+'Symphony_No._9_(Dvo%C5%99%C3%A1k)'),
     ('“Goin’ Home”', 1922, 'song', 'A pupil of Dvořák’s wrote the words. People often take it for an older spiritual.', W+'Symphony_No._9_(Dvo%C5%99%C3%A1k)'),
     ('Apollo 11', 1969, 'event', 'Neil Armstrong took a tape of the symphony to the Moon.', W+'Symphony_No._9_(Dvo%C5%99%C3%A1k)'),
     ('Ted Lasso', None, 'tv', 'Heard in the series.', DVO)],
    workEn='From the New World', aka=['Goin’ Home', 'the Hovis advert', 'Largo'], lead=['oboe'], speed='slow', meter='4/4', mood=['longing', 'peaceful', 'sad'],
    t=tune(52, 'F4/.75 Ab4/.25 Ab4/1 F4/.75 Eb4/.25 Db4/1 | Eb4/.75 F4/.25 Ab4/.75 F4/.25 Eb4/2 | F4/.75 Ab4/.25 Ab4/1 F4/.75 Eb4/.25 Db4/1 | Eb4/.5 F4/.5 Eb4/.75 Db4/.25 Db4/2', 'oboe', 'https://www.mutopiaproject.org/', 4,
      under=[('celli', 'Db3/4 | Ab2/4 | Db3/4 | Ab2/2 Db3/2'), ('violas', 'Ab3/4 | Gb3/4 | Ab3/4 | Gb3/2 F3/2')]))
add('mahler-sym5-4', 'Mahler’s Adagietto', MAH, 'Symphony No. 5', 1904, SYM, 'Fourth movement', (MV, 5, 4, 0),
    'Only strings and a harp, in a symphony for a huge orchestra. A friend of Mahler’s said it was a love letter to Alma, whom he was about to marry.',
    [('Death in Venice', 1971, 'film', 'A dying composer watches the sea.', 'https://theconversation.com/maestro-shows-the-enduring-power-of-gustav-mahler-through-leonard-bernsteins-passion-223169', CM)],
    aka=['Death in Venice music'], lead=['strings', 'harp'], speed='slow', meter='4/4', mood=['longing', 'tender', 'sad'],
    t=tune(44, 'C4/.5 D4/.5 E4/.5 | E4/1 F4/1.5 F4/.5 Bb4/.5 A4/.5 | A4/1 G4/1.5', 'violins', W+'Symphony_No._5_(Mahler)', 4,
      under=[('violas', 'C4/.5 D4/.5 E4/.5 | E4/1 F4/1.5 F4/.5 Bb4/.5 A4/.5 | A4/1 G4/1.5'), ('harp', 'r/1.5 | r/.5 A3/.5 C4/.5 A3/.5 F3/.5 A3/.5 C4/.5 A3/.5 | r/.5 Bb3/.5 C4/.5 E4/.5 C4/.5'), ('celli', 'r/1.5 | F3/4 | C3/2.5')]))
add('mahler-sym2-5', 'The Resurrection Symphony', MAH, 'Symphony No. 2', 1895, SYM, 'Fifth movement, the choir’s entry and the end', (MV, 5, 5, .65),
    'After an hour of orchestra, a choir that has been sitting there all along begins, as quietly as it can. By the end there are bells, an organ and ten horns.',
    [('Maestro', 2023, 'film', 'Bradley Cooper as Leonard Bernstein, conducting it in Ely Cathedral in 1973.', 'https://theconversation.com/maestro-shows-the-enduring-power-of-gustav-mahler-through-leonard-bernsteins-passion-223169')],
    workEn='Resurrection', aka=['Aufersteh’n'], lang='de', words='Aufersteh’n, ja aufersteh’n', means='Rise again, yes, rise again', sung=['choir', 'woman'], lead=['choir', 'brass', 'organ'], speed='slow', mood=['grand', 'peaceful', 'triumphant'],
    t=tune(76, 'Ab3/2 | Bb3/3 G3/1 | Ab3/1 Bb3/1 C4/1 D4/1 | F4/3 Eb4/1 | D4/1 Eb4/.5 C4/.5 Bb3/1 C4/.5 Ab3/.5 | G3/2 Bb3/2', 'horn', W+'Symphony_No._2_(Mahler)', 4))
add('strauss-zarathustra', 'Sunrise', 'Richard Strauss', 'Also sprach Zarathustra', 1896, ORCH, 'The first ninety seconds', ('Section', 9, 1, 0),
    'A man has lived alone on a mountain for ten years. One morning he talks to the sun. After this comes another half hour that hardly anyone knows.',
    [('2001: A Space Odyssey', 1968, 'film', 'The sun, the Earth and the Moon in a line.', W+'Also_sprach_Zarathustra'),
     ('Elvis Presley', 1971, 'event', 'He walked on stage to it until 1977.', W+'Also_sprach_Zarathustra'),
     ('Barbie', 2023, 'film', 'Girls smash their baby dolls.', W+'Also_sprach_Zarathustra'), ('WALL-E', 2008, 'film', 'The captain stands up.', W+'Also_sprach_Zarathustra'),
     ('Apollo on the BBC', 1969, 'tv', 'Theme for the coverage of the Moon landings.', W+'Also_sprach_Zarathustra')],
    workEn='Thus Spoke Zarathustra', aka=['the 2001 music', 'the space music', 'Ric Flair’s entrance'], lead=['trumpet', 'brass', 'drums', 'organ'], speed='slow', meter='4/4', mood=['grand', 'triumphant'],
    t=tune(66, 'r/2 | C4/2 G4/2 | C5/3.75 E5/.25 | Eb5/4 | r/1 G2/.5 C3/.5 G2/.5 C3/.5 G2/.5 C3/.5', 'trumpet*', bar=4,
      under=[('trumpet', 'r/2 | C4/2 G4/2 | C5/3.75 E5/.25 | Eb5/4'), ('basses', 'C2/2 | C2/4 | C2/4 | C2/4 | C2/4'), ('trombone', 'r/2 | r/4 | r/3.75 G3/.25 | G3/4'), ('horn', 'r/2 | r/4 | r/3.75 C4/.25 | C4/4'),
             ('timpani', 'r/2 | r/4 | r/4 | r/4 | G2/.5 C3/.5 G2/.5 C3/.5 G2/.5 C3/.5 G2/.5 C3/.5')]))

# ---------------------------------------------------------------- Neon's words, with our corrections on top
neon, fixes = json.load(open('neon-output.json')), json.load(open('neon-fixes.json'))
def curly(s):
    s = re.sub(r'(^|[\s(\[])"', r'\1“', s).replace('"', '”')
    return re.sub(r"(^|[\s(\[“])'", r'\1‘', s).replace("'", '’')
def neons(part):
    extra = set(fixes.get(part, {})) - set(neon[part])
    if extra: sys.exit(f'fixes for unknown keys: {extra}')
    return {k: curly(v) for k, v in {**neon[part], **fixes.get(part, {})}.items()}
about, what = neons('about'), neons('seen')
for e in out:
    e['about'] = about.pop(e['id'])
    e['more'] = ''  # Neon's text already holds it
    for i, s in enumerate(e['seen']): s['what'] = what.pop(f"{e['id']}#{i}", s['what'])
if about or what: sys.exit(f'texts without a place: {list(about) + list(what)}')
open('words.js', 'w').write('/* Written by make.py from neon-output.json and neon-fixes.json. */\nconst WORDS = ' + json.dumps(dict(story=neons('story'), can=neons('try')), ensure_ascii=False, indent=1) + '\n')

# ---------------------------------------------------------------- checks
bad = []
ids = [e['id'] for e in out]
if len(ids) != len(set(ids)): bad.append('two entries share an id')
for e in out:
    for k in ('name', 'work', 'composer', 'year', 'where', 'about', 'speed'):
        if not e[k]: bad.append(f"{e['id']}: no {k}")
    for s in e['seen']:
        if not s['src'] or not all(u.startswith('https://') for u in s['src']): bad.append(f"{e['id']}: {s['title']} has no source")
        if s['medium'] not in ('film', 'tv', 'cartoon', 'advert', 'sport', 'game', 'song', 'event'): bad.append(f"{e['id']}: medium {s['medium']}")
if bad: sys.exit('\n'.join(bad))
json.dump(out, open('moments.json', 'w'), ensure_ascii=False, indent=1)
tuned = [e for e in out if 'tune' in e]
print(len(out), 'passages,', sum(e['kind'] == 'opera' for e in out), 'from operas;', len(tuned), 'with a tune,', sum(bool(e['tune']['checked']) for e in tuned), 'of them read from a score;', sum(len(e['seen']) for e in out), 'uses with a source')
