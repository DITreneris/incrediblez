"""DID YOU HEAR? v4 — one clock, N=225 (5 bars of 3/4 at 120 BPM, 15 frames a beat). Frame 0 = the whisper.
Contact first (audit v3): every pose is placed by its contact point on the ring — soles running and climbing, the seat
sliding — in hoop coordinates, then the hoop's swing about the piercing carries her with it.
Placement: ring=(angle, r) puts the pose's sole on the ring; rot is added to the pose's drawn tilt."""
import numpy as np
from pathlib import Path
N = 225
C, A = (533.3, 1111.6), (518.3, 564.9)          # ring ellipse (fitted to the generator's marks)
PIV = (742.0, 560.0)                            # the hoop hangs from the clasp: swing pivot
EAR = (-70, 0)
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def lerp(a, b, u): return a + (b - a) * u
RUN = ["r1", "r2", "r3", "r4", "r5", "r6", "r7", "r8"]      # sheet A: contact, load, push, flight x2 legs
FLY = {"r4": 14, "r8": 14, "r3": 4, "r7": 4}                 # lift of the lowest foot off the metal

def ring(a, r):
    t = np.radians(a); return (C[0] + A[0] * r * np.cos(t), C[1] + A[1] * r * np.sin(t))

_P = {}
def local(k):
    if k not in _P:
        D = np.load(Path(__file__).resolve().parents[1] / "data/cut.npz")
        nm = f"fig{k}" if isinstance(k, str) else f"fig{k:02d}"; al = D[nm][..., 3]; ys, xs = np.where(al > 128)
        i = ys.argmin(); _P[k] = ((xs[i], ys[i]), (xs[ys > ys.max() - 12].mean(), ys.max()), D[nm.replace("fig", "off")])
    return _P[k]
def world(k, which="sole"):
    (hx, hy), (sx, sy), off = local(k)
    return (off[0] + (hx if which == "hand" else sx), off[1] + (hy if which == "hand" else sy))
def drawn_angle(k):
    x, y = world(k); return np.degrees(np.arctan2((y - C[1]) / A[1], (x - C[0]) / A[0]))

# ---- the hoop: spin (only while she drives it) and swing (impulses, periodic over the loop)
def spin(c): return 360 * sm(((c % N) - 84) / 26.0)
# the hoop hangs from the piercing: one pendulum, period 15 frames (a real earring this size swings ~0.5 s = one beat at 120 BPM)
# + deg = clockwise on screen (the bottom goes left). A push down left of the piercing (x < 742) turns it the other way.
W_SW = 2 * np.pi / 15; TAU_SW = 18.0
IMP = [(24, -0.8),    # hop take-off
       (30, -2.2),    # lands on her heel, the skid
       (40, -3.0),    # the grab: her whole weight yanks the band
       (49, 1.4),     # lets go: the hoop springs back
       (54, -2.4),    # thump at the bottom
       (114, 1.6),    # pushes off the wall for the leap (right of the piercing)
       (196, -2.4),   # lands on top again
       (213, -0.5)]   # the whisper hop
def _lean(c):                                    # running in the wheel, left of the piercing: the hoop leans her way
    c = c % N; return -2.2 * sm((c - 82) / 6) * (1 - sm((c - 108) / 6))
def _swing_raw(c):
    s = 0.0
    for t0, amp in IMP:
        d = (c - t0) % N
        s += amp * np.exp(-d / TAU_SW) * np.sin(W_SW * d)
    if 84 <= c % N < 110: s += 0.4 * np.sin(((c % N) - 84) / 8 * 2 * np.pi)            # her strides rock it
    return s + _lean(c)
_SWMAX = max(abs(_swing_raw(c)) for c in np.arange(0, N, 0.25))
def swing(c): return _swing_raw(c) * 4.0 / _SWMAX                  # peak exactly 4 deg

LIP = tuple(ring(-72, 0.995))                    # where her hand catches the inner edge of the band
def base(): return dict(key=None, place=None, ringpt=None, dx=0.0, dy=0.0, squash=1.0, pivot="sole", rot=0.0,
                        onhoop=True, flush=0.0, twitch=0.0, sweat=None, flip=False, sx=1.0, skid=None)

