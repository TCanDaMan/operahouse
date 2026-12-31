# Entering a stretch of Parsifal: voices, words, piano

One thread takes one stretch from the table at the end. It delivers two files and changes no shared script:

    score/voices/<stretch>.txt     notes and sung words, typed by eye from the printed vocal score
    score/voices/<stretch>.json    the text: German, meanings, one English line, older versions, notes, stage directions

Start your branch from `claude/project-thread-a82u3a`. `voices.py`, `choir.py` and `score_page.py` still hold settings for
the Grail scene only, so leave them alone; engraving and sound for the other stretches come after the files are joined.
Accuracy matters more than distance. A stretch that is half done and checked is better than a whole one that is not.

## Sources (all out of copyright in the US; check other countries before a release)
| what | archive.org id | notes |
|---|---|---|
| Notes, sung words, stage directions, piano | `parsifaleinbhn00wage` | Rubinstein, Schott, Mainz 1882. Image n = printed page + 3 |
| Orchestra, whole opera (later step) | `wagner23571parsifal` | Schott full score, 377 pages, about 1910, with rehearsal numbers. Image n150 = p. 139 = end of Act I. Looked at one page only: complete and readable |
| Wagner's printed poem, 1877 | `11359925bsb` | differs from the sung words in places |
| Older English | `parsifalfestival1880wagn` Corder; `parsifalinenglis00wagn` Forman 1899; `parsifalstagecon00wagn` Glyn 1904 | text at `/stream/<id>/<id>_djvu.txt`, double spaces between words, many reading errors |

The cloud container cannot open archive.org. The browser pane of the desktop app can.
Open `https://archive.org/download/parsifaleinbhn00wage/page/n89_w1600.jpg` (n89 = p. 86). It moves to another host, so run
the first script in a separate call after the page has loaded, and repeat it once if refused. Then define a zoom:

    window.V=(x,y,w)=>{let i=document.images[0];document.body.style.cssText='margin:0;overflow:hidden;background:#fff';i.style.cssText=`position:absolute;max-width:none;max-height:none;cursor:auto;width:${w}px;height:auto;left:${-x*w}px;top:${-y*w*3136/2318}px`;return i.src.match(/page=n\d+/)[0]}; V(.03,.04,2400)

x and y are fractions of the page. At w=2400 one view shows 43% of the width: use x = .03, .32, .58. Use w=3000 (x = .03, .33, .63)
for dense piano. Batch several views and screenshots in one call (limit 50 seconds).

## Order of work
1. Look at each page whole; count bars per system; write the `S` lines.
2. Zoom and read every system in three overlapping views, voice first, then piano. Look at anything doubtful again at w=3600.
3. Type the notes. Write what is printed. If the print looks wrong, enter the likely note and say so in a `#` comment above the bar.
4. Run `python3 check_stretch.py score/voices/<stretch>.txt`. Fix faults. Look at each "look" item again on the scan:
   a sung note outside the piano chord is often right (passing note), but it is where reading errors show up.
5. Second reading: take one bar in ten, chosen before looking, and read it again from the scan without looking at your file.
   Record bars reread and differences in `second_reading` in the JSON. More than 1 difference in 10 bars: reread the whole stretch.
6. Text file, commit, push, report.

## Notes file
`#` starts a comment. Bars count from 1 at the start of your stretch. Act-long numbers are made when stretches are joined.

    S 22 1 1 4                       page 22, system 1, holds bars 1 to 4 (a pick-up bar counts as a bar; use T to give its length)
    T 1 4/4                          time signature from bar 1
    K 1 -4                           key signature: 4 flats
    W 1 0 Sehr langsam.              tempo or playing words at bar, beat
    M 3 2 U pp                       mark at bar, beat, on U upper, L lower or a voice: pp, f, <, >, ! (end of hairpin), accents, words
    N gur bass F2 F4 | Gurnemanz     voice id, clef, lowest and highest likely note, name
    V gur 1 | 0+1:r 1+3:C3=Hal-      voice: beat+length:pitch=syllable
    R1 1 | 0+4:C4,E4                 piano

- Beats and lengths are in quarter notes, counted from 0. Fractions are allowed: `1/3`, `2/3+1/3:D4`.
- Pitch is what SOUNDS. C4 is middle C. `#`, `b`, `##`, `bb`. Tenors are printed an octave above their sound: enter them an octave lower.
- Accidentals hold to the end of the bar; the key signature does the rest. Write the full pitch every time.
- Syllables: `Hal-` the word goes on; `_` same syllable, new note; `~` tied, not sung again. Keep the print's spelling and apostrophes.
- Write rests as `r`, so that every bar of every line adds up.
- Two lines singing the same: `C ten1 alto`.
- Piano voices: `R` right, `L` left; `U`, `I`, `D`, `S`, `T` for further voices on the upper (U, D, I) and lower (S, T) staff; `M` tune and `B` its bass; `A` a run crossing both staves. A digit follows, usually 1.
- Lengths can be followed by: `%` equal notes filling the length (`0+1%:C4,E4,G4,C5`, chords inside with `&`); `*6` two items alternating, six in all; `@3` the chord struck 3 times; `~3` tremolo with 3 beams.
- `/` the run crosses to the upper staff, `\` to the lower. `'` after a note of a chord: printed on the upper staff. `~` before the notes: tied from before.

