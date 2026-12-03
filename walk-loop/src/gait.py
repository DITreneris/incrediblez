"""Walk's gait, with no pictures.

The belt is a repeating slat. It moves BELT px per frame, and frame N is
frame 0, so the step across the seam is part of the check. A planted foot
is not the slat: its screen position does not wrap, and a foot that keeps
walking off the side of the picture is not a loop.
"""
import sys

N = 225
BELT = 2500.0 / 225  # the build: 250 px of stance in 0.6 of a cycle, six cycles a loop (timeline.py)
SLAT = 2500.0 / 6    # the belt texture repeats once a cycle, so the slat closes six times
LIMIT = 8.0


def scroll(n=N, belt=BELT, slat=SLAT):
    """Slat phase, one sample per frame. The next sample after the last is frame 0."""
    return [(-belt * c) % slat for c in range(n)]


def open_foot():
    """One foot at belt speed that never comes back. 225 frames move it 2500 px."""
    return [500.0 - BELT * c for c in range(N)]


def measured_jump():
    """The failure in walk-loop/PLAN.md: the foot stays, then jumps."""
    xs = [500.0] * 6
    xs.append(150.0)
    return xs


def _step(a, b, slat):
    d = b - a
    if slat is None:
        return d
    if d > slat / 2:
        d -= slat
    elif d < -slat / 2:
        d += slat
    return d


def check(xs, belt=BELT, limit=LIMIT, slat=None, closed=True):
    """closed=True scores the step from the last sample back to the first."""
    fails = []
    n = len(xs)
    count = n if closed else n - 1
    for i in range(count):
        a = xs[i]
        b = xs[(i + 1) % n] if closed else xs[i + 1]
        step = _step(a, b, slat)
        if abs(step - (-belt)) > limit:
            fails.append("frame %d steps %.1f px; the belt moves %.1f" % (i, step, -belt))
    return fails


def check_self():
    fails = []
    fails.extend(check(scroll(), slat=SLAT))
    if not check(measured_jump(), belt=0.0):
        fails.append("the 350 px foot jump was accepted")
    if not check(open_foot()):
        fails.append("a foot that never returns was accepted")
    fails.extend(check(open_foot(), closed=False))
    return fails


if __name__ == "__main__":
    bad = check_self()
    for line in bad:
        print("FAIL", line)
    print("slat %d frames, belt %.1f px/frame, period %.0f px" % (N, BELT, SLAT))
    sys.exit(1 if bad else 0)
