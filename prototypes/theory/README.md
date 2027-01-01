# Chords and theory

The prelude (bars 1 to 116), the first scene of Act I (bars 111 to 393) and the walk to the Grail castle (Act I, bars 1072 to 1255) are read by hand: keys, chords, numerals. Everything else is named by computer and has chord names only.

- `prelude.txt`: the hand reading. Chords: `h7` half-diminished, `o7` diminished seventh, `/X` bass note, `-` one line alone, `.` silence; `~` after a numeral means only passed through. Beats are quarters from 1. Minor keys in small letters.
- `forest.txt`, `facts-forest.txt`, `neon-output-forest.json`, `fixes-forest.json`: the first scene of Act I, bar 1 here is bar 111 of the act (check with act1-p007+act1-p008).
- `walk.txt`, `facts-walk.txt`, `neon-output-walk.json`, `fixes-walk.json`: the same for the walk, bars counted from 1 in the scene. `key B T -` means no settled key: chords there have no numerals. To add a scene, make the same four files and add a line to `SCENES` in `build.py`.
- `check.py`: each chord of the hand reading against the notes that sound.
- `name.py`: names chords from the notes, and compares itself with the hand reading (949 half beats of the prelude: same chord 82%, same root 89%).
- `opera.py STUDY_DATA > opera.json`: the computer names for the three acts.
- `facts.txt`, `prompt.py`, `NEON_PROMPT.md`, `neon-output.json`, `fixes.json`: facts and sources, Neon's texts, our corrections.
- `build.py opera.json parsifal-prelude.json`: writes `../design/surface/chords-data.js`. It stops when a numeral does not fit its chord.

Open: no music scholar has reviewed the hand reading. A published analysis supports the plan of bars 1 to 38 only. Bars 111 to 116 are the concert ending; Act I uses bars 1 to 110. No published analysis of the first scene or the walk has been compared.