`score/voices/grail-nehmet-hin.txt` is a worked example (it is older: no written rests, no S, T, K, W or M lines).

## Text file
    {"status":"draft, not reviewed", "sources":{...}, "second_reading":{"bars":[...],"differences":[...]},
     "statements":[{"passage":"...","lines":["gur"],"singers":"Gurnemanz (bass)","german":"...","english":"...",
       "words":[["German","plain meaning"]], "older":{"corder":"...","forman":"...","glyn":"..."}, "notes":["note-id"]}],
     "notes":{"note-id":"..."}, "stage":[{"bar":1,"german":"...","english":"..."}]}

One statement per sentence or verse, in the order sung. For each line, its statements joined with spaces must equal its sung words; the checker compares.

## Translation rules (Tyler wants it faithful: purists will notice)
1. The German as sung is the main text. Take it from the score, never from the 1877 poem. Where the poem differs, say so in a note.
2. Meanings, word by word or phrase by phrase, plain, with a hint where grammar misleads (`mein'` in "mein' gedenkt" is "of me").
3. One plain English line. It is a guide, not a singing version. No rhyme, no added ideas, no softening, no invented old English. If Wagner is odd or unclear, stay odd and explain in a note.
4. A note for every loaded, disputed or old word. Reuse the ids and wording already in `grail-text.json` (`mitleid`, `wandeln`, `leib`, ...).
5. Compare with Corder, Forman and Glyn AFTER writing your own line. If one of them understood the sentence differently, write a note.
   Their texts come from machine reading: quote only words you can read clearly, and mark gaps.
6. Everything stays a draft until a named human expert has reviewed it. Contact nobody outside the project.

## Pace and error rate, measured 2026-12-31
- Grail scene bars 1-70 (about 7 pages): 40 minutes from first page to checked, engraved and recorded, tool building included. About 105 bars or 11 pages an hour.
- Bars 41-70 alone: 12 minutes. About 145 bars or 13 pages an hour. These are slow, simple bars with one voice at a time.
- Faster music with more notes will take longer per page. The Flowermaidens (up to 12 voices) are untested.
- Error rate: NOT known. The checks find wrong lengths, words and many wrong notes, but nobody has made a second independent reading.
  Two passages could be checked against other music (bars 1-30 against the prelude, the boys' verse against the youths'); both agreed.
  Step 5 above will give the first real number.

## The split
Vocal score, 260 pages. Each stretch runs from the first bar of its first page to the last bar of its last page, except where noted.
Bar counts are ROUGH, from a program that counts bar lines on the scan. On 5 pages also counted by eye it was exact on 3, low on one
(19 found, 27 there) and high on one (19 found, 15 there). It finds about 3,800 in all; dense pages tend to come out low, so expect 4,000 or more.

| stretch | pages | bars, roughly | what |
|---|---|---|---|
| (prelude) | 2-7 | 116 | orchestra done; Rubinstein's piano: 10 bars done |
| act1-p008 | 8-21 | 245 | Gurnemanz wakes the squires; Kundry; Amfortas is carried in |
| act1-p022 | 22-39 | 309 | Gurnemanz's long story, to "der reine Thor" |
| act1-p040 | 40-55 | 279 | the swan, Parsifal questioned, Kundry's news |
| act1-p056 | 56-67 | 155 | walk to the Grail castle; knights, youths and boys enter (choirs) |
| act1-p068 | 68-78 | 170 | Titurel's demand, Amfortas's lament; ends on p. 78 before "Sehr langsam" |
| act1-grail | 78-93 | about 190 | the Grail scene: "Add singers" thread, done to bar 70 (p. 85), working on |
| act2-p094 | 94-116 | 387 | Klingsor and Kundry |
| act2-p117 | 117-132 | 91 | Flowermaidens 1, up to 12 voices: the hardest reading |
| act2-p133 | 133-146 | 111 | Flowermaidens 2 |
| act2-p147 | 147-162 | 115 | Flowermaidens 3, to Kundry's call and their exit |
| act2-p163 | 163-174 | 203 | Kundry tells of his mother, to the kiss |
| act2-p175 | 175-188 | 224 | "Amfortas! Die Wunde!", Kundry's confession |
| act2-p189 | 189-201 | 223 | refusal, the spear, the garden falls |
| act3-p202 | 202-212 | 198 | Act III prelude, Gurnemanz finds Kundry; the armed stranger |
| act3-p213 | 213-228 | 258 | Parsifal's wandering, Titurel's death, washing |
| act3-p229 | 229-239 | 229 | anointing, baptism, Good Friday music |
| act3-p240 | 240-250 | 168 | second walk, funeral procession, Amfortas's despair |
| act3-p251 | 251-261 | 106 | Parsifal heals him; closing choirs |

A tie or a word that crosses into the next stretch: say so in a comment on your last bar. Do not type the neighbour's bars.
