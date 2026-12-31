#!/bin/bash
# Astra's thunder machine as one file for the sampler: thunder.json. manifest.json starts soft notes at the beginning and loud ones at second 6, where the machine rolls harder.
set -e; here=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); cd "$t"; python3 "$here/thunder_astra.py"; ffmpeg -v error -i thunder.wav -b:a 96k thunder.mp3
python3 -c "import base64,json,sys;json.dump([base64.b64encode(open('thunder.mp3','rb').read()).decode()],open(sys.argv[1],'w'))" "$here/thunder.json"; cp thunder.wav "${1:-/dev/null}"; rm -r "$t"
