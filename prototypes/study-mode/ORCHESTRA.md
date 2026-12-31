# Entering the full orchestra of a stretch

For the voices and piano see METHOD.md. This is the step after it: every player's line, from the printed full score.
First scene done this way: act3-p229 (Good Friday), 270 bars.

One thread takes one stretch and delivers `score/orchestra/<stretch>.txt`, `<stretch>-marks.txt`, the pieces they were built from in
`score/orchestra/work/<stretch>/`, and `data/orchestra-<stretch>.json`. Bar numbers are those of `score/voices/<stretch>.txt`.

## Source
Schott study score, 1906, plate 27200, archive.org, one volume per act: `parsifaleinbhnen01wagn`, `02`, `03`. Image = printed page + 7
(checked in vols. 1 and 3 only). It has about 909 pages of music. Rehearsal numbers are the same as in the first scan, `wagner23571parsifal`,
whose page table is `score/voices/fullscore-pages.json`: use it to find a place, then look for the rehearsal number.
Do a first pass over the page images of your stretch and write a table "image = bars", with the rehearsal numbers, before you type.

The cloud container cannot open archive.org. Read in the browser pane of the Claude desktop app, if your thread has it. Only look at the pages:
if one is blocked, do not look for another way in; tell the coordinator. Other work may be running on that Mac, so stay inside the pane, and
close your tab and reset its size at the end. All threads that read share that one computer.

## Looking at pages
Open https://archive.org/robots.txt in a tab, set the size to 1024 x 768, and run this once in the page:

```js
var CUR='parsifaleinbhnen03wagn', _c={};
var gi=(n,id)=>{id=id||CUR;const k=id+n;return _c[k]||(_c[k]=new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{delete _c[k];j('fail '+n)};i.src=`https://archive.org/download/${id}/page/n${n}_w2000.jpg`}))};
var mk=()=>{const c=document.createElement('canvas');c.width=1211;c.height=908;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,1211,908);document.body.innerHTML='';document.body.style.cssText='margin:0;overflow:hidden';c.style.width='1024px';document.body.append(c);return g};
// one crop: x, y, w as fractions of the page (after turning, if rot=1)
var q=async(n,x,y,w,rot)=>{const i=await gi(n);const a=i.naturalWidth,b=i.naturalHeight,RW=rot?b:a,RH=rot?a:b,k=1211/(w*RW);const g=mk();g.scale(k,k);g.translate(-x*RW,-y*RH);if(rot){g.translate(b,0);g.rotate(Math.PI/2)}g.imageSmoothingQuality='high';g.drawImage(i,0,0);return [a,b,k,908/k/RH]};
var pg=(n,half)=>q(n,n%2?.065:.03,half?.475:.01,.93,0);                       // upright page, half 0 or 1
var sw=(n,i)=>q(n,[.03,.44][i%2],i<2?(n%2?.03:0):.42,.56,1);                  // page printed sideways, quarter 0 to 3
// several zooms on one picture: [image,x,y,w,h, dx,dy, zoom]
var comp=async(l,rot)=>{const im=await Promise.all(l.map(e=>gi(e[0])));const g=mk();g.imageSmoothingQuality='high';l.forEach(([n,x,y,w,h,dx,dy,k],j)=>{const i=im[j],a=i.naturalWidth,b=i.naturalHeight,RW=rot?b:a,RH=rot?a:b;g.save();g.beginPath();g.rect(dx,dy,w*RW*k,h*RH*k);g.clip();g.translate(dx,dy);g.scale(k,k);g.translate(-x*RW,-y*RH);if(rot){g.translate(b,0);g.rotate(Math.PI/2)}g.drawImage(i,0,0);g.restore()})};
```

Then send batches that alternate `await pg(139,0)` and a screenshot. At most 8 screenshots in a batch.
- Two views read an upright page; a page printed sideways needs four. One system often runs over two facing pages: read the same line on both.
- For a doubtful note use `q(n,x,y,.42,0)`. **Zoom in on every two-note staff ("Cl. 1 u. 2") with notes above the staff, on ledger lines, and on
  close chords.** At page size a5 over f5 looked like c6 over a5 (bar 183), and stayed wrong through one "check" at too small a size.

## Typing
Format: see the top of `parse.py`, and act3-p229.txt as an example. In short:

    cl1 in A@165 | !pp a5/2 bb5/4 | a5/4~ a5/8 r8 r4 | - | <c5,a4>/8t ...

- One line per player, starting at the bar after `@`; bars split by `|`; `-` is a whole bar's rest.
- Written pitch, exactly as printed for that player. `/4` quarter, `.` dotted, `t` triplet, `~` tie, `#` `b` `=` signs, `##` double sharp, `!p` loudness, `:trem/2.` and `:tr/2` tremolo and trill.
- The key signature applies, so type a sign only where one is printed. A tie into a section with a new key needs its sign again.
- Names: fl ob eh cl bcl hn bn cbn tp tb tu timp bell hp vn1 vn2 va vc cb, with numbers for the players. Divided strings: `vc.a`, `vc.b`.
- **Transposition**: write "in A", "in E", "in F" as printed at that place; it changes within a scene. Known ones are in `TR` and `CROOK` in parse.py. Add a missing one there and test it on one bar.
- `q` after a length is a quintuplet, `32q`. `in B` for a horn is low B flat, `in H` low B natural. A harp is `hp`.
- **Contrabassoon**: printed at its sounding pitch in this score (it runs in unison with the tuba, and goes down to F1), so parse.py no longer moves it down an octave. Changed 2026-12-31: older data files must be rebuilt.
- **Old bass-clef horns**: notes for horn in the bass clef are printed an octave too low. Enter them an octave higher, and list the bars at the top of the file.
- A harp, or any player the viewer has not had yet: tell the thread that makes the viewer early.

