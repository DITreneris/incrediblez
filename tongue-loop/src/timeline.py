"""SLIP OF THE TONGUE clock: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional.

A loop where nothing is undone: the baton goes round. The tongue conducts faster and deeper until its last stroke
clips the lip (214); the baton flies out through the lips, tumbles and hangs in front of the face; the tongue falls
limp out of the mouth; the band stops and glares. The operator by the brain pulls his lever (45), the bellows gasp
(48-60), the breath draws the baton back through the lips, the tongue catches it (60) and conducts again.

Bar 1 (0-44)    the baton in the air (out since 214), the tongue limp, the band glaring, the bellows barely moving.
Bar 2 (45-89)   the lever (44-52), the gasp (48-60), the baton drawn back in (48-60), caught on 60; first strokes.
Bar 3 (90-134)  conducting on the beat (lows on 75..135), the band playing.
Bar 4 (135-179) twice as fast (lows every 7.5), deeper.
Bar 5 (180-224) three to the beat (lows every 5 to 210), deeper still; the last stroke goes all the way: the lip, 214.

Positions are master pixels (1080x1920, frame 1). Angles are degrees above the horizontal, the tip to the right.
CI runs this without the source frames.
"""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam
from tools.phone_travel import report as feed_report

N = 225; BAR = 45; BEAT = 15
HIT = 214.0                   # the last stroke reaches the lip: 11 frames before the seam, so frame 0 has the baton out
PULL = 45.0                   # the operator's lever
GASP0, CATCH = 48.0, 60.0     # the bellows' gasp; the tongue has the baton again on 60
GLARE0, GLARE1 = 218.0, 66.0  # the band: frozen for 4 frames after the hit, glaring 218-66, playing from 66
T_SUCK = (GASP0 - HIT) % N; T_END = (CATCH - HIT) % N        # flight time when the gasp starts; when it is caught

# measured on the 16 frames (src/measure_baton in the README): the baton turns about the tongue's grip
PIVOT = (685.0, 890.0); VISIBLE = 191.0; STUB = 65.0          # the grip; length above it; length through the curl
TOP = 61.3; DEEP = 29.8                                        # frame 1; frame 7 (the tip at the lip, 851,805)
POSE_ANGLE = {1: 61.3, 16: 61.1, 15: 58.9, 4: 57.8, 14: 54.9, 13: 49.6, 5: 46.5, 12: 43.9, 11: 38.3, 6: 34.7,
              10: 33.7, 9: 30.6, 7: 29.8}
LIP_GAP = (905.0, 800.0)      # between the lips, where the baton leaves and comes back
HOVER = (1004.0, 945.0)       # where it hangs, upright, in front of the chin

# the lows of the strokes (the ictus) and how deep each goes
LOWS = ([(t, 43.9) for t in (75, 90, 105, 120)] + [(135 + 7.5 * k, 38.3) for k in range(6)]
        + [(180 + 5.0 * k, 34.7) for k in range(7)] + [(HIT, DEEP)])     # v5: every level one pose deeper


def wrap(c): return float(c) % N


