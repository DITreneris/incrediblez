"""Walk's gait, with no pictures.

The 16 generated frames are a pose reference. Frame 06 put the planted foot
about 350 px from where it had stood. A legal stance foot moves back at the
belt speed. A step that is not that speed fails.
"""
import sys

N = 225
BELT = 4.0
LIMIT = 8.0


def legal_stance():
    """One planted foot, moving back at BELT px per frame, for a whole loop."""
    return [500.0 - BELT * c for c in range(N + 1)]


def measured_jump():
    """The failure in walk-loop/PLAN.md: the foot stays, then jumps."""
    xs = [500.0] * 6
    xs.append(150.0)
    return xs


def check(xs, belt=BELT, limit=LIMIT):
    fails = []
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        step = b - a
        if abs(step - (-belt)) > limit:
            fails.append("frame %d steps %.1f px; the belt moves %.1f" % (i, step, -belt))
    return fails


def check_self():
    fails = check(legal_stance())
    jumped = check(measured_jump(), belt=0.0)
    if not jumped:
        fails.append("the 350 px foot jump was accepted")
    return fails


if __name__ == "__main__":
    bad = check_self()
    for line in bad:
        print("FAIL", line)
    print("legal stance %d frames, belt %.1f px/frame" % (N, BELT))
    sys.exit(1 if bad else 0)
