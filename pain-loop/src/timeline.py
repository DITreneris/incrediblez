#!/usr/bin/env python3
"""One clock for picture and sound: frame -> wheel position -> everything else.

The wheel makes three turns in 225 frames (7.5 s at 30 fps). Twice the machine runs as built:
the crank pin reaches its far point, the rope goes taut, the knife comes down on the finger, the
finger pulls the thread, the thread cocks the striker, and when the knife lets go the striker flies
back into the bell: the brain flinches and lets one drop fall. The finger is ivory; it is the brain
that hurts. The third time the wheel drags through the same stroke in slow motion and the brain
does not wait for it: it flinches while the blade is still on its way, the bell rings with nothing
striking it, the drop falls, and only then the finger ducks and the blade comes down on nothing.

Everything is computed from the frame number, by a small simulation run twice round the loop so
frame 225 is frame 0 in position and in speed.

    python3 src/timeline.py        # print the events
"""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam

FPS, N, TURNS = 30, 225, 3
# (superseded by _phase_knots)  SLOW_AT, SLOW_W, SLOW_D = 161.0, 24.0, 0.93
HIT3 = 173.0                                       # frame at which the third stroke is at its deepest

WIN = 60.0                                         # rope taut within this many degrees of the far point
K_REST, K_FULL = 8.5, -5.16                        # knife angle, degrees: raised, and at the bottom of the stroke
K_TOUCH = -2.6                                     # knife angle at which the edge meets the resting finger
F_PER_K = 722.0 / 178.0                            # finger degrees per knife degree once they touch (lever arms)
DUCK = False                                       # v02: the finger no longer ducks on the third stroke (no cold viewer saw it)
F_DODGE, F_FLICK = (14.5 if DUCK else 0.0), 0.0                       # finger: the duck and the twitch, degrees
S_PER_F = 3.0                                      # striker cock (degrees back) per finger degree
S_HIT = 9.2                                        # striker angle at which the ball meets the bell


def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _phase_knots():
    """The third stroke, set by hand: (frame, degrees of wheel short of the far point). The rope goes
    taut at -WIN; the wheel then turns at about a fifth of its speed (slow, but plainly still
    turning: three cold viewers took a near-stop for a hung video), so the blade hangs for most of a second, lands,
    and is let go at the usual speed. Everywhere else the wheel runs evenly."""
    return [(T_TAUT3, -WIN), (T_TAUT3 + 6.0, -47.0), (T_TAUT3 + 13.3, -37.1), (T_TAUT3 + 20.7, -27.2), (T_TAUT3 + 28.0, -17.3),
            (HIT3, 0.0), (HIT3 + 11.0, WIN)]


T_TAUT3 = 142.0
from scipy.interpolate import PchipInterpolator as _Pchip
_kn = _phase_knots()
_c0, _c1 = _kn[0][0], _kn[-1][0]
_u0k, _u1k = TURNS + _kn[0][1] / 360.0, TURNS + _kn[-1][1] / 360.0
_v = (_u0k + TURNS - _u1k) / (_c0 + N - _c1)                                  # even speed for the rest of the loop
_xs = [_c0 - 10, _c0 - 5] + [k[0] for k in _kn] + [_c1 + 5, _c1 + 10]
_ys = [_u0k - 10 * _v, _u0k - 5 * _v] + [TURNS + k[1] / 360.0 for k in _kn] + [_u1k + 5 * _v, _u1k + 10 * _v]
_p = _Pchip(_xs, _ys)
_fine = np.arange(0, N + 1e-9, 0.02)
_u = np.where(_fine < _c0 - 10, _u1k + (_fine + N - _c1) * _v - TURNS, np.where(_fine > _c1 + 10, _u1k + (_fine - _c1) * _v, _p(_fine)))
U0 = float(_u[0])
_cum = _u - U0


def turns(c):
    """Wheel position in turns; a whole number means the pin is at its far point."""
    c = float(c)
    k, r = divmod(c, N)
    return U0 + TURNS * k + float(np.interp(r, _fine, _cum))


def crossings():
    """Frames at which the pin passes the far point."""
    return [float(np.interp(k - U0, _cum, _fine)) for k in range(1, TURNS + 1)]


def pull(c):
    """0..1: how far the taut rope has drawn the knife down."""
    ph = (turns(c) % 1.0) * 360.0
    ph = min(ph, 360.0 - ph)
    if ph >= WIN:
        return 0.0
    w = np.radians(WIN)
    return float((np.cos(np.radians(ph)) - np.cos(w)) / (1 - np.cos(w)))


