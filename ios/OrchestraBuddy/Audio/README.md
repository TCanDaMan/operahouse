The recordings go here by hand before a build. They are not in git, because this repository is public.

- `orchestra.m4a`, `piano.m4a`: the prelude at 320 kbps, Parsifal Prelude Orchestra v7 and Piano v3, made from the lossless files by `tools/encode.sh`
- `lossless/orchestra.m4a`, `lossless/piano.m4a`: the same in Apple Lossless, for the setting. Without them the setting is not shown
- `lines/fl1.m4a` and so on: the 31 separate lines of the same recording
- `scene/orchestra.m4a`, `scene/piano.m4a`, `lossless/scene/` and `scene/lines/`: bars 111 to 741 in the same forms, made by `tools/scene/render.cjs`, `join.py` and `tools/encode.sh`

Without `lines/` the app still plays, but holding a player only changes the picture.
