# Orchestra Buddy for iPad and iPhone

Act I of Parsifal as a native app. It began as a comparison with the web player in `prototypes/design/surface`. Needs iOS 26.4 or later.

- `OrchestraBuddy/Sources/Stage.swift` is the viewer: camera, rows, drawing. It follows `merged/stage.js`; the look is decided there.
- `Painter.swift` turns shapes into triangles on the graphics chip. `ScoreSurface.swift` has the gestures (`Heading.swift` decides between up and down and sideways), `Sound.swift` the recordings, `Player.swift` what they share, `ContentView.swift` the buttons.
- `tools/make_data.py` makes `Resources/music.json` from the web player's notes, words and engraving. Run it again when those change.
- `Shelf.swift` is the way in (composers, the opera, tunes, listening paths, acts) and `Library.swift` its data and the way there and back. `tools/library/export.cjs` makes `Resources/Library` from the web page's own lists and drawings; nothing is written twice. `Words.swift` explains names and words where they stand in a text (the web page's glossary). What the app cannot play yet is decided in one place, `Guide.reach`.
- The music plays from our Logic recordings: the prelude's up to bar 110, then the scenes', joined into one (`scene/`, bars 111 to 1666). The prelude's recording turns to its concert ending at bar 111, so `Sound.swift` takes it down just before (`seam` in `music.json`). `tools/scene/clock.json` is their clock, made by `clock.py` from the recordings. To add a scene: run `clock.py` with its name added, `render.cjs` for its bars, `join.py --measure` and then `join.py` with the level it suggests in `SING`, and `make_data.py` with a new `LAST`. `render.cjs` plays what the recording lacks, the singers' lines and the piano version, on the web player's sampled instruments in the same time; `join.py` puts them together.
- `tools/encode.sh` makes the 320 kbps files from the lossless ones on a Mac. The setting "Sound quality" chooses between them.
- Only the prelude at 320 kbps comes inside the app, because one act of recordings nearly fills the 4 GB an app may have. The rest is downloaded when asked for, from Apple (Apple-Hosted Background Assets): `Store.swift` fetches and removes the two packs, `parsifal-act1` and `parsifal-act1-lossless`, `Downloader/` is the extension Apple asks for, and `tools/packs.sh` makes the packs. Each pack is one folder of its own name, laid out like `OrchestraBuddy/Audio`. For testing in a simulator all recordings can lie in `OrchestraBuddy/Audio` instead: then nothing is downloaded.
- Build: put the recordings in `OrchestraBuddy/Audio` (see the README there), then `xcodegen` and open the project.
- The shown name is in `project.yml` (`CFBundleDisplayName`) and `Player.appName`. The ID `app.orchestrabuddy.ios` is permanent.

Not here yet: moving notes with the Pencil, slower playback, pulling the players apart.

## Checking it

- `OrchestraBuddyUITests` drives the page the way hands do and keeps screenshots: run the `OrchestraBuddy` scheme's tests on an iPad and an iPhone simulator. Pinching back out has to be done by hand.
- Built with `SWIFT_ACTIVE_COMPILATION_CONDITIONS=PROBE`, the app writes one line a second to `Documents/probe.txt`: the place in the recording against the machine's clock, and the time each frame took. It also records what goes to the loudspeaker in `Documents/heard.caf`. Launched with `-probe-from 630` (seconds), it plays by itself from there, with `-probe-line cl1` in front, or with `-probe-piano YES` the piano version. `-probe-seeks 405,572` makes it jump there, one every 1.7 seconds (`-probe-pace` changes that), and stop; `Documents/edges.txt` then has the moment of each start on the tape. These builds make no sound.
- Every start fades in over 15 ms and every stop fades out (`Sound.swift`): a wave cut in the middle pops. All players run all the time in silence, and a start gives each its music at an exact sample.
- Lines are played in two-second pieces (`Feed` in `Sound.swift`): Apple's decoder drops packets from these files when it reads them straight through.
- `screenshots/` shows how it looked on iPad Pro 13-inch and iPhone 18 Pro.
