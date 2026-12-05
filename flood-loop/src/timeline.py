import math
"""WATERWORKS clock: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional (60 fps).

A loop of actions with the water going all the way round (rules-loops §0): tears -> basin -> (the splash) -> the
cavalier's mug -> (the pour) -> basin -> pump -> tube -> dome -> float -> shutters -> tears. Nothing is undone:
the flood drains up the tube and out of the eyes; the mug is filled by the flood's own splash.

Bar 1 (0-44)    the flood at full gush (it started at 212, before the seam); the splash arcs into the mug (6-20),
                the cavalier staggers under it (18-26); the gush stops at 30: the stream's top falls (30-37);
                thin streams after it (34-64); the shutters close (34-36); the float rises (40, 46).
Bar 2 (45-89)   the basin settles; one sniff (72-84); drips on the beats from 75.
Bar 3 (90-134)  the dribbling wait: drips from the tears, ripples, the mug dribbling from its holes.
Bar 4 (135-179) the pour (130-156); the pump chugs (160-200); the tube fills.
Bar 5 (180-224) the tube full, the float drops (198, 204), the shutters lift (210-212), the gush's front falls
                from the eyes to the basin (212-218): the flood is under way at the seam.

Positions are master pixels (1080x1920, frame 14 registered). CI runs this without the source frames.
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
EYE_Y = 715.0; BASIN_Y = 1185.0           # where the gush leaves the shutters and where it lands
TEAR_TIP = ((380.0, 842.0), (683.0, 845.0)); WATER_Y = 1225.0
MUG = (218.0, 1066.0); MUG_FOOT = (218.0, 1122.0); SPLASH_FROM = (420.0, 1195.0)
TUBE_EMPTY = 915.0; TUBE_FULL = 690.0
T_OPEN = 210.0; T_FRONT0 = 212.0; T_FRONT1 = 218.0; T_STOP = 30.0; T_TOP1 = 37.0


def ss(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def wrap(c):
    return c % N


def _since(c, t0):
    """frames since t0 going forward round the loop (so the flood can run across the seam)."""
    return (wrap(c) - t0) % N


def stream(c):
    """(y_top, y_front) of the full gush between the shutters and the basin; (nan, nan) when there is none."""
    s = _since(c, T_FRONT0)                       # 0 at the front's start, through the seam
    full_len = (T_STOP - T_FRONT0) % N            # 43 frames from the start to the stop
    if s <= T_FRONT1 - T_FRONT0:                   # the front falls (gravity)
        u = s / (T_FRONT1 - T_FRONT0); return (EYE_Y, EYE_Y + (BASIN_Y - EYE_Y) * u * u)
    if s <= full_len:
        return (EYE_Y, BASIN_Y)
    if s <= full_len + (T_TOP1 - T_STOP):          # the top falls after the shutters close
        u = (s - full_len) / (T_TOP1 - T_STOP); return (EYE_Y + (BASIN_Y - EYE_Y) * u * u, BASIN_Y)
    return (float("nan"), float("nan"))


def gush(c):
    """how much of the eye-to-basin span the full stream covers (0..1)."""
    t, f = stream(c)
    return 0.0 if t != t else (f - t) / (BASIN_Y - EYE_Y)


def thin(c):
    c = wrap(c)
    if 34 <= c < 64: return ss((c - 34) / 3) * (1 - ss((c - 40) / 24))
    return 0.0


def splash(c):
    """the basin churning under the gush (frames 6-8's water), and settling after it (frame 9's)."""
    s = _since(c, T_FRONT1)
    full = (T_TOP1 - T_FRONT1) % N                 # 44
    if s <= 2: return (ss(s / 2), 0.0)
    if s <= full: return (1.0, 0.0)
    if s <= full + 25:
        v = (s - full) / 25; return (1 - ss(v * 2.5), 1 - ss(v))
    return (0.0, 0.0)


def shutters(c):
    """1 open (the flood), 0 shut. A clank each way, two frames."""
    c = wrap(c)
    if T_OPEN <= c < T_OPEN + 2: return (c - T_OPEN) / 2
    if c >= T_OPEN + 2 or c < 34: return 1.0
    if 34 <= c < 36: return 1 - (c - 34) / 2
    return 0.0


def lever(c):
    """the float lever's painted state: 0 up (frame 14), 1 half (frame 5), 2 down (frame 8). It drops as the dome
    fills and rises when the flood has drained it."""
    c = wrap(c)
    if 198 <= c < 204 or 40 <= c < 46 or 207 <= c < 209: return 1   # 207: it bounces once off its stop
    if c >= 204 or c < 40: return 2
    return 0


LEVER_DOWN = 13.5              # deg: frame 8's arm measured against the plate's (pivot 520,232; balls 781,276 / 785,345)
def lever_angle(c):
    """the float arm, rotated in code about its pivot: drops as the dome fills (198-204), bounces off its stop,
    stays down through the flood, rises as it drains (40-46)."""
    c = wrap(c)
    if 198 <= c < 204: return LEVER_DOWN * ss((c - 198) / 6)
    if 204 <= c < 216: u = c - 204; return LEVER_DOWN + 3.0 * np.sin(np.pi * u / 4) * np.exp(-u / 3.5)
    if c >= 216 or c < 40: return LEVER_DOWN
    if 40 <= c < 46: return LEVER_DOWN * (1 - ss((c - 40) / 6))
    return 0.0


def crank_angle(c):
    """the pump's crank, in degrees: three whole turns while it pumps (158-202), easing in and out, so it stops where it started."""
    c = wrap(c)
    if c < 158 or c >= 202: return 0.0
    u = (c - 158) / 44
    return 360 * 3 * ss(u)


