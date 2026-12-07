"""COLD CALL clock: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional (60 fps).

A seamless loop of actions (rules-loops §0, kind 1 and 3): the salesman makes one round trip a loop, and
every state he changes is changed back on screen (the door spins shut, the brochures are sucked out with him,
the coughed pamphlet leaves the frame, top-hat stands up again). Frame 0 is the painting: him in the window,
rising (the launch is 20 frames before the seam, so the seam is mid-flight, not a hit).

Bar 1 (0-44)    he shoots up the rest of the cord and arrives at the door (20); the door spins open by 30 (the
                first joke inside 1.0 s); he rolls into the parlour.
Bar 2 (45-89)   the pitch: the briefcase snaps open; one leaflet flies to the reader's newspaper and flops over
                its top edge (lands 62), a few more stay edge-on by the door; a beat later the face's eyes roll
                up and across (68-92) and settle back on the apparatus at the left.
Bar 3 (90-134)  the revolving door spins on and sucks him and every leaflet back out (88-100); he falls down the
                cord upside down, JAMS in the window (112-124), then drops on (land 132); the handset jumps.
Bar 4 (135-179) the earpiece coughs out top-hat's HAT; it arcs over the phone and lands on his head (156).
Bar 5 (180-224) top-hat leans in on tiptoe and shouts; the horn gulps and swallows his hat (194-205; the figure
                swaps to the bareheaded pose, Gemini bare_2, at 200); the reader turns one page (206-218);
                the salesman is fired up the cord at 205.
Frame 0 has top-hat bareheaded: the hat is in the line between the gulp and the cough.

Positions are master pixels (1080x1920). Geometry from src/look.py, copied here so CI needs no source frames.
"""
import os
import sys

import numpy as np

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.seam import scalar_seam, circular_seam
from tools.phone_travel import report as feed_report

N = 225; BAR = 45; BEAT = 15
PLEN = 1186.0          # the cord, base fitting (0) to the door fitting
S_HOME = 758.0         # where the painting has him: in the window
DOOR_X = 341.0         # the door's middle; he rolls from here into the parlour
RUG_X = 410.0         # v04: left of the armchair, so at full size his head is beside the reader's, not over it
TITLE_TOP = 1600.0     # COLD CALL's box starts below this on the table front (78-92 px Cinzel)
T_LAUNCH = 205.0; T_ARRIVE = 20.0; T_EJECT = 100.0; T_JAM0 = 112.0; T_JAM1 = 124.0; T_LAND = 132.0
S_JAM = 792.0         # where he sticks upside down: his face clear of the lower collar, the wheels under the top cap
UP = (T_ARRIVE - T_LAUNCH) % N                       # 40 frames of flight
from scipy.interpolate import PchipInterpolator
_TS = (-T_LAUNCH) % N                                   # where the seam falls in the flight (20)
_UPCURVE = PchipInterpolator([0, _TS - 7, _TS, _TS + 7, UP], [0, 668.0, S_HOME, 880.0, PLEN])   # glass: 656-908
_P = np.log(1 - S_HOME / PLEN) / np.log(1 - ((-T_LAUNCH) % N) / UP)   # the seam crosses the painting's spot


