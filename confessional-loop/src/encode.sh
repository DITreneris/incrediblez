#!/bin/bash
# FULL DISCLOSURE encode.  bash src/encode.sh FRAMES FPS NAME   e.g. build/out60 60 full_disclosure_60fps_v03  |  build/out03 30 full_disclosure_v03  (the brook sound keeps the old file name waltz_loop.wav)
#   60 fps frames: python3 src/stage_b.py build/out60 --from A --to B --half   (three workers: 0-150, 150-300, 300-450)
set -e; D=$1; R=$2; N=$3; S=${SND:-build/snd}
V="-c:v libx264 -profile:v high -preset slow -crf 16 -maxrate 24M -bufsize 48M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
F="noise=alls=4:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -y -v error -framerate $R -i $D/f_%03d.png -i $S/waltz_loop.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart build/tmp_$N.mp4
mv build/tmp_$N.mp4 build/${N}_1080.mp4
ffmpeg -y -v error -stream_loop 2 -framerate $R -i $D/f_%03d.png -i $S/waltz_loop_x3.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart build/tmp3_$N.mp4
mv build/tmp3_$N.mp4 build/${N}_1080_x3.mp4
