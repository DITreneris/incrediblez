"""Seam checks for a frame clock.

f(0) compared with f(N) is an identity when the clock reduces the frame modulo N.
The join a viewer sees is the last frame against frame 0. That step has to stay
within the steps the film already takes.
"""
from __future__ import annotations


def series_seam(xs, tol=1e-3):
    """xs[i] is frame i. Returns a message when the join outruns every interior step."""
    if len(xs) < 3:
        return None
    steps = [abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    worst = max(steps)
    seam = abs(xs[0] - xs[-1])
    if seam > worst + tol:
        return "frame seam %.4f is larger than any interior step (%.4f)" % (seam, worst)
    return None


def scalar_seam(fn, n, tol=1e-3):
    """Integer frames, plus the sub-frame just before the join (the 60 fps sample)."""
    xs = [float(fn(c)) for c in range(n)]
    msgs = []
    hit = series_seam(xs, tol)
    if hit:
        msgs.append(hit)
    edge = abs(float(fn(0)) - float(fn(n - 1e-3)))
    worst = max(abs(xs[i + 1] - xs[i]) for i in range(n - 1))
    if edge > worst + tol:
        msgs.append("sub-frame seam %.4f is larger than any interior step (%.4f)" % (edge, worst))
    return msgs


def rows_seam(rows, names, tol=1e-3):
    """Each row is one frame of named channels."""
    fails = []
    width = len(rows[0])
    for k in range(width):
        hit = series_seam([float(row[k]) for row in rows], tol)
        if hit:
            fails.append("%s: %s" % (names[k], hit))
    return fails


def circular_seam(fn, n, period=1.0, tol=1e-9):
    """A sawtooth phase. Distance is around the period, so the reset is not a jump."""
    xs = [float(fn(c)) for c in range(n)]

    def dist(a, b):
        d = abs(a - b) % period
        return min(d, period - d)

    steps = [dist(xs[i], xs[i + 1]) for i in range(n - 1)]
    worst = max(steps) if steps else 0.0
    seam = dist(xs[-1], xs[0])
    edge = dist(float(fn(n - 1e-3)), float(fn(0)))
    msgs = []
    if seam > worst + tol:
        msgs.append("frame seam %.6f is larger than any interior step (%.6f)" % (seam, worst))
    if edge > worst + tol:
        msgs.append("sub-frame seam %.6f is larger than any interior step (%.6f)" % (edge, worst))
    return msgs


def _self():
    n = 30
    smooth = scalar_seam(lambda c: __import__("math").sin(2 * 3.141592653589793 * (c % n) / n), n)
    # A ramp that only meets by modulo: the join is the whole rise, the interior steps are not.
    jump = scalar_seam(lambda c: 5.0 * ((c % n) / float(n - 1)), n)
    phase = circular_seam(lambda c: (c % n) / float(n), n, 1.0)
    fails = []
    if smooth:
        fails.append("a sine wave was rejected: %s" % smooth)
    if not jump:
        fails.append("a value that appears only on the last frame was accepted")
    if phase:
        fails.append("a closing phase was rejected: %s" % phase)
    return fails


if __name__ == "__main__":
    import sys
    bad = _self()
    for line in bad:
        print("FAIL", line)
    print("seam self-check")
    sys.exit(1 if bad else 0)
