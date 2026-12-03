#!/usr/bin/env bash
# AUTOPILOT (Walk): rebuild the review cut. Needs sources/walk_01.png .. walk_16.png (not in the repo) and
# data/brainlift.npz (the four Gemini brain edits registered to walk_01, not in the repo).
# FRAMES="0 1 2 …" ./build.sh renders only those frames (the 0.00-1.46 s test: FRAMES="$(seq 0 44)").
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py                       # 225 frames, 6 gait cycles, belt/crank/arm/brain close, heel does not slip
python3 src/gait.py
python3 src/prep.py                           # build/src.npy: the 16 frames at 1080x1920
python3 src/plate.py                          # build/plate_raw.npy and the leg, bar and chain masks
FRAMES=${FRAMES:-$(seq 0 224)}
rm -rf build/f30; mkdir -p build/f30
for w in 0 1 2; do                            # three workers at master size; more get killed for memory
  python3 src/anim.py build/f30 30 $(echo $FRAMES | tr ' ' '\n' | awk -v w=$w 'NR%3==w') &
done; wait
n=$(ls build/f30 | wc -l); want=$(echo $FRAMES | wc -w)
[ "$n" -eq "$want" ] || { echo "only $n of $want frames"; exit 1; }
first=$(echo $FRAMES | awk '{print $1}')
ffmpeg -loglevel error -y -framerate 30 -start_number $first -i build/f30/f%03d.png -frames:v $want \
  -vf scale=540:960:flags=lanczos -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart build/autopilot_review_540.mp4
ffmpeg -loglevel error -y -stream_loop 2 -i build/autopilot_review_540.mp4 -c copy build/autopilot_review_540_x3.mp4
if [ "$want" -eq 225 ]; then
  python3 ../tools/loop_gate.py build/autopilot_review_540.mp4 --subject 60,700,800,1600 || echo "gate: picture only, no sound yet (L5/L6 expected to fail)"
fi