Put the pieces in `score/orchestra/work/<stretch>/` (sections.txt, head.txt, notes1.txt, notes2.txt, marks1.txt; explained in `orchestra_build.py`). About 40 bars per piece works well.
Read a page, type it, go on. Type slurs and words in a pass of their own afterwards; that is also a second look at the notes.
Marks look like `slur cl1 | 165:1-166:2 176:3-177:3.75` (bar:beat to bar:beat, both on the start of a note), `words cl1 | 186:1 zart`, `fermata all | 268`, `tempo 116 Langsam`.

## Checks
    python3 orchestra_build.py act3-p229 score/orchestra/work/act3-p229
    python3 orchestra.py act3-p229 --diff > /tmp/o.txt       faults, then every difference from the voices and piano
    python3 orchestra.py act3-p229 --json                    at the end

1. Faults must be 0: full bars, ties that arrive, slurs that begin and end on notes, no player typed twice.
2. Read the differences bar by bar. Most are harmless (passing notes, figures the piano simplifies). Look at the print for each one that is not.
   A whole missing chord shows up here. If the vocal score's data looks wrong, tell the thread that owns it; don't change it.
3. The comparison **cannot** see a wrong octave, two players' notes exchanged, or a wrong note that belongs to the chord. Only the print shows those.
4. Bars and metres must match the vocal score. Write a difference in the head of the file.
5. If the print itself looks wrong, enter what is likely and say so with `# ? bar N`.
6. **Second reading by a different thread**: one bar in ten, drawn at random, every player, with zooms of the kind above. Give wrong bars out of bars read.
   If more than one in ten is wrong, read the whole stretch again.

## What is known about accuracy and pace
- act3-p229: 7,460 notes, 998 slurs. Its own reader looked again at 11 bars drawn at random: 2 were wrong (183, clarinets; 218, violas) and are corrected.
- **Second reading by another thread, complete**: all 270 bars, every player's notes, lengths, accidentals and ties against the print. 2 bars were wrong, both viola
  (about 13 minutes for the reading; 154, G sharp typed as G flat; 172, B typed as A in the last chord). Corrected. Slurs and words were only glanced at, so they have no error rate.
- A tie on one note only of a chord: put `~` on that note, `<f4,d4~>/8`. (act3-p229, violin 2, bars 167 to 169, was typed before this existed and lacks them.)
- That reader first passed bar 183 as correct. A check by the same reader is worth little.
- Pace: about 45 to 50 minutes for 51 pages and 270 bars, with slurs, words and checks. One heavy page of Act I (6 bars, 31 players, 512 notes; sideways) took about 2 minutes for the notes alone.
- The heaviest pages, the harp and long divided string passages are not timed properly yet.

## Pages of act3-p229 (vol. 3, image = bars)
99-118 = 1-112 (105-108 are sideways); 119 = 113-115; 120 = 116-125; 121 = 126-134; 122 = 135-138; 123 = 139-142; 124 = 143-148; 125 = 149-157; 126 = 158-161; 127 = 162-165;
128 = 166-169; 129 = 170-175; 130 = 176-178; 131 = 179-182; 132 = 183-186; 133 and 134, sideways = 187-193; 135 and 136, sideways = 194-202; 137 = 203-208;
138 = 209-222; 139 = 223-233; 140 = 234-240; 141 = 241-244; 142 = 245-247; 143 = 248-253; 144 = 254-257; 145 = 258-261; 146 = 262-265; 147 = 266-268;
148 = 269-270, then act3-p240. Rehearsal numbers: 259 at bar 116, 260 at 133, 261 at 147, 262 at 158, 263 at 180, 264 at 194, 265 at 212, 266 at 230, 267 at 242, 268 at 254.
Vol. 1, images 315-316 = Grail scene, bars 116-121 (`grail-nehmet-hin.txt`, the timed page).

## Pages of act1-p007 and act1-p008 (vol. 1, image = bars of act1-p008)
39 = act1-p007 (its three bars are the last three); 40 = 1-8; 41 = 9-17; 42 = 18-28; 43 = 29-36; 44 = 37-42; 45 = 43-48; 46 = 49-54; 47 = 55-62; 48 = 63-71; 49 = 72-81; 50 = 82-87; 51 = 88-89; 52 = 90-92;
53 = 93-95; 54 = 96-98; 55 = 99-101; 56 = 102-105; 57 = 106-114; 58 = 115-125; 59 = 126-132; 60 = 133-135; 61 = 136-145; 62 = 146-154; 63 = 155-161; 64 = 162-164; 65 = 165-168; 66 = 169-172; 67 = 173-181;
68 = 182-189; 69 = 190-198; 70 = 199-208; 71 = 209-219; 72 = 220-227; 73 = 228-235; 74 = 236-243; 75 = 244-247; 76 = 248-255; 77 = 256-262; 78 = 263-266; 79 = 267-269; 80 = 270-272; 81 = 273-278; 82 = 279-280, then act1-p022.

