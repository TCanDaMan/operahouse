#!/bin/sh
# From the lossless recording to the app's files, on a Mac:  sh encode.sh orchestra "Orchestra (lossless).flac" ../OrchestraBuddy/Audio   (also piano, scene/orchestra, scene/piano)
# Apple's own encoder, so its decoder finds nothing to skip. An older file of the same name is taken away: the app would find two.
set -e
mkdir -p "$(dirname "$3/$1")" "$(dirname "$3/lossless/$1")"
afconvert -f m4af -d aac -b 320000 -s 0 -q 127 "$2" "$3/$1.m4a"
[ "$2" -ef "$3/lossless/$1.flac" ] || cp "$2" "$3/lossless/$1.flac"
rm -f "$3/$1.mp3"
