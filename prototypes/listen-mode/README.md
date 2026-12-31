# Listen mode test
Passage on the page, versions to play against, one-tap sync, microphone following.

- `pub/` is the published page. `template.html` + `times.json` -> `python3 build.py` -> `pub/index.html`.
- `align.js` lines audio up with a score (whole file, or live). `test/` measures it on made-up performances, serve this folder on port 8123 first. `test/ui.cjs` and `test/mic.cjs` need `/tmp/mic.wav` and `/tmp/own.mp3` made from `pub/audio`.
- `bake.html` / `bake.cjs` render the audio from samples.
- `to/` and `samples/`: npm tiny-orchestra 0.2.0, VSCO 2 Community Edition, CC0 (see `to/LICENSE`).
- `piano/`: Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0, credit required. One loudness layer only, from npm @audio-samples/piano-mp3-velocity6.
- Notes come from published analyses, not checked against the full score.

## The 1925 disc
`pub/audio/tune-sf-orch.mp3` is the opening of the Parsifal prelude, San Francisco Symphony, Alfred Hertz, Victor 6498 (matrix PC-61 take 2), January 24, 1925, from the Discography of American Historical Recordings, UC Santa Barbara Library. Whole side: project files, `recordings/`.
- `align.js` found the tune (match 0.85, pitch about 65 cents sharp). `test/measure.py` separately times each pitch change: median gap 0.03 s, most 0.09 s, leaving out the very soft first note (set by eye at 3.85 s). `sf` in `times.json` averages the two. The end of bar 6 is estimated.
- Live following was lost on this disc (median error 6.7 beats) until `Follower` tried a semitone either way; now median 0.15, 90% within 0.66, most 1.21 beats. That is with the file fed in directly, not through a room.
