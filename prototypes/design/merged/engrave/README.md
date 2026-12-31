# Engraving, done once, ahead of time

`engraving.json` is the full prelude as one endless line, engraved by Verovio 6.5.0 and matched note for note to `score-data.js`.
The app ships only this drawing. Verovio itself (LGPL-3.0, about 3.5 MB compressed) never reaches a phone.

1. `python3 combine.py SCORE.musicxml SCORE-for-MuseScore.musicxml > both.musicxml` (Study thread's exports)
2. `npm i verovio@6.5.0`, then `node engrave.cjs both.musicxml OUT`
3. `python3 pack.py OUT ../score-data.js > ../engraving.json` (must report `unmatched notes 0`)

Compared on Violins 1, bars 9 to 12 (2026-12-31): Verovio had the best spacing, beams and slurs. OpenSheetMusicDisplay 3.0.0
(BSD-3, 386 KB compressed) was close but put one bar on a line. VexFlow (MIT) is the drawing layer beneath it, with no MusicXML reader of its own, so it was not drawn separately.

## the Grail scene, bars 1 to 135 (Act I)

Source: `parsifal-grail-voices.json` and the whole-scene MusicXML from the voices thread (commit `8b7036c`).

1. `python3 build_grail.py parsifal-grail-voices.json parsifal-grail-whole.musicxml OUT vowels.json` writes `grail-data.js`, `OUT/score.js` and `OUT/score.musicxml`
2. `node engrave.cjs OUT/score.musicxml DIR`, then `python3 pack.py DIR OUT/score.js > ../engraving-grail.json`; it must report 0 unmatched notes

The viewer draws the sung words itself, from the note data. `choir.js` is a synthetic stand-in that sings vowels only.

## Klingsor's garden (24 bars of the waltz)
1. `python3 build_garden.py DIR` writes garden-data.js, DIR/score.musicxml and DIR/score.js (the notes are typed in build_garden.py, from the 1882 vocal score, pp. 137 to 138)
2. `node engrave.cjs DIR/score.musicxml DIR`, then `python3 pack.py DIR DIR/score.js > ../engraving-garden.json`; it must report 0 unmatched notes
