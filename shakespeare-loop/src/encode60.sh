#!/bin/bash
# SELF-MADE MAN at 60 fps: 450 frames, frame k = clock time k/2 on the same 225-frame clock, same sound.
#   python3 src/stage_b.py build/out60 WAKE F01..F16 --from A --to B --half     (three workers: 0-150, 150-300, 300-450)
#   bash src/encode60.sh build
set -e; B=${1:-build}
V="-c:v libx264 -profile:v high -preset slow -crf 16 -maxrate 24M -bufsize 48M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
F="noise=alls=4:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -y -v error -framerate 60 -i $B/out60/f_%03d.png -i $B/waltz_loop.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart $B/tmp60.mp4
mv $B/tmp60.mp4 $B/self_made_man_60fps_1080.mp4
ffmpeg -y -v error -stream_loop 2 -framerate 60 -i $B/out60/f_%03d.png -i $B/waltz_loop_x3.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart $B/tmp603.mp4
mv $B/tmp603.mp4 $B/self_made_man_60fps_1080_x3.mp4
