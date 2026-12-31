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
| Notes, sung words, stage directions, piano | `parsifaleinbhn00wage` | Rubinstein, Schott, Mainz 1882. PDF in the project files |
| Orchestra, whole opera (later step) | `wagner23571parsifal` | Schott full score, 377 pages, about 1910, with rehearsal numbers. Image n150 = p. 139 = end of Act I. Looked at one page only: complete and readable |
| Wagner's printed poem, 1877 | `11359925bsb` | differs from the sung words in places |
| Older English | `parsifalfestival1880wagn` Corder; `parsifalinenglis00wagn` Forman 1899; `parsifalstagecon00wagn` Glyn 1904 | text at `/stream/<id>/<id>_djvu.txt`, double spaces between words, many reading errors |

### Reading the vocal score
Tyler put the scan in the project files: `/mnt/project-files/study-mode/scans/parsifaleinbhn00wage.pdf`. **Page of the PDF = printed page + 4**
(checked at pp. 2, 8, 56, 94, 117, 163, 202, 229 and 261). No browser and no desktop app is needed. Use printed page numbers with the script:

    python3 scan.py 88 out                                        whole page, to look at first
    python3 scan.py 88 out .03 .50 .45 .25  .32 .50 .45 .25       two views: left, top, width, height as fractions of the page

Then open the PNG files. .45 x .25 is good for voices; use .30 x .18 for dense piano, and smaller still for a doubtful note.
Write views to a scratch folder, not to the project files. If you started in the browser, change over: the pictures here are sharper.
(In the browser, archive.org image n = printed page + 3. The PDF is one page further on.)

### Older translations and the 1877 poem
These are not in the project files, and the cloud container cannot open archive.org.
- If your thread already has the desktop app's browser pane, read them there at the addresses above.
- If not, do NOT ask Tyler for it, look for another way in, or quote from memory. Leave them out of `older` and put
  `"older_checked": false` and `"poem_checked": false` at the top of the JSON. Write your own line from the German as sung.
  One thread that can open them compares every stretch later and adds the notes. A stretch counts as finished without this step.
- Check the list in `/mnt/project-files/study-mode/scans/` first: if the PDFs have been added since, use `pdftotext -layout`.

## Order of work
1. Render your pages once, on the container's own disk (`pdftoppm -r 520 -gray -png -f <first+4> -l <last+4> <pdf> /tmp/pages/p`), and cut every view from those pictures.
   Look at each page whole; count bars per system; write the `S` lines. In choir scenes also write down how many singers' staves each system has,
   and who is on each, before typing: two staves in unison are easy to take for one.
2. Zoom and read every system in three overlapping views, voice first, then piano. Look at anything doubtful again in a smaller view.
3. Type the notes, without marks. Write what is printed. If the print looks wrong, enter the likely note and say so in a `#` comment above the bar.
4. Run `python3 check_stretch.py score/voices/<stretch>.txt`. Fix faults. Look at each "look" item again on the scan:
   a sung note outside the piano chord is often right (passing note), but it is where reading errors show up.
   Then two separate passes over the pages, each on its own:
   - words only: every sung word and stage direction, letter by letter. In one stretch the slips were in the words, not in the notes.
   - marks only: loudness, hairpins with their ends, slurs, accents, dots, wedges, fermatas. Pedal signs are not needed.
   - then run the checker with `--same-letter` too. It lists notes of the same letter with different accidentals that sound together (G against Gb). Wagner often means it,
     but a missed sharp or flat shows up here. Look at each one in the print. The checker also lists signs and slurs that fall where no note starts.
   - then run it with `--ties`. It lists places where a note is struck again exactly as the same note ends, over a bar line or on a beat. Missed ties are a common slip (13 in act3-p229),
     and nothing else shows them. Most of the list is right as typed; compare each place with the print and correct only what the print shows.
   - **Count the lines of music on every page of the scan before you call a stretch finished**, and put the counts in `score/voices/lines-per-page.txt`. The checker compares them with your `S` lines.
     In act1-p056 a whole line (4 bars, page 58) had been skipped and nothing else showed it.
   - **Check every singer's octave.** A tenor in the treble clef sounds an octave lower than printed. The checker compares each singer's middle note with their kind of voice. Parsifal had been typed an octave too high in act1-p056.
   - **Zoom in on every new key signature before typing the bars after it**, and go by it for the singer's notes too. In act1-p040 bar 244 a sung E was typed natural although the key there has two flats; the sharps-and-flats list showed it.
