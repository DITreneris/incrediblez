#!/usr/bin/env python3
"""PAIN: a puppet built from two stills, not a morph of sixteen.

  build/A_1080.png  the master: knife up, bell, striker, red thread, rope, crank knob
  build/P_1080.png  the same cabinet with the moving parts taken out (src/prep.py aligns it)

The picture is the master everywhere except behind the parts that move, where the clean plate
shows through. The knife, the bell, the striker, the index finger and the crank knob are cut out
of the master and turned about their own pins; the rope and the thread are drawn, because a drawn
cord can hang and go taut and a cut-out cannot. The wheel face is the clean plate's, turning.
All of it follows src/timeline.py, so frame 225 is frame 0.

    python3 src/rig.py --stills          # check stills only
    python3 src/rig.py --size 1080       # build/f/f000.png ... f224.png
"""
import argparse, os, subprocess, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

W, H, N = 1080, 1920, TL.N
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fonts", "Cinzel.ttf")

RING = (922.0, 800.0)             # the knife turns on its ring
ATT = (911.0, 817.0)              # where the rope is tied to the ring
CEN = (528.0, 1396.0)             # wheel face centre
HUBC = (537.0, 1397.0)            # brass hub (does not turn)
RK = 165.0                        # wheel centre -> crank knob
KNOB0 = (448.0, 1540.0)           # the knob in the master
FPIV = (378.0, 966.0)             # index finger: the knuckle pin it bends at
FKNOT = (148.0, 874.0)            # top of the thread's knot on the fingertip
SPIV = (400.0, 489.0)             # striker: foot of its post
SKNOT = (392.0, 431.0)            # the thread's knot on the striker post
BPIV = (540.0, 283.0)             # bell: top of its ring
LOBES = ((290.0, 530.0), (790.0, 530.0))     # each half of the brain swells from where it sits on the tray
SWELL = 0.08                                 # v02: was 0.045; no cold viewer saw the flinch at phone size
DIM = 0.24                                   # the dark wood darkens this much while the brain flinches (0 = off); hand, brass and cut-outs keep their light
SHADOW = 0.32                                # the knife's shadow on the panel and the hand (0 = off)
LONG_DROP = True                             # the drop falls past the tray and the plate onto the blade (False = into the tray)
BBOX = (170, 70, 910, 566)                  # x0, y0, x1, y1 around the brain
DROP_AT = (453.0, 500.0)                     # the one point on the edge of the left lobe where the drop forms
DROP_LAND = 583.0                            # top of the tray's brass rail, where it lands
PULLEY = [(145.0, 560.0), (145.0, 500.0), (156.0, 462.0), (196.0, 444.0), (260.0, 440.0)]   # the thread's way round

_far = np.array(CEN) - np.array(RING); _far /= np.hypot(*_far)
A_FAR = float(np.arctan2(_far[1], _far[0]))                       # screen angle of the far point from the centre


def knob_at(c):
    a = A_FAR + 2 * np.pi * TL.turns(c)                           # y is down, so growing angle = clockwise
    return np.array([CEN[0] + RK * np.cos(a), CEN[1] + RK * np.sin(a)])


def _knob_phase(deg):
    a = A_FAR + np.radians(deg)
    return np.array([CEN[0] + RK * np.cos(a), CEN[1] + RK * np.sin(a)])


ROPE_L = float(np.hypot(*(_knob_phase(TL.WIN) - np.array(ATT))))  # taut exactly where the stroke begins


def rot(p, piv, deg):
    """Turn point p about piv by deg, clockwise on screen."""
    t = np.radians(deg); d = np.array(p, float) - np.array(piv, float)
    return np.array([piv[0] + d[0] * np.cos(t) - d[1] * np.sin(t), piv[1] + d[0] * np.sin(t) + d[1] * np.cos(t)])


