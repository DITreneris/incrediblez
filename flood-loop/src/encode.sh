#!/bin/bash
# WATERWORKS encode.  bash src/encode.sh FRAMES FPS NAME   e.g. build/frames 30 waterworks_v01  (sound: build/snd, from src/music.py)
set -e; D=$1; R=$2; N=$3; S=${SND:-build/snd}
V="-c:v libx264 -profile:v high -preset slow -crf 16 -maxrate 24M -bufsize 48M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
F="noise=alls=4:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -y -v error -framerate $R -i $D/f%03d.png -i $S/waterworks_loop.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart build/tmp_$N.mp4
mv build/tmp_$N.mp4 build/${N}_1080.mp4
ffmpeg -y -v error -stream_loop 2 -framerate $R -i $D/f%03d.png -i $S/waterworks_loop_x3.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart build/tmp3_$N.mp4
mv build/tmp3_$N.mp4 build/${N}_1080_x3.mp4
