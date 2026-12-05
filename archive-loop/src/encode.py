#!/usr/bin/env python3
"""Mux the frames and build/archive.wav into the posted cut, the x3 and the cover. No -shortest: it
drops the last frames, and the last frame is the join.
    python3 src/encode.py [30|60]"""
import os, shutil, subprocess, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FPS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
FD, TAG = ("build/f", "") if FPS == 30 else ("build/f60", "_60fps")
VIDEO = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M",
         "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
GRAIN = "noise=alls=2:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"


def ff(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


ff(["-framerate", str(FPS), "-i", "%s/%%04d.png" % FD, "-i", "build/archive.wav",
    "-vf", GRAIN, *VIDEO, "build/memory_archive_1080%s.mp4" % TAG])
ff(["-stream_loop", "2", "-framerate", str(FPS), "-i", "%s/%%04d.png" % FD,
    "-i", "build/archive_x3.wav", "-vf", GRAIN, *VIDEO, "build/memory_archive_1080%s_x3.mp4" % TAG])
if FPS == 30:
    shutil.copy("%s/0040.png" % FD, "memory_archive_cover.png")   # the old book on its way to the fire, a new one falling in
print("build/memory_archive_1080%s.mp4" % TAG)
