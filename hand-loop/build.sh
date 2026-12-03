#!/bin/sh
# SNOOZE: needs sources/hand_01.png (the master frame, 1080x1920)
set -e
cd "$(dirname "$0")"
python3 src/timeline.py    # the clapper closes and pose 225 is pose 0
python3 src/prep.py            # plate and sprites -> build/
python3 src/render.py 1 build/f30
ffmpeg -loglevel error -y -framerate 30 -i build/f30/%03d.png -vf scale=540:960 -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart build/snooze_review_540.mp4
