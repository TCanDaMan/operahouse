# The orchestra template
`orchestra.json` holds the sounds Tyler locked in on 2026-12-31: which Logic patch plays each family, seat, hall, level, and which controller shapes it. `parsifal-prelude.json` holds balance moves for this piece only.

For a new piece:
1. Enter the notes, then `python3 perform.py` writes the shaped MIDI (phrasing, swells, joined notes, written-out timpani rolls).
2. In Logic, open the MIDI, give each track its patch from `orchestra.json`, and export all tracks as audio (24-bit, 48 kHz, track number in the file name). Blended families need two exports: the `now` patch and the `section` patch. The controller rules differ, so make the section MIDI with `STUDIO=set()`.
3. Save the MIDI you recorded as `midi/recorded-v3.mid` (note starts are read from it). `python3 fullmix.py <lines> <brass sections> <string sections> out.mp3 lines/` polishes, seats, balances and mixes it, writes one file per line that together make the mix, and prints the level of every family in every bar. Fix balance in the piece's own file, not in the template.

`polish` in `orchestra.json` holds Tyler's notes from 2026-12-31: trumpets start soft and sit deeper in the hall; fast string arpeggios are evened out, softened and melted together (`polish.py`). `touch` holds the same ideas for the playing itself, for the next Logic recording; those numbers have not been tried in Logic.

Swap a sound: change `sound` to `now` (one player, or the studio strings), `section` or `blend`.
The file numbers in `fullmix.py` and the tempo shaping in `perform.py` (`lean`, `SECTIONS`) belong to the prelude; scenes use `scene.py` and `scenemix.py`.

## A scene of the opera
`python3 scene.py act1-p056 STUDY_DIR` does step 1 for a scene typed on the singers' branch (STUDY_DIR is that branch's `prototypes/study-mode`). It writes `midi/scenes/NAME-orchestra.mid`, `NAME-strings.mid` (the same bowed strings for the Jam Pack sections, to blend) and `NAME.json` (track by track: patch, seat, what to check in Logic; and the second each bar starts). It plays trills as notes, reads "pizz.", "Bogen", "cresc." and "dim." from the marks file, adds the small notes and extra wedges listed in `template/NAME.json`, and guesses where the bow comes back if no "Bogen" is entered (it prints each guess).

Seats and sounds for bass clarinet, stage trumpets and trombones, side drum and Grail bells are Claude's choice until Tyler has heard them. After recording, `python3 scenemix.py NAME STUDY_DIR <orchestra export> <strings export> out.mp3 lines/` mixes the scene with the same rules (`--only hn3,vc` for a quick try). Balance moves for one scene go in `template/NAME.json`, in the form of `parsifal-prelude.json`. Tried with rough stand-in sounds on five players, not yet on a Logic recording.

`carry` in `orchestra.json` keeps the horns over the strings (Tyler, 2026-12-31: "the horn is better").

## Phrases that breathe (Tyler, 2026-12-31)
"More of a diminuendo and die off rather than loud sound made soft ... more of a breath exhaling." The model is prelude bars 99-102, which sink about 12 dB over twelve seconds; bars 83-84 used to fall 8 dB in one second and then sit still.
- `phrase` in `orchestra.json`, done by `phrase.py`: a quick fall starts sooner and arrives later (printed sudden pianos too, only shorter after a crescendo), slurred lines lean toward their top, the last sound before a rest dies away, the last chord of a piece sinks into the hall, and the tone gets rounder as the line gets softer. `python3 phrase.py eh vn1` lists what it changes.
- For the prelude, recorded before these rules, they are done in the mix. For scenes, `scene.py` writes them into the MIDI, so Logic's players change tone by themselves, and `scenemix.py` does not do it twice.
- `keep` in a piece's own file lists passages to leave alone.
- `fades` in `orchestra.json`, done by `fades.py`: a note printed loud, then soft, then a rest: all players follow one curve and stop together, on their own held tone (Logic otherwise swaps to a dull sample at the barline). `brassy`: Logic's trombones jump to a blaring sample past a certain loudness; a note that crosses it alone is made round.
- Not yet recorded: the opera's own last three bars of the prelude (`act1-p007`, MIDI ready) in place of the concert ending, and the join into the first scene. `act1-p008` still needs a harp in the template.
