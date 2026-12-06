#!/usr/bin/env python3
"""COFFEE FIX.: draws one frame from the clock (timeline.py) over the wide plate (data/plate.npz, data/mech.npz).
Everything is drawn in plate pixels (1438 x 2576); the camera crops and scales to 1080 x 1920 at the end.

    python3 src/rig.py [--size 540|1080] [--fps 30|60] [--frames a:b]
"""
import os, sys, argparse, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
from look import put_title
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
N = T.N
D = dict(np.load("data/plate.npz")); K = dict(np.load("data/mech.npz"))   # read once: worker processes share it
A = D["A"]; SC = float(np.hypot(A[0, 0], A[0, 1]))
def mp(x, y): return (A @ np.array([x, y, 1.0]))                     # master px -> plate px
H, W = D["plate"].shape[:2]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------------------------------------------------------------- the base: the plate without the pot, the tube made coffee
from maker import maker_plate
BASE = maker_plate(K["bg"].astype(np.float32))                       # PROMPT ANATOMY on the table front
tube = K["tube"][..., None]
lum = cv2.cvtColor(BASE.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
ref = np.median(lum[K["tube"] > 0.5])
COFFEE = np.array([20, 44, 92], np.float32)                         # BGR: amber-brown, coffee in glass
EMPTY = np.array([120, 150, 175], np.float32)                       # BGR: the empty glass tube, pale
TUBE_FULL = (COFFEE * (lum / ref)[..., None] ** 1.15).clip(0, 255)
TUBE_EMPTY = (EMPTY * (lum / ref)[..., None] ** 0.8).clip(0, 255)
BASE = BASE * (1 - tube) + TUBE_EMPTY * tube
POSES = {k: D["pose_" + k].astype(np.float32) for k in "ABCDEFW"}
BOX = D["box"][..., None]; BX, BY = D["box_at"]; BH, BW = D["box"].shape
# the poses carry the old red tube where it passes through the box: make it coffee there too
for k in POSES:
    p = POSES[k]; tl = K["tube"][BY:BY + BH, BX:BX + BW, None]; lp = cv2.cvtColor(p.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    POSES[k] = p * (1 - tl) + (EMPTY * (lp / ref)[..., None] ** 0.8).clip(0, 255) * tl

# ---------------------------------------------------------------- helpers
def over(img, rgba, x, y, a_extra=None):
    h, w = rgba.shape[:2]; x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return img
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); a = s[..., 3:4] / 255.0
    if a_extra is not None: a = a * a_extra[y0:y1, x0:x1, None]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a
    return img


def rot_warp(img, piv, deg, mask, box):
    """turn what the soft mask covers about piv by deg (screen clockwise +), inside box (x0, y0, x1, y1)"""
    if abs(deg) < 1e-3: return img
    x0, y0, x1, y1 = [int(v) for v in box]; t = np.radians(deg)
    xx, yy = XX[y0:y1, x0:x1] - piv[0], YY[y0:y1, x0:x1] - piv[1]; m = mask[y0:y1, x0:x1]
    t = t * m                                                       # inverse map: where each pixel came from
    sx = piv[0] + xx * np.cos(t) + yy * np.sin(t); sy = piv[1] - xx * np.sin(t) + yy * np.cos(t)
    img[y0:y1, x0:x1] = cv2.remap(img, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img


def soft_ellipse(c, ax, ang=0, blur=4):
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(c[0]), int(c[1])), (int(ax[0]), int(ax[1])), ang, 0, 360, 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), blur)


