# Famous moments

Passages people may already know from films, television, adverts and sport, each traced to the opera or symphony it comes from.

- `make.py` holds the list and writes `moments.json`. It adds up every bar and refuses a film or programme without a source.
- `moments.json` is a plain list, for the web page, the music finder and the iOS app. `kind` is opera, symphony, orchestral or other; nothing in it is opera-only.
  - `place`: what the work is divided into (`unit`, `of`), which one (`n`) and roughly how far through it (`spot`, 0 to 1, a guess by eye).
  - `tune.notes`: [MIDI number or null, length in quarter notes]. `by` is a tiny-orchestra instrument, `under` holds other lines, `drawOnly` means the sound is all in `under`. `checked` is the score it was read from; empty means from memory.
  - `seen`: each use has at least one source that was read. `year` is null when it is not one single event.
  - `open`: a piece and bar in our own player.
- Ids match `prototypes/finder/pieces.txt` where both have the passage.

Not in the list because no source confirmed them: Mendelssohn's "Italian" in Breaking Away, Schubert's Unfinished in The Smurfs, the Symphonie fantastique in Sleeping with the Enemy.

## The page

`index.html`, `page.js` (wall, one moment, sound), `scenes.js` (every picture, drawn in code), `story.js` (why opera mattered, with sources). `python3 build.py OUT_DIR PACKAGE_DIR` puts the folder to publish together; the sounds are npm tiny-orchestra 0.2.0 (CC0). Published at the artifact named in project memory. A moment has its own address: `#bizet-carmen-habanera`.
The words are Neon's. `neon_prompt.py` writes the fact sheet (`NEON_PROMPT.md`), `neon-output.json` is the answer untouched, `neon-fixes.json` holds the lines corrected after checking them against the facts, and `make.py` puts them together (`moments.json`, `words.js`). Change wording in `neon-fixes.json`, not in `make.py`.

`tunes2.py` holds the second round of tunes, read from printed scores on archive.org; page numbers are in the comments. Still silent, because no openly readable score turned up: La mamma morta, Song to the Moon, the Organ Symphony. Parsifal's opening links to the player. The Bumblebee is from memory.
