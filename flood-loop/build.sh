#!/usr/bin/env bash
# WATERWORKS: encode + gate when frames and sound already exist under build/.
#   bash src/encode.sh build/frames 30 waterworks_v01
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py
NAME="${1:-waterworks_v01}"
if [[ -d build/frames && -d build/snd ]]; then
  bash src/encode.sh build/frames 30 "$NAME"
fi
MP4="build/${NAME}_1080.mp4"
if [[ -f "$MP4" ]]; then
  python3 ../tools/loop_gate.py "$MP4" --bpm 120 --beats 3 --bars 5
else
  echo "no $MP4 yet — render frames/sound, then: bash src/encode.sh build/frames 30 $NAME"
fi