5. Second reading, by a DIFFERENT thread, never the one that typed the notes. The first thread commits, pushes and says it is ready; the coordinator picks a reader.
   The reader:
   - runs `python3 check_stretch.py score/voices/<stretch>.txt --draw`, which draws one bar in ten and says where each is printed. Opens nothing else of the first thread's work;
   - types those bars from the scan, voices and piano, into `score/voices/<stretch>-reread.txt` in the same format (no S lines or text file needed; `T`, `K` and `N` lines may be left out);
   - runs `python3 check_stretch.py score/voices/<stretch>.txt --against score/voices/<stretch>-reread.txt`, and looks at every difference on the scan;
   - writes in the JSON `"second_reading": {"by": "<thread title>", "bars": [...], "differences": [{"bar":..,"what":"..","right":"first|second"}]}` and corrects the stretch file.
   Count only the differences where the first reader was wrong. More than 1 such bar in 10: the whole stretch is read again.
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
- `/` the run crosses to the upper staff, `\` to the lower. `'` after a note of a chord: printed on the upper staff. `~` before the notes: the whole chord is tied from before.
- `^` before one note of a chord: only that note is tied from before (`0+4:^C4,E4,^C5`). The checker looks for the note it is tied to.
- Small notes (grace notes, the two notes that end a trill): `3+g:G#3,F#3` stands just before beat 3 and takes no time of its own.
  Before the next bar, use the bar's length as the beat (`4+g:...` in 4/4). Works in voice lines too, without a syllable.
- Rolled chord: `!` after the length, `0+2!:C3,G3,E4`. Written low to high.
- A piano voice that changes staff inside a bar: `/` before the first note on the upper staff, `\` before the first one back on the lower
  (`T1 5 | 0+1:C3 1+1:/G4 2+2:\E3`). It then counts as filling both staves in that bar.
- Rests inside a run are fine: `.5+.5%:r,E3,F3,G3`.
- Hairpins: `M 12 0 U <` where it opens, `M 12 3 U !` where it ends, also when a loudness mark follows.
- Slurs: `M 12 0 R1 slur 13 2`, on the voice, from the bar and beat of its first note to the bar and beat of its last. Ties are not slurs.
- On single notes: `accent` (>), `^`, `stacc` (dot), `wedge`, `tenuto`, on the voice: `M 12 1.5 L1 stacc`. A row of them: `M 12 0 L1 stacc-3.5`, up to and including the note at beat 3.5.
- A singer in another metre than the piano (3/4 over 9/8, say): `T` follows the piano, and the singer's lengths are written as they fall against it,
  so three quarters over a 9/8 bar of 4.5 are 1.5 each. Add `W <bar> 0 <singer>: 3/4 over 9/8` where it starts, and another where it ends.
- Doubtful sharps, flats or notes: enter the likeliest and put `# ? bar 51 L1: last chord has no C4 in print` above the bar. `grep "^# ?" score/voices/*.txt` is the one list
  for all stretches, to be settled later against the full score.
- Optional notes, printed in brackets: `0+2:C3,(C4)`.
- A choir line that divides: a second id for the lower part, the first id with `b` (`jten1`, `jten1b`), with its own `N` line and only the bars where it divides.
  Add it to `lines` of the statement in the text file.
- Bars where the piano or one staff is silent: leave them out, then run `check_stretch.py <file> --fill`, which writes the rests and lists them.
- Fermata: `M 12 3 U fermata`, on U, L or a singer. Trill: `M 12 3 U1 tr`, on the voice that has it, with the upper note if a sign is printed (`tr Bb3`).
- `G1`: bells or other stage instruments printed on a staff of their own, at sounding pitch.
- A singer whose staff the print leaves out for some bars: write nothing for those bars. The checker takes them as rests and lists them, so that you can see that none was forgotten.

