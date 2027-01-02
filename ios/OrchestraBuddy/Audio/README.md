The recordings go here by hand before a build. They are not in git, because this repository is public.

- `orchestra.m4a`, `piano.m4a`: the prelude at 320 kbps, Parsifal Prelude Orchestra v7 and Piano v3, made from the lossless files by `tools/encode.sh`
- `lossless/orchestra.m4a`, `lossless/piano.m4a`: the same in Apple Lossless, for the setting
- `lines/fl1.m4a` and so on: the 31 separate lines of the same recording
- `scene/orchestra.m4a`, `scene/piano.m4a`, `lossless/scene/` and `scene/lines/`: bars 111 to 1666 in the same forms, made by `tools/scene/render.cjs`, `join.py` and `tools/encode.sh`

Without `lines/` the app still plays, but holding a player only changes the picture.

In a build for TestFlight only `orchestra.m4a` and `piano.m4a` stay here; `tools/packs.sh` puts all the others into packs.
