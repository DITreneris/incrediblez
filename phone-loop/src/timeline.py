"""COLD CALL clock: 225 frames = five bars of 3/4 at 120 BPM (45 a bar, 15 a beat). c may be fractional (60 fps).

A seamless loop of actions (rules-loops §0, kind 1 and 3): the salesman makes one round trip a loop, and
every state he changes is changed back on screen (the door spins shut, the brochures are sucked out with him,
the coughed pamphlet leaves the frame, top-hat stands up again). Frame 0 is the painting: him in the window,
rising (the launch is 20 frames before the seam, so the seam is mid-flight, not a hit).

Bar 1 (0-44)    he shoots up the rest of the cord and arrives at the door (20); the door spins open by 30 (the
                first joke inside 1.0 s); he rolls into the parlour.
Bar 2 (45-89)   the pitch: the briefcase snaps open, a fan of brochures over the rug and the paper; the reader
                turns a page; the face's eyes roll up and across.
Bar 3 (90-134)  the revolving door spins on and sucks him and every brochure back out (88-100); he falls down
                the cord upside down (100-126), past the window; clunk into the phone, the handset jumps.
Bar 4 (135-179) the earpiece coughs out one pamphlet; it flutters off the left edge, above the title, by 172.
Bar 5 (180-224) top-hat leans in on tiptoe and shouts; the horn gulps; he is fired up the cord at 205.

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
RUG_X = 470.0
TITLE_TOP = 1600.0     # COLD CALL's box starts below this on the table front (78-92 px Cinzel)
T_LAUNCH = 205.0; T_ARRIVE = 20.0; T_EJECT = 100.0; T_LAND = 126.0
UP = (T_ARRIVE - T_LAUNCH) % N                       # 40 frames of flight
_P = np.log(1 - S_HOME / PLEN) / np.log(1 - ((-T_LAUNCH) % N) / UP)   # the seam crosses the painting's spot


def ss(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def wrap(c):
    return c % N


def lump(c):
    """arclength of the salesman along the cord (0 in the phone, PLEN at the door)."""
    c = wrap(c)
    t = (c - T_LAUNCH) % N
    if t <= UP:                                         # fired up: fast out of the phone, slowing at the door
        return PLEN * (1 - (1 - t / UP) ** _P)
    if c < T_EJECT:
        return PLEN
    if c < T_LAND:                                      # dropped: gravity
        return PLEN * (1 - ((c - T_EJECT) / (T_LAND - T_EJECT)) ** 2)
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


def brochures(c):
    """0 shut briefcase, 1 the full fan out over the rug; back to 0 as the door sucks them out."""
    c = wrap(c)
    if 55 <= c < 64: return ss((c - 55) / 9)
    if 64 <= c < 88: return 1.0
    if 88 <= c < 98: return 1 - ss((c - 88) / 10)
    return 0.0


def page(c):
    c = wrap(c); return ss((c - 66) / 12) if 66 <= c < 78 else 0.0      # 0 -> 1 is one page; a new page is the same picture


def eyes(c):
    """iris offset (dx, dy) from the painting, which looks hard left. The roll goes up and across (60 px)."""
    c = wrap(c)
    if 22 <= c < 34:                                 # a glance up toward the door
        k = np.sin(np.pi * (c - 22) / 12); return (-4 * k, -9 * k)
    if 58 <= c < 84:                                 # the roll: up under the lid, across, down tired
        u = (c - 58) / 26
        return (60 * np.sin(np.pi * u) ** 0.8, -24 * np.sin(2 * np.pi * min(u, 0.5)) * (u < 0.5) - 6 * np.sin(np.pi * u))
    if T_EJECT <= c < T_LAND + 6:                    # follow him down
        k = np.sin(np.pi * (c - T_EJECT) / (T_LAND + 6 - T_EJECT)); return (-6 * k, 14 * k)
    return (0.0, 0.0)


def handset(c):
    """earpiece lift in px: the landing clunk throws it, it bounces twice; the ring rattles it while top-hat shouts."""
    c = wrap(c)
    if T_LAND <= c < T_LAND + 16:
        u = c - T_LAND
        return 40 * abs(np.sin(np.pi * u / 8)) * np.exp(-max(u - 4, 0) / 6)    # the first bounce to full height
    if 192 <= c < 206:
        return 3 * np.sin(2 * np.pi * (c - 192) / 2.5) * np.sin(np.pi * (c - 192) / 14)
    return 0.0


def pamphlet(c):
    """the coughed-out leaflet: (x, y, alive) from the earpiece mouth off the left edge."""
    c = wrap(c)
    if not (132 <= c < 172): return (float("nan"), float("nan"), 0.0)
    u = (c - 132) / 40
    x = 262 - 330 * u - 14 * np.sin(6 * u)
    y = 1352 - 110 * np.sin(np.pi * min(u * 1.6, 0.5)) + 150 * u ** 1.6 + 16 * np.sin(9 * u)
    return (x, y, 1.0)


LEAN_PX = 40.0          # frame 5's lean is 17 px at 1080 (4 px on a phone): pushed to 40, with a tiptoe hop


def lean(c):
    """top-hat: 0 upright (the painting), 1 leant into the horn by LEAN_PX."""
    c = wrap(c)
    if 182 <= c < 196: return ss((c - 182) / 14)
    if 196 <= c < 207: return 1.0
    if 207 <= c < 222: return 1 - ss((c - 207) / 15)
    return 0.0


def hop(c):
    c = wrap(c); return 12 * np.sin(np.pi * (c - 194) / 12) if 194 <= c < 206 else 0.0


def gulp(c):
    """the horn's swell: 1 as painted; up to +14 % (about 46 px on its 330 px mouth), a snap back with a bounce."""
    c = wrap(c)
    if 190 <= c < 199: return 1 + 0.14 * ss((c - 190) / 9)
    if 199 <= c < 214:
        u = (c - 199) / 15; return 1 + 0.14 * np.cos(np.pi * u * 1.5) * np.exp(-3 * u) * (1 - u)
    return 1.0


