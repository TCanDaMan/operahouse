# Orchestra Buddy: the full-screen music surface

One screen, no page to scroll. The music fills it and is played by touch. Built for iPad first; the phone has its own layout.
It shares the viewer, notes and art in `../merged` and adds only what is here.

- `index.html`: markup and style. The name is in `NAME` and `<title>`, nowhere else.
- `surface.js`: the gestures, which players are on show, the words underneath, the list of pieces (`PIECES`).
- `tape.js`: plays a recording cut into 20 second pieces, in step with the notes. Slower speed, and a line held forward, use the sampled instruments.
- `tape-data.js`: where every beat falls in the recording.
- `act.js`: a whole act in one piece. The bars, scene names and a coarse picture load first; the score follows in pieces of about 40 bars around the moment being heard.
- `build.py OUT_DIR TAPE_DIR ACT_DIR`: puts the folder to publish together. `ACT_DIR` is the output of `acts/refresh.sh`. `TAPE_DIR` is not in git (22 MB).

## Cutting the recordings
From the project files `study-mode/Parsifal Prelude Orchestra v3.mp3` and `Piano v2.mp3`, for N = 0 to 34:
start at N x 20 - 0.05 s (0 for the first), length 20.1 s, 128 kbit/s mp3, named `orch-N.mp3` and `piano-N.mp3`.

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
