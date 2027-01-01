#!/bin/sh
# From the lossless recording to the app's files, on a Mac:  sh encode.sh orchestra "Orchestra (lossless).flac" ../OrchestraBuddy/Audio   (also piano, scene/orchestra, scene/piano)
# Apple's own encoder, so its decoder finds nothing to skip. An older file of the same name is taken away: the app would find two.
# A fourth word is the depth of the lossless file: 3 is 24 bits, 1 is 16 (scene/piano).
set -e
mkdir -p "$(dirname "$3/$1")" "$(dirname "$3/lossless/$1")"
afconvert -f m4af -d aac -b 320000 -s 0 -q 127 "$2" "$3/$1.m4a"
# Apple Lossless holds the same samples. In a FLAC file Apple's reader looks for a place from the beginning on, and the recording then starts up to a fifth of a second late.
afconvert -f m4af -d "alac/${4:-3}" "$2" "$3/lossless/$1.m4a"
rm -f "$3/$1.mp3" "$3/lossless/$1.flac"
