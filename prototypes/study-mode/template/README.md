# The orchestra template
`orchestra.json` holds the sounds Tyler locked in on 2026-12-31: which Logic patch plays each family, seat, hall, level, and which controller shapes it. `parsifal-prelude.json` holds balance moves for this piece only.

For a new piece:
1. Enter the notes, then `python3 perform.py` writes the shaped MIDI (phrasing, swells, joined notes, written-out timpani rolls).
2. In Logic, open the MIDI, give each track its patch from `orchestra.json`, and export all tracks as audio (24-bit, 48 kHz, track number in the file name). Blended families need two exports: the `now` patch and the `section` patch. The controller rules differ, so make the section MIDI with `STUDIO=set()`.
3. `python3 fullmix.py <lines> <brass sections> <string sections> out.mp3` seats, balances and mixes it, and prints the level of every family in every bar. Fix balance in the piece's own file, not in the template.

Swap a sound: change `sound` to `now` (one player, or the studio strings), `section` or `blend`.
Not yet reusable as is: file numbers in `fullmix.py`, the tempo shaping in `perform.py` (`lean`, `SECTIONS`) and the seats of instruments the prelude doesn't use are still written for this piece.
