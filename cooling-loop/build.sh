#!/usr/bin/env bash
# NO SWEAT: rebuild the 7.5 s loop. Needs (not in the repo):
#   sources/cool_01.png .. cool_16.png  the 16 generated frames (1080x1920)
#   edits/eye_b.jpg                     Gemini: the eye shut (edit of cool_01)
#   edits/mid_4.jpg                     Gemini: halfway between cool_05 and cool_09 (the push)
#   edits/rec_2.jpg, edits/rec_4.jpg    Gemini: between cool_09 and cool_01 (the lever springs back)
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py                 # 225 frames; every level ends where it starts
python3 src/keys.py                     # the edits registered to their master frames; check/closed_b.png
python3 src/dome.py                     # the porthole taken out of the plate -> build/dome_fill.npy
rm -rf build/f30; mkdir -p build/f30
pids=()
for w in 0 1 2; do python3 src/anim.py build/f30 30 $(seq $w 3 224) & pids+=($!); done
fail=0
for pid in "${pids[@]}"; do wait "$pid" || fail=1; done
[ "$fail" -eq 0 ] || { echo "a frame worker failed"; exit 1; }
n=$(ls build/f30 | wc -l); [ "$n" -eq 225 ] || { echo "only $n of 225 frames"; exit 1; }
python3 src/sound.py                    # build/no_sweat.wav and its x3
V="-c:v libx264 -pix_fmt yuv420p -crf 16 -maxrate 14M -bufsize 28M -preset slow -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -movflags +faststart"
G="noise=alls=2:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"
ffmpeg -y -loglevel error -framerate 30 -i build/f30/f%03d.png -i build/no_sweat.wav -vf "$G" $V -t 7.5 build/no_sweat_1080.mp4
ffmpeg -y -loglevel error -stream_loop 2 -framerate 30 -i build/f30/f%03d.png -i build/no_sweat_x3.wav -vf "$G" $V -t 22.5 build/no_sweat_1080_x3.mp4
cp build/f30/f156.png no_sweat_cover.png    # the drop on the lashes, the eye still open, the scalp beaded
python3 ../tools/loop_gate.py build/no_sweat_1080.mp4 --bpm 120 --beats 3 --bars 5
