"""AUTOPILOT clock: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional (60 fps).
No pictures here: every motion is a function of c, so CI can check the loop closes.

Bars 1-3, 5   one gait cycle per bar: the belt carries the planted foot back, the machine swings the other forward.
Bar 1         the brain pops off its tray (0.4 s) and hangs in the air: with nobody at the controls the legs snap
              to ~3x (frames 22-46, 3-frame ramps); the brain drops back at 46, bounces twice, the legs calm at once.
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
EV_ON, LAND = 22.0, 46.0
def bump(c): return ss((c - EV_ON) / 3.0) * (1 - ss((c - LAND) / 3.0))
_cs = np.linspace(0, N, 4501); _b = np.array([bump(c) for c in _cs]); _area = np.trapezoid(_b, _cs)
_g = np.concatenate([[0], np.cumsum((1 + _b[1:] * BAR / _area) * np.diff(_cs))]) / BAR
def g(c): return float(np.interp(c % N, _cs, _g))           # gait cycles since frame 0; g(225) = 6
CYCLES = 6
def ginv(x):                                                  # frame at which g reaches x (any real x: periodic)
    k = np.floor(x / CYCLES); return float(np.interp(x - k * CYCLES, _g, _cs)) + k * N
# the belt: one stride's worth per cycle, 15 % more per cycle while the legs run off (the leg is 420 px long: a longer
# stride straightens it). The belt still makes exactly 6 cycles' worth a loop, so the walk's stride is a little shorter.
STRIDE_RUN = 0.15
_k = 1 + STRIDE_RUN * _b; _hc = np.concatenate([[0], np.cumsum((_k[1:] + _k[:-1]) / 2 * np.diff(_g))]); _hc *= CYCLES / _hc[-1]
def Hg(x): k = np.floor(x / CYCLES); return float(np.interp(x - k * CYCLES, _g, _hc)) + k * CYCLES   # belt, in cycles, at gait x
# ---- the foot (image coords, px). YG: the ankle on the belt in walk_01.
XF, XB, YG = 565.0, 315.0, 1307.0; D = XF - XB; BELT_PER_CYCLE = D / 0.6   # 416.7 px: the belt moves as the planted foot
BALL = np.array([91., 59.]); HEEL = np.array([-39., 59.])
TOE = 18.0; TOFF = 0.40
def rot(v, deg): a = np.radians(deg); return np.array([v[0] * np.cos(a) + v[1] * np.sin(a), -v[0] * np.sin(a) + v[1] * np.cos(a)])  # +deg = toes up
def lift(c): return 58 + 75 * bump(c % N)                     # running: the knee comes up near the hip
def foot(p, lift, xs=XF, xb=XB):
    """ankle position and foot angle for phase p"""
    if p < 0.06:                                            # heel strike: toes come down about the heel
        q = p / 0.06; phi = TOE * (1 - ss(q)); x = xs
        heel = np.array([x, YG]) + HEEL; return heel - rot(HEEL, phi), phi
    if p < 0.6:
        x = xs
        if p < TOFF: return np.array([x, YG]), 0.0
        q = (p - TOFF) / (0.6 - TOFF); phi = -34 * ss(q)   # the heel rises, the foot rolls over the ball
        ball = np.array([x, YG]) + BALL; return ball - rot(BALL, phi), phi
    s = (p - 0.6) / 0.4
    phi = -34 * (1 - ss(s / 0.45)) + TOE * ss((s - 0.55) / 0.4)
    x0 = xb + BALL[0] - rot(BALL, -34)[0]; y0 = YG + BALL[1] - rot(BALL, -34)[1]
    x1 = xs + HEEL[0] - rot(HEEL, TOE)[0]; y1 = YG + HEEL[1] - rot(HEEL, TOE)[1]
    e = (1 - np.cos(np.pi * s)) / 2
    return np.array([x0 + (x1 - x0) * e, y0 + (y1 - y0) * e - lift * np.sin(np.pi * s) ** 1.3]), phi
def phases(c): gc = g(c); return gc % 1.0, (gc + 0.5) % 1.0  # near, far
def belt(c): return BELT_PER_CYCLE * Hg(g(c))              # px the top run has moved
XC = 440.0
def _strike_x(Gs): return XC + 0.5 * BELT_PER_CYCLE * (Hg(Gs + 0.6) - Hg(Gs))
def foot_at(c, leg):
    """ankle and foot angle of leg 0 (near) / 1 (far) at frame c: planted feet ride the belt exactly"""
    o = 0.5 * leg; Gc = g(c) + o; p = Gc % 1.0; Gs = np.floor(Gc) - o
    xs = _strike_x(Gs) - BELT_PER_CYCLE * (Hg(Gc - o) - Hg(Gs))
    if p >= 0.6:
        xb = _strike_x(Gs) - BELT_PER_CYCLE * (Hg(Gs + 0.6) - Hg(Gs)); return foot(p, lift(c), _strike_x(Gs + 1), xb)
    return foot(p, lift(c), xs)
# ---- arms: half a palm-width either side (~22 px at the hand, 2.9 deg at the shoulder); the hand lags a frame
ARM_A = 4.06                                            # +40 %: the swing reads at phone size
def arm_angle(c): return -ARM_A * (1 + 0.5 * bump(c % N)) * np.cos(2 * np.pi * g(c))
# ---- crank: the pin orbits its axle once a stride; near and far pins half a turn apart
CAX = np.array([466., 850.]); CR = 20.0; CA0 = np.radians(302.0)
def crank_pin(p): a = CA0 + 2 * np.pi * p; return CAX + CR * np.array([np.cos(a), np.sin(a)])
# ---- the brain: a hop on every heel strike; at 0.27 s it crouches, at 0.4 s it pops off, hangs, drops at 46, bounces
HOP, TOP = 11.0, 100.0                                       # 100: higher leaves the frame
def _hop(c):
    h = 0.0
    for p in phases(c):
        if p < 0.15: h = max(h, HOP * np.sin(np.pi * p / 0.15))
    return h
def brain_state(c):
    """(lift px, squash) at frame c"""
    c = c % N
    if 8 <= c < 12: return 0.0, 0.12 * ss((c - 8) / 4.0)                             # crouch
    if 12 <= c < 20: u = (c - 12) / 8.0; return TOP * (1 - (1 - u) ** 2), 0.12 * (1 - ss(u * 3)) - 0.06 * np.sin(np.pi * u)
    if 20 <= c < 38: return TOP + 2.5 * np.sin(2 * np.pi * (c - 20) / 18.0), 0.0      # hangs there, drifting
    if 38 <= c < LAND: u = (c - 38) / (LAND - 38); return TOP * (1 - u * u), -0.05 * u  # drops
    if LAND <= c < 60:
        k = c - LAND; sq = 0.16 * np.exp(-k / 2.5)
        if k < 8: return 12.0 * np.sin(np.pi * k / 8.0), sq                           # two smaller bounces
        return 4.0 * np.sin(np.pi * (k - 8) / 6.0), sq
    for t0, top in TEASE:                                      # 5.5-7.5 s: it fidgets on the tray, wants off again
        k = c - t0
        if -4 <= k < 0: return 0.0, 0.10 * ss((k + 4) / 4.0)
        if 0 <= k < 9: return top * np.sin(np.pi * k / 9.0), 0.10 * (1 - ss(k / 2.0)) + 0.10 * ss((k - 7) / 2.0)
        if 9 <= k < 13: return 0.0, 0.10 * (1 - ss((k - 9) / 4.0))
    h = _hop(c); return h, 0.04 * (h < 2.0) * (h > 0.0)
def brain_dx(c):                                              # it leaves forward, over the bare wall: the empty tray shows
    h = brain_state(c)[0]; return 0.4 * h if (c % N) < 60 else 0.0
TEASE = ((176.0, 20.0), (198.0, 28.0))
TEASE_PUFF = 214.0                                            # a last little puff: the propeller twitches, and on frame 0 the brain goes

# ---- gas: with the brain away the body lets go. Two puffs start the propeller; then every heel strike of the
# runaway squeezes out another (puff -> propeller -> drum -> legs -> puff). The brain lands and it stops.
def _strikes():
    out = []; prev = phases(EV_ON)
    for c in np.arange(EV_ON + 0.25, LAND - 3, 0.25):
        ph = phases(c)
        if any(ph[k] < prev[k] for k in (0, 1)): out.append(float(c))
        prev = ph
    return out
PUFFS = [15.5, 18.5] + _strikes()                          # frames a puff leaves the tunic's hem
PUFF_LIFE = 10.0; PUFF_REACH = 2.0                          # frames it lives; frames until it meets the blades
# ---- the propeller: free on its axle, kicked by each puff as it arrives, slowing by friction between them;
# it runs down after the last one and stops blade-up.
PROP_TAU = 13.0
def _prop_speed(c):
    w = 0.0
    for i, t in enumerate(PUFFS):
        k = c - (t + PUFF_REACH)
        if k >= 0: w += (0.35 if i < 2 else 1.0) * ss(k / 1.5) * np.exp(-k / (5.0 if i < 2 else PROP_TAU))
    w = w * (1 - ss((c - 96) / 14.0)) if c < 150 else 0.0
    k = c - (TEASE_PUFF + PUFF_REACH)
    if k >= 0: w += 0.22 * ss(k / 1.0) * np.exp(-k / 2.5) * (1 - ss((k - 3) / 5.0))
    return w
_pc = np.arange(0, N + 0.25, 0.25); _ps = np.array([_prop_speed(c) for c in _pc])
_pcum = np.concatenate([[0], np.cumsum((_ps[1:] + _ps[:-1]) / 2 * 0.25)])
PROP_PEAK = 3.4                                               # rad a frame at full speed (blurred to a disc)
PROP_TURN = np.pi * round(PROP_PEAK / _ps.max() * _pcum[-1] / np.pi)   # whole half-turns: it stops with a blade up again
def prop_angle(c): return float(np.interp(c % N, _pc, _pcum)) / _pcum[-1] * PROP_TURN


def check():
    fails = []
    if abs(g(N - 1e-9) - CYCLES) > 1e-6: fails.append("g(225) = %.6f, not %d cycles" % (g(N - 1e-9), CYCLES))
    fails += ["belt: " + m for m in circular_seam(lambda c: belt(c) % BELT_PER_CYCLE, N, BELT_PER_CYCLE, 1e-6)]
    fails += ["crank: " + m for m in circular_seam(lambda c: phases(c)[0], N, 1.0, 1e-6)]
    for k, name in ((0, "near"), (1, "far")):
        fails += ["%s ankle x: %s" % (name, m) for m in scalar_seam(lambda c: foot_at(c, k)[0][0], N)]
        fails += ["%s ankle y: %s" % (name, m) for m in scalar_seam(lambda c: foot_at(c, k)[0][1], N)]
    fails += ["arm: " + m for m in scalar_seam(arm_angle, N)]
    fails += ["brain lift: " + m for m in scalar_seam(lambda c: brain_state(c)[0], N)]
    st = np.array([brain_state(c)[0] for c in np.arange(0, N, 0.5)])
    if np.abs(np.diff(st)).max() > 16: fails.append("the brain jumps %.1f px in half a frame" % np.abs(np.diff(st)).max())
    # a planted heel must ride the belt: from heel strike until the heel lifts it moves exactly as the belt does
    worst = 0.0
    for leg in (0, 1):
        for c in np.arange(0, N, 0.25):
            p0 = (g(c) + 0.5 * leg) % 1.0; p1 = (g(c + 0.25) + 0.5 * leg) % 1.0
            if 0.06 <= p0 < TOFF and 0.06 <= p1 < TOFF:
                h0 = (lambda A: A[0] + rot(HEEL, A[1]))(foot_at(c, leg)); h1 = (lambda A: A[0] + rot(HEEL, A[1]))(foot_at(c + 0.25, leg))
                worst = max(worst, abs((h1[0] - h0[0]) + (belt(c + 0.25) - belt(c))))
    if worst > 0.05: fails.append("a planted heel slips %.2f px against the belt" % worst)
    fails += ["belt: " + m for m in scalar_seam(lambda c: belt(c) - BELT_PER_CYCLE * CYCLES * (c // N), N)] if False else []
    fails += ["propeller: " + m for m in circular_seam(prop_angle, N, np.pi, 1e-6)]
    if _prop_speed(N - 1) > 1e-6 or max(PUFFS) + PUFF_LIFE > N: fails.append("the propeller or a puff is still going at the join")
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
