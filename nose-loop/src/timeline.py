#!/usr/bin/env python3
"""One clock for picture and sound: frame -> crank turns -> everything else.

The machine is a crank-rocker. A brass disc on the rotor in the amber drum carries a pin; a rod
from the pin pulls the right-hand leaf of the brass brain fan about the fan's pivot. One turn of the
rotor is one breath: the fan folds and opens once and the lungs empty and fill with it.

The loop opens on a held breath, so the joke comes first:

    0-17     held at the top: fan open, lungs swollen, hairs trembling
    17-20    everything freezes
    20-23    the sneeze: the fan snaps shut and the lungs empty in three frames, the machine
             jolts, mist and hairs blow out
    23-40    recoil: the rotor bounces back twice, so fan and lungs rebound
    40-63    breath in, back to open
    63-130   a calm breath
    130-175  breath out
    175-207  the caught breath: three hitches in
    207-225  held, into frame 0

    python3 src/timeline.py [-v]
"""
import numpy as np
from scipy.interpolate import PchipInterpolator

FPS, N = 30, 225
W0 = 1.0 / 75                                       # turns per frame in an ordinary breath

# geometry (master pixels, nose_01)
PIVOT = np.array([538.0, 548.0])                    # the fan's pivot
ATT_R, ATT_A0 = 288.3, -12.0                        # rod's knob on the fan's right rib: radius, angle when open
HUB = np.array([758.0, 845.0])                      # rotor hub
PSI_OPEN, PSI_FOLD = -12.0, -49.0                   # rib angle open (nose_01) and folded (nose_09)


def att(psi):
    t = np.radians(psi)
    return PIVOT + ATT_R * np.array([np.cos(t), np.sin(t)])


_d_open = float(np.hypot(*(att(PSI_OPEN) - HUB)))
_d_fold = float(np.hypot(*(att(PSI_FOLD) - HUB)))
L_ROD = (_d_open + _d_fold) / 2                     # the rocker's two dead points are rod and crank in line
R_CRANK = (_d_fold - _d_open) / 2
_u = (HUB - att(PSI_OPEN)) / _d_open
A0 = float(np.degrees(np.arctan2(_u[1], _u[0])))     # crank angle (screen, clockwise) with the fan open

# the clock: (frame, turns). Three turns a loop.
SNAP0, SNAP1 = 20.0, 23.0
KEYS = [(0, -0.025), (17, -0.004), (SNAP0, 0.0), (SNAP1, 0.5), (26, 0.63), (29, 0.55), (32, 0.6), (36, 0.575),
        (63, 1.0), (130, 2.0), (175, 2.5), (180, 2.64), (186, 2.66), (192, 2.79), (199, 2.81), (207, 2.95), (N, 2.975)]
_x = np.array([k[0] for k in KEYS], float)
_y = np.array([k[1] for k in KEYS], float)
# pad with a lap either side so the speed at the join is the same coming and going
_xp = np.concatenate([_x[:-1] - N, _x, _x[1:] + N])
_yp = np.concatenate([_y[:-1] - 3, _y, _y[1:] + 3])
_clock = PchipInterpolator(_xp, _yp)


def turns(c):
    k, r = divmod(float(c), N)
    return 3.0 * k + float(_clock(r))


def crank_deg(c):
    return A0 + 360.0 * turns(c)


def pin(c):
    t = np.radians(crank_deg(c))
    return HUB + R_CRANK * np.array([np.cos(t), np.sin(t)])


_psi = np.linspace(PSI_FOLD - 4, PSI_OPEN + 4, 4000)
_A = np.array([att(p) for p in _psi])


def psi(c):
    """Rib angle that keeps the rod at its length: the rocker of the four-bar."""
    q = pin(c)
    d = np.hypot(_A[:, 0] - q[0], _A[:, 1] - q[1]) - L_ROD
    i = int(np.argmin(np.abs(d)))
    j = min(max(i, 1), len(d) - 2)
    a, b = (j - 1, j) if d[j - 1] * d[j] <= 0 else (j, j + 1)
    if d[a] == d[b]:
        return float(_psi[i])
    return float(_psi[a] + (_psi[b] - _psi[a]) * (-d[a]) / (d[b] - d[a]))


def spread(c):
    """1 = open as drawn, PSI_FOLD gives nose_09's folded fan."""
    return (psi(c) + 90.0) / (PSI_OPEN + 90.0)


