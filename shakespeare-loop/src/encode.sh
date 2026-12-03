#!/bin/bash
# SELF-MADE MAN: encode the 225 frames with the waltz. bash encode.sh BUILD_DIR
set -e; B=${1:-build}
V="-c:v libx264 -profile:v high -preset slow -crf 16 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
F="noise=alls=4:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
# no -shortest: with AAC it drops the last video frames, and the last frame is the join
ffmpeg -y -v error -framerate 30 -i $B/out/f_%03d.png -i $B/waltz_loop.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart $B/tmp_1.mp4
mv $B/tmp_1.mp4 $B/self_made_man_1080.mp4
ffmpeg -y -v error -stream_loop 2 -framerate 30 -i $B/out/f_%03d.png -i $B/waltz_loop_x3.wav -vf "$F" $V -c:a aac -b:a 256k -movflags +faststart $B/tmp_3.mp4
mv $B/tmp_3.mp4 $B/self_made_man_1080_x3.mp4
cp $B/out/f_000.png $B/self_made_man_cover.png
for f in $B/self_made_man_1080.mp4 $B/self_made_man_1080_x3.mp4; do
  echo "$f: $(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 $f) frames, $(du -h $f | cut -f1)"; done