def bl(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def poly_mask(pts, grow=0, feather=1.2):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
    if grow:
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
    return bl(m.astype(np.float32) / 255, feather)


class Sprite:
    """A cut-out on its own small canvas, turned about a pin."""
    def __init__(self, img, alpha, box, piv):
        x0, y0, x1, y1 = box
        self.box, self.piv = box, piv
        self.img = img[y0:y1, x0:x1].copy()
        self.a = alpha[y0:y1, x0:x1].copy()

    def draw(self, f, deg, shift=(0.0, 0.0)):
        x0, y0, x1, y1 = self.box
        M = cv2.getRotationMatrix2D((self.piv[0] - x0, self.piv[1] - y0), -deg, 1.0)
        M[0, 2] += shift[0]; M[1, 2] += shift[1]
        im = cv2.warpAffine(self.img, M, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        a = cv2.warpAffine(self.a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None]
        f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + im * a
        return a


def cast(f, sp, deg, k, off=(9, 15), soft=7.0):
    """The cut-out's shadow on whatever is behind it."""
    if k <= 0:
        return
    x0, y0, x1, y1 = sp.box
    M = cv2.getRotationMatrix2D((sp.piv[0] - x0, sp.piv[1] - y0), -deg, 1.0)
    M[0, 2] += off[0]; M[1, 2] += off[1]
    a = cv2.warpAffine(sp.a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    f[y0:y1, x0:x1] *= (1 - k * bl(a, soft))[..., None]


BELL = [(531, 283), (549, 283), (560, 296), (556, 312), (548, 318), (575, 326), (590, 336), (603, 380), (618, 430), (642, 452),
        (644, 462), (628, 474), (590, 482), (530, 483), (490, 478), (470, 466), (469, 456), (492, 430), (506, 380), (512, 338),
        (522, 326), (533, 318), (524, 310), (521, 296)]
STRIKER = [(392, 374), (411, 374), (411, 382), (446, 383), (452, 374), (466, 369), (480, 374), (486, 388), (480, 402), (466, 407),
           (452, 402), (446, 394), (411, 396), (411, 416), (418, 420), (420, 444), (411, 448), (409, 494), (392, 494), (391, 448),
           (380, 444), (378, 420), (392, 416)]
ROPE_A = [(912, 818), (905, 860), (880, 960), (865, 1050), (848, 1130), (820, 1220), (780, 1310), (730, 1390), (690, 1440),
          (640, 1490), (580, 1530), (520, 1550), (470, 1548)]
THREAD_A = [(148, 905), (146, 560), (146, 500), (158, 462), (196, 445), (300, 438), (400, 432)]


def load(credit=True):
    A = cv2.imread("build/A_1080.png").astype(np.float32)
    P = cv2.imread("build/P_1080.png").astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.abs(bl(A, 1.5) - bl(P, 1.5)).mean(2)

    # ---- the clean plate loses its own ring under the bell (the bell brings the master's)
    pm = np.zeros((H, W), np.uint8); cv2.circle(pm, (551, 309), 25, 255, -1); pm[:288] = 0
    P8 = cv2.inpaint(np.clip(P, 0, 255).astype(np.uint8), pm, 5, cv2.INPAINT_TELEA).astype(np.float32)
    k = bl(pm.astype(np.float32) / 255, 2)[..., None]
    P = P * (1 - k) + P8 * k

    # ---- cut-outs from the master
    # knife: bright against dark wood, so the difference to the clean plate is its outline
    lumA = bl(A, 1.2).max(2)
    km = ((d > 13) & (lumA > 58) & (yy > 758) & (yy < 884) & (xx > 160) & (xx < 899)).astype(np.uint8)   # not its shadow
    km[(yy > 822) & (xx > 868)] = 0                                         # not the rope
    km = cv2.morphologyEx(km, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(km, 8)
    km = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    cv2.circle(km, (int(RING[0]), int(RING[1])), 26, 1, -1)
    cv2.rectangle(km, (880, 786), (905, 814), 1, -1)
    knife_a = bl(km.astype(np.float32), 1.0)
    knife = Sprite(A, knife_a, (120, 640, 990, 960), RING)
    edge = []                                                                 # the blade's upper edge as drawn, for the drop to land on
    for x in range(300, 720, 6):
        col = np.where(knife_a[:, x] > 0.5)[0]
        if len(col):
            edge.append((x, col[0]))
    edge = np.array(edge, np.float32)
    keep = np.exp(-(((xx - 540) / 430.0) ** 2 + ((yy - 345) / 300.0) ** 2) ** 2)[..., None]   # the brain keeps its light

    bell_a = poly_mask(BELL)
    bell = Sprite(A, bell_a, (420, 250, 690, 520), BPIV)

    str_a = poly_mask(STRIKER)
    red = ((A[..., 2] > 95) & (A[..., 2] > 2.2 * A[..., 1]) & (xx > 372) & (xx < 428) & (yy > 414) & (yy < 452)).astype(np.float32)
    str_a = np.maximum(str_a, bl(cv2.dilate(red, np.ones((3, 3), np.uint8)), 1.0))
    striker = Sprite(A, str_a, (330, 330, 540, 540), SPIV)

    # index finger: ivory, from the tip to the knuckle pin, with the thread's knot and its ring
    lum = bl(A, 1.0).max(2)
    ax = np.array([-0.885, -0.465])
    side = (xx - FPIV[0]) * ax[0] + (yy - FPIV[1]) * ax[1]
    under = 953 + np.maximum(xx - 292, 0) * 0.60 - np.clip(292 - xx, 0, 200) * 0.20      # the finger's lower edge
    fm = ((lum > 80) & (side > -17) & (xx > 150) & (xx < 420) & (yy > 866) & (yy < 1004) & (yy < under)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fm, 8)
    fm = (lab == lab[900, 250]).astype(np.uint8)
    fm = cv2.morphologyEx(fm, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    cs, _ = cv2.findContours(fm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(fm, cs, -1, 1, -1)                                       # solid: joint bands and pins included
    redk = ((A[..., 2] > 90) & (A[..., 2] > 2.0 * A[..., 1]) & (xx > 118) & (xx < 186) & (yy > FKNOT[1]) & (yy < 916)).astype(np.uint8)
    loop = np.zeros((H, W), np.uint8); cv2.circle(loop, (171, 906), 11, 1, -1)
    loop &= (lum > 70).astype(np.uint8)
    fm = fm | cv2.dilate(redk, np.ones((3, 3), np.uint8)) | loop
    soft = np.clip((side + 17) / 12.0, 0, 1)                                  # the cut across the knuckle fades, so the bend has no edge
    fing_a = bl(fm.astype(np.float32), 1.0) * soft
    finger = Sprite(A, fing_a, (60, 800, 470, 1080), FPIV)

    kn = np.zeros((H, W), np.float32); cv2.circle(kn, (int(KNOB0[0]), int(KNOB0[1])), 21, 1.0, -1, cv2.LINE_AA)
    kn = bl(kn, 1.2)
    S = 30
    knob = (A[int(KNOB0[1]) - S:int(KNOB0[1]) + S, int(KNOB0[0]) - S:int(KNOB0[0]) + S].copy(),
            kn[int(KNOB0[1]) - S:int(KNOB0[1]) + S, int(KNOB0[0]) - S:int(KNOB0[0]) + S].copy())

    # ---- the plate: the master, with the clean plate behind everything that moves
    hole = np.zeros((H, W), np.float32)
    grow = lambda m, r: cv2.dilate((m > 0.3).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))).astype(np.float32)
    kd = ((d > 9) & (yy > 750) & (yy < 900) & (xx > 150) & (xx < 899)).astype(np.float32)
    hole = np.maximum(hole, grow(kd, 7))
    hole = np.maximum(hole, grow(bell_a, 9))
    hole = np.maximum(hole, grow(str_a, 8))
    cord = np.zeros((H, W), np.uint8)
    cv2.polylines(cord, [np.array(ROPE_A, np.int32)], False, 1, 34, cv2.LINE_AA)
    cv2.polylines(cord, [np.array(THREAD_A, np.int32)], False, 1, 30, cv2.LINE_AA)
    cv2.rectangle(cord, (108, 452), (220, 562), 1, -1)                       # the pulley whole, so it is one drawing
    cv2.circle(cord, (int(CEN[0]), int(CEN[1]) + 4), 197, 1, -1)             # the wheel whole
    hole = np.maximum(hole, cord.astype(np.float32))
    rd = ((d > 7) & (xx > 600) & (xx < 960) & (yy > 826) & (yy < 1640)
          & ~((xx > 440) & (xx < 892) & (yy > 880) & (yy < 1135))).astype(np.float32)   # the master's rope, wherever it runs (not the hand)
    rd = cv2.morphologyEx(rd, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    hole = np.maximum(hole, grow(rd, 9))
    hole[(xx > 899) & (xx < 950) & (yy > 770) & (yy < 826)] = 0              # the ring's own patch of bracket stays the master's
    hole = bl(hole, 3.0)[..., None]
    plate = A * (1 - hole) + P * hole
    # behind the finger there is only wood: borrow it from higher up the same panel
    fgrow = grow(bl(fm.astype(np.float32), 1.0), 9)
    fgrow[(side < -6) | ((yy > under + 2) & (xx > 285))] = 0                                                      # nothing is uncovered at the knuckle
    src = np.roll(plate, 118, axis=0)                                         # the same panel, higher up
    ring = ((grow(fgrow, 16) - fgrow) > 0) & (plate.max(2) < 75) & (src.max(2) < 75)
    rf = ring.astype(np.float32)[..., None]
    gain = (bl(plate * rf, 22) + 1e-3) / (bl(src * rf, 22) + 1e-3)            # ... brought to the tone around the hole
    filled = src * np.clip(gain, 0.5, 2.0)
    fh = bl(fgrow, 2.0)[..., None]
    plate = plate * (1 - fh) + filled * fh

    # ---- the wheel face: light stays where it is, the grain turns
    R = 176
    x0, y0 = int(CEN[0]) - R, int(CEN[1]) - R
    disc = plate[y0:y0 + 2 * R, x0:x0 + 2 * R].copy()
    dy, dx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32) - R
    rr = np.hypot(dx, dy)
    rh = np.hypot(dx - (HUBC[0] - CEN[0]), dy - (HUBC[1] - CEN[1]))
    bare = cv2.inpaint(np.clip(disc, 0, 255).astype(np.uint8), (rh < 80).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32)
    k = np.clip((80 - rh) / 10.0, 0, 1)[..., None]
    bare = disc * (1 - k) + bare * k                                          # the face without its hub: this is what turns
    light = bl(disc, 22) + 1.0
    grain = bare / (bl(bare, 22) + 1.0)
    face = np.clip((166 - rr) / 6.0, 0, 1)
    hub = np.clip((72 - rh) / 10.0, 0, 1)                                     # hub and its shadow stay put
    face = (face * (1 - hub))[..., None]

    # ---- the brain: found by its colour, so it can flinch
    Bc, Gc, Rc = plate[..., 0], plate[..., 1], plate[..., 2]
    bm = ((Rc > 92) & (Gc < 0.68 * Rc) & (Rc - Bc > 38) & (xx > BBOX[0] + 20) & (xx < BBOX[2] - 20)
          & (yy > 140) & (yy < 548)).astype(np.uint8)
    bm[(yy > 500) & (xx > 470) & (xx < 640)] = 0
    bm = cv2.morphologyEx(bm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    bm = cv2.morphologyEx(bm, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bm, 8)
    big = [i for i in range(1, n) if st[i, 4] > 8000]
    bm = np.isin(lab, big).astype(np.uint8)
    cs, _ = cv2.findContours(bm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(bm, cs, -1, 1, -1)
    brain_m = bl(bm.astype(np.float32), 2.0)[BBOX[1]:BBOX[3], BBOX[0]:BBOX[2]].copy()
    cv2.imwrite("build/_mask_brain.png", np.clip(plate * (0.3 + 0.7 * bl(bm.astype(np.float32), 2.0)[..., None]), 0, 255).astype(np.uint8)[BBOX[1]:BBOX[3], BBOX[0]:BBOX[2]])

    if credit:
        plate = credit_plate(plate)
    lum = bl(plate, 3.0).max(2)
    wood = 1 - np.clip((lum - 95) / 60.0, 0, 1)                               # only the dark panels dim
    dimmap = ((1 - keep[..., 0]) * wood)[..., None]
    cv2.imwrite("build/_mask_finger.png", np.clip(A * (0.35 + 0.65 * fing_a[..., None]), 0, 255).astype(np.uint8)[820:1040, 80:460])
    return dict(plate=plate, knife=knife, bell=bell, striker=striker, finger=finger, knob=knob, S=S,
                grain=grain, light=light, face=face, R=R, brain_m=brain_m, edge=edge, dimmap=dimmap)


def hang(p0, p1, L, n=70):
    """A cord of length L hanging between two points (a catenary); straight when it is taut."""
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    if p0[0] > p1[0]:
        return hang(p1, p0, L, n)[::-1]
    h = p1[0] - p0[0]; v = -(p1[1] - p0[1])                                   # y up
    d = np.hypot(h, v)
    if L <= d + 0.5 or h < 2:
        return np.linspace(p0, p1, n)
    k = np.sqrt(L * L - v * v) / h                                            # = sinh(x)/x, x = h/2a
    lo, hi = 1e-6, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if np.sinh(mid) / mid < k:
            lo = mid
        else:
            hi = mid
    a = h / (2 * lo)
    xm = (p0[0] + p1[0]) / 2 - a * np.arctanh(v / L)
    c0 = -p0[1] - a * np.cosh((p0[0] - xm) / a)
    xs = np.linspace(p0[0], p1[0], n)
    ys = -(a * np.cosh((xs - xm) / a) + c0)
    return np.stack([xs, ys], 1)


def smooth(pts, n=12):
    """Catmull-Rom through the points."""
    P = np.array(pts, float); P = np.vstack([P[0], P, P[-1]]); out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * P[i]) + (-P[i - 1] + P[i + 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t
                              + (-P[i - 1] + 3 * P[i] - 3 * P[i + 1] + P[i + 2]) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def cord(img, pts, width, body, shade, twist, step, shadow=0.35, off=(5, 4), hl=None):
    """A twisted cord along a polyline, with its shadow on the wall behind."""
    pts = np.asarray(pts, np.float32)
    x0 = int(max(0, pts[:, 0].min() - 24)); x1 = int(min(W, pts[:, 0].max() + 24))
    y0 = int(max(0, pts[:, 1].min() - 24)); y1 = int(min(H, pts[:, 1].max() + 24))
    q = pts - np.array([x0, y0], np.float32)
    S = 8                                                                     # sub-pixel positions: no stair-stepping as it moves
    qi = np.round(q * S).astype(np.int32)
    lay = np.zeros((y1 - y0, x1 - x0), np.float32); col = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    cv2.polylines(lay, [qi], False, 1.0, width, cv2.LINE_AA, 3)
    cv2.polylines(col, [qi], False, body, width, cv2.LINE_AA, 3)
    seg = np.diff(q, axis=0); sl = np.hypot(seg[:, 0], seg[:, 1]) + 1e-6
    u = seg / sl[:, None]; nrm = np.stack([-u[:, 1], u[:, 0]], 1)
    side = q[:-1] + nrm * (width * 0.24)
    cv2.polylines(col, [np.round(np.vstack([side, q[-1] + nrm[-1] * (width * 0.24)]) * S).astype(np.int32)], False, shade,
                  max(2, width // 3), cv2.LINE_AA, 3)
    cum = np.concatenate([[0], np.cumsum(sl)])
    hw = width * 0.46
    for t in np.arange(step / 2, cum[-1], step):
        i = min(int(np.searchsorted(cum, t)) - 1, len(seg) - 1)
        c = q[i] + u[i] * (t - cum[i])
        a = c - nrm[i] * hw - u[i] * hw * 0.6; b = c + nrm[i] * hw + u[i] * hw * 0.6
        cv2.line(col, tuple(np.round(a * S).astype(int)), tuple(np.round(b * S).astype(int)), twist, 1, cv2.LINE_AA, 3)
    if hl is not None:                                                         # a thin catch-light on the lit side
        top = np.vstack([q[:-1] - nrm * (width * 0.28), q[-1] - nrm[-1] * (width * 0.28)])
        cv2.polylines(col, [np.round(top * S).astype(np.int32)], False, hl, 1, cv2.LINE_AA, 3)
    lay = bl(lay, 0.8)[..., None]; col = bl(col, 0.7)
    reg = img[y0:y1, x0:x1]
    if shadow:
        sh = bl(np.roll(lay[..., 0], off, (0, 1)), 3)[..., None]
        reg *= (1 - shadow * sh)
    img[y0:y1, x0:x1] = reg * (1 - lay) + col * lay


def frame(c, K):
    f = K["plate"].copy()
    u = TL.turns(c)
    kd, fd, sd, bd = TL.knife(c), TL.finger(c), TL.striker(c), TL.bell(c)

    e = TL.brain(c)
    if DIM and e > 0.004:
        f *= 1 - DIM * e * K["dimmap"]
    flinch(f, K, e)

    # the wheel face turns under fixed light
    R = K["R"]; x0, y0 = int(CEN[0]) - R, int(CEN[1]) - R
    M = cv2.getRotationMatrix2D((R, R), -360.0 * u, 1.0)
    g = cv2.warpAffine(K["grain"], M, (2 * R, 2 * R), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    reg = f[y0:y0 + 2 * R, x0:x0 + 2 * R]
    f[y0:y0 + 2 * R, x0:x0 + 2 * R] = reg * (1 - K["face"]) + g * K["light"] * K["face"]
    kp = knob_at(c)
    S = K["S"]; ki, ka = K["knob"]
    M = np.float32([[1, 0, kp[0] - KNOB0[0]], [0, 1, kp[1] - KNOB0[1]]])
    bx, by = int(KNOB0[0]) - S, int(KNOB0[1]) - S
    ix, iy = int(np.floor(kp[0] - KNOB0[0])), int(np.floor(kp[1] - KNOB0[1]))
    Mf = np.float32([[1, 0, kp[0] - KNOB0[0] - ix], [0, 1, kp[1] - KNOB0[1] - iy]])
    im = cv2.warpAffine(ki, Mf, (2 * S, 2 * S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(ka, Mf, (2 * S, 2 * S), flags=cv2.INTER_LINEAR)[..., None]
    sh = np.zeros((H, W), np.float32)
    cv2.circle(sh, (int(kp[0]) + 5, int(kp[1]) + 6), 20, 1.0, -1, cv2.LINE_AA)
    f[by + iy - 14:by + iy + 2 * S + 14, bx + ix - 14:bx + ix + 2 * S + 14] *= \
        (1 - 0.38 * bl(sh, 5)[by + iy - 14:by + iy + 2 * S + 14, bx + ix - 14:bx + ix + 2 * S + 14])[..., None]
    reg = f[by + iy:by + iy + 2 * S, bx + ix:bx + ix + 2 * S]
    f[by + iy:by + iy + 2 * S, bx + ix:bx + ix + 2 * S] = reg * (1 - al) + im * al

    # finger (it bends down, so counter-clockwise), bell, striker
    K["finger"].draw(f, -fd)
    jit, flash = TL.bell_fx(c)
    ba = K["bell"].draw(f, -bd - jit)
    if flash > 0:                                                             # the struck rim catches the light
        mc = rot((556.0, 468.0), BPIV, -bd - jit)
        ring = np.zeros((H, W), np.float32)
        cv2.ellipse(ring, (int(mc[0]), int(mc[1]) - 4), (80, 10), -bd - jit, 190, 350, 1.0, 3, cv2.LINE_AA)   # the lit front lip only
        bx0, by0, bx1, by1 = K["bell"].box
        inside = cv2.erode(ba[..., 0], np.ones((7, 7), np.uint8))
        ring[by0:by1, bx0:bx1] *= inside; ring[:by0] = 0; ring[by1:] = 0; ring[:, :bx0] = 0; ring[:, bx1:] = 0
        f += bl(ring, 1.2)[..., None] * np.array([60, 120, 165], np.float32) * flash
        f[by0:by1, bx0:bx1] *= (1 + 0.16 * flash * ba)                       # the whole bell brightens for a moment
    K["striker"].draw(f, sd)
    tg = min(((c - rr_) % N for rr_ in TL.RELEASES))                       # the ball catches the light as it snaps in
    gl = float(np.exp(-((tg - 1.6) / 1.1) ** 2)) if tg < 5 else 0.0
    if gl > 0.02:
        bc = rot((466.0, 388.0), SPIV, sd)
        gy, gx = np.mgrid[330:470, 380:560].astype(np.float32)
        g = np.exp(-(((gx - bc[0] + 6) ** 2 + (gy - bc[1] + 6) ** 2) / (2 * 6.0 ** 2)))
        f[330:470, 380:560] += g[..., None] * np.array([120, 190, 235], np.float32) * 0.8 * gl

    # the pulley turns with the thread: the fingertip's travel round a 42 px wheel (bracket and axle cap stay)
    PC, PR = (172.0, 508.0), 41
    pa = -np.degrees(np.radians(max(fd, -3.0)) * 248.0 / PR)
    y0p, x0p = int(PC[1]) - 48, int(PC[0]) - 48
    crop = f[y0p:y0p + 96, x0p:x0p + 96].copy()
    if "pdisc" not in K:                                                      # the disc's own face, without the fixed bracket and cap
        src = np.clip(K["plate"][y0p:y0p + 96, x0p:x0p + 96], 0, 255).astype(np.uint8)
        hole = np.zeros((96, 96), np.uint8)
        cv2.rectangle(hole, (118 - x0p, 498 - y0p), (190 - x0p, 540 - y0p), 255, -1)     # bracket and the shadow it casts
        cv2.circle(hole, (176 - x0p, 510 - y0p), 22, 255, -1)
        ring_ = np.zeros((96, 96), np.uint8); cv2.circle(ring_, (int(PC[0]) - x0p, int(PC[1]) - y0p), PR + 2, 255, -1)
        hole &= ring_
        opp = cv2.warpAffine(src, cv2.getRotationMatrix2D((PC[0] - x0p, PC[1] - y0p), 180, 1.0), (96, 96), flags=cv2.INTER_CUBIC)   # the clean far side of the same disc
        hf = bl(hole.astype(np.float32) / 255, 2.0)[..., None]
        K["pdisc"] = src.astype(np.float32) * (1 - hf) + opp.astype(np.float32) * hf
    M = cv2.getRotationMatrix2D((PC[0] - x0p, PC[1] - y0p), -pa, 1.0)
    disc = cv2.warpAffine(K["pdisc"], M, (96, 96), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    for k_ in (0, 1):                                                         # two rivets on its face show the turn
        ang = np.radians(pa + 25 + 180 * k_)
        p_ = (int(round((PC[0] - x0p + 29 * np.cos(ang)) * 4)), int(round((PC[1] - y0p + 29 * np.sin(ang)) * 4)))
        cv2.circle(disc, p_, 14, (26, 52, 82), -1, cv2.LINE_AA, 2); cv2.circle(disc, (p_[0] - 4, p_[1] - 4), 6, (120, 170, 210), -1, cv2.LINE_AA, 2)
    mk = np.zeros((96, 96), np.float32)
    cv2.circle(mk, (int(PC[0]) - x0p, int(PC[1]) - y0p), PR, 1.0, -1, cv2.LINE_AA)
    cv2.rectangle(mk, (122 - x0p, 501 - y0p), (179 - x0p, 527 - y0p), 0.0, -1)
    cv2.circle(mk, (173 - x0p, 505 - y0p), 15, 0.0, -1, cv2.LINE_AA)
    mk = bl(mk, 0.8)[..., None]
    f[y0p:y0p + 96, x0p:x0p + 96] = crop * (1 - mk) + disc * mk

    # the red thread: fingertip knot, up and round the pulley, across to the striker post.
    # It sags a little at rest, pulls dead straight while the finger is pressed, and whips when let go.
    a = rot(FKNOT, FPIV, -fd); b = rot(SKNOT, SPIV, sd)
    bow = TL.thread_bow(c); s_ = np.linspace(0, 1, 12)[:, None]
    p_top = np.array(PULLEY[0], float)
    up = (a + [0, 4]) * (1 - s_) + p_top * s_
    up[:, 0] += bow * np.sin(np.pi * s_[:, 0])
    p_end = np.array(PULLEY[-1], float)
    across = p_end * (1 - s_) + b * s_
    across[:, 1] += 0.6 * bow * np.sin(np.pi * s_[:, 0])
    path = smooth([p for p in up] + [np.array(p) for p in PULLEY[1:-1]] + [p for p in across])
    cord(f, path, 8, (38, 30, 186), (22, 14, 104), (20, 12, 92), 5.0, shadow=0.38, off=(4, 4), hl=(110, 110, 235))

    cast(f, K["knife"], kd, SHADOW)
    K["knife"].draw(f, kd)
    blood(f, c, K)

    # the rope: hangs slack, and is a straight line while it pulls
    att = rot(ATT, RING, kd)
    pts = hang(kp, att, ROPE_L)
    t = TL.since_slack(c)
    if t < 40:                                                                # let go, the slack rope swings and settles
        sway = 15.0 * np.exp(-t / 11.0) * np.sin(2 * np.pi * t / 13.0) * (1 - TL.sstep(25, 40, t))
        pts = pts.copy(); pts[:, 0] += sway * np.sin(np.pi * np.linspace(0, 1, len(pts)))
    cord(f, pts, 10, (150, 196, 226), (96, 136, 172), (88, 122, 156), 7.0, shadow=0.5, off=(9, 11))   # v03: a clearer shadow, so it sits in front of the wheel
    return np.clip(f, 0, 255).astype(np.uint8)


def _lobe(p, e):
    k = 1 + SWELL * e                                                         # forward of flinch()'s map, left of the middle
    return np.array([LOBES[0][0] + (p[0] - LOBES[0][0]) * k, LOBES[0][1] + (p[1] - LOBES[0][1]) * k])


def flinch(f, K, e):
    """The brain clenches: each half swells up and in towards the bell, and flushes."""
    if e < 0.004:
        return
    x0, y0, x1, y1 = BBOX
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    k = 1 + SWELL * e
    t = np.clip((xx - 500) / 80.0, 0, 1); t = t * t * (3 - 2 * t)             # one smooth map, so the halves do not tear where they meet
    ax = LOBES[0][0] + (LOBES[1][0] - LOBES[0][0]) * t; ay = np.float32(LOBES[0][1])
    mx = ax + (xx - ax) / k - x0; my = ay + (yy - ay) / k - y0
    reg = f[y0:y1, x0:x1]
    w = cv2.remap(reg, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.remap(K["brain_m"], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[..., None]
    w = w * (1 + e * np.array([-0.10, -0.12, 0.07], np.float32))
    f[y0:y1, x0:x1] = reg * (1 - m) + w * m


def _ss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


T_FORM, T_NECK, T_SNAP = 2.0, 10.0, 15.0
T_FALL = 8.0 if LONG_DROP else 5.0     # frames after the ding: it beads, stretches, lets go; and how long it falls
DROP_R = 10.0


def blade_at(K, deg, x):
    """Where the blade's upper edge is, at column x, with the knife at this angle."""
    t = np.radians(deg); d = K["edge"] - np.array(RING, np.float32)
    px = RING[0] + d[:, 0] * np.cos(t) - d[:, 1] * np.sin(t); py = RING[1] + d[:, 0] * np.sin(t) + d[:, 1] * np.cos(t)
    o = np.argsort(px)
    return float(np.interp(x, px[o], py[o]))


def blood(f, c, K):
    """One drop per ding, as liquid: it beads at one point on the edge of the left lobe, grows, sags
    on a thinning neck, lets go, rounds up and falls faster and faster, flattens on the brass rail
    with two specks of spatter, and leaves a wet mark that dries before the next. Drawn four times
    oversize as a blurred field with a threshold, so neck and bead join the way liquid does."""
    t = TL.drop(c)
    if t is None or t < T_FORM:
        return
    att = _lobe(DROP_AT, TL.brain(c))
    x0, y0, x1, y1 = 380, 460, 540, (900 if LONG_DROP else 620)
    S = 4
    Hh, Ww = (y1 - y0) * S, (x1 - x0) * S
    fld = np.zeros((Hh, Ww), np.float32)
    q = lambda p: (int(round((p[0] - x0) * S * 8)), int(round((p[1] - y0) * S * 8)))
    disc = lambda p, r, v=1.0: cv2.circle(fld, q(p), max(1, int(round(r * S * 8))), v, -1, cv2.LINE_AA, 3)
    body = None; flat = None
    hang = DROP_R + 11.0                                                       # how far the bead sags before the neck gives
    dropx = DROP_AT[0] + 0.6
    c_land = c - t + T_SNAP + T_FALL                                          # the frame it arrives, and where the blade is then
    k_land = TL.knife(c_land)
    floor = blade_at(K, k_land, dropx) + 1.5 if LONG_DROP else DROP_LAND
    y_free = att[1] + hang; y_land = floor - DROP_R * 0.7
    if t < T_SNAP:
        grow = _ss(T_FORM, T_NECK, t)
        sag = _ss(T_NECK - 2, T_SNAP, t) ** 1.6
        r = 2.0 + (DROP_R - 2.0) * grow
        body = np.array([att[0] + 0.6, att[1] + r * 0.55 + (hang - DROP_R * 0.55) * sag])
        disc(att + [0, 1.5], 4.0 + 2.0 * grow * (1 - sag))                    # where it clings
        neck = 1.5 + (r * 0.85 - 1.5) * (1 - sag)
        for k in np.linspace(0, 1, 9):
            disc(att + (body - att) * k, neck + (r - neck) * k ** 3)
        disc(body, r)
        rb = r
    else:
        tf = t - T_SNAP
        back = 1 - _ss(0, 3.0, tf)                                            # what stayed behind draws back into the tissue
        if back > 0.02:
            disc(att + [0, 1.5], 4.0 * back)
        if tf < T_FALL:
            y = y_free + (y_land - y_free) * (tf / T_FALL) ** 2               # constant acceleration: the gaps grow
            wob = 1 + 0.16 * np.exp(-tf / 1.6) * np.cos(2 * np.pi * tf / 2.6) # it rings once as it rounds up
            body = np.array([att[0] + 0.6, y]); rb = DROP_R
            wob *= 1 + 0.22 * (tf / T_FALL) ** 2 * (1.0 if LONG_DROP else 0.0)     # and draws out a little as it gathers speed
            cv2.ellipse(fld, q(body), (int(DROP_R / wob * S * 8), int(DROP_R * wob * S * 8)), 0, 0, 360, 1.0, -1, cv2.LINE_AA, 3)
        else:
            tl = tf - T_FALL
            land = np.array([dropx, floor])
            tilt = 0.0
            if LONG_DROP:                                                     # the mark rides with the knife
                kd = TL.knife(c)
                land = rot(rot(land, RING, -k_land), RING, kd); tilt = kd
            sq = _ss(0, 2.0, tl)
            dry = 1 - _ss(8.0, TL.DROP_LIFE - T_SNAP - T_FALL, tl)
            if dry <= 0.01:
                return
            flat = (land, DROP_R * (1 + 0.9 * sq), DROP_R * (1 - 0.72 * sq), dry)
            cv2.ellipse(fld, q(land - [0, DROP_R * (1 - 0.72 * sq) * 0.6]), (int(flat[1] * S * 8), max(8, int(flat[2] * S * 8))), tilt, 0, 360,
                        1.0, -1, cv2.LINE_AA, 3)
            if tl < 4.0:                                                      # two specks, low and short
                for sx, vx, vy in ((-1, 4.6, 4.4), (1, 3.8, 3.4)):
                    p = land + [sx * (DROP_R + vx * tl), -(vy * tl - 0.85 * tl * tl) - 1.5]
                    if p[1] <= land[1]:
                        disc(p, 2.6 * (1 - tl / 5.0))
    fld = cv2.GaussianBlur(fld, (0, 0), 2.0 * S)
    al = np.clip((fld - 0.42) / 0.14, 0, 1)
    al = al * al * (3 - 2 * al)
    depth = cv2.GaussianBlur(al, (0, 0), 3.4 * S)                             # thick in the middle, thin at the rim
    col = np.zeros((Hh, Ww, 3), np.float32) + np.array([16, 8, 58], np.float32)             # dark burgundy
    opac = al * (0.50 + 0.44 * np.clip(depth * 1.35, 0, 1))                   # the rim lets the wood through
    dry = 1.0
    if flat is not None:
        dry = flat[3]
        opac *= 0.25 + 0.75 * dry
    if body is not None:
        yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
        bx, by = (body[0] - x0) * S, (body[1] - y0) * S
        # light comes from upper left: a small warm glint there, and the light that passed through pooling low on the far side
        g = np.exp(-(((xx - bx + rb * 0.36 * S) ** 2 + (yy - by + rb * 0.40 * S) ** 2) / (2 * (rb * 0.17 * S) ** 2)))
        p = np.exp(-(((xx - bx - rb * 0.30 * S) ** 2 + (yy - by - rb * 0.38 * S) ** 2) / (2 * (rb * 0.34 * S) ** 2)))
        col += p[..., None] * np.array([14, 10, 62], np.float32) * al[..., None]
        col += g[..., None] * np.array([70, 120, 170], np.float32) * 0.75 * al[..., None]
    elif flat is not None:
        yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
        bx, by = (flat[0][0] - x0) * S, (flat[0][1] - y0) * S
        g = np.exp(-(((xx - bx + flat[1] * 0.4 * S) ** 2) / (2 * (flat[1] * 0.3 * S) ** 2) + ((yy - by + flat[2] * 0.9 * S) ** 2) / (2 * (0.9 * S) ** 2)))
        col += g[..., None] * np.array([60, 100, 140], np.float32) * 0.5 * dry * al[..., None]
    col = cv2.resize(col * opac[..., None], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)   # premultiplied
    a = cv2.resize(opac, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None]
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + col


def credit_plate(img, cx=540, cy=688, text="PROMPTANATOMY.APP"):
    """The maker's plate (see docs/rules-loops.md): Prompt Anatomy built the machine, so the name is
    a part of it. Oxidised brass, two rivets, engraved Roman capitals, on the panel between the
    brain's tray and the knife. Painted into the plate once, so it cannot drift or flicker."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rng = np.random.default_rng(11)
    f = ImageFont.truetype(FONT, 21); tr = 2.2
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]
    tw = sum(ws) + tr * (len(text) - 1)
    pw, ph = int(tw + 46), 38
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    under = cv2.GaussianBlur(img[y0:y0 + ph, x0:x0 + pw].mean(2), (0, 0), 14)
    light = 0.80 + 0.20 * under / (under.mean() + 1e-6)
    mott = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 5)
    mott = mott / (np.abs(mott).max() + 1e-6)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 0.8) * 0.05
    tone = (0.92 + 0.14 * mott + fine) * light * (1.06 - 0.16 * yy / ph)
    brass = np.stack([52 * tone, 88 * tone, 126 * tone], 2)
    green = np.clip(mott - 0.35, 0, 1)[..., None] * 0.55
    brass = brass * (1 - green) + np.array([58, 84, 70], np.float32) * green * light[..., None]
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 3, fill=255)
    al = np.asarray(m).astype(np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(3.0))).astype(np.float32) / 255
    brass *= (0.50 + 0.50 * np.clip(inner * 1.25, 0, 1))[..., None]
    brass[1, 3:-3] *= 1.35; brass[2:-2, 1] *= 1.2
    brass[-2, 3:-3] *= 0.6; brass[2:-2, -2] *= 0.7
    t = Image.new("L", (pw, ph), 0); d = ImageDraw.Draw(t)
    x = (pw - tw) / 2
    for ch, w in zip(text, ws):
        d.text((x, ph / 2 - 15), ch, font=f, fill=255); x += w + tr
    ta = np.asarray(t).astype(np.float32) / 255
    lip = np.clip(np.roll(ta, (1, 1), (0, 1)) - ta, 0, 1)[..., None]
    shade = np.clip(np.roll(ta, (-1, -1), (0, 1)) - ta, 0, 1)[..., None]
    brass = brass * (1 + 0.68 * lip) * (1 - 0.30 * shade)                       # v03: engraving harder, as on the heart
    brass = brass * (1 - 0.97 * ta[..., None]) + np.array([6, 11, 18], np.float32) * 0.97 * ta[..., None]
    for sx in (11, pw - 12):
        cv2.circle(brass, (sx, ph // 2), 4, (30, 54, 80), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx - 1, ph // 2 - 1), 2, (96, 150, 190), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx, ph // 2), 5, (16, 28, 40), 1, cv2.LINE_AA)
    sh = np.zeros(img.shape[:2], np.float32); sh[y0 + 2:y0 + ph + 2, x0 + 1:x0 + pw + 1] = al
    img *= (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 2.2))[..., None]
    reg = img[y0:y0 + ph, x0:x0 + pw]
    img[y0:y0 + ph, x0:x0 + pw] = reg * (1 - al[..., None]) + brass * al[..., None]
    pad = 6
    r = img[y0 - pad:y0 + ph + pad, x0 - pad:x0 + pw + pad]
    img[y0 - pad:y0 + ph + pad, x0 - pad:x0 + pw + pad] = cv2.GaussianBlur(r, (0, 0), 0.55)
    return img


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=1080)
    ap.add_argument("--out", default="build")
    ap.add_argument("--credit", default="plate", choices=("none", "plate"))
    ap.add_argument("--fps", type=int, default=30, choices=[30, 60])
    ap.add_argument("--part", default="0/1", help="k/n: every n-th picture from k, for parallel runs")
    ap.add_argument("--stills", nargs="*", type=float, help="write only these frames as check stills")
    a = ap.parse_args()
    K = load(a.credit == "plate")
    os.makedirs(a.out, exist_ok=True)
    if a.stills is not None:
        cv2.imwrite("%s/plate.png" % a.out, np.clip(K["plate"], 0, 255).astype(np.uint8))
        for c in (a.stills or [0, 19, 21, 23, 162, 170, 186]):
            cv2.imwrite("%s/still_%05.1f.png" % (a.out, c), frame(c, K))
        raise SystemExit
    sub = a.fps // 30                                                           # 60 fps: the same clock, drawn at every half frame
    fd = os.path.join(a.out, "f" if sub == 1 else "f60"); os.makedirs(fd, exist_ok=True)
    hh = a.size * 16 // 9
    k0, kn = (int(x) for x in a.part.split("/"))
    for i in range(k0, N * sub, kn):
        im = frame(i / sub, K)
        if a.size != W:
            im = cv2.resize(im, (a.size, hh), interpolation=cv2.INTER_AREA)
        cv2.imwrite("%s/f%03d.png" % (fd, i), im)
    print(fd)