def along(path, u):
    p = np.asarray(path, np.float32); seg = np.hypot(*np.diff(p, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
    s = np.clip(u, 0, 1) * L[-1]; i = min(np.searchsorted(L, s, side="right") - 1, len(seg) - 1)
    f = (s - L[i]) / max(seg[i], 1e-6); return p[i] + f * (p[i + 1] - p[i])


def bulge(img, c, r, k, box_r=None):
    x0, y0 = int(max(c[0] - 2 * r, 0)), int(max(c[1] - 2 * r, 0)); x1, y1 = int(min(c[0] + 2 * r, W)), int(min(c[1] + 2 * r, H))
    xx, yy = XX[y0:y1, x0:x1] - c[0], YY[y0:y1, x0:x1] - c[1]; d = np.hypot(xx, yy)
    f = 1 - k * np.exp(-(d / r) ** 2)
    img[y0:y1, x0:x1] = cv2.remap(img, (c[0] + xx * f).astype(np.float32), (c[1] + yy * f).astype(np.float32), cv2.INTER_LINEAR)
    return img


# ---------------------------------------------------------------- fixed geometry (plate px)
CLOCK = mp(759, 310); CLOCK_R = 176 * SC
HAND = D["hand"]; HUB = D["hub"]
BELL_P = mp(575, 470); BELL_M = soft_ellipse(mp(595, 540), (80 * SC, 75 * SC), 0, 3)
STRK_P = mp(712, 555); STRK_M = np.zeros((H, W), np.float32)
_s0, _s1 = mp(636, 505), mp(706, 572); cv2.rectangle(STRK_M, (int(_s0[0]), int(_s0[1])), (int(_s1[0]), int(_s1[1])), 1.0, -1); STRK_M = cv2.GaussianBlur(STRK_M, (0, 0), 2)
CLOCK_M = soft_ellipse(CLOCK, (CLOCK_R, CLOCK_R), 0, 2)
HEADS = [(soft_ellipse(mp(565, 690), (62 * SC, 58 * SC), -20, 4), None, mp(520, 742), -19.0),    # red: face lifts (counter-clockwise)
         (soft_ellipse(mp(830, 705), (66 * SC, 58 * SC), 20, 4), None, mp(885, 752), 19.0)]       # blue: face lifts (clockwise)
ANVIL = mp(690, 1008)
SUN_C = K["sun_c"]; SUN_R = float(K["sun_r"]); SUN_M = soft_ellipse(SUN_C, (SUN_R, SUN_R), 0, 1.5)
CUPS = K["cups"]
EYE_M = D["eye_mask"][..., None]; EX, EY = D["eye_at"]; EYES = {k: D["eye_" + k].astype(np.float32) for k in ("awake", "wide", "red")}
POT = K["pot"]; POT_AT = K["pot_at"]; POT_PIV = K["pot_pivot"]; SPOUT = K["spout"]
GOB_P = np.array([772.0, 1336.0])
GOB_M = np.zeros((H, W), np.float32)
cv2.fillPoly(GOB_M, [np.array([(540, 1268), (795, 1268), (805, 1360), (700, 1540), (640, 1700), (440, 1700), (440, 1600), (560, 1520)], np.int32)], 1.0)
GOB_M = cv2.GaussianBlur(GOB_M, (0, 0), 6) * np.clip((1600 - YY) / 80, 0, 1) + cv2.GaussianBlur(GOB_M, (0, 0), 6) * (YY >= 1600) * 0.0
GOB_IN = np.array([640.0, 1300.0])                                   # where the stream meets the coffee in the goblet
NECK = [(880, 1505), (915, 1600), (958, 1695), (1000, 1775)]
GEARS = K["gears"]; LINKS = K["links"]
RINGS = {k: (K["gear_%s" % k].astype(np.float32), K["gear_%s_a" % k], K["gear_%s_at" % k]) for k in ("left", "bottom", "small")}
# the steam: what is lighter than the wall in the air between pot, goblet and face
g = cv2.cvtColor(D["plate"], cv2.COLOR_BGR2GRAY).astype(np.float32)
air = np.zeros((H, W), np.float32); cv2.fillPoly(air, [np.array([(330, 560), (640, 560), (620, 870), (575, 960), (560, 1100), (575, 1262), (540, 1290), (420, 1300), (330, 1100)], np.int32)], 1.0)
STEAM_M = cv2.GaussianBlur(air, (0, 0), 10)
rng = np.random.default_rng(7)
NZ = cv2.GaussianBlur(rng.normal(0, 1, (900, 500)).astype(np.float32), (0, 0), 14); NZ /= np.abs(NZ).max()
NZ = np.vstack([NZ, NZ])                                             # periodic in y
PUFFS = rng.uniform(0, 1, (9, 4))
SMOKE = rng.uniform(0, 1, (14, 4))
JIT = rng.uniform(-1, 1, (64, 2)).astype(np.float32); VIB = 4.0
GLOW_M = np.zeros((H, W), np.float32); GLOW_M[BY:BY + BH, BX:BX + BW] = D["box"]
GLOW_M = np.clip(GLOW_M + 0.35 * cv2.GaussianBlur(D["open"], (0, 0), 20), 0, 1) * np.clip(1.4 - np.hypot(XX - ANVIL[0], YY - ANVIL[1]) / 420, 0.25, 1)
CROWN = [mp(*q) for q in ((470, 110), (620, 50), (780, 30), (940, 60), (1050, 110))]
_ew = D["eye_wide"].astype(np.float32); _g = cv2.GaussianBlur(cv2.cvtColor(_ew.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 3)
_g[D["eye_mask"] < 0.6] = 255; PUPIL = np.array(np.unravel_index(np.argmin(_g), _g.shape)[::-1], np.float32)
SPARK = rng.uniform(0, 1, (22, 3))


LID = np.array([300.0, 690.0])                                       # the pot's lid knob
WISPS = rng.uniform(0, 1, (12, 5))


def wisp_layer(lay, src, c, n, height, amp, width, strength, lean, seed):
    """n ribbons of steam rising from src: waves travel up (whole cycles per loop), puffs ride them, they widen and fade"""
    t = (c % N) / N
    for k in range(n):
        a1, a2, a3, a4, a5 = WISPS[(seed + k) % len(WISPS)]
        ys = np.linspace(0, height * (0.75 + 0.35 * a1), 40)
        ph = 2 * np.pi * (ys / (150 + 90 * a2) - (2 + k % 2) * t) + a3 * 6
        xs = src[0] + (amp * (ys / height) ** 0.8) * np.sin(ph) + lean * ys + 12 * (a4 - 0.5)
        al = (1 - ys / ys[-1]) ** 1.3 * np.clip(ys / 25, 0, 1)
        al *= 0.55 + 0.45 * np.sin(2 * np.pi * (ys / (90 + 60 * a5) - (3 + k % 2) * t) + a1 * 6)   # puffs riding up
        for i in range(len(ys) - 1):
            w = int(width * (1 + 2.2 * ys[i] / height))
            cv2.line(lay, (int(xs[i]), int(src[1] - ys[i])), (int(xs[i + 1]), int(src[1] - ys[i + 1])), float(strength * al[i]), max(w, 1), cv2.LINE_AA)
    return lay


def steam(img, c):
    """hot coffee: steam rises off the goblet's rim, curls off the spout and the lid; more after the pour"""
    heat = 0.65 + 0.35 * np.exp(-((c % N) / 50)) + 0.35 * T.bump(c, 200, 24, 1)
    deg = T.pot_tilt(c); sp = pot_point(SPOUT, deg); ld = pot_point(LID, deg)
    rim = _rot(np.array([640.0, 1300.0]), LIP, -T.goblet_tip(c))
    lay = np.zeros((H, W), np.float32)
    lay = wisp_layer(lay, rim, c, 4, 560, 40, 9, 1.1 * heat, -0.18, 0)
    lay = wisp_layer(lay, sp + np.array([4.0, -6.0]), c, 3, 320, 26, 7, 0.95 * heat, -0.05, 4)
    lay = wisp_layer(lay, ld + np.array([0.0, -14.0]), c, 2, 280, 24, 7, 0.8 * heat, 0.05, 7)
    lay = np.clip(cv2.GaussianBlur(lay, (0, 0), 5) * 1.3, 0, 0.7)
    sm_ = lay * 0.0
    fast, slow = T.smoke(c); sl = np.zeros((H, W), np.float32)
    if fast > 0:                                                     # the overheated head smokes: grey ribbons off the crown
        for j, q in enumerate(CROWN[1:4]):
            sl = wisp_layer(sl, np.array(q, np.float64) + np.array([0.0, -8.0]), c, 2, 300, 30, 9, 1.1 * fast, -0.12, 3 * j + 1)
    if slow is not None:                                             # after the crash, one slow grey wisp
        sl = wisp_layer(sl, np.array(CROWN[2], np.float64) - np.array([0.0, 10 + 120 * slow]), c, 1, 220, 24, 10, 0.9 * (1 - slow) ** 1.5 * min(1, slow * 8), -0.1, 9)
    if sl.any(): lay = lay + cv2.GaussianBlur(sl, (0, 0), 6) * 0.9
    lay = np.clip(lay, 0, 0.85)
    if (c % N) > 216 or (c % N) < 4:                                 # the spout's puff before the pour
        u = (((c % N) - 216) % N) / 13
        cv2.circle(lay, (int(SPOUT[0] + 40 * u), int(SPOUT[1] - 120 + 10 - 60 * u)), int(14 + 40 * u), float(0.0), -1)
    return img * (1 - lay[..., None]) + np.array([210, 214, 212], np.float32) * lay[..., None]


def pot_point(p, deg):
    t = np.radians(-deg); q = np.asarray(p) - POT_PIV
    return POT_PIV + np.array([q[0] * np.cos(t) + q[1] * np.sin(t), -q[0] * np.sin(t) + q[1] * np.cos(t)])


def draw_pot(img, c):
    deg = T.pot_tilt(c)
    Mrot = cv2.getRotationMatrix2D((float(POT_PIV[0] - POT_AT[0]), float(POT_PIV[1] - POT_AT[1])), -deg, 1.0)
    Mrot[:, 2] += POT_AT
    lay = cv2.warpAffine(POT, Mrot, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)).astype(np.float32)
    a = lay[..., 3:4] / 255
    img = img * (1 - a) + lay[..., :3] * a
    # the stream: out of the spout, falling into the goblet
    sp = pot_point(SPOUT, deg); s = T.stream(c); cc = c % N
    if s > 0:
        front = T.stream_front(c)
        pts = [(sp[0] + (GOB_IN[0] - sp[0]) * (u ** 0.6), sp[1] + (GOB_IN[1] - sp[1]) * u ** 1.6) for u in np.linspace(0, front, 30)]
        pts = np.int32(pts)
        m = np.zeros((H, W), np.float32); cv2.polylines(m, [pts], False, 1.0, int(5 + 12 * s), cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
        img = img * (1 - m) + np.array([18, 38, 70], np.float32) * m
        hl = np.zeros((H, W), np.float32); cv2.polylines(hl, [pts + np.int32([-3, 0])], False, 1.0, max(1, int(3 * s)), cv2.LINE_AA)
        img = img * (1 - 0.35 * hl[..., None]) + np.array([90, 150, 210], np.float32) * 0.35 * hl[..., None]
        # the splash ring where it lands
        r = int(10 + 4 * np.sin(cc * 1.7)); rm = np.zeros((H, W), np.float32)
        cv2.ellipse(rm, (int(GOB_IN[0]), int(GOB_IN[1] - 2)), (r, r // 3), 0, 0, 360, 0.5, 2, cv2.LINE_AA)
        img = img * (1 - rm[..., None]) + np.array([120, 160, 200], np.float32) * rm[..., None]
    d = T.drop(c)
    if d is not None:
        p = (sp[0] + (GOB_IN[0] - sp[0]) * d ** 0.6, sp[1] + (GOB_IN[1] - sp[1]) * d ** 1.6)
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(p[0]), int(p[1])), (5, 8), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        img = img * (1 - m[..., None]) + np.array([18, 38, 70], np.float32) * m[..., None]
    return img


def draw_gears(img, c):
    turn = T.gear_turn(c); tilt = T.pot_tilt(c) - T.REST
    angs = {"left": 1.3 * turn + 3.2 * tilt, "bottom": turn, "small": -turn * GEARS[1][3] / GEARS[2][3]}
    base = img.copy()
    for k, (patch, a, (x0, y0)) in RINGS.items():
        R = patch.shape[0] // 2; Mr = cv2.getRotationMatrix2D((R, R), -angs[k], 1.0)
        rp = cv2.warpAffine(patch, Mr, (2 * R, 2 * R), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ra = cv2.warpAffine(a, Mr, (2 * R, 2 * R), flags=cv2.INTER_LINEAR)
        img = over(img, np.dstack([rp, a * 255]), int(x0), int(y0))
    L = LINKS[..., None]
    return img * (1 - L) + base * L


def draw_head(img, c):
    # the smiths
    k = T.pose(c); p = POSES[k]
    sub = img[BY:BY + BH, BX:BX + BW]; img[BY:BY + BH, BX:BX + BW] = sub * (1 - BOX) + p * BOX
    hl_ = T.heads_up(c)                                                # the coffee is coming: both heads come up
    if hl_ > 0 and k == "A":
        for (hc, ax, piv, deg) in HEADS:
            img = rot_warp(img, piv, deg * hl_, hc, (piv[0] - 110, piv[1] - 110, piv[0] + 110, piv[1] + 60))
    v = VIB * T.frenzy(c)                                              # the workshop shakes with the frenzy
    if v > 0.2:
        dx, dy = JIT[int(c * 2) % len(JIT)] * v
        mv = cv2.warpAffine(img[BY:BY + BH, BX:BX + BW], np.float32([[1, 0, dx], [0, 1, dy]]), (BW, BH), borderMode=cv2.BORDER_REFLECT)
        img[BY:BY + BH, BX:BX + BW] = img[BY:BY + BH, BX:BX + BW] * (1 - BOX) + mv * BOX
    gl = T.glow(c)                                                     # the forge light
    if gl > 0:
        m = (GLOW_M * gl)[..., None]
        img = img * (1 + 0.45 * m) + np.array([20, 90, 200], np.float32) * 0.22 * m
    # sparks off the anvil
    s = T.since_strike(c)
    if s is not None and s < 7:
        lay = np.zeros((H, W), np.float32)
        for a1, a2, a3 in SPARK:
            ang = np.pi * (1.0 + 1.0 * a1); sp = 14 + 18 * a2
            for tail in (0.0, 0.35):                                   # each spark drawn with a short streak
                ss = max(s - tail, 0); px, py = ANVIL[0] + np.cos(ang) * sp * ss, ANVIL[1] + np.sin(ang) * sp * ss + 1.6 * ss * ss
                cv2.circle(lay, (int(px), int(py)), 2 + int(a3 * 2.5), float((1 - s / 7) * (1 - tail)), -1, cv2.LINE_AA)
        fl = np.zeros((H, W), np.float32); cv2.circle(fl, (int(ANVIL[0]), int(ANVIL[1])), 40, float(max(0, 1 - s / 3) * 0.75), -1); fl = cv2.GaussianBlur(fl, (0, 0), 14)
        lay = np.clip(cv2.GaussianBlur(lay, (0, 0), 0.7) + fl, 0, 1)[..., None]
        img = img * (1 - lay) + np.array([60, 170, 255], np.float32) * lay
    # the coffee: it fills the tube from his throat up to the valve, then out along both branches to the cups
    tf = T.tube_fill(c)
    if tf > 0:
        fm = np.zeros((H, W), np.float32); paths = [K["tube_in"]] + ([K["tube_l"], K["tube_r"]] if tf > 1 else [])
        for j, pth in enumerate(paths):
            u = min(tf, 1.0) if j == 0 else tf - 1
            pts = np.int32([along(pth, v) for v in np.linspace(0, u, 30)])
            if len(pts) > 1: cv2.polylines(fm, [pts], False, 1.0, 34, cv2.LINE_AA)
            hd = along(pth, u); cv2.circle(fm, (int(hd[0]), int(hd[1])), 20, 1.0, -1, cv2.LINE_AA)
        fm = cv2.GaussianBlur(fm, (0, 0), 3) * K["tube"]
        lp = cv2.cvtColor(img.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        full = (COFFEE * (lp / 150.0)[..., None] ** 1.1).clip(0, 255)
        img = img * (1 - fm[..., None]) + full * fm[..., None]
    pu = T.pulse(c)
    if pu:
        part, u = pu; lay = np.zeros((H, W), np.float32)
        pts = [along(K["tube_in"], u)] if part == "in" else [along(K["tube_l"], u), along(K["tube_r"], u)]
        for q in pts: cv2.circle(lay, (int(q[0]), int(q[1])), 13, 1.0, -1)
        lay = cv2.GaussianBlur(lay, (0, 0), 6) * np.clip(K["tube"] * 1.3, 0, 1)
        img = img * (1 - 0.8 * lay[..., None]) + np.array([60, 150, 230], np.float32) * 0.8 * lay[..., None]
    img = rot_warp(img, SUN_C, T.valve(c), SUN_M, (SUN_C[0] - SUN_R - 4, SUN_C[1] - SUN_R - 4, SUN_C[0] + SUN_R + 4, SUN_C[1] + SUN_R + 4))
    f = T.cups(c)
    if f > 0 and k == "A":
        for q in CUPS:
            m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(q[0]), int(q[1] + 3)), (int(9 * f + 2), int(3 * f + 1)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
            img = img * (1 - m[..., None]) + np.array([25, 45, 80], np.float32) * m[..., None]
    # the bell and its striker
    sw, lift = T.bell(c)
    if lift: img = rot_warp(img, STRK_P, -28 * lift, STRK_M, (STRK_P[0] - 80, STRK_P[1] - 60, STRK_P[0] + 10, STRK_P[1] + 40))
    if sw: img = rot_warp(img, BELL_P, sw, BELL_M, (BELL_P[0] - 80, BELL_P[1] - 10, BELL_P[0] + 90, BELL_P[1] + 120))
    # the clock: shaken at the bell, the hand drawn turning (a smear when it races)
    sh = T.shake(c) + (JIT[int(c * 2 + 7) % len(JIT)][0] * VIB * 0.8 * T.frenzy(c))
    if abs(sh) > 0.3:
        x0, y0, x1, y1 = int(CLOCK[0] - CLOCK_R - 6), int(CLOCK[1] - CLOCK_R - 6), int(CLOCK[0] + CLOCK_R + 6), int(CLOCK[1] + CLOCK_R + 6)
        mov = cv2.warpAffine(img[y0:y1, x0:x1], np.float32([[1, 0, sh], [0, 1, 0]]), (x1 - x0, y1 - y0), borderMode=cv2.BORDER_REFLECT); m = CLOCK_M[y0:y1, x0:x1, None]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + mov * m
    h0 = T.hand(c); h1 = T.hand(c + 0.5); n = int(np.clip(abs(h1 - h0) / 4, 1, 16))
    acc = np.zeros((H, W, 3), np.float32); aa = np.zeros((H, W, 1), np.float32)
    hs = HAND.astype(np.float32); hc = (39.0, 190.0)
    for j in range(n):
        ang = h0 + (h1 - h0) * j / n
        Mr = cv2.getRotationMatrix2D(hc, -ang, SC); Mr[:, 2] += np.array(CLOCK) - hc
        l = cv2.warpAffine(hs, Mr, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        acc += l[..., :3] * l[..., 3:4] / 255; aa += l[..., 3:4] / 255
    a = aa / n; col = acc / np.maximum(aa, 1e-4)
    img = img * (1 - a) + col * a
    hub = cv2.resize(HUB, None, fx=SC, fy=SC, interpolation=cv2.INTER_AREA)
    img = over(img, hub, int(CLOCK[0] - hub.shape[1] / 2), int(CLOCK[1] - hub.shape[0] / 2))
    return img


def draw_eye(img, c):
    a, b, f = T.eye(c)
    def get(k): return img[EY:EY + EYE_M.shape[0], EX:EX + EYE_M.shape[1]] if k == "closed" else EYES[k]
    cur = get(a) if b is None else get(a) * (1 - f) + get(b) * f
    pp = T.pupil(c)
    if pp > 0 and (a in ("wide", "red") or b == "wide"):              # the pupil pinches
        h_, w_ = cur.shape[:2]; yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32); dx, dy = xx - PUPIL[0], yy - PUPIL[1]
        fct = 1 + 0.55 * pp * np.exp(-(np.hypot(dx, dy) / 9) ** 2)
        cur = cv2.remap(cur.astype(np.float32), (PUPIL[0] + dx * fct).astype(np.float32), (PUPIL[1] + dy * fct).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if a == "red" and b is None and T.twitch(c): cur = cur * 0.5 + get("awake") * 0.5
    if a == "closed" and b is None: return img
    sub = img[EY:EY + EYE_M.shape[0], EX:EX + EYE_M.shape[1]]
    img[EY:EY + EYE_M.shape[0], EX:EX + EYE_M.shape[1]] = sub * (1 - EYE_M) + cur * EYE_M
    return img


ARM = {k: (K["arm_%s" % k], K["arm_%s_at" % k]) for k in ("lower", "link", "gob")}
LIP, JOINT, ELBOW, BASE_P = [np.array(p, np.float64) for p in K["arm_pts"]]
L1, L2 = np.linalg.norm(ELBOW - BASE_P), np.linalg.norm(JOINT - ELBOW)


def _rot(p, c, deg):
    t = np.radians(deg); q = p - c
    return c + np.array([q[0] * np.cos(t) + q[1] * np.sin(t), -q[0] * np.sin(t) + q[1] * np.cos(t)])


def _place(img, key, M):
    spr, at = ARM[key]; Mt = M.copy(); Mt[:, 2] += M[:, :2] @ at          # sprite px -> plate px
    lay = cv2.warpAffine(spr, Mt, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)).astype(np.float32)
    a = lay[..., 3:4] / 255; return img * (1 - a) + lay[..., :3] * a


def draw_arm(img, c):
    """the goblet tips about his lips; the two links follow it (two-link solve from the base on the bottom gear)"""
    th = -T.goblet_tip(c)                                             # clockwise: the foot comes up, the coffee goes in
    Jp = _rot(JOINT, LIP, th); d = np.linalg.norm(Jp - BASE_P)
    a = np.arctan2(*(Jp - BASE_P)[::-1]); b = np.arccos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
    Ep = min((BASE_P + L1 * np.array([np.cos(a + s_ * b), np.sin(a + s_ * b)]) for s_ in (1, -1)), key=lambda e: np.linalg.norm(e - ELBOW))
    d_low = np.degrees(np.arctan2(*(Ep - BASE_P)[::-1]) - np.arctan2(*(ELBOW - BASE_P)[::-1]))
    d_link = np.degrees(np.arctan2(*(Jp - Ep)[::-1]) - np.arctan2(*(JOINT - ELBOW)[::-1]))
    M_low = cv2.getRotationMatrix2D(tuple(BASE_P), -d_low, 1.0)
    M_link = cv2.getRotationMatrix2D(tuple(ELBOW), -d_link, 1.0); M_link[:, 2] += Ep - ELBOW
    M_gob = cv2.getRotationMatrix2D(tuple(LIP), th, 1.0)
    img = _place(img, "lower", M_low); img = _place(img, "link", M_link); img = _place(img, "gob", M_gob)
    return img


DRIP0 = np.array([452.0, 1694.0]); TABLE_Y = 2080.0               # from the goblet's foot, onto the big gear
DRIPS = rng.uniform(0, 1, (6, 3))


def draw_drip(img, c):
    st = T.drip(c)
    if st is None: return img
    kind, v = st; lay = np.zeros((H, W), np.float32); hl = np.zeros((H, W), np.float32)
    if kind == "grow":
        r = 4 + 9 * v; p = DRIP0 + np.array([0, 8 * v])
        cv2.ellipse(lay, (int(p[0]), int(p[1] + r * 0.4)), (int(r), int(r * 1.35)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        cv2.circle(hl, (int(p[0] - r * 0.35), int(p[1])), max(2, int(r * 0.35)), 1.0, -1, cv2.LINE_AA)
    elif kind == "fall":
        y = DRIP0[1] + 10 + (TABLE_Y - DRIP0[1] - 10) * v * v; sp = 2 * (TABLE_Y - DRIP0[1]) * v / 8
        ln = int(8 + min(sp * 0.6, 26))
        cv2.ellipse(lay, (int(DRIP0[0]), int(y - ln * 0.4)), (11, ln), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        cv2.line(hl, (int(DRIP0[0] - 3), int(y - ln)), (int(DRIP0[0] - 3), int(y)), 1.0, 3, cv2.LINE_AA)
    else:                                                               # the splash, then a spot that dries
        t = v
        if t < 10:
            for a1, a2, a3 in DRIPS:
                ang = np.pi * (1.1 + 0.8 * a1); sp = 5 + 6 * a2
                px, py = DRIP0[0] + np.cos(ang) * sp * t, TABLE_Y + np.sin(ang) * sp * t + 0.7 * t * t
                if py < TABLE_Y + 6: cv2.circle(lay, (int(px), int(py)), 3 + int(a3 * 3), 1.0, -1, cv2.LINE_AA); cv2.circle(hl, (int(px - 1), int(py - 1)), 1, 1.0, -1)
            cr = int(4 + 2.2 * t); cv2.ellipse(lay, (int(DRIP0[0]), int(TABLE_Y)), (cr, max(2, cr // 3)), 0, 180, 360, float(1 - t / 10), 3, cv2.LINE_AA)
        dry = np.clip(1 - (t - 20) / 80, 0, 1) * min(1.0, t / 2)
        cv2.ellipse(lay, (int(DRIP0[0]), int(TABLE_Y + 3)), (24, 7), 0, 0, 360, float(0.8 * dry), -1, cv2.LINE_AA)
        cv2.ellipse(hl, (int(DRIP0[0] - 5), int(TABLE_Y + 1)), (5, 1), 0, 0, 360, float(0.6 * dry), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8)[..., None]; hl = cv2.GaussianBlur(hl, (0, 0), 0.8)[..., None] * 0.8
    img = img * (1 - lay) + np.array([16, 34, 64], np.float32) * lay
    return img * (1 - hl) + np.array([150, 190, 225], np.float32) * hl


def frame(c, title=True, size=1080):
    img = BASE.copy()
    img = draw_head(img, c)
    img = draw_eye(img, c)
    img = draw_gears(img, c)
    img = draw_arm(img, c)
    img = draw_drip(img, c)
    gp = T.gulp(c)
    if gp is not None: img = bulge(img, along(NECK, gp), 32, -0.45 * np.sin(np.pi * min(gp * 1.3, 1)) - 0.1)
    img = steam(img, c)
    img = draw_pot(img, c)
    # the camera
    z = T.zoom(c); cw, ch = W / z, H / z; x0 = (W - cw) * 0.92; y0 = (H - ch) * 0.30
    Mc = np.float32([[1080 / cw, 0, -x0 * 1080 / cw], [0, 1920 / ch, -y0 * 1920 / ch]])
    out = cv2.warpAffine(img, Mc, (1080, 1920), flags=cv2.INTER_AREA if z < 1.01 else cv2.INTER_CUBIC)
    if title: out = put_title(out)
    out = out.clip(0, 255)
    if size != 1080: out = cv2.resize(out, (size, size * 16 // 9), interpolation=cv2.INTER_AREA)
    return out.astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--size", type=int, default=1080); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--frames", default=None); a = ap.parse_args()
    n = N * a.fps // 30; out = "build/f" if (a.size == 1080 and a.fps == 30) else "build/f%s%s" % ("" if a.size == 1080 else a.size, "" if a.fps == 30 else "_%d" % a.fps)
    os.makedirs(out, exist_ok=True)
    idx = range(n) if not a.frames else range(*map(int, a.frames.split(":")))
    from concurrent.futures import ProcessPoolExecutor
    def job(i): cv2.imwrite("%s/%04d.png" % (out, i), frame(i * 30 / a.fps, size=a.size)); return i
    with ProcessPoolExecutor(2) as ex: list(ex.map(_job, [(out, i, a.fps, a.size) for i in idx]))
    print(out, len(list(idx)))


def _job(arg):
    out, i, fps, size = arg; cv2.imwrite("%s/%04d.png" % (out, i), frame(i * 30 / fps, size=size)); return i


if __name__ == "__main__":
    main()