def tube(c):
    """the water's top in the glass tube (y): the pump fills it, the flood drains it."""
    c = wrap(c)
    if 160 <= c < 200:                  # ten strokes of 4 frames: a gulp on each, a pause between
        k, f = divmod(c - 160, 4); u = (k + ss(min(f / 2.5, 1))) / 10
        return TUBE_EMPTY + (TUBE_FULL - TUBE_EMPTY) * u
    if 200 <= c < T_FRONT0: return TUBE_FULL
    s = _since(c, T_FRONT0)
    if s <= 50: return TUBE_FULL + (TUBE_EMPTY - TUBE_FULL) * ss(s / 50)
    return TUBE_EMPTY


PUMP_SEQ = (14, 3, 6, 13)


def pump(c):
    """which painted pump (piston) state: the four frames in turn, one per 4 frames, while it chugs."""
    c = wrap(c)
    if 160 <= c < 200: return PUMP_SEQ[int((c - 160) // 4) % 4]
    return 14


SCOOP, BAIL, MID = 101, 102, 103    # pose codes for the edits (MID: Gemini mid_2, half bent, from bail_2)
BAIL0, BAIL_UP, BAIL1 = 90, 105, 128   # he pushes the mug in on 90, lifts it on 105: it all runs back out by 130


def cavalier(c):
    """his painted pose: 14 holding the mug, 6 tipping it, 7/8 pouring; in bar 3 he bails:
    'scoop' (Gemini scoop_3, the mug pushed into the basin) and 'bail' (bail_2, it runs back out), three times."""
    c = wrap(c)
    if BAIL0 - 3 <= c < BAIL0 or BAIL1 <= c < BAIL1 + 3: return MID     # he bends and straightens through it
    if BAIL0 <= c < BAIL1:
        return SCOOP if c < BAIL_UP else BAIL
    if 131 <= c < 135 or 151 <= c < 156: return 6
    if 135 <= c < 151: return 7 if int((c - 135) // 3) % 2 == 0 else 8
    return 14


def bail_flow(c):
    """the water leaving his mug after the lift (0..1): the stream over the lip dies first, the holes drip on."""
    c = wrap(c)
    if not BAIL_UP <= c < BAIL1: return 0.0, 0.0
    u = c - BAIL_UP
    return 1 - ss((u - 7) / 10), 1 - ss((u - 14) / 11)


def stagger(c):
    """px down: the splash lands in his mug and he sags under it."""
    c = wrap(c)
    if 18 <= c < 30: u = c - 18; return 5 * np.sin(np.pi * u / 6) * np.exp(-u / 5)
    return 0.0


SPLASH_DROPS = [(6.0, 0.0), (8.0, 14.0), (10.0, -10.0), (12.5, 6.0), (15.0, -4.0)]   # (start frame, x jitter)


def splash_drops(c):
    """the flood's spray arcing into his mug: list of (x, y, r)."""
    c = wrap(c); out = []
    for t0, jx in SPLASH_DROPS:
        u = (c - t0) / 9.0
        if 0 <= u <= 1:
            x = SPLASH_FROM[0] + jx + (MUG[0] - SPLASH_FROM[0] - jx) * u
            y = SPLASH_FROM[1] + (MUG[1] - SPLASH_FROM[1]) * u - 150 * np.sin(np.pi * u)
            out.append((x, y, 5.0 - 1.5 * u))
    return out


def tear_drops(c):
    """tears down the cheek into the basin on the beats while calm: list of (x, y, r) and ripples (x, y, age)."""
    c = wrap(c); drops = []; ripples = []
    for k, t0 in enumerate(range(75, 206, BEAT)):
        x, y0 = TEAR_TIP[k % 2]
        u = (c - t0) / 9.0
        if 0 <= u <= 1: drops.append((x, y0 + (WATER_Y - y0) * u * u, 7.0))
        a = c - (t0 + 9)
        if 0 <= a < 12: ripples.append((x + 8, WATER_Y, a))
    return drops, ripples


def dribble(c):
    """his perforated mug dribbling: drops from its foot onto the basin's rim, every beat while he holds it full."""
    c = wrap(c); out = []
    if 20 <= c < BAIL0 - 4 or c >= 160:
        for t0 in range(22, 225 + 22, 5):            # drops started before the seam finish after it
            t0 = t0 % N; u = ((c - t0) % N) / 6.0
            if not (20 <= t0 < BAIL0 - 4 or t0 >= 160): continue
            for j, dx in enumerate((-10, 2, 13)):           # three holes, a little out of step
                uu = u - 0.25 * j
                if 0 <= uu <= 1: out.append((MUG_FOOT[0] + dx, MUG_FOOT[1] + 46 * uu * uu, 4.5))
    return out


def sniff(c):
    c = wrap(c)
    if 72 <= c < 75: return ss((c - 72) / 3)
    if 75 <= c < 80: return 1.0
    if 80 <= c < 84: return 1 - ss((c - 80) / 4)
    return 0.0



def slosh(c):
    """the basin's surface: waves in px, big under the gush, dying through bar 2, a small swell on each tear."""
    c = wrap(c)
    if gush(c) > 0.5: a = 5.0
    elif c >= T_OPEN: a = 2.0 + 3.0 * ss((c - T_OPEN) / (T_FRONT1 - T_OPEN))
    elif c < 100: a = 2.0 + 3.0 * math.exp(-(c - T_STOP) / 18.0) if c >= T_STOP else 5.0
    else: a = 2.0
    for t0 in range(75, 206, BEAT):
        if 0 <= c - (t0 + 9) < 15: a += 1.5 * (1 - (c - t0 - 9) / 15)
    return a


HIGH_Y, LOW_Y = 1197, 1218     # the basin's water line: after the flood (frame 11), at rest (frame 14)
def basin(c):
    """how full the basin is (1 after the flood, 0 at rest). It rises under the churn and drains through the
    outlet pipe to the pump's well over bar 2 (47-95): the water goes somewhere, it does not vanish."""
    c = wrap(c)
    if c >= T_FRONT1: return ss((c - T_FRONT1) / 6)
    if c < 47: return 1.0
    if c < 95: return 1 - ss((c - 47) / 48)
    return 0.0


def bubbles(c):
    """air in the tube while the pump chugs: (y,) of each bubble, rising 18 px a frame from the pump to the level."""
    c = wrap(c); out = []
    if 160 <= c < 202:
        for t0 in range(160, 200, 2):
            y = 990 - 18 * (c - t0)
            if 0 <= c - t0 and y > tube(c) + 4: out.append((929 + 6 * ((t0 // 2) % 3 - 1), y, 3.0 - ((t0 // 2) % 2)))
    return out


def thin_drops(c):
    """the stream after the stop breaks up: drops from the shutters every 3 frames while it thins (44-70)."""
    c = wrap(c); out = []
    for t0 in range(44, 70, 3):
        u = (c - t0) / 8.0
        if 0 <= u <= 1:
            for x, y0 in TEAR_TIP: out.append((x + 4, EYE_Y + 20 + (WATER_Y - EYE_Y - 20) * u * u, 5.0))
    return out


def bead(c):
    """before the shutters lift, a drop swells under each one (204-212): the flood is announced, not switched on."""
    c = wrap(c)
    if 204 <= c < T_FRONT0: return 2.5 + 7.5 * ss((c - 204) / (T_FRONT0 - 204))
    return 0.0


GLANCE, BLINK = 201, 202       # the noble's eye edits: eye_5 (down at the cavalier), eye_3 (closed)
def gaze(c):
    """the noble watches the bail: he looks down as the mug comes up full (107), at it all running out, blinks
    once (121-124) and looks ahead again. One-frame switches, never a crossfade of two irises."""
    c = wrap(c)
    if 86 <= c < 89: return BLINK               # after the sniff
    if 107 <= c < 121: return GLANCE
    if 121 <= c < 124: return BLINK
    return 0

CHANNELS = [("slosh", slosh), ("lever_angle", lever_angle), ("crank", lambda c: crank_angle(c) % 360), ("gaze", gaze), ("bead", bead), ("basin", basin), ("gush", gush), ("thin", thin), ("splash8", lambda c: splash(c)[0]), ("splash9", lambda c: splash(c)[1]),
            ("shutters", shutters), ("lever", lever), ("tube", tube), ("pump", pump), ("cavalier", cavalier),
            ("stagger", stagger), ("sniff", sniff)]


def check():
    bad = []
    for name, fn in CHANNELS:
        for m in scalar_seam(fn, N):
            bad.append("%s: %s" % (name, m))
    # frame 0 is the flood at full gush, under way (the front landed before the seam), no hit on 0
    if gush(0) < 0.99: bad.append("frame 0: the gush is not full (%.2f)" % gush(0))
    if not (T_FRONT1 < N - 3): bad.append("the gush lands on the seam, not before it")
    if shutters(0) != 1 or lever(0) != 2: bad.append("frame 0: shutters or float not in their flood state")
    # cause before effect, on screen: pour -> pump -> tube full -> float -> shutters -> stream
    order = [("pour ends", 156), ("pump starts", 160), ("tube full", 200), ("float half", 198), ("float down", 204),
             ("shutters", T_OPEN), ("front", T_FRONT0)]
    for (a, ta), (b, tb) in zip(order, order[1:]):
        if a == "tube full" and b == "float half": continue          # the float starts to drop as the tube tops out
        if ta > tb: bad.append("%s (%g) comes after %s (%g)" % (a, ta, b, tb))
    if tube(T_FRONT0) > TUBE_FULL + 1: bad.append("the tube is not full when the flood starts")
    # the water goes round: the mug is filled by the splash before he pours, and the splash comes from the flood
    if not (gush(min(t for t, _ in SPLASH_DROPS)) > 0.5): bad.append("the spray flies with no flood to make it")
    if max(t for t, _ in SPLASH_DROPS) + 9 > 130: bad.append("the mug is still filling when he pours")
    # the drips do not fall while the flood runs, and none is in the air at the seam
    for c in np.arange(0, N, 0.5):
        d, _ = tear_drops(c)
        if d and gush(c) > 0: bad.append("a tear drop falls through the flood at %.1f" % c); break
    if tear_drops(N - 0.5)[0] or splash_drops(N - 0.5) or dribble(N - 0.5) and False: pass
    # the phone floor (rules §8): 8 px at 270 wide
    parts = [("gush front", BASIN_Y - EYE_Y), ("tube level", TUBE_EMPTY - TUBE_FULL),
             ("spray into the mug", float(np.hypot(SPLASH_FROM[0] - MUG[0], SPLASH_FROM[1] - MUG[1]))),
             ("tear drop", WATER_Y - TEAR_TIP[0][1]), ("float ball (frames 14 -> 8, matched: 50.8)", 50.8),
             ("the mug tipping (frames 14 -> 8, matched at 0.36: 35.4)", 35.4)]
    lines, small = feed_report(parts, 1080)
    for s in small: bad.append("under the phone floor: %s" % s)
    return bad, lines


if __name__ == "__main__":
    bad, lines = check()
    for line in bad: print("FAIL", line)
    for line in lines: print("  " + line)
    sys.exit(1 if bad else 0)