def fill(c):
    """Lungs: 1 full (fan open), 0 empty (fan folded)."""
    return float(np.clip((psi(c) - PSI_FOLD) / (PSI_OPEN - PSI_FOLD), 0, 1))


def _lung_sim():
    """The leather lags the fan and overshoots: a damped spring chasing fill(), run twice round the
    loop so the second lap is periodic."""
    SUB = 8
    w0, z = 2 * np.pi * 3.4 / FPS, 0.30                  # 3.4 Hz, light damping
    x, v = 1.0, 0.0
    out = np.zeros(N * SUB)
    for lap in range(2):
        for i in range(N * SUB):
            c = i / SUB
            a = -w0 * w0 * (x - fill(c)) - 2 * z * w0 * v
            v += a / SUB; x += v / SUB
            if lap == 1:
                out[i] = x
    return out, SUB


def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


_LS = None


def lung(c):
    """0..1 (a little past either end when it overshoots): how full the bellows are."""
    global _LS
    if _LS is None:
        _LS = _lung_sim()
    arr, sub = _LS
    i = (float(c) % N) * sub
    return float(np.interp(i, np.arange(len(arr)), arr, period=len(arr)))


def held(c):
    """0..1: the held breath at the top (lungs swell a little past full, hairs tremble)."""
    t = (float(c) - 200.0) % N                                          # 0 at frame 200, 45 at frame 20
    return float(sstep(7, 14, t) * (1 - sstep(SNAP0 + 25, SNAP0 + 26.5, t)))


def frozen(c):
    """1 for the frames everything stops, just before the sneeze."""
    c = float(c) % N
    return float(sstep(15.5, 17, c) * (1 - sstep(SNAP0 - 0.5, SNAP0, c)))


def blast(c):
    """Frames since the sneeze, or None."""
    t = (float(c) - SNAP0) % N
    return t if t < 45 else None


def flare(c):
    """v2: the nose's own sneeze. 0..1 while the breath is held (the "ah..."), held through the freeze;
    on the snap it pinches back past rest and settles. Negative = pinched."""
    t = (float(c) - 200.0) % N                                          # 0 at frame 200, 45 at the snap
    if t < 45:
        return float(sstep(10, 40, t))
    bt = t - 45
    if bt > 20:
        return 0.0
    return float((1 - sstep(0, 2.5, bt)) - 0.35 * sstep(0, 2.0, bt) * np.exp(-bt / 3.0))


def jolt(c):
    """The machine's recoil from the sneeze, px (it blows left, so the machine kicks right)."""
    t = blast(c)
    if t is None or t < 0.5:
        return 0.0
    return float(8.0 * np.exp(-(t - 0.5) / 2.2) * np.cos((t - 0.5) * 1.15))


def airflow(c, h=0.5):
    """Positive breathing out (lungs emptying), negative breathing in."""
    return (fill(c - h) - fill(c + h)) / (2 * h)


def check():
    fails = []
    spun = turns(N) - turns(0)
    if abs(spun - 3.0) > 1e-4:
        fails.append("the rotor closes %.4f turns, not 3" % spun)
    leave0 = turns(1) - turns(0)
    leaveN = turns(N + 1) - turns(N)
    if abs(leave0 - leaveN) > 1e-4:
        fails.append("rotor speed does not repeat (%.5f, %.5f)" % (leave0, leaveN))
    for name, fn in (("psi", psi), ("fill", fill), ("lung", lung)):
        if abs(float(fn(0) - fn(N))) > 1e-3:
            fails.append("%s at frame 0 and frame %d differ" % (name, N))
    return fails


if __name__ == "__main__":
    import sys
    bad = check()
    print("rod %.1f px, crank %.1f px, crank at %.1f deg with the fan open" % (L_ROD, R_CRANK, A0))
    for c in (0, 224.999):
        print("frame %7.3f  turns %.4f  psi %.2f  spread %.3f  fill %.3f" % (c, turns(c) % 3, psi(c), spread(c), fill(c)))
    sp = np.diff([turns(c) for c in np.arange(-2, 3, 1.0)])
    print("speed at the join (turns/frame):", np.round(sp, 4), " ordinary:", round(W0, 4))
    if "-v" in sys.argv:
        for c in range(N):
            print("%3d  turns %.3f  psi %6.2f  spread %.3f  fill %.3f  air %+.3f  held %.2f" % (c, turns(c), psi(c), spread(c), fill(c), airflow(c), held(c)))
    for line in bad:
        print("FAIL", line)
    sys.exit(1 if bad else 0)
