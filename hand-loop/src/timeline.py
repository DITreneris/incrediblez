"""SNOOZE clock v2: 225 frames, 15 a beat (120 BPM, 3/4). Frame -> pose.
0-12 rest | 12-15 the index cocks back | 15/30/45 three pulls (anticipation, phalanx overlap), dings on contact
60-80 snooze: lever, thread, thumb lands | 80-186 the fight: four tugs every two beats, each harder
186-200 the fourth wins: thumb slips sideways -> index springs back -> clapper swings free ('tink')
-> lever drops, tassel swings -> brain exhales | 200-225 settle into frame 0."""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import rows_seam
N, BEAT = 225, 15
PULLS = (9, 24, 39)                          # first ding at 0.4 s
LEVER0, THUMB0 = 63, 65                     # half a bar of dread after the third ding, then a fast slam
TUGS = ((90, 0.40), (105, 0.30), (120, 0.55), (135, 0.40), (150, 0.70), (160, 0.55), (170, 0.85), (186, 1.00))
SLIP = 189                                   # thumb lets go (3 frames after the last tug peaks)
I_FULL, T_FULL, LEVER_FULL = np.array([8., 32., 36.]), np.array([40., -24.]), 40.0
RIM_R, RIM_L = -33.0, 26.0
LAPS = 5