CHANNELS = [("lump", lump), ("upside_down", upside_down), ("brochures", brochures), ("page", page),
            ("eye_x", lambda c: eyes(c)[0]), ("eye_y", lambda c: eyes(c)[1]), ("handset", handset),
            ("lean", lean), ("hop", hop), ("gulp", gulp)]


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
        if abs(float(fn(0)) - rest) > 1e-6: bad.append("frame 0: %s is %.3f, not the painting" % (name, fn(0)))
    if door(0) != 0: bad.append("frame 0: the door is not shut")
    # nothing is left behind: every state he changes is back by the last frame
    for name, fn in [("brochures", brochures), ("page", page), ("lean", lean)]:
        if abs(float(fn(N - 1)) - float(fn(0))) > 0.02: bad.append("%s is not back by frame %d" % (name, N - 1))
    if pamphlet(N - 1)[2] or pamphlet(0)[2]: bad.append("the pamphlet is still on screen at the seam")
    # no hit on frame 0: the launch and the shout land before the seam (§8)
    if not (180 <= T_LAUNCH <= N - 10): bad.append("the launch is not inside the last bar, before the seam")
    # the first joke by 0:01: the door is at least two thirds open by frame 30
    if door(30) < 60: bad.append("the door is not open by 1.0 s (%.0f deg at frame 30)" % door(30))
    # nothing moves under the title: the pamphlet leaves the frame above the table front
    for c in np.arange(132, 172, 0.5):
        x, y, a = pamphlet(c)
        if a and y > TITLE_TOP - 40: bad.append("the pamphlet crosses the title at frame %.1f (y %.0f)" % (c, y))
        if a and x > 270 and c > 140: bad.append("the pamphlet drifts right toward the phone at frame %.1f" % c)
    if pamphlet(171.5)[0] > -40: bad.append("the pamphlet has not left the frame by 172 (x %.0f)" % pamphlet(171.5)[0])
    # the phone floor (rules §8, tools/phone_travel.py): every part's travel at 270 px wide
    ex = [eyes(c)[0] for c in np.arange(0, N, 0.5)]; ey = [eyes(c)[1] for c in np.arange(0, N, 0.5)]
    parts = [("salesman along the cord", PLEN), ("salesman into the parlour", RUG_X - DOOR_X),
             ("door leaf (53 px, edge-on and back)", 53.0), ("eye roll", float(np.hypot(max(ex) - min(ex), max(ey) - min(ey)))),
             ("handset jump", max(handset(c) for c in np.arange(0, N, 0.25))), ("top-hat lean", LEAN_PX + 12),
             ("horn gulp", 330 * 0.14), ("pamphlet", 330.0)]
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
