#!/usr/bin/env bash
# BLACKOUT: rebuild the 7.5 s loop. Needs data/ (not in the repo): keys.npz (the 22 stabilised keys),
# wheel_median.npy, wheel_dark.npy, disc_mask.npy, wheel_layers.npz.
set -euo pipefail
cd "$(dirname "$0")"
python3 src/timeline.py             # 225 frames, 7.5 s, before any frame
ALL=$(seq 0 224)
python3 src/rig.py                          # build/out3: keys morphed, shutter rigged, spokes, flame, brain
python3 src/fix_tube.py $ALL                # build/out3b: brain + tube locked to one drawing, brain beat
python3 src/tube_pulse.py $ALL              # build/out3e: the wave up the tube, eye -> brain
python3 src/link.py build/out3e build/out4 $ALL   # disc, pin, rod, strap driven by the wheel; steam
python3 src/shutter.py build/out4 build/out6 $ALL # the cap over the eye, the push at 4.0 s, lamp light, relight, grade, plate, hits
START=48                                          # the file starts at 1.6 s: the cap closes 0.8 s in, the push lands at 2.4 s
rm -rf build/rot; mkdir build/rot
for n in $ALL; do ln -s ../out6/$(printf f%03d.png $(( (n+START)%225 ))) build/rot/$(printf f%03d.png $n); done
python3 src/sound.py A && python3 src/sound.py B  # machine; machine + cello
python3 src/encode.py A && python3 src/encode.py B
# 60 fps: every stage again at half-frame moments, in memory (about 15 min on two cores)
# seq 0 449 | xargs -P 2 -n 45 python3 src/frames.py build/out60 60 $START && python3 src/encode.py A 60 && python3 src/encode.py B 60
cp build/rot/f073.png blackout_cover.png              # the push (4.03 s on the picture clock); the committed cover also has the film grain
python3 ../tools/loop_gate.py build/blackout_1080_cello.mp4 --bpm 120 --beats 3 --bars 5 --subject 250,520,900,1100
