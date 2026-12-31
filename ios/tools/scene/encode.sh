#!/bin/sh
# From render.cjs's files to the app's:  sh encode.sh RENDERED ../../OrchestraBuddy/Audio/scene
# The samples are louder than the recording, most of all where it is very soft, as in bar 110 where the two cross: so they come in 9 dB down and rise to 3.5 dB down over the next 26 seconds (the piano 16 and 6.5).
# TNS, PNS and intensity stereo are off because Apple's decoder drops packets of files that use them.
set -e
mkdir -p "$2/lines"
one() { ffmpeg -v error -y -nostdin -i "$1" -af "volume='pow(10,($3+$4*clip((t-5.7)/26,0,1))/20)':eval=frame" -c:a aac -b:a "$5" -aac_pns 0 -aac_tns 0 -aac_is 0 -movflags +faststart "$2"; }
one "$1/orchestra.flac" "$2/orchestra.m4a" -9 5.5 192k
one "$1/piano.flac" "$2/piano.m4a" -16 9.5 192k
for f in "$1"/lines/*.flac; do one "$f" "$2/lines/$(basename "$f" .flac).m4a" -9 5.5 64k; done
