# Orchestra Buddy for iPad and iPhone

The Parsifal prelude alone, as a native app, to compare with the web player in `prototypes/design/surface`.

- `OrchestraBuddy/Sources/Stage.swift` is the viewer: camera, rows, drawing. It follows `merged/stage.js`; the look is decided there.
- `Painter.swift` turns shapes into triangles on the graphics chip. `ScoreSurface.swift` has the gestures, `Sound.swift` the recordings, `Player.swift` what they share, `ContentView.swift` the buttons.
- `tools/make_data.py` makes `Resources/prelude.json` from the web player's notes and engraving. Run it again when those change.
- Build: put the recordings in `OrchestraBuddy/Audio` (see the README there), then `xcodegen` and open the project.
- The shown name is in `project.yml` (`CFBundleDisplayName`) and `Player.appName`. The ID `app.orchestrabuddy.ios` is permanent.

Not here yet: moving notes with the Pencil, slower playback, pulling the players apart.
