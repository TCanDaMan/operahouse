# Orchestra Buddy for iPad and iPhone

The opening of Parsifal, Act I (the prelude and the first scene, "Morning in the forest"), as a native app, to compare with the web player in `prototypes/design/surface`.

- `OrchestraBuddy/Sources/Stage.swift` is the viewer: camera, rows, drawing. It follows `merged/stage.js`; the look is decided there.
- `Painter.swift` turns shapes into triangles on the graphics chip. `ScoreSurface.swift` has the gestures (`Heading.swift` decides between up and down and sideways), `Sound.swift` the recordings, `Player.swift` what they share, `ContentView.swift` the buttons.
- `tools/make_data.py` makes `Resources/music.json` from the web player's notes, words and engraving. Run it again when those change.
- `Shelf.swift` is the way in (composers, the opera, tunes, listening paths, acts) and `Library.swift` its data and the way there and back. `tools/library/export.cjs` makes `Resources/Library` from the web page's own lists and drawings; nothing is written twice. `Words.swift` explains names and words where they stand in a text (the web page's glossary). What the app cannot play yet is decided in one place, `Guide.plays`.
- The prelude plays from the recording. From bar 111 on there is none yet, so `tools/scene/render.cjs` writes the web player's sampled instruments to files: all together, the piano version, and each line alone. They go in `OrchestraBuddy/Audio/scene`, and `Sound.swift` crosses from one to the other in bar 110 (`seam` in `music.json`). `tools/prelude/encode.sh` makes the 320 kbps file from the lossless recording; the lossless one goes into the app too, for the setting "Sound quality". A new recording of the prelude with the same clock can simply replace the old one.
- Build: put the recordings in `OrchestraBuddy/Audio` (see the README there), then `xcodegen` and open the project.
- The shown name is in `project.yml` (`CFBundleDisplayName`) and `Player.appName`. The ID `app.orchestrabuddy.ios` is permanent.

Not here yet: moving notes with the Pencil, slower playback, pulling the players apart.

## Checking it

- `OrchestraBuddyUITests` drives the page the way hands do and keeps screenshots: run the `OrchestraBuddy` scheme's tests on an iPad and an iPhone simulator. Pinching back out has to be done by hand.
- Built with `SWIFT_ACTIVE_COMPILATION_CONDITIONS=PROBE`, the app writes one line a second to `Documents/probe.txt`: the place in the recording against the machine's clock, and the time each frame took. It also records what goes to the loudspeaker in `Documents/heard.caf`. Launched with `-probe-from 630` (seconds), it plays by itself from there, with `-probe-line cl1` in front, or with `-probe-piano YES` the piano version.
- Lines are played in two-second pieces (`Feed` in `Sound.swift`): Apple's decoder drops packets from these files when it reads them straight through.
- `screenshots/` shows how it looked on iPad Pro 13-inch and iPhone 18 Pro.
