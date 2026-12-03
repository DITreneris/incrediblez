#!/usr/bin/env bash
# Full Disclosure: the clock, then the gate on the posted cut.
# The frames are src/look.py and src/encode.sh. This script does not invent those stages.
# See confessional-loop/README.md.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py
mp4=build/full_disclosure_v03_1080.mp4
if [ ! -f "$mp4" ]; then
    echo "no $mp4 — the render is in confessional-loop/README.md" >&2
    exit 1
fi
python3 ../tools/loop_gate.py "$mp4" --bpm 120 --beats 3 --bars 5