def state(c):
    c = c % N; s = base()
    s["spin"] = spin(c); s["swing"] = swing(c)
    d = (c - 214) % N; s["flush"] = 0.65 * sm(d / 24) * (1 - sm((d - 52) / 50))
    s["twitch"] = 0.0                              # a human ear does not move on its own: blush only
    T0 = world("w1"); T0 = (T0[0] + EAR[0] + 2, T0[1] + EAR[1])          # where her soles stand at the ear
    def at_ear(k, dx=0.0, dy=0.0): s["key"] = k; s["place"] = (T0[0] + dx, T0[1] + dy)
    if 196 <= c < 206:                             # lands on the ring top left of the strand, staggers right to the ear
        g = c - 196; L = (T0[0] - 22, T0[1] + 1)
        if g < 3: s["key"] = "b4"; s["flip"] = True; s["place"] = (L[0], L[1]); s["squash"] = 1 - 0.13 * sm(g / 2)
        else:
            u = (g - 3) / 7; s["key"] = "b6"
            s["place"] = (lerp(L[0], T0[0], sm(u)), lerp(L[1], T0[1], u) - 8 * abs(np.sin(u * 2 * np.pi)))   # two tired steps
            s["squash"] = 0.92 + 0.08 * u
    elif 206 <= c < 212:                           # winded: bent double, heaving
        g = c - 206; at_ear("e1", (1 if g % 2 else -1)); s["squash"] = 1 - 0.07 * (1 - np.cos(g / 3 * np.pi)) / 2
        s["sweat"] = g
    elif 212 <= c < 214: at_ear("e2", 0, -3 * (c - 212))                       # head snaps up: she remembered
    elif c >= 214 or c < 9:                        # whispering, the mouth working (two mouth shapes on threes)
        u = (c - 214) % N; at_ear("e3" if (u // 3) % 2 == 0 else "e4", 0, -6 * np.exp(-u / 3))
    elif c < 15: at_ear("e5")                      # eyes slide to us: is anyone listening?
    elif c < 20: at_ear("e3" if ((c - 15) // 3) % 2 == 0 else "e4")
    elif c < 22: at_ear("e7")                      # "!"
    elif c < 24: at_ear("e7"); s["squash"] = 0.88  # crouch: she winds up
    elif c < 29:                                   # a hop of pure joy at her own news
        u = (c - 24) / 5; at_ear("e7", 6 * u, -64 * np.sin(np.pi * u)); s["squash"] = 1 + 0.1 * np.sin(np.pi * u)
    elif c < 31:                                   # lands on her heel
        u = (c - 29) / 2; at_ear("e7", 6 + 8 * u, 0); s["squash"] = 1 - 0.1 * (1 - u)
    elif c < 37:                                   # the heel skids: one foot shoots up and forward, she goes over backwards (a banana-peel slip)
        u = (c - 31) / 6; s["key"] = "b1"
        s["place"] = (T0[0] + 14 + 40 * u ** 1.3, T0[1] + 4 - 18 * np.sin(np.pi * u)); s["rot"] = -6 - 70 * u ** 1.6
        s["skid"] = (T0[0] + 6, T0[1], 14 + 40 * u ** 1.3)
    elif c < 43:                                   # her hand catches the top of the band; she swings down around it, in front of the metal
        d = c - 37; s["key"] = "c5"; s["pivot"] = "fist"; s["hang"] = True; s["place"] = LIP
        s["rot"] = 105 * (1 - sm(d / 5)) if d < 5 else -14
        s["squash"] = 1 + 0.1 * np.exp(-max(0, d - 4) / 1.5)          # the arm yanked straight
    elif c < 49:                                   # hangs straight down by one arm, swaying under her fist; the grip going
        d = c - 43; s["key"] = "c1"; s["pivot"] = "fist"; s["hang"] = True; s["place"] = (LIP[0], LIP[1] + (3 * (d - 4) if d > 4 else 0))
        s["rot"] = 14 * np.exp(-d / 3) * np.cos(1.0 * d); s["squash"] = 1 + 0.06 * np.exp(-d / 2)
    elif c < 54:                                   # lets go: drops, already moving, flailing
        u = (c - 48) / 6; a1 = ring(73, 0.935); p0 = (a1[0], LIP[1] + 470)            # straight down
        s["key"] = "b1"; s["onhoop"] = False
        s["place"] = (lerp(p0[0], a1[0], u), p0[1] + (a1[1] - p0[1]) * (0.35 * u + 0.65 * u * u)); s["rot"] = lerp(8, 18, u)
    elif c < 66:                                   # sits where she landed, slides a little down to the bottom
        g = c - 54; u = sm(g / 12); a = lerp(73, 74, u)
        s["key"] = "b2" if g < 6 else "b3"; s["flip"] = True; s["ringpt"] = (a, 0.935); s["rot"] = a - 90
        s["squash"] = 1 - 0.14 * np.exp(-g / 1.5)                   # thump
    elif c < 84:                                   # lands: touch, deep crouch, rises out of breath
        g = c - 66; k = "b4" if g < 3 else ("b5" if g < 11 else "b6"); a = 74 - 4 * sm(g / 18)
        s["key"] = k; s["flip"] = True; s["ringpt"] = (a, 0.935); s["rot"] = (a - 90) * 0.6
        s["squash"] = 1 - 0.08 * np.exp(-((g - 4) / 2.0) ** 2)
    elif c < 96:                                   # one stride in the wheel (8 poses on 1.5s), the sole rides the metal back
        g = c - 84; k = RUN[int((g * 8) // 12)]; tp = 84 + ((g * 8) // 12) * 1.5
        a = 70 + (spin(c) - spin(tp)) * 0.55
        s["key"] = k; s["ringpt"] = (a, 0.93 - FLY.get(k, 0) / 560); s["rot"] = (a - 90) * 0.5 + 4
    elif c < 110:                                  # outruns the wheel: up the inside wall, leaning into it
        g = c - 96; k = RUN[int((g // 2) % 8)]; u = sm(g / 14); a = lerp(70, 46, u)
        s["key"] = k; s["ringpt"] = (a, 0.93 - FLY.get(k, 0) / 560); s["rot"] = (a - 90) * 0.7 + 4
    elif c < 114:                                  # crouches on the wall, eyes on the hanging strand
        s["key"] = "l1"; s["flip"] = True; s["ringpt"] = (46, 0.93); s["rot"] = (38 - 90) * 0.3
        s["squash"] = 1 - 0.1 * sm((c - 110) / 3)
    elif c < 124:                                  # leaps across the hoop for the strand
        u = (c - 114) / 10; p0 = ring(46, 0.93); p0 = (p0[0] - 60, p0[1] - 150); g = grip(124)
        s["key"] = "l2"; s["flip"] = True; s["pivot"] = "fist"; s["onhoop"] = False
        s["place"] = (lerp(p0[0], g[0], u), lerp(p0[1], g[1], u) - 120 * np.sin(u * np.pi)); s["rot"] = lerp(-10, 0, u)
    elif c < 134:                                  # catches it: the fist stops, the body swings on past it and back
        d = c - 124; s["key"] = "l3"; s["flip"] = True; s["pivot"] = "fist"; s["onhoop"] = False
        s["place"] = grip(c); s["rot"] = strand_tilt(c) + 34 * np.exp(-d / 4) * np.cos(d * 0.6)
        s["squash"] = 1.1 - 0.1 * sm(d / 4)          # arms take the jolt
    elif c < 138:                                  # settles under her fist, legs coming up to the strand
        s["key"] = "l3"; s["flip"] = True; s["pivot"] = "fist"; s["onhoop"] = False
        s["place"] = grip(c); s["rot"] = strand_tilt(c)
    elif c < 196:                                  # hand over hand; the slip; swings toward the ring
        s["onhoop"] = False; s["pivot"] = "fist"; s["place"] = grip(c); s["rot"] = strand_tilt(c); s["flip"] = True
        if 158 <= c < 165:                         # slip: drops, stops hard, legs kick
            d = c - 158; s["key"] = "c5"
            if d < 3: s["squash"] = 1.06                              # falling: stretched
            else:                                                     # the arm takes her whole weight, she swings under her fist
                s["squash"] = 1 + 0.14 * np.exp(-(d - 3) / 1.2); s["rot"] += 16 * np.exp(-(d - 3) / 2.5) * np.cos(1.3 * (d - 3))
        elif c >= 188: s["key"] = "c6"; s["rot"] += -62 * sm((c - 190) / 6)
        else:
            k, ph = pull_pose(c); s["key"] = k
            s["squash"] = lerp(1.07, 0.95, sm(ph))           # fist locked, the body pulls up to it
    else:
        pass
    if 33 <= c < 43:                               # crossing the band: she passes in FRONT of it (closer, her shadow on the metal)
        w = np.sin(np.pi * (c - 33) / 10); s["cross"] = w
        s["sx"] = s.get("sx", 1.0) * (1 + 0.05 * w); s["squash"] = s["squash"] * (1 + 0.05 * w)
    return s

# ---- the hair strand: a pendulum. Top locked in the hair behind the ear; while she hangs on it, the part above her
# fists is taut (a straight line to her grip), the part below hangs from her fists. Her weight swings it.
STRAND_TOP = (545.0, 60.0); STRAND_LEN = 1290.0; GRAB = 980.0; ON = (124, 196)
PULLS = [("c1", 4), ("c2", 6), ("c3", 4), ("c4", 6)]          # the knees-up clamping poses get the longer holds
def pull_pose(c):
    t0 = 138 if c < 158 else 165; d = c - t0; acc = 0
    for k, n in PULLS * 2:
        if d < acc + n: return k, (d - acc) / max(n - 1, 1)
        acc += n
    return "c4", 1.0
def theta(c):
    """swing angle of the strand (deg, + = bottom to the right), periodic over the loop"""
    c = c % N; th = 0.0
    def kick(t0, amp, per, tau):
        d = (c - t0) % N
        return amp * np.exp(-d / tau) * np.sin(2 * np.pi * d / per) * (1 - np.exp(-d / 1.2))
    th += kick(124, -12.0, 34, 20)          # she hits it moving left
    for t0 in (142, 148, 172, 178): th += kick(t0, 1.6, 20, 6)    # pulls wobble it
    th += kick(161, -9.0, 16, 8)            # the slip's hard stop whips it
    if 188 <= c < 196: th += -14 * np.sin((c - 188) / 8 * np.pi / 2) - (-14.0 * np.exp(-((c - 196) % N) / 32) * np.cos(2 * np.pi * ((c - 196) % N) / 40))
    d = (c - 196) % N
    th += -14.0 * np.exp(-d / 32) * np.cos(2 * np.pi * d / 40)       # released: swings back from where the pump left it
    return th
def climb_y(c):
    """height of her top fist on the strand: each pose takes a hold ~50 px higher; the slip drops 40 px"""
    c = c % N
    if c < 138: return GRAB
    if c >= 188: return 300.0
    if 158 <= c < 165:
        d = c - 158; y0 = GRAB - 3 * 85
        return y0 + 90 * (min(d, 3) / 3) ** 2
    if c < 158: return GRAB - [i for i, (t, _) in enumerate(_starts(138)) if c >= t][-1] * 85
    y0 = GRAB - 3 * 85 + 90
    return y0 - (1 + [i for i, (t, _) in enumerate(_starts(165)) if c >= t][-1]) * 117
def _starts(t0):
    out, acc = [], t0
    for k, n in PULLS: out.append((acc, k)); acc += n
    return out
def grip(c):
    L = climb_y(c) - STRAND_TOP[1]; t = np.radians(theta(c))
    return (STRAND_TOP[0] + L * np.sin(t), STRAND_TOP[1] + L * np.cos(t))
TUG = (142, 148, 161, 172, 178)                       # her pulls: each one sets the taut hair humming
def _perp(t): return np.array([np.cos(t), -np.sin(t)])
def strand_pts(c):
    """a lock of hair hanging from a fixed root. Free: each point follows the root's swing a little later
    (the tip lags), with one gentle S. In her fists: straight and taut to the grip, a small hum after each pull,
    the tail below lagging. Released: it swings back, and buzzes like a plucked string for a moment."""
    c = c % N; on = ON[0] <= c < ON[1]
    if on:
        L = climb_y(c) - STRAND_TOP[1]; t = np.radians(theta(c))
        ls = np.arange(0, L, 6); u = ls / max(L, 1)
        hum = sum(1.6 * np.exp(-((c - k) % N) / 3) * np.sin(2 * np.pi * ((c - k) % N) / 3) for k in TUG if (c - k) % N < 12)
        pts = [np.array(STRAND_TOP) + l * np.array([np.sin(t), np.cos(t)]) + hum * np.sin(np.pi * uu) * _perp(t) for l, uu in zip(ls, u)]
        gx, gy = STRAND_TOP[0] + L * np.sin(t), STRAND_TOP[1] + L * np.cos(t)
        for l in np.arange(0, STRAND_LEN - L, 6):                       # the tail under her fists, lagging behind
            lag = np.radians(theta(c - 3 - l / 60)) * 0.5
            pts.append(np.array([gx + l * np.sin(lag) + 0.002 * l * l * np.sin(t - lag), gy + l * np.cos(lag)]))
        return np.array(pts)
    ls = np.arange(0, STRAND_LEN, 6); u = ls / STRAND_LEN
    d = (c - ON[1]) % N
    pluck = 7.0 * np.exp(-d / 4) * np.sin(2 * np.pi * d / 4) if d < 24 else 0.0   # the plucked-string buzz after she lets go
    pts = []; p = np.array(STRAND_TOP, float); step = ls[1] - ls[0]
    for l, uu in zip(ls, u):
        t = np.radians(theta(c - 9 * uu ** 1.3))                         # the tip is 9 frames behind the root
        p = p + step * np.array([np.sin(t), np.cos(t)])
        off = 26 * np.sin(2 * np.pi * uu) * (0.3 + 0.7 * uu) + pluck * np.sin(np.pi * uu)
        pts.append(p + off * _perp(t))
    return np.array(pts)
def strand_tilt(c): return -theta(c)

def breath(c): return 1.5 * np.sin(2 * np.pi * 2 * (c % N) / N)
