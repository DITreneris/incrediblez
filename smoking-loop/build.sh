#!/bin/sh
# LAST ONE: sources/ holds smoking_01.png, smoking_09.png and smoke_ref.mp4 (Gemini video 4); not in git.
set -e
cd "$(dirname "$0")"
python3 src/timeline.py
mkdir -p build/v4
[ -f build/v4/001.png ] || ffmpeg -v error -y -i sources/smoke_ref.mp4 -q:v 2 build/v4/%03d.png

count() {
    find "$1" -name '*.png' | wc -l | tr -d ' '
}

rm -rf build/f
mkdir -p build/f
python3 src/rig.py --part 0/2 & p0=$!
python3 src/rig.py --part 1/2 & p1=$!
wait "$p0"
wait "$p1"
n=$(count build/f)
[ "$n" -eq 225 ] || { echo "build/f has $n frames, want 225" >&2; exit 1; }

rm -rf build/f60
mkdir -p build/f60
python3 src/rig.py --fps 60 --part 0/2 & p0=$!
python3 src/rig.py --fps 60 --part 1/2 & p1=$!
wait "$p0"
wait "$p1"
n=$(count build/f60)
[ "$n" -eq 450 ] || { echo "build/f60 has $n frames, want 450" >&2; exit 1; }

python3 src/sound.py
python3 src/encode.py 30
python3 src/encode.py 60
python3 ../tools/loop_gate.py build/last_one_1080.mp4 --bpm 120 --beats 3 --bars 5
python3 ../tools/loop_gate.py build/last_one_1080_60fps.mp4 --bpm 120 --beats 3 --bars 5
