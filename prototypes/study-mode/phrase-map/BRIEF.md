# Phrase map of the Parsifal prelude: brief
You are an experienced Wagner conductor preparing players who have only notes. Work from `../data/parsifal-prelude.json` (116 bars; every line has notes with bar, beat counted from 0, length in quarters, midi pitch, slurs by note id, printed dynamics, words, fermatas; "tied" notes continue the one before).
For each line, divide what it plays into musical phrases, as one breath or one bow of thought, not one bar. Judge from the melody, the slurs, the harmony, and who has the tune at that moment.

Write `astra-map.json`: a list of
{"line":"eh","from":[83,0.5],"peak":[83,2.0],"to":[84,4.0],"role":"tune|answer|support","release":"dies away|hands over|stops together|broken off","ends":-14,"why":"at most 15 words"}
- from / peak / to: [bar, beat]. "ends": how many dB softer than the peak the very end should be.
- `release` "hands over" means another line takes it on; then the end must not sink too far.
- Skip pure accompaniment (tremolo, repeated chords, arpeggios) unless its shape matters; one entry for a whole group is fine ("line":"vn1 vn2").
Then write `astra-review.md`, one page at most:
1. The ten places where `../phrase.py` and `../fades.py` (numbers under "phrase" and "fades" in `../template/orchestra.json`) would shape the music wrongly, with bar and line, and what to do instead. `python3 phrase.py eh` prints what it changes for a line, if numpy and mido are there; do not install anything.
2. Any real bug in those two files.

What the listener said (they were a professional-level bass trombonist): held notes dropped from forte to piano as if players fell off early; bars 83-84 were "loud sound made soft", they want "a breath exhaling"; bars 99-102 are wonderful and must not change; the pp at bar 103 should be drawn into, not switched on; think of "musical passages instead of just notes". Do not search the web. Do not change any other file.
