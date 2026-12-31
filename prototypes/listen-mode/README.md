# Listen mode test
Passage on the page, versions to play against, one-tap sync, microphone following.

- `pub/` is the published page. `template.html` + `times.json` -> `python3 build.py` -> `pub/index.html`.
- `align.js` lines audio up with a score (whole file, or live). `test/` measures it on made-up performances, serve this folder on port 8123 first. `test/ui.cjs` and `test/mic.cjs` need `/tmp/mic.wav` and `/tmp/own.mp3` made from `pub/audio`.
- `bake.html` / `bake.cjs` render the audio from samples.
- `to/` and `samples/`: npm tiny-orchestra 0.2.0, VSCO 2 Community Edition, CC0 (see `to/LICENSE`).
- `piano/`: Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0, credit required. One loudness layer only, from npm @audio-samples/piano-mp3-velocity6.
- Notes come from published analyses, not checked against the full score.
