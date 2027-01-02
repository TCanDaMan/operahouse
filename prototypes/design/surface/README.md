# Orchestra Buddy: the full-screen music surface

One screen, no page to scroll. The music fills it and is played by touch. Built for iPad first; the phone has its own layout.
It shares the viewer, notes and art in `../merged` and adds only what is here.

- `index.html`: markup and style. The name is in `NAME` and `<title>`, nowhere else.
- `surface.js`: the gestures, which players are on show, the words underneath, the list of pieces (`PIECES`).
- `tape.js`: plays a recording cut into 20 second pieces, in step with the notes. Slower speed, and a line held forward, use the sampled instruments.
- `tape-data.js`: where every beat falls in the recording.
- `act.js`: a whole act in one piece. The bars, scene names and a coarse picture load first; the score follows in pieces of about 40 bars around the moment being heard.
- `chords.js`: the chord lane under the bar numbers and the card of one chord, off until "Chords" is pressed. Its data, `chords-data.js`, is made in `../../theory` (README there).
- `build.py OUT_DIR TAPE_DIR ACT_DIR`: puts the folder to publish together. `ACT_DIR` is the output of `acts/refresh.sh`. `TAPE_DIR` is not in git (22 MB).

## Cutting the recordings
The page may hold 512 files and 256 MB in all, so recordings are mp3 at LAME's top variable quality (`-c:a libmp3lame -q:a 0`, 150 to 230 kbit/s here), always from the lossless FLAC, never from an mp3, no limiter. Piece N starts at N x size - 0.05 s (0 for the first) and is size + 0.1 s long; give -ss after -i.
Prelude (20 s pieces, so it starts fast): `orch7v-N`, `piano3v-N` from the project files `study-mode/Parsifal Prelude Orchestra v7 (lossless).flac` and `Parsifal Prelude Piano v3 (lossless).flac`; the last orchestra piece is 8.3 s, up to where the sound ends.
Scenes (80 s pieces, `size:80`) from `study-mode/scenes/*/mix.flac`: `open2` (bars 111 to 113), `morningv` (114 to 393), `storyv` (394 to 741), `swan` (742 to 1071), `walk4v` (1072 to 1255, from the v4 FLAC), `amfortas` (1256 to 1439), `grail` (1440 to 1574), `close` (1575 to 1666). Clocks come from `acts/clock.py SCENE-orchestra.mid bar-times.json OUT.json` and stand in `tape-data.js` with the bars (`ACT1_TAPES`). A changed recording gets a new file name, so that no browser plays the old one.
Act I with the prelude fills the page (about 247 MB). Acts II and III need another place for their sound, or a lower bitrate.

## Keep on the page
Alexander Holm's piano credit (CC BY 3.0), and the note that bars 111 to 116 of the piano version are our own arrangement.

## The three acts
`acts/refresh.sh WORK_DIR VEROVIO_DIR` fetches the singers' branch, engraves what changed and builds `out/act1`, `out/act2`, `out/act3` (about 6 minutes). `acts/act1.json` and so on hold the scenes, their moments and colours.
- When a new stretch is typed, run it again: its striped part becomes music by itself. Then add its `moments` with plain names, and new singers to `groups` and `names`.
- A part that is not typed yet is striped, on the act's page and in the score. The music stops there and never runs on across it. `bars` is only a rough length for the page.
- Bars are numbered through the act up to the first missing part, and from 1 in each scene after it.
- A scene counts as read twice when its data says so for at least 8% of its bars, or when it has `"checked":true`. `"draft":true` forces the Unchecked label.
- Known gaps: grace notes are drawn but silent; the bells play on the piano; after the first prelude there is only the piano, no orchestra.

## Where am I
`where.js` holds who is on stage, what happens and which tune sounds. Make it with `python3 prototypes/writing/where.py`: Neon's texts, our corrections (`where-fixes.json`) and the list of tune places, which has only sure ones. Bars count from 1 in each scene.

## A scene with its full orchestra

When the singers' branch has `prototypes/study-mode/score/orchestra/<stretch>.txt` (and `-marks.txt`), `acts/refresh.sh` picks it up by itself. `acts/orchestra.py` joins it to the voices and the piano in one MusicXML, so every bar has one width for everyone, and `build_act.py` keeps those bars in pieces of their own. It may cover the whole stretch or a run of bars.

- In those bars the orchestra is seen and heard, and the piano arrangement only after "On piano" is chosen; never both. The switch is in `act.js` (`join_`).
- Singers stand above the orchestra on the page, and in the seats.
- The instruments needed for the first 20 seconds load before the sound starts, the others while it plays.
- What a player reads (a clarinet in A, a horn in E) is kept bar by bar in `hands`.
- An instrument that is new to us stops the build with a message: it needs a name in `acts/orchestra.py`, a seat and a sound in `surface.js` (`actPiece`, `HOUSE`). The bass clarinet (`bcl`), a fourth trombone (`tb4`), a second timpani player (`timp2`), the band on stage (`stp`, `stb1`, `stb2`, `drum`), the harp (`hp`, its samples in `samples/`) and the stage bells (`bell1`, `bell2`) are known; where the full score's bells play, those of the vocal score are left out.
