#!/usr/bin/env python3
"""Mux the frames and the music into the posted cut, and the x3 for places that do not loop.

TikTok, Reels and Shorts loop the file themselves, so the single 6 s pass is what gets posted;
_x3 is for anywhere that plays it once. Encoded as the repo's loops are: H.264 High, BT.709
tagged (limited range), CRF 16 capped at 14 Mbit/s, light temporal grain, audio about -14.5 LUFS
with the true peak under -1 dBFS. No -shortest: it drops the last frames, and the last frame is
the join (docs/rules-loops.md S5).

    python3 src/encode.py [--frames build/f_A] [--out build]
"""
import argparse
import os
import re
import shutil
import subprocess

VIDEO = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M",
         "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
GRAIN = "noise=alls=3:allf=t+u,scale=out_color_matrix=bt709:out_range=tv"


def run(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True).stderr[-2500:]
    i = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", r)
    p = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", r)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def main(frames, out_dir, name):
    n = len([f for f in os.listdir(frames) if f.endswith(".png")])
    one = os.path.join(out_dir, name + "_1080.mp4")
    x3 = os.path.join(out_dir, name + "_1080_x3.mp4")
    cover = os.path.join(out_dir, name + "_cover.png")
    run(["-framerate", "30", "-i", os.path.join(frames, "f%03d.png"),
         "-i", os.path.join(out_dir, "emblem_loop.wav"), "-vf", GRAIN, *VIDEO, one])
    run(["-stream_loop", "2", "-framerate", "30", "-i", os.path.join(frames, "f%03d.png"),
         "-i", os.path.join(out_dir, "emblem_loop_x3.wav"), "-vf", GRAIN, *VIDEO, x3])
    shutil.copy(os.path.join(frames, "f090.png"), cover)   # 3.0 s: the swap
    for f in (one, x3):
        lu, pk = loudness(f)
        print("%-46s %d frames  %.1f LUFS  peak %.1f dBFS" % (os.path.basename(f), n, lu, pk))
    print(cover)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default="build/f_A")
    ap.add_argument("--out", default="build")
    ap.add_argument("--name", default="tiger_dragon_yinyang")
    a = ap.parse_args()
    main(a.frames, a.out, a.name)
