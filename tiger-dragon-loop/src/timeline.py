"""Tiger & Dragon clock. 180 frames, four bars of 4/4 at 160 BPM. No pictures."""
import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import circular_seam

FPS, BARS, BAR = 30, 4, 45
N = BARS * BAR


def phase(c):
    return (c % N) / float(N)


def check():
    fails = []
    if N != BARS * BAR:
        fails.append("frame count %d is not %d bars of %d" % (N, BARS, BAR))
    if abs(N / FPS - 6.0) > 1e-9:
        fails.append("the loop is not 6 seconds")
    fails.extend(circular_seam(phase, N, 1.0))
    return fails


if __name__ == "__main__":
    bad = check()
    for line in bad:
        print("FAIL", line)
    print("%d frames, %.1f s" % (N, N / FPS))
    sys.exit(1 if bad else 0)
