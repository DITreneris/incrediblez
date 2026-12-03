#!/usr/bin/env bash
# LULLABY: rebuild the 7.5 s loop. Needs data/ (not in the repo): src.npy (the 16 frames), glass08.npy,
# and the registered edits gem.npz, devils.npz, eyes.npz, hand1.npy, states.npz, palms.npz.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py                         # 225 frames, 7.5 s
mkdir -p build; cd data
export PYTHONPATH=../src
START=108                                           # the file starts at the top of the third push: the face is in the window
FPS=${FPS:-30}; NF=$(( 225*FPS/30 ))                # FPS=60 ./build.sh renders 450 true frames, not interpolated ones
python3 ../src/prep.py                              # flows.npz, win_aff.npy
python3 ../src/plate.py                             # plate.npz
python3 ../src/glass.py                             # glass08_v3.npy: the glass inside the brass ring
rm -rf ../build/frames
mkdir -p ../build/frames
seq 0 $((NF-1)) | xargs -P "$(nproc)" -n 15 python3 ../src/lullaby.py ../build/frames "$FPS" "$START"
n=$(find ../build/frames -name '*.png' | wc -l | tr -d ' ')
[ "$n" -eq "$NF" ] || { echo "build/frames has $n pngs, want $NF" >&2; exit 1; }
python3 ../src/sound.py                             # ../build/lullaby_loop.wav and _x3.wav, turned by the same START
cd ../build; S=$([ "$FPS" = 30 ] && echo "" || echo "_${FPS}fps")
A="-vf noise=alls=2:allf=t+u -c:v libx264 -preset slow -crf 16 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart"
ffmpeg -v error -y -framerate "$FPS" -i frames/f%03d.png -i lullaby_loop.wav $A -t 7.5 "lullaby_1080$S.mp4"
ffmpeg -v error -y -stream_loop 2 -framerate "$FPS" -i frames/f%03d.png -i lullaby_loop_x3.wav $A -t 22.5 "lullaby_1080${S}_x3.mp4"
# the cover is file frame 10 at 30 fps (the full grin) with the film's grain; it is kept in the repo, not rebuilt here
python3 ../../tools/loop_gate.py "lullaby_1080$S.mp4" --subject 380,760,710,1410
