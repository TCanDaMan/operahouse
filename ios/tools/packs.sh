#!/bin/sh
# The two packs of recordings that Apple keeps for the app, on a Mac:  sh packs.sh AUDIO OUT
# AUDIO: a folder laid out like OrchestraBuddy/Audio, with everything in it. OUT: a new folder; the packs are OUT/parsifal-act1.aar and OUT/parsifal-act1-lossless.aar.
# Upload, with Apple's own tool:  xcrun altool --upload-asset-pack OUT/parsifal-act1.aar --apple-id APP_ID and the sign-in. Each upload under the same name is a new version, and every device gets it.
# To try downloads without Apple: a signed simulator build (CODE_SIGN_IDENTITY=-) and  xcrun ba-serve --host localhost OUT/parsifal-act1.aar  with a certificate the simulator trusts (xcrun simctl keychain DEVICE add-root-cert).
# The simulator takes the address from MBAURLOverride, an archived NSURL, in the defaults of com.apple.backgroundassets.managed. `ba-serve url-override` sets it for the Mac, not the simulator.
# A recording with another clock needs another name, here and in Store.swift: the notes in an older app would not fit it.
set -e
audio=$(cd "$1" && pwd); mkdir -p "$2"; cd "$2"; out=$(pwd)
pack() { # name, then the folders and files it gets
  name=$1; shift; rm -rf "$name"; mkdir "$name"
  for f in "$@"; do mkdir -p "$name/$(dirname "$f")"; cp -Rc "$audio/$f" "$name/$f"; done
  printf '{"assetPackID":"%s","downloadPolicy":{"onDemand":{}},"fileSelectors":[{"directory":"%s"}],"platforms":["iOS"]}\n' "$name" "$name" > "$name.json"
  rm -f "$name.aar"; xcrun ba-package "$name.json" -o "$name.aar"; rm -rf "$name"; ls -l "$out/$name.aar"
}
pack parsifal-act1 lines scene/orchestra.m4a scene/piano.m4a scene/lines
pack parsifal-act1-lossless lossless/orchestra.m4a lossless/piano.m4a lossless/scene
