#!/bin/sh
# DID YOU HEAR?: needs data/cut.npz (the cut plate, hoop, sprites and the neck; not in git).
# To rebuild it from scratch you need sources/ (the 16 generated frames, the keys, the pose
# sheets, sources/neck/n2.jpg): src/cut.py, src/cut_keys.py, src/cut_sheet.py, src/hoop.py,
# src/engrave.py, src/neck.py 2. The sprite cleanups were one-off and are not repeatable as is.
set -e
cd "$(dirname "$0")"

count() {
    find "$1" -name '*.png' | wc -l | tr -d ' '
}

rm -rf build/f build/f60
python3 src/rig.py --size 1080 --fps 30
n=$(count build/f)
[ "$n" -eq 225 ] || { echo "build/f has $n frames, want 225" >&2; exit 1; }
python3 src/rig.py --size 1080 --fps 60
n=$(count build/f60)
[ "$n" -eq 450 ] || { echo "build/f60 has $n frames, want 450" >&2; exit 1; }

python3 src/sound.py
python3 src/encode.py 30
python3 src/encode.py 60
python3 ../tools/loop_gate.py build/did_you_hear_1080.mp4 --bpm 120 --beats 3 --bars 5
python3 ../tools/loop_gate.py build/did_you_hear_1080_60fps.mp4 --bpm 120 --beats 3 --bars 5
