"""ECHO CHAMBER clock: 225 frames, five bars of 45 (3/4 at 120 BPM).

Picture and sound read this module. The rig solves the rope and the bones.
The clapper is a function of the bar: a driven pendulum missed the downbeat
once the picture changed, so that integrator is not here.
"""
import sys

import numpy as np

N = 225
BAR = 45


def cyc(keys, u):
    """Periodic Catmull-Rom through (u, value) keys over one bar."""
    ks = sorted(keys)
    us = [k[0] for k in ks]
    vs = [k[1] for k in ks]
    n = len(ks)
    U = us + [us[0] + BAR]
    V = vs + [vs[0]]
    for i in range(n):
        if U[i] <= u < U[i + 1]:
            t = (u - U[i]) / (U[i + 1] - U[i])
            p0 = V[i - 1]
            p1 = V[i]
            p2 = V[i + 1]
            p3 = V[(i + 2) % n]
            return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    return vs[0]


# v4: the echo builds. The rope only kicks the bell.
LVL = [1.0, 0.45, 0.60, 0.75, 0.88]
AMP = 12.0
STALL = 4
PANK = [(0, -0.7), (7, 0.0), (14, 0.0), (26, 0.0), (30, 2.4), (35, 2.6), (39, -2.0), (42, -1.4)]
PANS = [(0, -0.7), (7, 0.0), (14, 0.0), (26, 0.0), (30, 2.4), (35, 2.7), (40, 2.8), (42.6, -2.3), (44.2, -1.5)]


def bu(c):
    c = c % N
    return int(c // BAR), c % BAR


def free(c):
    b, u = bu(c)
    L = LVL[b]
    nx = LVL[(b + 1) % 5]
    if u < 7.5:
        return AMP * L * np.cos(np.pi * u / 15)
    if u < 22.5:
        return AMP * L * 0.45 * np.cos(np.pi * (u - 15) / 15)
    if u < 37.5:
        return AMP * L * 0.20 * np.cos(np.pi * (u - 30) / 15)
    if b == STALL:
        return 0.0 if u < 40.5 else AMP * nx * np.sin(np.pi / 2 * (u - 40.5) / 4.5)
    return AMP * nx * np.cos(np.pi * (u - 45) / 15)


def tug(t, k):
    return k * np.exp(-t / 4.0) * np.sin(np.pi * t / 5.0) if t >= 0 else 0.0


def pan(c):
    b, u = bu(c)
    base = cyc(PANS if b == STALL else PANK, u)
    hold = 0.12 * np.sin(u * 2.6) * float(np.clip((u - 30) / 3.0, 0, 1) * np.clip((40 - u) / 1.5, 0, 1)) if b == STALL else 0.0
    return base + 0.9 * LVL[b] * (tug(u - 7.5, 1.0) + tug(u - 22.5, 0.5)) + hold


def clap(c):
    """Thrown back by the kick, on the wall at the downbeat, then ringing down."""
    b, u = bu(c)
    k0 = 40.5 if b == STALL else 37.5
    ring = 10 * 0.8 * LVL[b] ** 0.5 * np.cos(2 * np.pi * u / 16) * np.exp(-u / 13.0) if u > 0 else 10.0
    if u < k0 - 1.5:
        return float(ring)
    s = np.clip((u - k0) / (45 - k0), 0, 1)
    thrown = -6 * np.sin(np.pi * s) * (1 - s) + 10 * s ** 3
    w = np.clip((u - (k0 - 1.5)) / 1.5, 0, 1)
    return float(ring * (1 - w) + thrown * w)


def swell(c):
    b, u = bu(c)
    L = LVL[b]
    return 0.030 * L * ((u / 2.0) if u < 2 else np.exp(-(u - 2) / 7.0)) + 0.008 * L * np.exp(-((u - 11) / 3.0) ** 2)


def flush(c):
    b, u = bu(c)
    f = 0.0
    if u >= 21:
        f += 0.55 * LVL[b] * min((u - 21) / 3.0, 1) * np.exp(-max(u - 24, 0) / 14.0)
    else:
        f += 0.55 * LVL[(b - 1) % 5] * np.exp(-(u + 21) / 14.0) * (0 if b == 0 else 1)
    if b == STALL:
        f = max(f, 1.7 * float(np.clip((u - 26) / 8.0, 0, 1)))
    if b == 0:
        f = max(f, 1.7 * float(np.exp(-u / 3.5)))
    return f


def check():
    """Frame N is frame 0, and the step leaving 0 is the step leaving N."""
    fails = []
    if N % BAR:
        fails.append("%d frames is not a whole number of %d-frame bars" % (N, BAR))
    for name in ("pan", "free", "clap", "swell", "flush"):
        fn = globals()[name]
        if abs(float(fn(0) - fn(N))) > 1e-6:
            fails.append("%s at frame 0 and frame %d differ (%.6f, %.6f)" % (name, N, fn(0), fn(N)))
        leave0 = float(fn(1) - fn(0))
        leaveN = float(fn(N + 1) - fn(N))
        if abs(leave0 - leaveN) > 1e-6:
            fails.append("%s does not repeat its speed (%.6f leaving 0, %.6f leaving %d)" % (name, leave0, leaveN, N))
    return fails


if __name__ == "__main__":
    bad = check()
    for line in bad:
        print("FAIL", line)
    print("pan %.3f  free %.3f  clap %.3f" % (pan(0), free(0), clap(0)))
    sys.exit(1 if bad else 0)
