"""One clock. 225 frames = 7.5 s = five bars of 3/4 at 120 BPM (a beat = 0.5 s).
u is the machine's own time (s), u = 0 the instant the crank snaps over; the loop opens mid-drag.

The chain: crank snaps -> beam tips, brain rises -> rod slides up through the bearing -> fork lifts
-> bellows open and swell, ember brightens, the cheek draws in -> eyes half close (reward) -> the
brain squeezes: a ball of smoke out of the cavity -> it squeezes again with the cough: a second ball
-> eyes snap open on us, lid a frame later, hold -> fast exhale: bellows squeeze past rest, breath
jets from the lips -> withdrawal, the crank winds itself back -> snaps: he never decided."""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam

N, FPS, T = 225, 30, 7.5
U0 = 0.55
INHALE = (0.0, 1.5)
CLOSE = (1.15, 1.45)
PULSES = ((1.75, 5), (2.20, 6))     # brain squeezes (u, smoke seed); the second is the cough
COUGH = 2.20
GAZE = 2.32
LID = GAZE + 1 / 30
HOLD_END = 2.64
EXHALE = (2.90, 3.70)   # fast: bellows 1 -> SQUEEZE in 0.8 s
SETTLE = 5.2
SQUEEZE = -0.35
COCK = (5.7, 7.36)
SNAP = 0.09


def sm(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def u_of(c): return (c / FPS + U0) % T


def crank_angle(u):
    if COCK[0] <= u < COCK[1]:
        return 150 * sm((u - COCK[0]) / (COCK[1] - COCK[0])) ** 1.3
    if u >= COCK[1]:
        k = min((u - COCK[1]) / SNAP, 1.0)
        return 150 + 210 * k ** 2
    return -14 * np.exp(-u * 10) * np.sin(2 * np.pi * 4 * u)


def pulse_at(t):
    """One squeeze: in fast (0.07 s), out with a small overshoot."""
    if t < 0 or t > 0.6: return 0.0
    if t < 0.07: return float(np.sin(np.pi / 2 * t / 0.07))
    tt = t - 0.07
    return float(np.exp(-tt * 9) * np.cos(2 * np.pi * 3.2 * tt))


def state(c):
    u = u_of(c)
    up = sm((u - INHALE[0]) / (INHALE[1] - INHALE[0]))
    down = sm((u - EXHALE[0]) / (EXHALE[1] - EXHALE[0]))
    back = sm((u - EXHALE[1]) / (SETTLE - EXHALE[1]))
    lift = up * (1 - down) + SQUEEZE * down * (1 - back)
    dt = u - COUGH
    jolt = np.exp(-dt * 9) * (dt > 0)
    cough = jolt * np.sin(2 * np.pi * 11 * max(dt, 0))
    lift = lift - 0.10 * jolt
    if 5.7 <= u < 7.30:                                                 # withdrawal: three shallow breaths, quicker each time
        ph = 3 * ((u - 5.7) / 1.60) ** 1.45
        lift += (8 / 68) * 0.5 * (1 - np.cos(2 * np.pi * ph))
    snapkick = np.exp(-u * 12) * 10.0 if u < 0.6 else 0.0              # the snap jerks the brain up
    pulse = sum(pulse_at(u - p) for p, _ in PULSES)
    puffs = [(u - p - 0.03, sd) for p, sd in PULSES if 0 < u - p - 0.03 < 1.8]
    ember = min(1.0, up * (1 - sm((u - 2.4) / 2.6)) + 0.8 * np.exp(-u * 9) * (u < 0.6))   # flares the instant it snaps
    cheek = up * (1 - sm((u - 1.45) / 0.45))
    close = sm((u - CLOSE[0]) / (CLOSE[1] - CLOSE[0])) * (1 - sm((u - GAZE + 0.03) / 0.06))
    glance = sm((u - GAZE) / 0.08) * (1 - sm((u - HOLD_END) / 0.12))
    lid = sm((u - LID) / 0.08) * (1 - sm((u - HOLD_END) / 0.10))
    crave = sm((u - 5.7) / 1.0) if u >= 5.7 else (1 - sm(u / 0.25)) * (u < 0.25)
    flash = (np.exp(-((u - 7.42) / 0.035) ** 2) if u > 7.2 else np.exp(-((u + 0.08) / 0.035) ** 2))
    tvf, tsg = None, 0.0
    if 1.0 <= u < 6.6:
        tvf = 96 + (u - 1.0) * 19
        tsg = sm((u - 1.0) / 0.6) * (1 - sm((u - 5.6) / 1.0))
    return dict(u=u, lift=lift, beam=10.0 * lift + 3.2 * cough + snapkick + 1.5 * pulse, bdy=1.6 * cough,
                crank=crank_angle(u), pulse=pulse, crave=crave, flash=flash, puffs=puffs, cheek=cheek, ember=ember, close=close,
                glance=glance, lid=lid, tvf=tvf, tsg=tsg, ue=u - EXHALE[0])


_NUM = ("lift", "beam", "bdy", "crank", "pulse", "crave", "flash", "cheek", "ember",
        "close", "glance", "lid", "tsg", "ue")


def _pack(c):
    s = state(c)
    return tuple(float(s[k]) for k in _NUM)


def check():
    """The snap sits inside the loop. The file seam is mid-drag, and it is scored as a step."""
    fails = []
    if abs(N / FPS - T) > 1e-9:
        fails.append("frame count and duration disagree")
    for name in _NUM:
        for msg in scalar_seam(lambda c, name=name: state(c)[name], N, tol=1e-6):
            fails.append("%s: %s" % (name, msg))
    return fails


if __name__ == "__main__":
    import sys
    bad = check()
    for line in bad:
        print("FAIL", line)
    s = state(0)
    print("u %.3f  crank %.2f  lift %.3f" % (s["u"], s["crank"], s["lift"]))
    sys.exit(1 if bad else 0)