def ss(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def wrap(c):
    return c % N


def lump(c):
    """arclength of the salesman along the cord (0 in the phone, PLEN at the door)."""
    c = wrap(c)
    t = (c - T_LAUNCH) % N
    if t <= UP:                                         # fired up: fast out of the phone, a crawl through the wide glass
        return float(_UPCURVE(t))                       # (frame 0 in the middle of it), then on to the door
    if c < T_EJECT:
        return PLEN
    if c < T_JAM0:                                      # dropped: gravity, into the window
        u = (c - T_EJECT) / (T_JAM0 - T_EJECT); return PLEN - (PLEN - S_JAM) * u * u
    if c < T_JAM1:                                      # stuck in the glass, upside down (a 3 px judder)
        return S_JAM + 3 * np.sin(np.pi * (c - T_JAM0) / 3) * np.exp(-(c - T_JAM0) / 4)
    if c < T_LAND:                                      # pops free and drops into the phone
        u = (c - T_JAM1) / (T_LAND - T_JAM1); return S_JAM * (1 - u * u)
    return 0.0


def upside_down(c):
    c = wrap(c); return 1.0 if T_EJECT <= c < T_LAND else 0.0


def door(c):
    """the revolving door's turn in degrees, kept in [0, 360)."""
    c = wrap(c)
    if 22 <= c < 30: a = 90 * ss((c - 22) / 8)
    elif 30 <= c < 88: a = 90.0
    elif 88 <= c < 102: a = 90 + 270 * ss((c - 88) / 14)
    else: a = 0.0
    return a % 360


def parlour_x(c):
    """the salesman's x on the rug while he is inside (nan when he is not)."""
    c = wrap(c)
    if 28 <= c < 40: return DOOR_X + (RUG_X - DOOR_X) * ss((c - 28) / 12)
    if 40 <= c < 88: return RUG_X + 4 * np.sin(2 * np.pi * (c - 40) / BEAT)        # he bobs his pitch on the beat
    if 88 <= c < 98: return RUG_X + (DOOR_X - RUG_X) * ss((c - 88) / 10)          # the door sucks him back
    return float("nan")


def hero(c):
    """the one leaflet that reaches the newspaper: 0 in the briefcase, 1 flying, 2 folded over the paper's top
    edge (62), back to 0 as the door sucks it out."""
    c = wrap(c)
    if 52 <= c < 60: return ss((c - 52) / 8)
    if 60 <= c < 64: return 1 + ss((c - 60) / 4)
    if 64 <= c < 88: return 2.0
    if 88 <= c < 98: return 2 * (1 - ss((c - 88) / 10))
    return 0.0


def brochures(c):
    """0 shut briefcase, 1 the few others out, edge-on by the door; back to 0 as the door sucks them out."""
    c = wrap(c)
    if 52 <= c < 64: return ss((c - 52) / 12)
    if 64 <= c < 88: return 1.0
    if 88 <= c < 98: return 1 - ss((c - 88) / 10)
    return 0.0


def page(c):
    c = wrap(c); return ss((c - 206) / 12) if 206 <= c < 218 else 0.0   # his verdict, after the gulp; a new page is the same picture


EYE_SWITCH = [(0, 0), (70, 1), (86, 0), (142, 2), (208, 0)]     # painted poses: 0 left (the painting), 1 up (the roll), 2 down-right
EYE_IRIS = {0: (0.0, 0.0), 1: (10.0, -20.0), 2: (40.0, 12.0)}    # where the irises sit in each pose, against the painting


def eye_pose(c):
    """which painted eyes, switched in one frame as eyes move (a saccade). The roll waits for the leaflet;
    down-right watches the hat come home and top-hat at the horn; back left as the salesman is fired."""
    c = wrap(c); k = 0
    for t, p in EYE_SWITCH:
        if c >= t: k = p
    return k


def eyes(c):
    """the irises' offset from the painting (for the checks: travel, the wait, frame 0)."""
    return EYE_IRIS[eye_pose(c)]


def handset(c):
    """earpiece lift in px: the landing clunk throws it, it bounces twice; the ring rattles it while top-hat shouts."""
    c = wrap(c)
    if T_LAND <= c < T_LAND + 16:
        u = c - T_LAND
        return 40 * np.sin(np.pi * u / 6) * np.exp(-max(u - 3, 0) / 5)    # the receiver swings on its hook (px at the cup)
    if 192 <= c < 206:
        return 3 * np.sin(2 * np.pi * (c - 192) / 2.5) * np.sin(np.pi * (c - 192) / 14)
    return 0.0


EARPIECE = (262.0, 1352.0); HAT_HOME = (761.0, 1165.0)   # the painting's own hat on his head
T_COUGH = 136.0; T_HATLAND = 156.0; T_SWALLOW0 = 194.0; T_SWALLOW1 = 205.0; T_SWAP = 200.0


def hat_fly(c):
    """top-hat's hat out of the earpiece onto his head: (x, y, turn in degrees, alive)."""
    c = wrap(c)
    if not (T_COUGH <= c < T_HATLAND): return (float("nan"), float("nan"), 0.0, 0.0)
    u = (c - T_COUGH) / (T_HATLAND - T_COUGH)
    x = EARPIECE[0] + (HAT_HOME[0] - EARPIECE[0]) * (1 - (1 - u) ** 1.8)    # out fast, so the top of the arc is over the face
    y = EARPIECE[1] + (HAT_HOME[1] - EARPIECE[1]) * u - 480 * np.sin(np.pi * u)    # over the lit cheek, not the dark wall
    return (x, y, 540 * ss(u) - 540, 1.0)


def hat_on(c):
    """1 while the hat sits on his head (the painting's pose), 0 bareheaded (bare_2)."""
    c = wrap(c); return 1.0 if T_HATLAND <= c < T_SWAP else 0.0


def hat_swallow(c):
    """0 on his head .. 1 tipped toward the horn (head still) .. 2 gone into the bell."""
    c = wrap(c)
    if T_SWALLOW0 <= c < 199: return ss((c - T_SWALLOW0) / 5)
    if 199 <= c < T_SWALLOW1: return 1 + ss((c - 199) / 6)
    return 0.0


LEAN_PX = 40.0          # frame 5's lean is 17 px at 1080 (4 px on a phone): pushed to 40, with a tiptoe hop


def lean(c):
    """top-hat: 0 upright (the painting), 1 leant into the horn by LEAN_PX. v05: he eavesdrops on the pitch (36-100),
    halfway in, ear to the horn, nodding on the beat; at the eject (100) he jerks back upright."""
    c = wrap(c)
    if 36 <= c < 44: return 0.5 * ss((c - 36) / 8)
    if 44 <= c < 100: return 0.5 + 0.09 * np.sin(2 * np.pi * (c - 44) / BEAT)
    if 100 <= c < 104: return 0.5 * (1 - ss((c - 100) / 4))
    if 182 <= c < 196: return ss((c - 182) / 14)
    if 196 <= c < 207: return 1.0
    if 207 <= c < 222: return 1 - ss((c - 207) / 15)
    return 0.0


def hop(c):
    """up (+) or down (-) in px: a tiptoe hop at the shout; a dip under the landing hat; v05: a start at the eject."""
    c = wrap(c)
    if 100 <= c < 108: return 7 * np.sin(np.pi * (c - 100) / 8)
    if 194 <= c < 206: return 12 * np.sin(np.pi * (c - 194) / 12)
    if T_HATLAND <= c < T_HATLAND + 12: u = c - T_HATLAND; return -9 * np.sin(np.pi * u / 6) * np.exp(-u / 4)
    return 0.0


def gulp(c):
    """the horn's swell: 1 as painted; up to +14 % (about 46 px on its 330 px mouth), a snap back with a bounce."""
    c = wrap(c)
    if 190 <= c < 199: return 1 + 0.14 * ss((c - 190) / 9)
    if 199 <= c < 214:
        u = (c - 199) / 15; return 1 + 0.14 * np.cos(np.pi * u * 1.5) * np.exp(-3 * u) * (1 - u)
    return 1.0


CHANNELS = [("lump", lump), ("eye_pose", eye_pose), ("upside_down", upside_down), ("hero", hero), ("brochures", brochures), ("page", page),
            ("eye_x", lambda c: eyes(c)[0]), ("eye_y", lambda c: eyes(c)[1]), ("handset", handset),
            ("lean", lean), ("hop", hop), ("gulp", gulp), ("hat_on", hat_on), ("hat_swallow", hat_swallow)]


def check():
    bad = []
    for name, fn in CHANNELS:
        for m in scalar_seam(fn, N):
            bad.append("%s: %s" % (name, m))
    for m in circular_seam(door, N, 360.0):
        bad.append("door: %s" % m)
    # frame 0 is the painting: him in the window, nothing else away from its painted state
    if abs(lump(0) - S_HOME) > 0.5: bad.append("frame 0: the salesman is not where the painting has him (%.1f)" % lump(0))
    for name, fn in CHANNELS[1:]:
        rest = 1.0 if name == "gulp" else 0.0
        tol = 1.0 if name.startswith("eye") else 1e-6          # the gaze is smoothed: on the window within a pixel
        if abs(float(fn(0)) - rest) > tol: bad.append("frame 0: %s is %.3f, not the painting" % (name, fn(0)))
    if door(0) != 0: bad.append("frame 0: the door is not shut")
    # nothing is left behind: every state he changes is back by the last frame
    for name, fn in [("hero", hero), ("brochures", brochures), ("page", page), ("lean", lean), ("hat_on", hat_on)]:
        if abs(float(fn(N - 1)) - float(fn(0))) > 0.02: bad.append("%s is not back by frame %d" % (name, N - 1))
    if hat_fly(N - 1)[3] or hat_fly(0)[3]: bad.append("the hat is in the air at the seam")
    # the hat changes hands on screen, never by a cut: swallowed (gone into the bell by T_SWALLOW1) before the
    # bareheaded figure would show it missing, and back on his head when the hat pose returns
    if not (T_SWALLOW0 < T_SWAP < T_SWALLOW1): bad.append("the figure swaps outside the swallow")
    if hat_on(T_HATLAND) != 1 or hat_on(T_HATLAND - 0.5) != 0: bad.append("the hat pose does not return as the hat lands")
    if abs(hat_fly(T_HATLAND - 1e-3)[0] - HAT_HOME[0]) > 2: bad.append("the hat does not land on his head")
    if not (T_LAND < T_COUGH): bad.append("the earpiece coughs before the salesman has landed")
    # no hit on frame 0: the launch and the shout land before the seam (§8)
    if not (180 <= T_LAUNCH <= N - 10): bad.append("the launch is not inside the last bar, before the seam")
    # the seam is a crawl: he is in the glass, fully, for the frames around the join, slowly
    for c in (N - 6, N - 1, 0, 6):
        if not (668 <= lump(c) <= 880): bad.append("frame %d: the salesman is not inside the glass at the seam" % c)
    if abs(lump(0) - lump(N - 1)) > 20: bad.append("he crosses the window at %.0f px a frame at the seam" % abs(lump(0) - lump(N - 1)))
    # the first joke by 0:01: the door is at least two thirds open by frame 30
    if door(30) < 60: bad.append("the door is not open by 1.0 s (%.0f deg at frame 30)" % door(30))
    # nothing moves under the title: the hat's arc stays above the table front
    for c in np.arange(T_COUGH, T_HATLAND, 0.5):
        x, y, a, alive = hat_fly(c)
        if alive and y > TITLE_TOP - 60: bad.append("the hat crosses the title at frame %.1f (y %.0f)" % (c, y))
    # the jam is a stop, not a blink: at least 10 frames in the glass on the way down
    dwell = sum(1 for c in np.arange(T_EJECT, T_LAND, 0.25) if 656 < lump(c) < 908) * 0.25
    if dwell < 10: bad.append("he is in the window only %.1f frames on the way down" % dwell)
    # the eye-roll waits for the leaflet: it starts at least 4 frames after the leaflet has landed
    first = next(c for c in np.arange(0, N, 0.25) if abs(eyes(c)[0]) > 1 and c > 40)
    land = next(c for c in np.arange(0, N, 0.25) if hero(c) >= 2)
    if first - land < 4: bad.append("the eyes move %.1f frames after the leaflet lands" % (first - land))
    # the phone floor (rules §8, tools/phone_travel.py): every part's travel at 270 px wide
    ex = [eyes(c)[0] for c in np.arange(0, N, 0.5)]; ey = [eyes(c)[1] for c in np.arange(0, N, 0.5)]
    parts = [("salesman along the cord", PLEN), ("salesman into the parlour", RUG_X - DOOR_X),
             ("door leaf (53 px, edge-on and back)", 53.0), ("eye roll", float(np.hypot(max(ex) - min(ex), max(ey) - min(ey)))),
             ("handset swing", max(abs(handset(c)) for c in np.arange(0, N, 0.25))), ("top-hat lean", LEAN_PX + 12),
             ("horn gulp", 330 * 0.14), ("hat flight", float(np.hypot(HAT_HOME[0] - EARPIECE[0], HAT_HOME[1] - EARPIECE[1]))),
             ("hero leaflet", 270.0)]
    lines, small = feed_report(parts, 1080)
    for s in small: bad.append("under the phone floor: %s" % s)
    return bad, lines


if __name__ == "__main__":
    bad, lines = check()
    for line in bad:
        print("FAIL", line)
    for line in lines:
        print("  " + line)
    print("lump %.1f (home %.1f)  door %.1f  power %.3f" % (lump(0), S_HOME, door(0), _P))
    sys.exit(1 if bad else 0)


ZOOM_C = (700.0, 1580.0)   # v05: the push is about the title's height (the table under the letters barely moves)
def zoom(c):
    """v05: a slow push into the gulp - 1.0 to 1.04 over 165-196, held while the horn swallows the hat, back to 1.0 by
    220, before the launch. Frame 0 is at 1.0 (the thumbnail)."""
    c = wrap(c)
    if 165 <= c < 196: return 1 + 0.04 * ss((c - 165) / 31)
    if 196 <= c < 207: return 1.04
    if 207 <= c < 220: return 1 + 0.04 * (1 - ss((c - 207) / 13))
    return 1.0
