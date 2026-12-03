#!/usr/bin/env python3
"""Mux build/f/ and the sound into the posted cut, the x3 and the cover. No -shortest: it drops
the last frames, and the last frame is the join.

    python3 src/encode.py        # soundtrack B, the music-box waltz (the one chosen)
    python3 src/encode.py A      # the machine alone
"""
import shutil, subprocess, sys
S = sys.argv[1] if len(sys.argv) > 1 else "B"
FPS = int(sys.argv[2]) if len(sys.argv) > 2 else 30          # 60: the same 7.5 s from build/f60 (450 pictures)
FD = "build/f" if FPS == 30 else "build/f60"
VIDEO = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M",
         "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
GRAIN = "noise=alls=2:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"


def ff(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


name = "build/heart_operates_itself_1080" + ("" if S == "B" else "_" + S) + ("" if FPS == 30 else "_60fps")
ff(["-framerate", str(FPS), "-i", "%s/f%%03d.png" % FD, "-i", "build/heart_loop_%s.wav" % S,
    "-vf", GRAIN, *VIDEO, name + ".mp4"])
ff(["-stream_loop", "2", "-framerate", str(FPS), "-i", "%s/f%%03d.png" % FD,
    "-i", "build/heart_loop_%s_x3.wav" % S, "-vf", GRAIN, *VIDEO, name + "_x3.mp4"])
shutil.copy("%s/f%03d.png" % (FD, 17 * FPS // 30), "build/heart_cover.png")      # the squeeze, surge in the arches
print(name + ".mp4")
