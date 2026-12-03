#!/usr/bin/env bash
# BREATHE: rebuild the 7.5 s loop from the sources in sources/.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py             # the rotor closes three turns before any frame
python3 src/prep.py                 # align the edits, relight the clean plate -> build/*.png
python3 src/sound.py                # build/nose_A.wav (machine), nose_B.wav (with the oboe)
python3 src/rig.py --size 1080      # build/f: the 225 frames
python3 src/encode.py               # the posted cut (A, no music), its x3 and the cover; "encode.py B" adds the oboe
python3 ../tools/loop_gate.py build/breathe_1080_A.mp4
