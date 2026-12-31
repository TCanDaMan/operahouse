# Music finder: a piece you half remember

Twenty questions for tunes, with no AI chat. Plain arithmetic in the browser: each answer moves every piece up or down a little, and nothing is ever ruled out by one wrong answer.

- `pieces.txt`: the list, one block per passage (format at its top). Written from general knowledge. Films and tunes in it are NOT source-checked and the page says so.
- `moments.json`, copied from `prototypes/moments/moments.json` on branch claude/project-thread-07p8bz (thread "Collect famous opera and symphony moments"): source-checked entries; they win. `moments-traits.json` joins them: `{"their-id": {"same": "our-id"}}`, or full traits (speed, loud, beat, era, mood, lead, pic, sung, lang) for a new passage. Map their `sung`, `lang` and `medium` words to the ones in `engine.js`.
- `engine.js`: questions, ranking, matching of misheard words, tapped rhythm, drawn shape, notes on keys. `nextQuestion` picks the question that should tell most.
- `finder.js`, `icons.js`, `index.html`: the page. Look follows `../design/surface`.
- `build.py OUT_DIR` makes the folder to publish. `node test.cjs` plays simulated people with patchy memories.

The simulated people answer from our own descriptions of the pieces, so the scores show that the arithmetic works, not that real people describe music the way we do.

## Growing the list: licences (2026-12-31)
| Source | What it gives | Terms |
|---|---|---|
| MusicBrainz, most of the data | works, composers | CC0 (about page). The rest is CC BY-NC-SA 3.0: leave it out |
| RISM | openings of tunes in historical sources, searchable by notes at rism.online | CC BY 3.0, credit needed; terms for the incipit search itself not stated |
| Open Opus | composers and works | code is GPL-3.0; terms of the data not confirmed |
| Musical Theme Dataset (Erlangen) | about 2,000 themes with notes | the paper is CC BY 4.0; the data's own licence was not found, ask before use |

None of them knows what a piece feels like or which film used it. That part has to be written and checked by hand.
