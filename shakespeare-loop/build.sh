#!/bin/bash
# SELF-MADE MAN: the whole build. Needs sources/frame_01..16.png and sources/wake_01.jpg.
# Cinzel is fonts/Cinzel.ttf at the repo root.
set -e; cd "$(dirname "$0")"; mkdir -p build
python3 src/timeline.py                                                   # 225 frames, 7.5 s
python3 src/stage_b.py build/out sources/wake_01.jpg sources/frame_*.png      # the 225 frames (about 4 minutes)
python3 src/music.py build                                                    # the waltz, x1 and x3
bash src/encode.sh build                                                      # the posted cut, the x3, the cover
python3 ../tools/loop_gate.py build/self_made_man_1080.mp4 --bpm 120 --beats 3 --bars 5 --subject 165,345,855,1230
