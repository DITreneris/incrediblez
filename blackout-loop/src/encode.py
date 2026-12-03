#!/usr/bin/env python3
"""Mux the frames (build/rot: out6 turned to start at 1.6 s, or build/out60) and a soundtrack into the posted cut and its x3. No -shortest: it drops the last
frames, and the last frame is the join.   python3 src/encode.py A|B [30|60]   (A machine, B with the cello)"""
import subprocess, sys
S = sys.argv[1] if len(sys.argv) > 1 else "B"
FPS = sys.argv[2] if len(sys.argv) > 2 else "30"
SRC = "build/rot" if FPS == "30" else "build/out%s" % FPS
V = ("-c:v libx264 -pix_fmt yuv420p -crf 16 -maxrate 14M -bufsize 28M -preset slow -colorspace bt709 "
     "-color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -movflags +faststart")
G = "noise=alls=2:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"
if FPS != "30":   # at 60 fps the typical step is half as big, so the file's own seam (last P-frame against the first
    # I-frame) stands out: crf 14 without a rate cap keeps it under the gate (crf 16 with the cap failed it)
    V = V.replace("-crf 16 -maxrate 14M -bufsize 28M", "-crf 14")
run = lambda c: subprocess.run(c, shell=True, check=True)
wav = "build/blackout_loop" + ("" if S == "A" else "_cello")
name = "build/blackout_1080" + ("" if FPS == "30" else "_%sfps" % FPS) + ("" if S == "A" else "_cello")
run("ffmpeg -y -loglevel error -framerate %s -i %s/f%%03d.png -i %s.wav -vf %s %s -t 7.5 %s.mp4" % (FPS, SRC, wav, G, V, name))
run("ffmpeg -y -loglevel error -stream_loop 2 -framerate %s -i %s/f%%03d.png -i %s_x3.wav -vf %s %s -t 22.5 %s_x3.mp4" % (FPS, SRC, wav, G, V, name))
print(name + ".mp4")
