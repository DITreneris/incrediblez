#!/usr/bin/env bash
# SMELL CHECK.: rebuild frames, sound, the 1080 loop and its x3, then the loop gate.
# Needs (not in the repo, see README "Inputs"): build/plate.png and build/layer_<pose>.npy.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf build/f30; mkdir -p build/f30
pids=()
for w in 0 1 2; do python3 src/anim.py build/f30 $(seq $w 3 224) & pids+=($!); done
fail=0; for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ "$fail" -eq 0 ] || { echo "a frame worker failed"; exit 1; }
n=$(ls build/f30 | wc -l); [ "$n" -eq 225 ] || { echo "only $n of 225 frames"; exit 1; }
python3 src/sound.py
V="-c:v libx264 -pix_fmt yuv420p -crf 16 -maxrate 14M -bufsize 28M -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -movflags +faststart"
G="noise=alls=2:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"
ffmpeg -y -loglevel error -framerate 30 -i build/f30/f%03d.png -i build/smell_check.wav -vf "$G" $V -t 7.5 build/smell_check_1080.mp4
ffmpeg -y -loglevel error -stream_loop 2 -framerate 30 -i build/f30/f%03d.png -i build/smell_check_x3.wav -vf "$G" $V -t 22.5 build/smell_check_1080_x3.mp4
cp build/f30/f024.png smell_check_cover.png    # the recoil: nose pinched, the green stink at the keyhole
python3 ../tools/loop_gate.py build/smell_check_1080.mp4 --bpm 120 --beats 3 --bars 5