## Pages of the Grail scene, grail-nehmet-hin and act1-p089 (vol. 1, image = bars)
grail-nehmet-hin: 284 = 1-5; 285 = 6-7; 286 = 8-9; 287 = 10-11; 288 = 12-13; 289 = 14-15; 290 = 16-17; 291 = 18-24; 292 = 25-26; 293-294 = 27-28; 295-296 = 29-31; 297-298 = 32-36; 299-300 = 37-44; 301-302 = 45-53; 303 = 54-57; 304 = 58-62; 305 = 63-67;
306 = 68-72; 307 = 73-86; 308 = 87-91; 309 = 92-96; 310 = 97-101; 311 = 102-105; 312 = 106-109; 313-314 = 110-115; 315-316 = 116-121; 317-318 = 122-129; 319 = 130-135 (293-302 and 313-318 are sideways).
act1-p089: 320 = 1-5; 321 = 6-10; 322 = 11-14; 323 = 15-19; 324 = 20-24; 325 = 25-28; 326 = 29-31; 327 = 32-36; 328 = 37-41; 329 = 42-46; 330 = 47-50; 331 = 51-54; 332 = 55-59; 333 = 60-63; 334 = 64-71; 335 = 72-75; 336 = 76-86; 337 = 87-92.
Rehearsal numbers in act1-p089: 121 at bar 1, 122 at 15, 123 at 24, 124 at 37, 125 at 52, 126 at 61, 127 at 72, 128 at 81.
In act1-p089 type `score/orchestra/work/act1-p089/notes.src` (a note without a length is a quarter; one line can serve several players), then run its make.py before orchestra_build.py.

Second reading of act1-p007 and act1-p008, all 283 bars, by another thread (2026-12-31): 3 wrong. Bar 113 lacked the cello's pizzicato D2, and bars 216-217 had a contrabass line that is not printed (only the cello plays). Corrected. Slurs, wedges and words of bars 1-132 typed later by one reader, not second-read; that pass found the basses missing in bar 103.
Second reading of act1-p022, all 348 bars, by another thread (2026-12-31, about 15 minutes for 64 pages): 1 wrong note (bar 19, violins 1, C natural, not C sharp). 42 loudness signs in 9 bars corrected from sf to fp or sfp. Slurs (577), wedges and words typed afterwards for all bars, one reader, not second-read; that pass found missing ties in bars 28 (clarinet 2, bass clarinet), 59 (cellos), 67 (clarinet 3), 74 (bassoon 3), 121 (violins 1), 135 (bassoon 3), 309 (trombone 1) and 341 (flute 2, horn 3); entered.
Second reading of grail-nehmet-hin (135 bars) and act1-p089 (92 bars), every bar, by another thread (2026-12-31, read at 2f99599): 0 wrong bars. Slurs, tempo and written words not second-read.
Second reading of act2-p175, all 265 bars, by another thread (2026-12-31): 7 wrong bars, corrected: 6 (horn 2, last note A, not C), 14 (bass clarinet and bassoon 3, length), 43 and 44 (upper violas, no tremolo), 87 (violins 2, D flat, not E flat), 101 (cellos and basses, G, not F sharp), 225 (violas, last chord is one note). Slurs, wedges, tempo and words are complete, one reader. The slur pass found two missing ties: bar 69 (trombone 2) and bars 260-261 (cellos and basses, E flat); entered.
Second reading of act2-p189, all 259 bars, by another thread (2026-12-31): 2 wrong (126-127, the four horns left out). Corrected. Slurs (696), wedges and words typed afterwards for all bars, one reader, not second-read; that pass found missing ties in bars 129 (bassoons 2 and 3) and 196 (oboe 3, English horn); entered.
Second reading of act1-p040, all 330 bars, by another thread (2026-12-31): 12 wrong. Wrong notes: 52 (horn 1), 61 (violas), 95 and 97 (bassoon 3), 165-166 (cellos), 293 (bassoon 1 and cellos, A as in the vocal score, no longer doubtful). Left out: 177 (horns 3 and 4), 205-206 (contrabass). Lengths and ties: 176 (cellos), 255 (violins 2). Corrected. 731 slurs, wedges and words typed afterwards by one reader, not second-read; 1 missing tie added (horn 2, bars 303-304).
Second reading of act1-p056, all 184 bars, by another thread (2026-12-31, 48 pages): 4 wrong. Bars 45 and 67 (cellos), 69-70 (bass clarinet, one held note). Corrected. Slurs (588), printed wedges, cresc. and dim. entered afterwards by one reader, not second-read.

