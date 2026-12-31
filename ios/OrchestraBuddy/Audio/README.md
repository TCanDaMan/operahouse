The recordings go here by hand before a build. They are not in git, because this repository is public.

- `orchestra.mp3`: Parsifal Prelude Orchestra v6
- `piano.mp3`: Parsifal Prelude Piano v3
- `lines/fl1.m4a` and so on: the 31 separate lines of the same recording
- `scene/orchestra.m4a`, `scene/piano.m4a` and `scene/lines/`: what plays from bar 111 on, made by `tools/scene/render.cjs` and `encode.sh`

Without `lines/` the app still plays, but holding a player only changes the picture.
