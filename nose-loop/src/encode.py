#!/usr/bin/env python3
"""Mux build/f/ and build/nose.wav into the posted cut, the x3 and the cover. No -shortest: it drops
the last frames, and the last frame is the join."""
import shutil, subprocess, sys
S = sys.argv[1] if len(sys.argv) > 1 else "A"                  # A (the posted cut): the machine alone; B: with the oboe
FPS = int(sys.argv[2]) if len(sys.argv) > 2 else 30            # 60: the same 7.5 s from build/f60 (450 pictures)
FD, TAG = ("build/f", "") if FPS == 30 else ("build/f60", "_60fps")
V = ("-c:v libx264 -pix_fmt yuv420p -crf 16 -maxrate 14M -bufsize 28M -preset slow -colorspace bt709 "
     "-color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -movflags +faststart")
G = "noise=alls=2:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"
run = lambda c: subprocess.run(c, shell=True, check=True)
run("ffmpeg -y -loglevel error -framerate %d -i %s/f%%03d.png -i build/nose_%s.wav -vf %s %s build/breathe_1080_%s%s.mp4" % (FPS, FD, S, G, V, S, TAG))
run("ffmpeg -y -loglevel error -stream_loop 2 -framerate %d -i %s/f%%03d.png -i build/nose_%s_x3.wav -vf %s %s build/breathe_1080_%s%s_x3.mp4" % (FPS, FD, S, G, V, S, TAG))
shutil.copy("%s/f000.png" % FD, "breathe_cover.png")            # the held breath
print("build/breathe_1080_%s%s.mp4" % (S, TAG))