Wedges and swells: a printed wedge goes into the notes as `!<` or `!>` at the note where it begins; the words "cresc." and "dim." go into the marks file as `words`, also inside a held note. Anything that plays the score should read both. In act1-p056 the wedges are listed in work/act1-p056/hairpins.txt and its expand.py puts them into the notes; copy that for other stretches.
Second reading of act1-p068, all 184 bars, by another thread (2026-12-31, 36 pages): 2 wrong. Bar 116 (violas, last note an octave higher) and 117 (bassoon 2, one sixteenth note). Corrected. Slurs, wedges, cresc. and dim. entered afterwards for all bars, one reader, not second-read.
Second reading of act2-p163, all 230 bars, by another thread (2026-12-31): 3 wrong. Bar 104 (violins 2, G sharp), 133 (violas, G sharp and E) and 187 (violas, lower half, D). Corrected. Slurs (795), wedges and words typed afterwards, one reader; bar 100 corrected on the way: F flat, not F natural, in clarinet 1, bassoon 1, violins 1 and violas (a natural and a flat before a note cancel the sharp of the key and mean flat).

Second reading of act2-p094, all 426 bars, by another thread (2026-12-31): 11 wrong in 5 places. Bars 50-55 (bassoons 1 and 2 left out of a page), 9-10 (contrabassoon: tied F, not E), 145 (violins 1, G sharp), 282 (violas, a run one step off), 381-382 (bassoon 2 doubled bassoon 1's G). Corrected. 868 slurs, swells, words and tempo typed by one reader, not second-read; swells inside one held note (bars 344-345, 409, 411) are left out.

Second reading of act2-p117, all 95 bars, by another thread (2026-12-31): 1 wrong. Bar 81 (clarinet 1: D is one beat, not two). Corrected. The D flats of bars 81 (oboe 1, violins 1), 82 (oboe 1) and 83 (violas) are printed. Bar 53 (bassoon 2: a rest, not C sharp) was found and corrected in the slurs pass. 272 slurs, swells and words typed by one reader, not second-read; the slur of violins 1 from bar 79 into the rest of bar 80 is left out.

Second reading of act2-p133, all 139 bars, by another thread (2026-12-31): 2 wrong. Bar 5 (flutes 2 and 3, oboe 3, English horn, clarinet 3: dotted rhythm) and 73 (basses, length). Corrected. Slurs, wedges and words typed afterwards by one reader, not second-read; tremolos between two notes have one slur a bar, as printed. The program no longer adds its own slurs to such tremolos in any stretch.

## Pages of act1-p022 (vol. 1, image = bars)
82 = act1-p008's last 2, then 1-2; 83 = 3-6; 84 = 7-11; 85 = 12-18; 86 = 19-21; 87 = 22-28; 88 = 29-31; 89 = 32-34; 90 = 35-43; 91 = 44-52; 92 = 53-58; 93 = 59-67; 94 = 68-75; 95 = 76-81; 96 = 82-87; 97 = 88-90; 98 = 91-100; 99 = 101-107;
100 = 108-113; 101 = 114-116; 102 = 117-120; 103 = 121-123; 104 = 124-126; 105 = 127-130; 106 = 131-134; 107 = 135-137; 108 = 138-141; 109 = 142-147; 110 = 148-150; 111 = 151-157; 112 = 158-166; 113 = 167-174; 114 = 175-181; 115 = 182-186; 116 = 187-190; 117 = 191-197; 118 = 198-201; 119 = 202-205;
120 = 206-210; 121 = 211-214; 122 = 215-218; 123 = 219-224; 124 = 225-229; 125 = 230-240; 126 = 241-248; 127 = 249-254; 128 = 255-261; 129 = 262-265; 130 = 266-269; 131 = 270-272; 132 = 273-275; 133 = 276-278; 134 = 279-281; 135 = 282-292; 136 = 293-298; 137 = 299-302; 138 = 303-305; 139 = 306-308;
140 = 309-312; 141 = 313-319; 142 = 320-327; 143 = 328-331; 144 = 332-336; 145 = 337-348; 146 = act1-p040 from its bar 1.

## Pages of act1-p040 (vol. 1, image = bars)

146 = 1-4; 147 = 5-9; 148 = 10-13; 149 = 14-17; 150 = 18-22; 151 = 23-28; 152 = 29-32; 153 = 33-36; 154 = 37-42; 155 = 43-48; 156 = 49-52; 157 = 53-58; 158 = 59-68; 159 = 69-79; 160 = 80-85; 161 = 86-90; 162 = 91-94; 163 = 95-98; 164 = 99-102; 165 = 103-107; 166 = 108-111; 167 = 112-116; 168 = 117-125; 169 = 126-133; 170 = 134-138; 171 = 139-142; 172 = 143-147; 173 = 148-156; 174 = 157-166; 175 = 167-174; 176 = 175-181; 177 = 182-191; 178 = 192-199; 179 = 200-206; 180 = 207-214; 181 = 215-220; 182 = 221-226; 183 = 227-230; 184 = 231-232; 185 = 233-236; 186 = 237-241; 187 = 242-245; 188 = 246-248; 189 = 249-256; 190 = 257-259; 191 = 260-262; 192 = 263-265; 193 = 266-268; 194 = 269-272; 195 = 273-282; 196 = 283-289; 197 = 290-292; 198 = 293-295; 199 = 296-303; 200 = 304-313; 201 = 314-322; 202 = 323-330 and act1-p056 bar 1.

## Pages of act1-p056 (vol. 1, image = bars)

202 (last bar) = 1; 203 = 2-7; 204 = 8-10; 205 = 11-14; 206 = 15-17; 207 = 18-21; 208 = 22-24; 209 = 25-27; 210 = 28-31; 211 = 32-35; 212 = 36-38; 213 = 39-42; 214 = 43-46; 215 = 47-49; 216 = 50-52; 217 = 53-55; 218 = 56-62; 219 = 63-64; 220 = 65-66; sideways pairs: 221/222 = 67-71; 223/224 = 72-76; 225/226 = 77-85; 227/228 = 86-91; 229/230 = 92-98; 231/232 = 99-105; 233/234 = 106-112; 235/236 = 113-120; 237/238 = 121-127; 239/240 = 128-134; upright again: 241 = 135-137; 242 = 138-141; 243 = 142-145; 244 = 146-149; 245 = 150-153; 246 = 154-157; 247 = 158-161; 248 = 162-170; 249 = 171-184, then act1-p068 bars 1-2.
Stage players there: stp (6 trumpets in F), stb1 and stb2 (6 trombones), drum (side drum).

## Pages of act1-p068 (vol. 1, image = bars)

249 (last two bars) = 1-2; 250 = 3-5; 251 = 6-8; 252 = 9-17; 253 = 18-27; 254 = 28-35; 255 = 36-42; 256 = 43-49; 257 = 50-57; 258 = 58-61; 259 = 62-64; 260 = 65-69; 261 = 70-77; 262 = 78-83; 263 = 84-87; 264 = 88-92; 265 = 93-95; 266 = 96-101; 267 = 102-104; 268 = 105-107; 269 = 108-110; 270 = 111-113; 271 = 114-115; 272 = 116-117; 273 = 118-119; 274 = 120-122; 275 = 123-125; 276 = 126-128; 277 = 129-135; 278 = 136-139; 279 = 140-143; 280 = 144-154; 281 = 155-159; 282 = 160-164; 283 = 165-180; 284 (first four bars) = 181-184, then the Grail scene.

## Pages of act2-p163 (vol. 2, image = bars)

191 (last bar) = 1; 192 = 2-10; 193 = 11-19; 194 = 20-22; 195 = 23-27; 196 = 28-36; 197 = 37-46; 198 = 47-55; 199 = 56-65; 200 = 66-75; 201 = 76-84; 202 = 85-90; 203 = 91-98; 204 = 99-103; 205 = 104-105; 206 = 106-108; 207 = 109-112; 208 = 113-115; 209 = 116-121; 210 = 122-129; 211 = 130-133; 212 = 134-138; 213 = 139-145; 214 = 146-149; 215 = 150-158; 216 = 159-166; 217 = 167-170; 218 = 171-178; 219 = 179-182; 220 = 183-185; 221 = 186-192; 222 = 193-198; sideways pairs: 223/224 = 199-205; 225/226 = 206-211; 227/228 = 212-217; upright again: 229 = 218-220; 230 = 221-223; 231 = 224-226; 232 = 227-229; 233 (first bar) = 230, then act2-p175.

Rehearsal numbers: 175 at bar 22; 176 at 39; 177 at 85; 178 at 109; 179 at 130; 180 at 151; 181 at 162; 182 at 172; 183 at 198; 184 at 218; 185 at bar 1 of act2-p175.

This stretch brought two additions to the format. A bar of 9/8 is written `4.5` in sections.txt. A player who is printed in 3/4 inside a 9/8 bar gets `[3/4]` in the line's head (`vc [3/4]@179 | ...`): the bar then adds up to 3 quarters and is stretched to the full 9/8. `[4/4]` and `[6/4]` do the same for bars where winds and brass are printed in 4/4 while harps and strings have 6/4, or the other way round (act3-p251, bars 104-107 and 116-119): the bar in sections.txt has one length and the other players are stretched to it. In the marks file the beats of a stretched player are counted in the bar's own metre. The work folder's expand.py adds shorthand for typing: `n D` = dotted eighth and sixteenth, `n*9` = nine eighths, `n*4/16`, and `a4%c5*6` = the two notes in turn as 32nds, six times (a printed two-note tremolo).

## Pages of act2-p175 (vol. 2, image = bars)

233 (from its second bar) = 1-3; 234 = 4-6; 235 = 7-11; 236 = 12-15; 237 = 16-18; 238 = 19-21; 239 = 22-25; 240 = 26-29; sideways pairs: 241/242 = 30-35; 243/244 = 36-40; 245/246 = 41-45; upright again: 247 = 46-48; 248 = 49-50; 249 = 51-55; 250 = 56-58; 251 = 59-64; 252 = 65-67; 253 = 68-71; 254 = 72-81; 255 = 82-84; 256 = 85-90; 257 = 91-94; 258 = 95-97; 259 = 98-99; 260 = 100-101; 261 = 102-105; 262 = 106-110; 263 = 111-115; 264 = 116-123; 265 = 124-128; 266 = 129-132; 267 = 133-137; 268 = 138-142; 269 = 143-152; 270 = 153-159; 271 = 160-164; 272 = 165-167; 273 = 168-171; 274 = 172-181; 275 = 182-187; 276 = 188-190; 277 = 191-195; 278 = 196-206; 279 = 207-209; 280 = 210-214; 281 = 215-217; 282 = 218-220; 283 = 221-223; 284 = 224-227; 285 = 228-233; 286 = 234-238; 287 = 239-243; 288 = 244-252; 289 = 253-261; 290 (first four bars) = 262-265, then act2-p189.

Rehearsal numbers: 186 at bar 28; 187 at 38; 188 at 51; 189 at 66; 190 at 80; 191 at 98; 192 at 111; 193 at 127; 194 at 160; 195 at 177; 196 at 201; 197 at 213; 198 at 237; 199 at 260.

## Pages of act2-p094 (vol. 2, image = bars)

8 = 1-5; 9 = 6-9; 10 = 10-13; 11 = 14-23; 12 = 24-27; 13 = 28-32; 14 = 33-37; 15 = 38-41; 16 = 42-45; 17 = 46-49; 18 = 50-53; 19 = 54-58; 20 = 59-72; 21 = 73-80; 22 = 81-88; 23 = 89-92; 24 = 93-96; 25 = 97-101; 26 = 102-107; 27 = 108-117; 28 = 118-126; 29 = 127-133; 30 = 134-140; 31 = 141-144; 32 = 145-147; 33 = 148-151; 34 = 152-157; 35 = 158-164; 36 = 165-175; 37 = 176-185; 38 = 186-193; 39 = 194-198; 40 = 199-204; 41 = 205-213; 42 = 214-217; 43 = 218-220; 44 = 221-222; 45 = 223-224; 46 = 225-227; 47 = 228-234; 48 = 235-238; 49 = 239-241; 50 = 242-245; 51 = 246-248; 52 = 249-251; 53 = 252-254; 54 = 255-257; 55 = 258-260; 56 = 261-263; 57 = 264-271; 58 = 272-276; 59 = 277-282; 60 = 283-291; 61 = 292-300; 62 = 301-306; 63 = 307-311; 64 = 312-316; 65 = 317-320; 66 = 321-323; 67 = 324-326; 68 = 327-332; 69 = 333-335; 70 = 336-338; 71 = 339-342; 72 = 343-345; 73 = 346-348; 74 = 349-352; 75 = 353-356; 76 = 357-361; 77 = 362-365; 78 = 366-369; 79 = 370-374; 80 = 375-379; 81 = 380-388; 82 = 389-393; 83 = 394-398; 84 = 399-404; 85 = 405-409; 86 = 410-413; 87 = 414-418; 88 = 419-426; 89 = act2-p117 from its bar 1.

Rehearsal numbers: 131 at bar 50; 132 at 70; 133 at 83; 134 at 100; 135 at 108; 136 at 132; 137 at 149; 138 at 164; 139 at 186; 140 at 204; 141 at 220; 142 at 239; 143 at 258; 144 at 277; 145 at 299; 146 at 321; 147 at 333; 148 at 349; 149 at 357; 150 at 369; 151 at 387; 152 at 418; 153 at bar 1 of act2-p117.

The work folder's expand.py has its own shorthand: `n D` = dotted eighth and sixteenth, `[a3 b3/4]` = slashed notes written out as sixteenths, `{a3/2}` = unmeasured tremolo, and one line for several players with an octave shift (`va, vc-1@110 | ...`).

## Pages of act2-p117 (vol. 2, image = bars)

89 = 1-6; 90 = 7-11; sideways pairs (odd image = winds and upper strings, even image = singers with cellos and basses at the bottom): 91/92 = 12-16; 93/94 = 17-19; 95/96 = 20-22; 97/98 = 23-27; 99/100 = 28-32; 101/102 = 33-37; 103/104 = 38-42; 105/106 = 43-47; 107/108 = 48-52; 109/110 = 53-57; 111/112 = 58-62; upright again, two systems a page from 114: 113 = 63-66; 114 = 67-74; 115 = 75-82; 116 = 83-86; 117 = 87-89; 118 = 90-92; sideways pair 119/120 = 93-95, then act2-p133 (here the violins and violas are at the top of the even image).

Rehearsal numbers: 153 at bar 1; 154 at 21; 155 at 35; 156 at 59; 157 at 73; 158 at bar 2 of act2-p133.

## Pages of act2-p189 (vol. 2, image = bars)

290 (from its fifth bar) = 1; 291 = 2-5; 292 = 6-16; 293 = 17-26; 294 = 27-31; 295 = 32-35; 296 = 36-39; 297 = 40-45; 298 = 46-50; 299 = 51-55; 300 = 56-58; 301 = 59-62; 302 = 63-67; 303 = 68-72; 304 = 73-76; 305 = 77-79; 306 = 80-83; 307 = 84-89; 308 = 90-95; 309 = 96-100; 310 = 101-103; 311 = 104-107; 312 = 108-112; 313 = 113-116; 314 = 117-119; 315 = 120-125; 316 = 126-130; 317 = 131-139; 318 = 140-143; 319 = 144-148; 320 = 149-153; 321 = 154-158; 322 = 159-162; 323 = 163-166; 324 = 167-170; 325 = 171-175; 326 = 176-178; 327 = 179-186; 328 = 187-191; 329 = 192-196; 330 = 197-202; 331 = 203-206; 332 = 207-211; sideways pair 333/334 = 212-216; upright: 335 = 217-220; 336 = 221-225; sideways pair 337/338 = 226-231; upright: 339 = 232-237; 340 = 238-244; 341 = 245-249; 342 = 250-254; 343 = 255-259, the end of the act.

Rehearsal numbers: 200 at bar 41; 201 at 61; 202 at 94; 203 at 106; 204 at 115; 205 at 122; 206 at 138; 207 at 159; 208 at 179; 209 at 195; 210 at 213; 211 at 226; 212 at 240.

New here: the player `thunder` (thunder machine on the stage) and trumpets `in D`.

## Pages of act2-p133 (vol. 2, image = bars)

Sideways pairs (odd image = winds, even image = singers, cellos and basses; the upper strings stand on either): 119/120 (last three bars) = 1-3; 121/122 = 4-10; 123/124 = 11-16; upright: 125 = 17-20; 126 = 21-23; 127 = 24-27; 128 = 28-31; sideways: 129/130 = 32-36; 131/132 = 37-43; upright: 133 = 44-50; 134 = 51-56; sideways to the end: 135/136 = 57-65; 137/138 = 66-73; 139/140 = 74-81; 141/142 = 82-89; 143/144 = 90-97; 145/146 = 98-105; 147/148 = 106-113; 149/150 = 114-121; 151/152 = 122-129; 153/154 = 130-136; 155/156 (first three bars) = 137-139, then act2-p147 with a new key.

Rehearsal numbers: 158 at bar 2; 159 at 14; 160 at 30; 161 at 46; 162 at 62; 163 between 66 and 91, not noted; 164 at 92; 165 at 116; 166 at 136.

The work folder's expand.py adds to that of act2-p117: `Q( )` quarters, `E( )` eighths, `S( )` sixteenths, `W( )` 32nds, `T( )` eighth triplets, `Y( )` sixteenth triplets, `x%y*n` = the two notes in turn as 32nds, n times.

## Pages of act3-p202 (vol. 3, image = bars)

8 = 1-11; 9 = 12-20; 10 = 21-23; 11 = 24-25; 12 = 26-29; 13 = 30-33; 14 = 34-36; 15 = 37-40; 16 = 41-50; 17 = 51-58; 18 = 59-64; 19 = 65-70; 20 = 71-78; 21 = 79-88; 22 = 89-98; 23 = 99-104; 24 = 105-108; 25 = 109-119; 26 = 120-129; 27 = 130-139; 28 = 140-146; 29 = 147-154; 30 = 155-162; 31 = 163-171; 32 = 172-178; 33 = 179-190; 34 = 191-201; 35 = 202-208; 36 = 209-215; 37 = 216-223; 38 = 224-230; 39 = 231-236; 40 = 237-239, then act3-p213. All upright. Bar 1 is a one-beat pick-up.

Rehearsal numbers: 213 at bar 1; 214 at 13; 215 at 25; 216 at 39; 217 at 49; 218 at 61; 219 at 69; 220 at 86; 221 at 108; 222 at 130; 223 at 147; 224 at 159; 225 at 170; 226 at 187; 227 at 208; 228 at 231.

## Pages of act3-p213 (vol. 3, image = bars)

40 (from its 4th bar) = 1-4; 41 = 5-11; 42 = 12-14; 43 = 15-19; 44 = 20-22; sideways: 45/46 = 23-27; 47/48 = 28-32; 49/50 = 33-39; upright: 51 = 40-46; 52 = 47-53; 53 = 54-59; 54 = 60-66; 55 = 67-72; 56 = 73-74; 57 = 75-76; 58 = 77-78; 59 = 79-81; 60 = 82-84; 61 = 85-87; 62 = 88-90; sideways: 63/64 = 91-95; 65/66 = 96-101; 67/68 = 102-108; upright: 69 = 109-113; 70 = 114-121; 71 = 122-129; 72 = 130-131; 73 = 132-133; 74 = 134-140; 75 = 141-146; 76 = 147-152; 77 = 153-159; 78 = 160-168; 79 = 169-174; 80 = 175-180; 81 = 181-186; 82 = 187-190; 83 = 191-197; 84 = 198-200; 85 = 201-207; 86 = 208-218; 87 = 219-231 (no bar 223); 88 = 232-238; 89 = 239-249; 90 = 250-258; 91 = 259-266; 92 = 267-272; 93 = 273-283; 94 = 284-288; 95 = 289-293; 96 = 294-303; 97 = 304-308; 98 = 309-312; 99 = 313-321, then act3-p229.
Second reading of act3-p202, all 239 bars, by another thread (2026-12-31): 1 wrong bar, corrected: 31 (English horn, a tie that is not printed). Bar 118, cellos respelled F double sharp. Bar 231, English horn: E really has no flat in print, kept as E flat (tied from bar 230).
Slurs (604), wedges, words and tempo marks of act3-p202 are typed for all 239 bars (one reader). That pass also found the cellos' plucked F of bar 190, which both readings had missed.
Second reading of act3-p213, all 321 bars, by another thread (2026-12-31, 60 images): 1 wrong bar, corrected: 165 (cellos, last note E, not G). Looked at enlarged and kept as typed: bar 30 (violin 2 G sharp is printed, a misprint), 89, 115-117 (lines printed one staff too low), 219 (clarinet 1 E flat is printed and fits the sequence with bar 217; clarinet 2's first note, printed E, is probably meant as F), 318 (clarinet 1 A natural, sounding F sharp, is printed; the vocal score's F natural is probably wrong). Slurs (926), wedges, words and tempo marks are typed for all 321 bars (one reader).

## Pages of act2-p147 (vol. 2, image = bars)

Sideways pairs unless marked: 155/156 (from the new key) = 1-4; 157/158 = 5-12; 159/160 = 13-19; 161/162 = 20-26; 163/164 = 27-34; 165/166 = 35-41; 167/168 = 42-47; 169/170 = 48-53; 171/172 = 54-58; 173/174 = 59-64; 175/176 = 65-68; 177/178 = 69-73; 179/180 = 74-78; upright: 181 = 79-85; 182 = 86-96; 183 = 97-104; 184 = 105-110; sideways: 185/186 = 111-114; 187/188 = 115-117; 189/190 = 118-120; upright: 191 = 121-125, then act2-p163.

Rehearsal numbers: 167 at bar 13; 168 at 34; 169 at 43; 170 at 57; 171 at 79; 172 at 97; 173 at 111; 174 at 121. On sideways pages the two halves of the viewer overlap: count barlines on one half only.

Second reading of act2-p147, all 125 bars, by another thread (2026-12-31, 37 images): 0 wrong bars. Looked at enlarged: bar 23 (violas, first note G natural), 104 (violas) and 114 (violins 2, beat 2.5: the sharp before G is printed). Slurs, wedges, tempo and written words not second-read.
## Pages of act3-p240 (vol. 3, image = bars)

148 (last two bars) = 1-2; 149 = 3-6; 150 = 7-10; sideways 151/152 = 11-17; 153/154 = 18-23; upright: 155 = 24-28; 156 = 29-33; 157 = 34-37; 158 = 38-41; 159 = 42-46; 160 = 47-51; 161 = 52-55; 162 = 56-59; 163 = 60-62; 164 = 63-66; sideways: 165/166 = 67-72; 167/168 = 73-78; 169/170 = 79-84; 171/172 = 85-90; upright: 173 = 91-95; 174 = 96-101; 175 = 102-104; 176 = 105-110; 177 = 111-116; 178 = 117-123; 179 = 124-126; 180 = 127-131; 181 = 132-137; 182 = 138-140; 183 = 141-149; 184 = 150-155; 185 = 156-160; 186 = 161-166; sideways: 187/188 = 167-170; 189/190 = 171-175; upright: 191 = 176-178; 192 = 179-184; 193 = 185-187; 194 = 188-190; 195 (first bar) = 191, then act3-p251.

Rehearsal numbers: 269 at bar 7; 270 at 23; 271 at 34; 272 at 43; 273 at 56; 274 at 67; 275 not noted; 276 at 92; 277 at 105; 278 at 128; 279 at 141; 280 at 150; 281 at 165; 282 at 172; 283 at 183.

Second reading of act3-p240, all 191 bars, by another thread (2026-12-31, about 60 images): 0 wrong notes, 2 missing ties entered: bar 46 (trombone 2, C flat) and bar 166 (violins 2, last B flat into bar 167). Looked at enlarged and kept as typed: 13 beat 4 (horn 4, sounding E), 80 (cellos and basses, last note B natural), 104 beat 3.5 (G sharp), 134 (basses), 171 (bassoons), 187 (the flutes' last two notes are both printed B flat, a misprint: the oboes, clarinets and bassoons beside them have B, B flat). Slurs, wedges and words not second-read.


## Pages of act3-p251 (vol. 3, image = bars)

195 (from its 2nd bar) = 1-5; 196 = 6-8; 197 = 9-11; 198 = 12-15; 199 = 16-19; 200 = 20-29; 201 = 30-37; 202 = 38-40; sideways: 203/204 = 41-45; 205/206 = 46-50; 207/208 = 51-56; upright: 209 = 57-60 (last bar runs on); 210 = 61-65; sideways: 211/212 = 66-70; 213/214 = 71-73; 215/216 = 74-76; 217/218 = 77-79; 219/220 = 80-82; 221/222 = 83-85; 223/224 = 86-89; 225/226 = 90-94; 227/228 = 95-99; 229/230 = 100-103; 231/232 = 104-107; 233/234 = 108-111; 235/236 = 112-115; 237/238 = 116-118; 239/240 = 119-122 (end of the opera).

Rehearsal numbers: 284 at bar 6; 285 at 16; 286 at 31; 287 at 38; 288 at 45; 289 at 62; 290 at 69; 291 at 79; 292 at 87; 293 at 100; 294 at 108; 295 at 116.

act3-p251: 8,691 notes, 736 slurs, 330 written words, printed wedges (hairpins.txt); one reader for the marks. Second reading of the notes, all 122 bars, by another thread (2026-12-31): 3 bars wrong, corrected: 72 (harp 2, upper notes of the four lower chords left out), 79 (harp 2, first three notes) and 107 (horn 2, C not B flat; bassoon 1, B flat not A flat). The marks pass found seven players left out of bar 79 (flutes 1 and 3, oboes 1 and 3, the clarinets): slurs that find no note are a good check for players left out.

Tie across a join: the bass clarinet's G sharp (written B) in act1-p040 bar 330 is tied into bar 1 of act1-p056. The two files show separate notes; whoever plays the act without a break should hold it.
