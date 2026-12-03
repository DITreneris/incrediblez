#!/bin/sh
# LAST ONE: sources/ holds smoking_01.png, smoking_09.png and smoke_ref.mp4 (Gemini video 4); not in git.
set -e
cd "$(dirname "$0")"
mkdir -p build/v4
[ -f build/v4/001.png ] || ffmpeg -v error -y -i sources/smoke_ref.mp4 -q:v 2 build/v4/%03d.png
python3 src/rig.py --part 0/2 & python3 src/rig.py --part 1/2; wait                    # build/f, 225 frames
python3 src/rig.py --fps 60 --part 0/2 & python3 src/rig.py --fps 60 --part 1/2; wait  # build/f60, 450
python3 src/sound.py
python3 src/encode.py 30
python3 src/encode.py 60
python3 ../../tools/loop_gate.py build/last_one_1080.mp4 --bpm 120 --beats 3 --bars 5
