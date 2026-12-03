"""Blackout's length. The picture is driven by the frame index in src/rig.py.

The stabilised keys live in data/, which is not in git, so this module only
asserts the clock those frames are counted on.
"""
import sys

FPS, N, BAR = 30, 225, 45


def check():
    fails = []
    if N % BAR:
        fails.append("%d frames is not a whole number of %d-frame bars" % (N, BAR))
    if abs(N / FPS - 7.5) > 1e-9:
        fails.append("the loop is not 7.5 seconds")
    return fails


if __name__ == "__main__":
    bad = check()
    for line in bad:
        print("FAIL", line)
    sys.exit(1 if bad else 0)
