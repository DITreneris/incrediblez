#!/usr/bin/env bash
# Sweet Tooth: the clock, then the gate on the posted cut.
# The frames are src/look.py and src/encode.sh. This script does not invent those stages.
# See taste-loop/README.md.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py
mp4=build/sweet_tooth_final_1080.mp4
if [ ! -f "$mp4" ]; then
    echo "no $mp4 — the render is in taste-loop/README.md" >&2
    exit 1
fi
python3 ../tools/loop_gate.py "$mp4" --bpm 120 --beats 3 --bars 5