`score/voices/act1-p089.txt` is a worked example. (`grail-nehmet-hin.txt` is older: no written rests, no S, T, K, W or M lines.)
`stretch.py` reads these files for the checker and for the score and sound builders.

## Text file
    {"status":"draft, not reviewed", "sources":{...}, "second_reading":{"bars":[...],"differences":[...]},
     "statements":[{"passage":"...","lines":["gur"],"singers":"Gurnemanz (bass)","german":"...","english":"...",
       "words":[["German","plain meaning"]], "older":{"corder":"...","forman":"...","glyn":"..."}, "notes":["note-id"]}],
     "notes":{"note-id":"..."}, "stage":[{"bar":1,"german":"...","english":"..."}]}

One statement per sentence or verse, in the order sung. For each line, its statements joined with spaces must equal its sung words; the checker compares.

## Translation rules (Tyler wants it faithful: purists will notice)
1. The German as sung is the main text. Take it from the score, never from the 1877 poem. Where the poem differs, say so in a note (if you can open it).
2. Meanings, word by word or phrase by phrase, plain, with a hint where grammar misleads (`mein'` in "mein' gedenkt" is "of me").
3. One plain English line. It is a guide, not a singing version. No rhyme, no added ideas, no softening, no invented old English. If Wagner is odd or unclear, stay odd and explain in a note.
   Use the wording list in `score/voices/ENGLISH.md`, so that a German phrase that returns gets the same English.
4. A note for every loaded, disputed or old word. Reuse the ids and wording already in `grail-text.json` (`mitleid`, `wandeln`, `leib`, ...).
5. Where you can open them, compare with Corder, Forman and Glyn AFTER writing your own line. If one of them understood the sentence differently, write a note.
   Their texts come from machine reading: quote only words you can read clearly, and mark gaps.
6. Everything stays a draft until a named human expert has reviewed it. Contact nobody outside the project.

## Pace and error rate, measured 2026-12-31
- Grail scene bars 1-70 (about 7 pages): 40 minutes from first page to checked, engraved and recorded, tool building included. About 105 bars or 11 pages an hour.
- Bars 41-70 alone: 12 minutes. About 145 bars or 13 pages an hour. These are slow, simple bars with one voice at a time.
- Faster music with more notes will take longer per page. The Flowermaidens (up to 12 voices) are untested.
- Error rate, second reading by another thread: act1-p008 2 wrong bars in 28 (one wrong note, one wrong length, both in the piano); act1-p089 0 in 10.
  So about 1 bar in 20 so far, too few bars to be sure. The singers' lines had no differences.
  Two passages could be checked against other music (bars 1-30 against the prelude, the boys' verse against the youths'); both agreed.

## The split
Vocal score, 260 pages. Each stretch runs from the first bar of its first page to the last bar of its last page, except where noted.
Bar counts are ROUGH, from a program that counts bar lines on the scan. On 5 pages also counted by eye it was exact on 3, low on one
(19 found, 27 there) and high on one (19 found, 15 there). It finds about 3,800 in all; dense pages tend to come out low, so expect 4,000 or more.

| stretch | pages | bars, roughly | what |
|---|---|---|---|
| (prelude) | 2-7 | 116 | orchestra done; Rubinstein's piano: 10 bars done |
| act1-p008 | 8-21 | 280 (counted) | Gurnemanz wakes the squires; Kundry; Amfortas is carried in |
| act1-p022 | 22-39 | 309 | Gurnemanz's long story, to "der reine Thor" |
| act1-p040 | 40-55 | 279 | the swan, Parsifal questioned, Kundry's news |
| act1-p056 | 56-67 | 155 | walk to the Grail castle; knights, youths and boys enter (choirs) |
| act1-p068 | 68-78 | 170 | Titurel's demand, Amfortas's lament; ends on p. 78 before "Sehr langsam" |
| act1-grail | 78-93 | 227 | the Grail scene, "Add singers" thread: first reading done. Bars 1-135 in grail-nehmet-hin.txt, 136-227 in act1-p089.txt |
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
| act3-p251 | 251-261 | 122 | Parsifal heals him; closing choirs |

A tie or a word that crosses into the next stretch: say so in a comment on your last bar. Do not type the neighbour's bars.