def ss(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def held(c):
    """1 while the tongue holds the baton (60 .. 214), else 0."""
    c = wrap(c); return 1.0 if CATCH <= c <= HIT else 0.0


def angle(c):
    """the baton's angle while it is held: up between the lows, each low as deep as LOWS says."""
    c = wrap(c)
    if not held(c): return TOP
    t0, d0 = CATCH + 7.5, TOP                    # it starts from the top, half a beat after the catch
    if c <= t0:                                   # v6: the catch has weight: the tip dips under the baton and comes back
        t = c - CATCH; return min(TOP, TOP - 12.0 * np.sin(2 * np.pi * t / 5.0) * np.exp(-t / 2.5))
    for t1, d1 in LOWS:
        if c <= t1:
            u = (c - t0) / (t1 - t0)
            if u < 0.5: return d0 + (TOP - d0) * ss(u * 2)
            return TOP + (d1 - TOP) * ss(u * 2 - 1)
        t0, d0 = t1, d1
    return DEEP


def pose(c):
    """the source frame whose baton is nearest the clock's angle (the mouth zone comes from that frame)."""
    a = angle(c); return min(POSE_ANGLE, key=lambda k: abs(POSE_ANGLE[k] - a))


def limp(c):
    """1 while the tongue hangs out with nothing to hold (215 .. 59)."""
    return 0.0 if held(c) else 1.0


HINGE = (665.0, 1010.0)       # where the limp tongue bends over the jaw's rim (limp_3)
TIP = (825.0, 1170.0)         # its tip at rest
REST = (822.0, 1124.0)        # where the baton comes to lie across it
SWING = 14.0; SWING_T = 15.0; SWING_TAU = 34.0; FLICK = 62.0
T_LAND = 24.0                 # flight time when the baton lands on the tongue


def swing(c):
    """the limp tongue's swing in degrees (+ toward the neck): it drops in raised, swings a beat each way and dies
    out before the lever; when the baton lands on it (24) it gets a small kick."""
    c = wrap(c); t = (c - HIT) % N
    if held(c): return 0.0
    a = -SWING * np.cos(2 * np.pi * t / SWING_T) * np.exp(-t / SWING_TAU)
    if t >= T_LAND: a += 5.0 * np.sin(2 * np.pi * (t - T_LAND) / SWING_T) * np.exp(-(t - T_LAND) / 26.0)
    a *= 1 - ss((t - (T_SUCK - 6)) / 6)
    return float(a - FLICK * ss((t - (T_END - 6)) / 6) ** 1.3)        # v5: it whips up and in to meet the baton (54-60)


def turned(pt, deg, about=HINGE):
    r = np.radians(deg); dx, dy = pt[0] - about[0], pt[1] - about[1]
    return (about[0] + dx * np.cos(r) - dy * np.sin(r), about[1] + dx * np.sin(r) + dy * np.cos(r))


def rest(c):
    """the baton lying across the tongue's tip: carried by the swing and see-sawing on it. (x, y, angle)."""
    a = swing(c); x, y = turned(REST, a)
    return (x, y - 4.0, 8.0 - 1.6 * a)


def flight(c):
    """the baton off the tongue: (x, y, angle, 1) of its middle, or (.., 0) while it is held.
    t counts from the hit: 0-5 out through the lips like a dart, 5-24 tumbling in an arc out and down onto the
    limp tongue's tip, 24-T_SUCK lying across it and riding its swing, then turned base-first and drawn back in
    through the lips to the grip."""
    c = wrap(c); t = (c - HIT) % N
    if held(c): return (0.0, 0.0, 0.0, 0.0)
    u0 = np.array([np.cos(np.radians(DEEP)), -np.sin(np.radians(DEEP))])
    start = np.array(PIVOT) + (VISIBLE - STUB) / 2 * u0
    u1 = np.array([np.cos(np.radians(TOP)), -np.sin(np.radians(TOP))])
    end = np.array(PIVOT) + (VISIBLE - STUB) / 2 * u1
    gap = np.array(LIP_GAP)
    if t < 5:
        u = t / 5.0; p = start + (gap - start) * u; a = DEEP + (22 - DEEP) * u
    elif t < T_LAND:
        u = (t - 5) / (T_LAND - 5); rx, ry, ra = rest(HIT + T_LAND)
        ctrl = np.array(HOVER) + np.array([40.0, -190.0])                 # up and out before it comes down
        p = (1 - u) ** 2 * gap + 2 * u * (1 - u) * ctrl + u * u * np.array([rx, ry])
        a = 22 + (360 + ra - 22) * (1 - (1 - u) ** 1.6)                    # one turn, slowing, to lie flat
    elif t < T_SUCK:
        rx, ry, ra = rest(c); hop = 10.0 * abs(np.sin(np.pi * (t - T_LAND) / 5.0)) * np.exp(-(t - T_LAND) / 4.0)
        p = np.array([rx, ry - hop]); a = ra
    else:
        rx, ry, ra = rest(HIT + T_SUCK)
        u = ((t - T_SUCK) / (T_END - T_SUCK)) ** 1.3                      # accelerating: drawn in
        if u < 0.63:
            v = u / 0.63; p = np.array([rx, ry]) + (gap - np.array([rx, ry])) * v; a = ra + (22 - ra) * ss(v)
        else:
            v = (u - 0.63) / 0.37; p = gap + (end - gap) * v; a = 22 + (TOP - 22) * v
    return (float(p[0]), float(p[1]), float(a % 360), 1.0)


def drips(c):
    """a drop of spit leaves the swinging tip on beats 0, 15 and 30 and is gone within 9 frames: (x, y, r, alpha).
    It fades out above the title."""
    c = wrap(c); out = []
    if held(c): return out
    for t0 in (0.0, 15.0, 30.0):
        t = c - t0
        if 0 <= t < 9:
            x, y = turned(TIP, swing(t0))
            out.append((x - 2, y + 4 + 0.95 * t * t, 5.0 - 0.2 * t, 1 - ss((t - 5) / 4)))
    return out


def band(c):
    """the band: 0 playing, 1 frozen on its last pose (214-218), 2 glaring (218 .. 66), 3 the gesture at the
    tongue (15-30: the lute player's hand thrown up, the bow pointing)."""
    c = wrap(c)
    if 15 <= c < 30: return 3
    if c >= GLARE0 or c < GLARE1: return 2
    if c > HIT: return 1
    return 0


def band_phase(c):
    """how far through its 16 poses the band is while it plays: one round for every two lows, so it speeds up."""
    c = wrap(c)
    if c < GLARE1 or c > HIT: c = HIT
    ts = [GLARE1] + [t for t, _ in LOWS]
    k = 0.0
    for a, b in zip(ts, ts[1:]):
        if c >= b: k += 1
        elif c > a: k += (c - a) / (b - a)
    return k / 2.0


def breath(c):
    """the bellows' phase in rounds of the 16 frames: half a round, slowly, through the silence; the gasp is half
    a round in 12 frames (48-60); then four rounds while it conducts. Five whole rounds a loop."""
    c = wrap(c)
    if c < GASP0: return 0.5 * ss(c / GASP0)
    if c < CATCH: return 0.5 + 0.5 * ss((c - GASP0) / (CATCH - GASP0))
    return 1.0 + 4.0 * (c - CATCH) / (N - CATCH)


def operator(c):
    """the man by the brain: the source frame of his lever (1 at rest; 2-6 the pull, frames 3-4 fully over)."""
    c = wrap(c); t = c - (PULL - 1)
    for t0 in (34, 39):                          # v5: two impatient little taps before the pull
        if 0 <= c - t0 < 3: return [2, 3, 2][int(c - t0)]
    if t < 0 or t >= 9: return tap(c)
    return [2, 3, 4, 4, 4, 4, 4, 5, 6][int(t)]



# ---- v2: the eye, the larynx strings, the limp tongue's wobble, the notes
EYE_WINCE, EYE_DOWN, EYE_SIDE = 1, 2, 3
def eye(c):
    """the singer's eye (Gemini edits, one-frame switches): shut in a wince at the hit (214-220), down at his own
    tongue through the silence (220-38), a guilty look at the viewer (38-48), then up again as the gasp starts."""
    c = wrap(c)
    if HIT <= c < HIT + 6: return EYE_WINCE
    if c >= HIT + 6 or c < 38: return EYE_DOWN
    if c < GASP0: return EYE_SIDE
    return 0


def strings(c):
    """the two strings in the larynx: -1..1, flipping every frame while the band plays, still in the silence."""
    c = wrap(c)
    if band(c) != 0: return 0.0
    return float(np.cos(np.pi * c)) * min(1.0, (c - GLARE1) / 4.0)


def wobble(c):
    """which limp tongue (Gemini limp_1..3) hangs out: it swings twice as it falls, then rests on limp_3."""
    return 3                      # v3: one painted tongue, swung in code (three shapes jumped: step 2.11)


def tap(c):
    """the operator beats the bar: a short press on the first beat of bars 3, 4 and 5 (frames 2..6 of the sources)."""
    c = wrap(c)
    for t0 in (90, 135, 180):
        t = c - (t0 - 1)
        if 0 <= t < 5: return [2, 3, 4, 5, 6][int(t)]
    return 1


NOTE_FROM = (930.0, 796.0); NOTE_TO = (1046.0, 548.0); NOTE_LIFE = 20.0
def notes(c):
    """a note leaves the lips on every low (every other low in bar 5, larger) and floats up past the nose:
    (x, y, alpha, tilt, broken, size).
    The one at the hit breaks: it drops and spins. None is born in the silence."""
    c = wrap(c); out = []
    for i, (t0, _) in enumerate(LOWS):
        t = (c - t0) % N
        if t0 == HIT:
            if t < 24:
                out.append((NOTE_FROM[0] + 3.2 * t, NOTE_FROM[1] - 60 * (t / 6.0) + 0.9 * t * t, 1 - ss((t - 16) / 8), 25.0 * t, 1, 1.6))
            continue
        fast = t0 >= 180
        if fast and int(round((t0 - 180) / 5.0)) % 2: continue
        if t < NOTE_LIFE:
            u = t / NOTE_LIFE; side = 1 if i % 2 else -1
            x = NOTE_FROM[0] + (NOTE_TO[0] - NOTE_FROM[0]) * ss(u / 0.45) + 6 * side * np.sin(np.pi * u * 2) * u      # v6: out of the lips first,
            y = NOTE_FROM[1] - 14 * u + (NOTE_TO[1] - NOTE_FROM[1] + 14) * ss((u - 0.2) / 0.8) ** 1.2                   # then up along the edge, clear of the nose
            out.append((float(x), float(y), float(min(1, u * 5) * (1 - ss((u - 0.6) / 0.4))), 8.0 * side, 0, 1.6 if fast else (0.95 if i == 0 else 1.25)))      # the first one after the catch is timid
    return out


VIOL_LAG = 4.0
def band_of(c, who):
    """each player's state (see band): the lute player reacts first, the viol player VIOL_LAG frames later; both
    freeze at the hit and both start playing again together."""
    b = band(c)
    if who == "lute" or b in (0, 1): return b
    late = band(c - VIOL_LAG)
    return late if late in (2, 3) else 1          # not there yet: still frozen on his last playing pose


def air(c):
    """the gasp, seen: thin streaks of air drawn in through the lips (48-60): (x0, y0, x1, y1, alpha)."""
    c = wrap(c); out = []
    if not GASP0 <= c < CATCH: return out
    env = np.sin(np.pi * (c - GASP0) / (CATCH - GASP0)) ** 0.6
    for k, (sx, sy) in enumerate(((1076, 716), (1078, 768), (1076, 820), (1078, 872), (1070, 918))):
        u = ((c - GASP0) / 7.0 + k * 0.23) % 1.0
        path = lambda v: (sx + (LIP_GAP[0] - sx) * min(v / 0.7, 1) + (790 - LIP_GAP[0]) * max(v - 0.7, 0) / 0.3,
                          sy + (LIP_GAP[1] - sy) * ss(min(v / 0.7, 1)) + 14 * max(v - 0.7, 0) / 0.3)
        a, b = path(u), path(min(u + 0.16, 1.0))
        out.append((a[0], a[1], b[0], b[1], float(env * np.sin(np.pi * u) * 0.65)))
    return out

CHANNELS = [("held", held), ("angle", angle), ("breath (frac)", lambda c: np.cos(2 * np.pi * breath(c))),
            ("flight on", lambda c: flight(c)[3]), ("swing", swing)]


def check():
    bad = []
    # the join: every channel but the baton's release, which is a hit and is meant to be one frame
    for name, fn in CHANNELS:
        if name in ("held", "flight on"): continue
        for m in scalar_seam(fn, N):
            bad.append("%s: %s" % (name, m))
    if abs(breath(N - 1e-6) - 5.0) > 1e-3: bad.append("the bellows do not close a whole number of rounds")
    # frame 0 is the thumbnail: the baton in the air, the tongue limp; the hit is before the seam, not on it
    if not (N - 12 <= HIT <= N - 3): bad.append("the hit is not a few frames before the seam")
    if held(0) or not flight(0)[3] or not limp(0): bad.append("frame 0: the baton is not in the air")
    x, y, a, on = flight(0)
    if not (LIP_GAP[0] - 20 < x < 1080): bad.append("frame 0: the baton is not outside the lips (x %.0f)" % x)
    # cause before effect: lever -> gasp -> the baton moves back -> catch -> the band plays
    if not (PULL < GASP0 < CATCH < GLARE1): bad.append("lever, gasp, catch, band are out of order")
    if operator(PULL + 1) != 4 or operator(PULL - 2) != 1: bad.append("the lever is not pulled on 45")
    # the flight is continuous (no jump over 60 px a frame) and ends in the grip at the catch
    prev = None
    for c in np.arange(HIT + 1, HIT + (CATCH - HIT) % N, 0.5):
        x, y, a, on = flight(c)
        if prev is not None and np.hypot(x - prev[0], y - prev[1]) > 30: bad.append("the baton jumps at %.1f" % (c % N)); break
        prev = (x, y)
    if abs(swing(GASP0)) > 0.3 or swing(CATCH - 0.5) > -FLICK * 0.6 or abs(swing(HIT + 1)) < 8: bad.append("the tongue's swing does not start big and end before the gasp")
    if max((d[1] for c in np.arange(0, 40, 0.5) for d in drips(c)), default=0) > 1262: bad.append("a drop reaches the title")
    if not (T_LAND < T_SUCK - 10): bad.append("the baton has no time to lie on the tongue")
    x, y, a, on = flight(CATCH - 0.01)
    u1 = np.array([np.cos(np.radians(TOP)), -np.sin(np.radians(TOP))]); end = np.array(PIVOT) + (VISIBLE - STUB) / 2 * u1
    if np.hypot(x - end[0], y - end[1]) > 6 or abs(a - TOP) > 3: bad.append("the baton does not arrive in the grip")
    # the strokes: the lows are on the clock's grid and get deeper; only the last reaches the lip
    if any(d <= DEEP + 3 for t, d in LOWS[:-1]): bad.append("a stroke before the last reaches the lip")
    if pose(HIT) != 7: bad.append("the last stroke does not use frame 7")
    if pose(CATCH) != 1: bad.append("the catch is not frame 1")
    # v2: no note is born in the silence; the eye is on the viewer before the lever, up again with the gasp
    for c in np.arange(HIT + 30, HIT + (GLARE1 - HIT) % N, 0.5):
        if notes(c): bad.append("a note in the silence at %.1f" % (c % N)); break
    if not notes(HIT + 1) or notes(HIT + 1)[-1][4] != 1 and not any(n[4] for n in notes(HIT + 1)): bad.append("no broken note at the hit")
    if band_of(GLARE0 + 1, "lute") != 2 or band_of(GLARE0 + 1, "viol") != 1 or band_of(16, "viol") != 2 or band_of(20, "viol") != 3 or band_of(GLARE1, "viol") != 0:
        bad.append("the viol player does not lag the lute player")
    if air(30) or not air(54): bad.append("the air streaks are not on the gasp")
    if pose(CATCH + 1) == 1: bad.append("the catch has no dip")
    if operator(34) != 2 or operator(35) != 3 or operator(37) != 1: bad.append("the operator's impatient taps are missing")
    if eye(HIT) != EYE_WINCE or eye(0) != EYE_DOWN or eye(PULL - 1) != EYE_SIDE or eye(CATCH) != 0: bad.append("the eye's cues are off")
    if strings(30) != 0 or abs(strings(100)) < 0.99: bad.append("the strings do not follow the band")
    # the phone floor (rules: 8 px at 270 wide)
    tip = lambda ang: np.array(PIVOT) + VISIBLE * np.array([np.cos(np.radians(ang)), -np.sin(np.radians(ang))])
    parts = [("baton tip, beat strokes", float(np.linalg.norm(tip(TOP) - tip(43.9)))),
             ("baton tip, bar 4 strokes", float(np.linalg.norm(tip(TOP) - tip(38.3)))),
             ("baton tip, bar 5 strokes", float(np.linalg.norm(tip(TOP) - tip(34.7)))),
             ("baton tip, the last stroke", float(np.linalg.norm(tip(TOP) - tip(DEEP)))),
             ("baton out and down onto the tongue", float(np.hypot(REST[0] - PIVOT[0], REST[1] - PIVOT[1]))),
             ("the limp tongue's first swing (tip)", float(2 * np.sin(np.radians(SWING)) * np.hypot(TIP[0] - HINGE[0], TIP[1] - HINGE[1]))),
             ("its swing a beat later", float(2 * np.sin(np.radians(SWING * np.exp(-15 / SWING_TAU))) * np.hypot(TIP[0] - HINGE[0], TIP[1] - HINGE[1]))),
             ("tongue falling out (grip to limp tip 810,1170)", float(np.hypot(810 - 700, 1170 - 900))),
             ("a note's rise", float(np.hypot(NOTE_TO[0] - NOTE_FROM[0], NOTE_TO[1] - NOTE_FROM[1]))),
             ("the bellows' sides (36 px each)", 36.0)]
    lines, small = feed_report(parts, 1080)
    for s in small: bad.append("under the phone floor: %s" % s)
    return bad, lines


if __name__ == "__main__":
    bad, lines = check()
    for line in bad: print("FAIL", line)
    for line in lines: print("  " + line)
    sys.exit(1 if bad else 0)