def _lets_go():
    """Frames at which the rope goes slack again after each stroke."""
    out = []
    for x in crossings():
        t = x
        while pull(t) > 0:
            t += 0.05
        out.append(t)
    return out


def since_slack(c):
    """Frames since the rope last went slack (large while it is taut)."""
    c = float(c) % N
    if pull(c) > 0:
        return 1e9
    return min((c - t) % N for t in LETS_GO)


QUIVER = 1.1                                       # degrees: the blade shivers when the rope lets it go


def knife(c):
    p = pull(c)
    k = K_REST + (K_FULL - K_REST) * p ** 2.2      # it hangs back, then drops: weight
    t = since_slack(c)
    if t < 22:
        k += QUIVER * np.exp(-t / 4.5) * np.sin(2 * np.pi * t / 5.5) * (1 - sstep(12, 22, t))
    return float(k)


LETS_GO = []        # filled just below, once pull() exists


def _push(c):
    """Finger angle the knife forces at frame c (0 when they are apart)."""
    return max(0.0, (K_TOUCH - knife(c)) * F_PER_K)


LETS_GO[:] = _lets_go()


def _simulate():
    X = crossings()
    # the third stroke: when the rope first goes taut the finger answers on its own
    t_a = X[2]
    while pull(t_a) > 0.02:
        t_a -= 0.25
    t_b = X[2]
    while pull(t_b) > 0.25:
        t_b += 0.25
    T_FLICK = T_TAUT3 + 6.0

    def target(c):
        c = c % N
        flick = F_FLICK * sstep(T_FLICK, T_FLICK + 3, c) * (1 - sstep(T_FLICK + 3.5, T_FLICK + 5.0, c))
        duck = F_DODGE * sstep(T_FLICK + 4.5, T_FLICK + 8, c) * (1 - sstep(t_b + 5, t_b + 33, c))
        return float(flick + duck)

    SUB = 20
    w0, zeta = 2 * np.pi * 5.5 / FPS, 0.30             # the finger's own spring, per frame
    f, v = 0.0, 0.0
    F = np.zeros(2 * N * SUB)
    for i in range(2 * N * SUB):
        c = i / SUB
        a = -w0 * w0 * (f - target(c)) - 2 * zeta * w0 * v
        v += a / SUB
        f += v / SUB
        lo = _push(c)
        if lo > 0 and f < lo:
            f, v = lo, max(v, 0.0)
        F[i] = f
    F = F[N * SUB:]                                    # the second lap is the periodic one
    # releases: the finger comes up fast through one degree -> the striker flies
    rel = []
    for i in range(1, len(F)):
        if F[i - 1] >= 1.0 > F[i] and (F[i - 1] - F[i]) * SUB > 1.2:
            rel.append(i / SUB)
    return F, SUB, rel, dict(taut3=t_a, clear3=t_b, flick=T_FLICK)


_F, _SUB, RELEASES, MARKS = _simulate()
PHANTOM = MARKS["flick"]                               # third stroke: the brain flinches on its own
STRUCK = sorted((r + 1.6) % N for r in RELEASES)        # the ball reaches the bell
# what the brain answers: the first two bells, and on the third stroke its own, ahead of the blade.
# When the blade then lands and the striker does ring the bell, the brain has already had it.
DINGS = sorted(STRUCK[:2] + [PHANTOM])
BELLS = sorted(set(STRUCK) | {PHANTOM})


def finger(c):
    i = (float(c) % N) * _SUB
    return float(np.interp(i, np.arange(len(_F)), _F, period=len(_F)))


def striker(c):
    """Degrees: negative = cocked back by the thread, +S_HIT = on the bell."""
    c = float(c) % N
    s = -S_PER_F * min(max(finger(c), 0.0), 6.0)
    for r in RELEASES:
        t = (c - r) % N
        if t < 26:
            if t < 1.6: fly = S_HIT * (t / 1.6)
            elif t < 2.6: fly = S_HIT                                  # v03: it rests on the bell for one frame, whatever the sub-frame timing
            else: fly = S_HIT * np.exp(-(t - 2.6) / 2.2) * np.cos(2 * np.pi * (t - 2.6) / 9.0)
            s += fly * (1 - sstep(16, 26, t))
    return float(s)


