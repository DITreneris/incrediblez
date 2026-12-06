#!/bin/sh
# COFFEE FIX.: needs sources/ (the 16 OVERCLOCK frames and sources/keys/: gemini_zoomout.jpg, gemini_waking.jpg,
# eye_1.png, eye_3.jpg, eye_4.jpg); src/plate.py and src/mech.py build data/ from them.
set -e
cd "$(dirname "$0")"

count() {
    find "$1" -name '*.png' | wc -l | tr -d ' '
}

python3 src/plate.py
python3 src/mech.py
rm -rf build/f build/f_60
python3 src/rig.py --size 1080 --fps 30
n=$(count build/f)
[ "$n" -eq 225 ] || { echo "build/f has $n frames, want 225" >&2; exit 1; }
python3 src/rig.py --size 1080 --fps 60
n=$(count build/f_60)
[ "$n" -eq 450 ] || { echo "build/f_60 has $n frames, want 450" >&2; exit 1; }

python3 src/sound.py
python3 src/encode.py 30
python3 src/encode.py 60
python3 ../tools/loop_gate.py build/coffee_fix_1080.mp4 --bpm 120 --beats 3 --bars 5
python3 ../tools/loop_gate.py build/coffee_fix_1080_60fps.mp4 --bpm 120 --beats 3 --bars 5
