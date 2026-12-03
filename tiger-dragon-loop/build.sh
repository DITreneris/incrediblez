#!/usr/bin/env bash
# Tiger & Dragon: rebuild the 6 s loop from sources/emblem_12.png.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py                     # 180 frames, 6.0 s, phase repeats
python3 src/music.py                        # emblem_loop.wav (+ _x3): four bars, middle cycle kept
python3 src/loop.py A --size 1080 --credit  # build/f_A: the 180 frames
python3 src/encode.py                       # the posted cut, the x3 and the cover
python3 ../tools/loop_gate.py build/tiger_dragon_yinyang_1080.mp4 --bpm 160 --beats 4 --bars 4