def bell(c):
    """Degrees, positive = mouth swung to the right. Rings from each ding and is still again before the next."""
    c = float(c) % N
    b = 0.0
    for d in BELLS:
        t = (c - d) % N
        if t < 58:
            b += 9.0 * np.exp(-t / 17.0) * np.sin(2 * np.pi * t / 15.0) * (1 - sstep(44, 58, t))
    return float(b)


# v03: every strike shows on the bell: it shivers in place and its rim flashes. The dings grow; the
# phantom (third stroke) rings as hard as the second with nothing touching it; the striker's real hit
# after it, which the brain no longer answers, is smaller.
STRIKES = [(STRUCK[0], 0.70), (STRUCK[1], 0.85), (PHANTOM, 0.85), (STRUCK[2], 0.45)]


def bell_fx(c):
    """(extra degrees of shiver, rim flash 0..1)"""
    c = float(c) % N; j = fl = 0.0
    for d, a in STRIKES:
        u = (c - d) % N
        if u < 6: j += a * 2.6 * (1 - np.exp(-u / 0.7)) * np.exp(-u / 1.8) * np.cos(np.pi * u)   # zero at contact: the bell does not dodge the ball
        if u < 2: fl = max(fl, a * (1 - u / 2))
    return j, fl


def thread_bow(c):
    """Sideways px at the middle of the red thread: a slight sag at rest, dead straight while the finger
    is pressed, a whip when it lets go."""
    c = float(c) % N
    k = min(max(finger(c), 0.0) / 1.5, 1.0)
    b = 6.0 * (1 - k)
    for r in RELEASES:
        u = (c - r) % N
        if u < 22: b += 11.0 * np.exp(-u / 5.0) * np.sin(2 * np.pi * u / 6.0)
    return b


HOLD = 24.0                                            # frames the flinch lasts (0.8 s)


def brain(c):
    """0..1: the flinch. Two frames in, held, eased out over 0.8 s, on every bell the brain answers.
    Before the third it builds while the blade is still coming down."""
    c = float(c) % N
    e = max(sstep(0, 2.0, (c - d) % N) * (1 - sstep(9.0, HOLD, (c - d) % N)) for d in DINGS)
    dread = 0.30 * sstep(MARKS["taut3"], PHANTOM, c) * (1.0 if c < PHANTOM else 0.0)
    return float(max(e, dread))


DROP_LIFE = 56.0                                       # frames from the ding until the last of the wet mark has dried


def drop(c):
    """Frames since the ding that let the current drop go, or None when there is none."""
    c = float(c) % N
    for d in DINGS:
        t = (c - d) % N
        if t < DROP_LIFE:
            return t
    return None


def check():
    fails = []
    spun = turns(N) - turns(0)
    if abs(spun - TURNS) > 1e-3:
        fails.append("the wheel closes %.4f turns, not %d" % (spun, TURNS))
    leave0 = turns(1) - turns(0)
    leaveN = turns(N + 1) - turns(N)
    if abs(leave0 - leaveN) > 1e-3:
        fails.append("wheel speed does not repeat (%.5f, %.5f)" % (leave0, leaveN))
    for name, fn in (("knife", knife), ("finger", finger), ("striker", striker), ("bell", bell), ("brain", brain)):
        for msg in scalar_seam(fn, N, tol=1e-3):
            fails.append("%s: %s" % (name, msg))
    return fails


if __name__ == "__main__":
    import sys
    bad = check()
    X = crossings()
    print("start %.3f turns; far point at frames %s" % (U0, ", ".join("%.1f" % x for x in X)))
    print("third stroke: rope taut %.1f, twitch %.1f, clear %.1f" % (MARKS["taut3"], MARKS["flick"], MARKS["clear3"]))
    print("phantom ding (no striker) at %.1f" % PHANTOM)
    print("releases %s -> bell at %s" % (["%.1f" % r for r in RELEASES], ["%.1f (%.2f s)" % (d, d / FPS) for d in DINGS]))
    for c in (0, 224.999):
        print("frame %7.3f: turns %.4f knife %.3f finger %.3f striker %.3f bell %.3f" % (c, turns(c) % 1, knife(c), finger(c), striker(c), bell(c)))
    import sys
    if "-v" in sys.argv:
        for c in range(N):
            print("%3d  u %.3f  pull %.2f  knife %5.2f  finger %5.2f  striker %6.2f  bell %5.2f  brain %.2f  %s" % (c, turns(c) % 1, pull(c), knife(c), finger(c), striker(c), bell(c), brain(c), drop(c)))
    for line in bad:
        print("FAIL", line)
    sys.exit(1 if bad else 0)
