#!/usr/bin/env bash
# ALL CLEAR. (frozen): rebuild the parts and render the silent review.
# Needs the 16 generated frames in sources/ as inv_01.png .. inv_16.png (1080x1920), see README.md.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/prep.py          # plate, bell cut-out and angles, registered pose edits
python3 src/gate_build.py    # one gate, chain, lever, net guard of key 06, germ sprite, clean background
python3 src/netter_masks.py  # net guard cut-outs for the sigh edit and keys 12-15
mkdir -p build/t
# two workers: three at full size run out of memory
python3 src/anim.py build/t $(seq 0 2 224) & python3 src/anim.py build/t $(seq 1 2 224); wait
ffmpeg -y -loglevel error -framerate 30 -i build/t/f%03d.jpg -vf "scale=540:960:flags=lanczos,format=yuv420p" \
  -c:v libx264 -crf 20 -preset veryfast build/all_clear_review_540.mp4
echo "build/all_clear_review_540.mp4"