def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def eout(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 3
def ein(x): x = np.clip(x, 0, 1); return x ** 3
def bump(u, up, hold, down):
    if u < 0: return 0.0
    if u < up: return eout(u / up)
    if u < up + hold: return 1.0
    return 1 - ease((u - up - hold) / down)

def tug(f):
    f = f % N; s = 0.0
    for t, a in TUGS: s += a * bump(f - t, 3, 3, 5)
    return s

def tremble(f):                               # the index never quite rests while pinned
    f = f % N
    if not (80 <= f < SLIP): return 0.0
    env = ease((f - 80) / 10) * (1 - ease((f - SLIP + 4) / 4))
    return env * (1.1 * np.sin(2 * np.pi * f / 5.0) + 0.7 * np.sin(2 * np.pi * f / 3.3 + 1.3))

def pull_target(f):
    f = f % N; x = 0.0
    for k, p in enumerate(PULLS):
        x -= 0.14 * bump(f - (p - 3), 2, 0, 2) * (f < p + 1)        # cock back
        if k < 2: x += bump(f - p, 4, 2, 6)
        else:     x += eout((f - p) / 3) * (f >= p) * (1 - ease((f - SLIP - 2) / 3))
    return x - 0.80 * tug(f)                    # the index fights to straighten out from under the thumb

def thumb_target(f):
    f = f % N
    if f < THUMB0: return 0.0
    if f < SLIP: return ein((f - THUMB0) / 3.0) - 0.70 * tug(f - 1)
    return 0.3 * (1 - eout((f - SLIP) / 3.0))

def lever_target(f):
    f = f % N
    if f < LEVER0: return 0.0
    if f < SLIP + 4: return eout((f - LEVER0) / 3.0) + 0.30 * tug(f - 2)
    return 1 - ease((f - SLIP - 4) / 6.0)

def spring(target, hz, z, delay=0, laps=LAPS):
    w = 2 * np.pi * hz / 30.0; x = v = 0.0; out = np.zeros(N * laps)
    for i in range(N * laps):
        v += w * w * (target(i - delay) - x) - 2 * z * w * v; x += v; out[i] = x
    return out[N * (laps - 1):]

# index: three phalanges, each its own spring, the outer ones later and looser (overlap, follow-through)
P0 = spring(pull_target, 5.0, 0.62, 0)
P1 = spring(pull_target, 4.4, 0.45, 1)
P2 = spring(pull_target, 3.8, 0.30, 2)
THUMB = spring(thumb_target, 6.0, 0.36)
LEVER = spring(lever_target, 5.5, 0.45)

def clapper(laps=LAPS):
    """pendulum on the clapper rod; the taut cord stops it hanging further left, the rims stop it.
    Returns angle per frame and the frames that ring (frame, side, speed)."""
    w = 2 * np.pi * 2.3 / 30; z = 0.10; th = v = 0.0; ang = np.zeros(N * laps); hits = []; freed = False
    for i in range(N * laps):
        k = P0[i % N]
        lim = 40.0 - 74.0 * k
        v += -w * w * th - 2 * z * w * v
        th += v
        if th > lim: th = lim; v = min(v, 0.0) - 0.15 * (th - lim)
        fm = i % N
        if fm < SLIP: freed = False
        elif not freed and lim > RIM_L + 10:             # the index springs back, the cord whips slack and flicks the clapper across: 'tink'
            v = 14.0; freed = True
        if th < RIM_R:
            if ang[i - 1] > RIM_R + 0.3: hits.append((i, 'R', max(abs(v), 2.0)))
            th = RIM_R; v = -0.45 * v
        if th > RIM_L:
            if ang[i - 1] < RIM_L - 0.3: hits.append((i, 'L', abs(v)))
            th = RIM_L; v = -0.45 * v
        ang[i] = th
    return ang[N * (laps - 1):], [(i - N * (laps - 1), s, sp) for i, s, sp in hits if i >= N * (laps - 1)]

CLAP, _RAW = clapper()
STRIKES = []                                   # (frame, kind, amp): three dings that grow, muffled rattles while snoozed, one tink
for i, side, sp in _RAW:
    if any(0 < (i - j) % N < 8 for j, _, _ in STRIKES): continue
    if side == 'L': STRIKES.append((i, 'tink', 0.5))
    elif i < LEVER0: STRIKES.append((i, 'ding', (0.6, 0.8, 1.0)[min(2, sum(k == 'ding' for _, k, _ in STRIKES))]))
    elif i < SLIP: STRIKES.append((i, 'rattle', 0.3))
DINGS = [(i, k, a) for i, k, a in STRIKES if k != 'rattle']

def since(events, f):
    best = None
    for e in events:
        u = (f - e) % N
        if best is None or u < best: best = u
    return best

def flinch(f):
    s = 0.0
    for i, kind, amp in STRIKES:
        u = (f - i) % N
        if u < 12 and kind == 'ding': s += 0.042 * amp * np.exp(-u / 3.0)
        if u < 10 and kind == 'tink': s += 0.012 * np.exp(-u / 2.5)
    for t, a in TUGS:
        u = (f - t - 2) % N
        if u < 10: s += 0.012 * a * np.exp(-u / 2.5)
    f = f % N
    if 44 <= f < LEVER0 + 2:                             # dread: the brain trembles before it hits snooze
        s += 0.007 * ease((f - 44) / 8) * (1 + np.sin(2 * np.pi * f / 2.3)) / 2
    return s

def sleep(f):                                            # 0 awake .. 1 slumped
    f = f % N
    return ease((f - THUMB0 - 2) / 12) * (1 - ease((f - SLIP - 1) / 3))

def exhale(f):
    u = (f - SLIP - 5) % N
    return 0.016 * np.sin(np.pi * min(u, 14) / 14) if u < 14 else 0.0

def breath(f):
    f = f % N
    return 0.024 * np.sin(np.pi * 2 * (f - 80) / (SLIP - 80)) ** 2 if 80 <= f < SLIP else 0.0

DLEV = np.gradient(LEVER)
def tassel_drive(f):
    return 40.0 * DLEV[f % N] + 120.0 * flinch(f)
TASSEL = spring(tassel_drive, 1.1, 0.10)

def shiver(f):
    """bell shake (px) and rim flash (0..1): flash only on real strikes, a muffled tremor on rattles and tugs."""
    dx = fl = 0.0
    for i, kind, amp in STRIKES:
        u = (f - i) % N
        if u < 5: dx += amp * 1.6 * np.exp(-u / 1.6) * np.cos(np.pi * u)
        if u < 2 and kind != 'rattle': fl = max(fl, amp * (1 - u / 2))
    for t, a in TUGS:
        u = (f - t - 2) % N
        if u < 4: dx += 0.7 * a * np.exp(-u / 1.5) * np.cos(np.pi * u)
    return dx, fl

SLAM = int(np.argmax(THUMB > 0.9))                        # the thumb lands
def jolt(f):
    """the whole cabinet kicks on each ding (harder each time) and when the thumb slams down."""
    x = y = 0.0
    for i, kind, amp in STRIKES:
        u = (f - i) % N
        if u < 4 and kind == 'ding': y += 3.2 * amp * np.exp(-u / 1.2) * np.cos(np.pi * u)
    u = (f - SLAM) % N
    if u < 5: y += 3.5 * np.exp(-u / 1.3) * np.cos(np.pi * u); x -= 1.5 * np.exp(-u / 1.3) * np.cos(np.pi * u)
    return x, y

def light(f):
    """dim (dark wood only, in the rig) while snoozed, lifting on each tug; a warm flash on each ding."""
    dim = max(0.0, 0.22 * sleep(f) - 0.07 * tug(f))
    fl = 0.0
    for i, kind, amp in STRIKES:
        u = (f - i) % N
        if u < 3 and kind == 'ding': fl = max(fl, 0.09 * amp * (1 - u / 3))
    return dim, fl

def thread_vib(f):
    """the taut red thread hums like a string on every tug, louder until the thumb slips."""
    f = f % N; a = 0.0
    for t, amp in TUGS:
        u = f - t
        if 0 <= u < 12: a += 7.0 * amp * np.exp(-u / 4.0)
    a += 5.0 * ease((f - 172) / 14) * (f < SLIP)
    u = f - SLAM
    if 0 <= u < 10: a += 6.0 * np.exp(-u / 3.0)
    return a * np.sin(2 * np.pi * f / 2.6)

def pose(f):
    f = int(f) % N
    tr = tremble(f)
    i = (I_FULL[0] * P0[f], I_FULL[1] * P1[f] + 0.6 * tr, I_FULL[2] * P2[f] + 1.0 * tr)
    t = T_FULL * float(THUMB[f])
    if f >= SLIP: t = t + np.array([0.0, -10.0]) * bump(f - SLIP, 2, 0, 5)     # slips off sideways
    lev = LEVER_FULL * float(LEVER[f]); dx, fl = shiver(f)
    return dict(i=tuple(float(x) for x in i), t=tuple(float(x) for x in t), clap=float(CLAP[f]),
                a_taut=float(np.clip(P0[f] * 1.4, 0, 1)), lever=lev, red_taut=float(np.clip(LEVER[f], 0, 1)),
                turn=-70.0 * float(P0[f]), brain=(1.0 + flinch(f) + exhale(f) + 0.022 * sleep(f), 1.0 + flinch(f) + exhale(f) + breath(f)),
                jolt=jolt(f), light=light(f), fingers=1.3 * float(P1[(f - 3) % N]), red_vib=float(thread_vib(f)),
                tassel=float(TASSEL[f]), bell_dx=dx, flash=fl)

def _flat(value):
    out = []

    def walk(v):
        if isinstance(v, dict):
            for key in sorted(v):
                walk(v[key])
        elif isinstance(v, (tuple, list)):
            for item in v:
                walk(item)
        else:
            out.append(float(v))

    walk(value)
    return out


def check():
    fails = []
    if N % BEAT:
        fails.append("%d frames is not a whole number of %d-frame beats" % (N, BEAT))
    again, _ = clapper(LAPS + 2)
    err = float(np.abs(again - CLAP).max())
    if err > 1e-3:
        fails.append("the clapper is not periodic (max %.4f deg)" % err)
    rows = [_flat(pose(c)) for c in range(N)]
    names = ["pose[%d]" % i for i in range(len(rows[0]))]
    fails.extend(rows_seam(rows, names, tol=1e-3))
    return fails


if __name__ == '__main__':
    import sys
    bad = check()
    print('strikes', STRIKES, 'slam', SLAM)
    a2, _ = clapper(LAPS + 2); print('clapper periodic', round(float(np.abs(a2 - CLAP).max()), 3))
    for name, arr in (('P0', P0), ('P2', P2), ('THUMB', THUMB), ('LEVER', LEVER), ('CLAP', CLAP), ('TASSEL', TASSEL)):
        st = np.abs(np.diff(np.r_[arr, arr[0]]))
        print(name, 'join', round(abs(arr[0] - arr[-1]), 3), 'max step', round(float(st.max()), 3), 'at', int(st.argmax()))
    for line in bad:
        print('FAIL', line)
    sys.exit(1 if bad else 0)
