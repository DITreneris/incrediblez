"""AUTOPILOT clock: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional (60 fps).
No pictures here: every motion is a function of c, so CI can check the loop closes.

Bars 1-3, 5   one gait cycle per bar: the belt carries the planted foot back, the machine swings the other forward.
Bar 4         the machine speeds up: two cycles in the bar (frames 133-176, 8-frame ramps), a jog; the brain is thrown.
g(225) = 6 cycles, so the belt, the rollers, the chain and the crank all close.

Per leg, phase p in [0,1): stance 0-0.6 rides the belt back (heel strike 0-0.06, trailing heel up from TOFF),
swing 0.6-1 arcs forward. The far leg is half a cycle on. Near heel strike: near hand back, far hand forward."""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam, circular_seam

N = 225; BAR = 45; BEAT = 15
def ss(x): u = np.clip(x, 0, 1); return u * u * (3 - 2 * u)
# ---- the clock: one cycle a bar, one extra in bar 4
def bump(c): return ss((c - 133) / 8.0) * (1 - ss((c - 176) / 8.0))
_cs = np.linspace(0, N, 4501); _b = np.array([bump(c) for c in _cs]); _area = np.trapezoid(_b, _cs)
_g = np.concatenate([[0], np.cumsum((1 + _b[1:] * BAR / _area) * np.diff(_cs))]) / BAR
def g(c): return float(np.interp(c % N, _cs, _g))           # gait cycles since frame 0; g(225) = 6
CYCLES = 6
# ---- the foot (image coords, px). YG: the ankle on the belt in walk_01.
XF, XB, YG = 565.0, 315.0, 1307.0; D = XF - XB; BELT_PER_CYCLE = D / 0.6   # 416.7 px: the belt moves as the planted foot
BALL = np.array([91., 59.]); HEEL = np.array([-39., 59.])
TOE = 18.0; TOFF = 0.40
def rot(v, deg): a = np.radians(deg); return np.array([v[0] * np.cos(a) + v[1] * np.sin(a), -v[0] * np.sin(a) + v[1] * np.cos(a)])  # +deg = toes up
def lift(c): return 58 + 40 * bump(c % N)
def foot(p, lift):
    """ankle position and foot angle for phase p"""
    if p < 0.06:                                            # heel strike: toes come down about the heel
        q = p / 0.06; phi = TOE * (1 - ss(q)); x = XF - D * p / 0.6
        heel = np.array([x, YG]) + HEEL; return heel - rot(HEEL, phi), phi
    if p < 0.6:
        x = XF - D * p / 0.6
        if p < TOFF: return np.array([x, YG]), 0.0
        q = (p - TOFF) / (0.6 - TOFF); phi = -34 * ss(q)   # the heel rises, the foot rolls over the ball
        ball = np.array([x, YG]) + BALL; return ball - rot(BALL, phi), phi
    s = (p - 0.6) / 0.4
    phi = -34 * (1 - ss(s / 0.45)) + TOE * ss((s - 0.55) / 0.4)
    x0 = XB + BALL[0] - rot(BALL, -34)[0]; y0 = YG + BALL[1] - rot(BALL, -34)[1]
    x1 = XF + HEEL[0] - rot(HEEL, TOE)[0]; y1 = YG + HEEL[1] - rot(HEEL, TOE)[1]
    e = (1 - np.cos(np.pi * s)) / 2
    return np.array([x0 + (x1 - x0) * e, y0 + (y1 - y0) * e - lift * np.sin(np.pi * s) ** 1.3]), phi
