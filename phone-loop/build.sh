#!/usr/bin/env bash
# COLD CALL: the clock, then the gate on the posted cut.
# Stills: src/cut.py then src/stills.py (needs the 16 frames in sources/, kept local). See phone-loop/README.md.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py
mp4=build/cold_call_final_1080.mp4
if [ ! -f "$mp4" ]; then
    echo "no $mp4 — not rendered yet (stills stage)" >&2
    exit 1
fi
python3 ../tools/loop_gate.py "$mp4" --bpm 120 --beats 3 --bars 5 --subject 0,640,160,920
