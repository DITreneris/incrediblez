#!/bin/sh
# MEMORY ARCHIVE: needs data/cut.npz (the clean plate and the sprites; not in git).
# To rebuild it you need sources/ (the 16 generated frames and sources/keys/plate_empty.png): src/cut.py.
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
python3 ../tools/loop_gate.py build/memory_archive_1080.mp4 --bpm 120 --beats 3 --bars 5
python3 ../tools/loop_gate.py build/memory_archive_1080_60fps.mp4 --bpm 120 --beats 3 --bars 5
