"""Tiger & Dragon clock. 180 frames, four bars of 4/4 at 160 BPM. No pictures."""
import sys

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
    if abs(phase(0) - phase(N)) > 1e-12:
        fails.append("phase does not close")
    leave0 = phase(1) - phase(0)
    leaveN = phase(N + 1) - phase(N)
    if abs(leave0 - leaveN) > 1e-12:
        fails.append("phase speed does not repeat")
    return fails


if __name__ == "__main__":
    bad = check()
    for line in bad:
        print("FAIL", line)
    print("%d frames, %.1f s" % (N, N / FPS))
    sys.exit(1 if bad else 0)