def phases(c): gc = g(c); return gc % 1.0, (gc + 0.5) % 1.0  # near, far
def belt(c): return BELT_PER_CYCLE * g(c)                  # px the top run has moved
# ---- arms: half a palm-width either side (~22 px at the hand, 2.9 deg at the shoulder); the hand lags a frame
ARM_A = 2.9
def arm_angle(c): return -ARM_A * (1 + 0.5 * bump(c % N)) * np.cos(2 * np.pi * g(c))
# ---- crank: the pin orbits its axle once a stride; near and far pins half a turn apart
CAX = np.array([466., 850.]); CR = 20.0; CA0 = np.radians(302.0)
def crank_pin(p): a = CA0 + 2 * np.pi * p; return CAX + CR * np.array([np.cos(a), np.sin(a)])
# ---- the brain: thrown by the footfalls (harder in the jog), lands with a squash. Three loops, the third kept.
def _sim():
    G = 0.9; fr = np.arange(0, 3 * N, 0.25); h = 0.0; v = 0.0; out = []; sq = 0.0; prev = None
    for c in fr:
        gc = g(c % N) + CYCLES * (c // N); ph = [gc % 1.0, (gc + 0.5) % 1.0]
        if prev is not None:
            for k in (0, 1):
                if ph[k] < prev[k] and h <= 0.01:           # a heel strike while the brain sits
                    v = max(v, 2.6 + 7.6 * bump(c % N) ** 1.5)
        prev = ph
        v -= G * 0.25; h += v * 0.25
        if h < 0: sq = min(0.16, max(sq, -v * 0.018)); h = 0.0; v = 0.0
        sq *= 0.86 ** 0.25
        out.append((h, sq))
    return fr, np.array(out)
_fr, _hb = _sim(); _n = len(_fr) // 3
def brain_state(c):
    """(lift px, squash) at frame c"""
    i = (c % N) / 0.25 + 2 * _n; i0 = int(i); t = i - i0
    a = _hb[i0]; b = _hb[min(i0 + 1, len(_hb) - 1)]; return a * (1 - t) + b * t


def check():
    fails = []
    if abs(g(N - 1e-9) - CYCLES) > 1e-6: fails.append("g(225) = %.6f, not %d cycles" % (g(N - 1e-9), CYCLES))
    fails += ["belt: " + m for m in circular_seam(lambda c: belt(c) % BELT_PER_CYCLE, N, BELT_PER_CYCLE, 1e-6)]
    fails += ["crank: " + m for m in circular_seam(lambda c: phases(c)[0], N, 1.0, 1e-6)]
    for k, name in ((0, "near"), (1, "far")):
        fails += ["%s ankle x: %s" % (name, m) for m in scalar_seam(lambda c: foot(phases(c)[k], lift(c))[0][0], N)]
        fails += ["%s ankle y: %s" % (name, m) for m in scalar_seam(lambda c: foot(phases(c)[k], lift(c))[0][1], N)]
    fails += ["arm: " + m for m in scalar_seam(arm_angle, N)]
    fails += ["brain lift: " + m for m in scalar_seam(lambda c: brain_state(c)[0], N)]
    if np.abs(_hb[_n:2 * _n] - _hb[2 * _n:]).max() > 1e-3: fails.append("the brain has not settled into a loop by the third pass")
    # a planted heel must ride the belt: no slip from the heel strike until the heel lifts
    worst = 0.0
    for c in np.arange(0, N, 0.5):
        p = phases(c)[0]
        if 0.06 <= p < TOFF:
            A, phi = foot(p, lift(c)); heel_x = (A + rot(HEEL, phi))[0]
            mark = XF + HEEL[0] - BELT_PER_CYCLE * (g(c) - np.floor(g(c)))
            worst = max(worst, abs(heel_x - mark))
    if worst > 0.5: fails.append("the planted heel slips %.2f px against the belt" % worst)
    hs = [phases(c)[0] for c in (0.0,)]
    pins = crank_pin(0.0), crank_pin(0.5)
    if np.hypot(*(pins[0] + pins[1] - 2 * CAX)) > 1e-6: fails.append("the pins are not opposite at opposite heel strikes")
    return fails


if __name__ == "__main__":
    bad = check()
    for line in bad: print("FAIL", line)
    h = max(brain_state(c)[0] for c in np.arange(0, N, 0.25))
    print("AUTOPILOT clock: %d frames, %d gait cycles, belt %.1f px a loop, brain up to %.1f px" % (N, CYCLES, BELT_PER_CYCLE * CYCLES, h))
    sys.exit(1 if bad else 0)
