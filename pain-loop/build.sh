#!/usr/bin/env bash
# PAIN: rebuild the 7.5 s loop from the two stills in sources/.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py             # the wheel closes before any frame
python3 src/prep.py                 # align the clean plate to the master -> build/*_1080.png
python3 src/sound.py                # build/pain_loop_A.wav, _B.wav (+ _x3)
python3 src/rig.py --size 1080      # build/f: the 225 frames
python3 src/encode.py               # the posted cut (organ), its x3 and the cover; 'encode.py A' = machine alone
python3 ../tools/loop_gate.py build/pain_1080_organ.mp4
