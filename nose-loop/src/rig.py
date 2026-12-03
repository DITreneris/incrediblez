#!/usr/bin/env python3
"""BREATHE: a puppet from one master still, not a morph of sixteen.

  build/A.png  nose_01, the master. Every pixel that does not move comes from it.
  build/P.png  the same panel with the fan, its pivot, the rod and the crank arm taken out
  build/S.png  an edit with the hair blown out; only the hair is taken from it

  - The fan folds about its pivot by compressing angles toward its middle (the folded fan in
    nose_09 is exactly that), with the pleats darkening as it closes. Its two knobs are cut out
    and drawn round, so they do not squash.
  - Rotor, crank, rod and the fan's rib are a four-bar linkage solved in timeline.py; the rod keeps
    its length. The rotor turns under fixed light (its grain turns, the glass glare stays).
  - The lungs are squeezed toward their collars as they empty (a warp of the same drawing), over
    a wall with no lungs on it.
  - The hair sways with the air. At the sneeze it is swapped for the blown-out hair of the edit,
    for the frames of the blast, and a mist leaves the nostril.

    python3 src/rig.py --stills [frames...]
    python3 src/rig.py --size 1080
"""
import argparse, os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

W, H, N = 1080, 1920, TL.N
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fonts", "Cinzel.ttf")
PV = TL.PIVOT
KNOB_TOP = (820.0, 488.0)          # the rod's knob on the fan
KNOB_PIVOT = (538.0, 548.0)
PIN0 = (815.0, 825.0)              # crank pin knob in the master
ROD_TEX = (806, 836, 505, 690)     # x0, x1, y0, y1 of a clean length of rod in the master
HAIR_ROOT = (300.0, 966.0)
TUFT_ROOT = (338.0, 980.0)         # where the blown hair leaves the nostril in the edit
ROTOR_R = 126
# the fan's leaves, along the seams of its own scalloped edge (degrees about the pivot; mirror pairs)
LEAF_EDGES = [-180.0, -166.0, -154.0, -147.0, -133.0, -123.0, -112.0, -102.0, -89.0, -76.0, -66.0, -56.0, -47.0,
              -33.5, -26.0, -14.0, 0.0]
DISC_R = 90                        # the brass crank disc on the rotor hub; the pin sits at TL.R_CRANK
LUNG_CX = (410.0, 690.0)


def bl(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def disc_mask(c, r, feather=1.2):
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (int(round(c[0])), int(round(c[1]))), int(r), 1.0, -1, cv2.LINE_AA)
    return bl(m, feather)


def tophat_mask(img, box, thr, k=9):
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m = np.zeros((H, W), np.uint8)
    m[y0:y1, x0:x1] = (th[y0:y1, x0:x1] > thr).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = [i for i in range(1, n) if st[i, 4] > 25]
    return np.isin(lab, keep).astype(np.uint8)


def load():
    A = cv2.imread("build/A.png").astype(np.float32)
    P = cv2.imread("build/P.png").astype(np.float32)
    S = cv2.imread("build/S.png").astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    K = {}

    # ---- the fan: gold, above the nose, without the rod
    fm = np.load("build/fanmask.npy").astype(np.uint8)
    fm[(yy > 505) & (xx > 795) & (xx < 848)] = 0                 # the rod hangs below the rib
    fm[yy > 570] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(fm, 8)
    fm = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    cs, _ = cv2.findContours(fm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(fm, cs, -1, 1, -1)
    knobs = np.zeros((H, W), np.uint8)
    cv2.circle(knobs, (int(KNOB_TOP[0]), int(KNOB_TOP[1])), 22, 1, -1)
    cv2.circle(knobs, (int(KNOB_PIVOT[0]), int(KNOB_PIVOT[1])), 23, 1, -1)
    fan_img = cv2.inpaint(np.clip(A, 0, 255).astype(np.uint8), knobs & fm, 6, cv2.INPAINT_TELEA).astype(np.float32)
    K["fan_img"] = fan_img
    K["fan_a"] = bl(fm.astype(np.float32), 1.0)
    S_ = 30
    for name, c, r in (("knob_top", KNOB_TOP, 20), ("knob_pivot", KNOB_PIVOT, 21), ("knob_pin", PIN0, 16)):
        x, y = int(c[0]), int(c[1])
        m = np.zeros((2 * S_, 2 * S_), np.float32); cv2.circle(m, (S_, S_), r, 1.0, -1, cv2.LINE_AA)
        K[name] = (A[y - S_:y + S_, x - S_:x + S_].copy(), bl(m, 1.0))
    hx, hy = int(TL.HUB[0]), int(TL.HUB[1])
    m = np.zeros((2 * S_, 2 * S_), np.float32); cv2.circle(m, (S_, S_), 21, 1.0, -1, cv2.LINE_AA)
    K["hubcap"] = (P[hy - S_:hy + S_, hx - S_:hx + S_].copy(), bl(m, 1.0))
    x0, x1, y0, y1 = ROD_TEX
    K["rod_tex"] = A[y0:y1, x0:x1].copy()
    band = A[720:960, 560:600]                                           # the drum's brass band
    K["brass"] = np.median(band.reshape(-1, 3), 0).astype(np.float32) * 1.05
    g = A[700:1000, 560:600] - bl(A[700:1000, 560:600], 3)
    K["brass_grain"] = np.tile(g, (2, 6, 1))[:300, :240]

    # ---- hair
    hair = tophat_mask(A, (200, 940, 372, 1100), 12)
    hair[(yy < 948)] = 0
    tuft = tophat_mask(S, (40, 955, 372, 1095), 14)
    K["hair"] = (A.copy(), bl(cv2.dilate(hair, np.ones((2, 2), np.uint8)).astype(np.float32), 0.6))
    K["tuft"] = (S.copy(), bl(cv2.dilate(tuft, np.ones((2, 2), np.uint8)).astype(np.float32), 0.6))

    # ---- lungs: their own layer, over a wall with no lungs
    lum = bl(A, 2.0).max(2)
    lm = ((lum > 52) & (yy > 1222) & (yy < 1850) & (xx > 48) & (xx < 1034)).astype(np.uint8)
    lm = cv2.morphologyEx(lm, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(lm, 8)
    out = np.zeros_like(lm)
    for i in range(1, n):                                                 # each lung, as its hull: no holes in the folds
        if st[i, 4] > 40000:
            hull = cv2.convexHull(np.column_stack(np.where(lab == i))[:, ::-1].astype(np.int32))
            cv2.fillConvexPoly(out, hull, 1, cv2.LINE_AA)
    lm = out
    lm[(yy > 1742) & (xx > 325) & (xx < 755)] = 0                      # the T-shaped base stays put
    lm = lm.astype(np.float32) * (1 - TL.sstep(1724, 1742, yy) * ((xx > 325) & (xx < 755)))
    K["lung_a"] = bl(lm.astype(np.float32), 1.2)
    K["lung_aL"] = K["lung_a"] * (xx < 540); K["lung_aR"] = K["lung_a"] * (xx >= 540)

    # ---- the plate
    base = A.copy()
    grow = lambda m, r: cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    hole = grow(fm, 80).astype(np.float32)                              # v2: the fan and all of its painted shadow (30 px left a dark rim: the ghost)
    hole[yy > 610] = 0
    hole[(yy > 566) & (xx > 430) & (xx < 650)] = 0                     # the nose's top
    rod = np.zeros((H, W), np.uint8)
    cv2.line(rod, (int(KNOB_TOP[0]), int(KNOB_TOP[1])), (int(PIN0[0]), int(PIN0[1])), 1, 46)
    cv2.line(rod, (hx, hy), (int(PIN0[0]), int(PIN0[1])), 1, 40)
    hole = np.maximum(hole, rod.astype(np.float32))
    hole = np.maximum(hole, disc_mask(TL.HUB, ROTOR_R + 6, 1))
    hole = bl(hole, 10.0)[..., None]
    base = base * (1 - hole) + P * hole
    hb = grow(hair, 4)
    base = cv2.inpaint(np.clip(base, 0, 255).astype(np.uint8), hb, 5, cv2.INPAINT_TELEA).astype(np.float32)
    # the wall under the lungs (only thin slivers of it ever show)
    gap = A[:, 505:575]                                                 # the bare wall between the lungs, row by row
    isw = (gap.max(2) < 48) & (gap[..., 2] - gap[..., 0] < 22)          # wall, not a lung's edge
    row = np.array([np.median(gap[y][isw[y]], 0) if isw[y].sum() > 4 else np.array([np.nan] * 3) for y in range(H)])
    ok = ~np.isnan(row[:, 0])
    for ch in range(3):
        row[:, ch] = np.interp(np.arange(H), np.where(ok)[0], row[ok, ch])
    row[1730:] = row[1729]
    row = cv2.GaussianBlur(row.astype(np.float32)[:, None, :], (0, 0), 6)[:, 0, :]
    fill = np.repeat(row[:, None, :], W, axis=1)
    grain = A[620:900, 50:190] - bl(A[620:900, 50:190], 4)                 # bare wall left of the nose
    gt = np.tile(grain, (H // 280 + 1, W // 140 + 1, 1))[:H, :W]
    wall_nolung = fill + gt * 0.9
    k = bl(grow(lm, 5).astype(np.float32), 3)[..., None]
    K["lung_img"] = A.copy()
    K["base_lungs"] = base * (1 - k) + wall_nolung * k                # behind the lungs
    K["base"] = base

    # ---- the rotor turns under fixed light
    R = ROTOR_R
    x0, y0 = hx - R, hy - R
    disc = P[y0:y0 + 2 * R, x0:x0 + 2 * R].copy()
    light = bl(disc, 18) + 1.0
    K["rotor"] = (disc / light, light)
    dy, dx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32) - R
    K["rotor_a"] = np.clip((R - np.hypot(dx, dy)) / 5.0, 0, 1)[..., None]

    K["plate_done"] = False
    return K


def finish_plate(K, credit):
    if credit:
        K["base"] = credit_plate(K["base"])
        K["base_lungs"] = credit_plate(K["base_lungs"])


def paste(f, img_a, c, deg=0.0, scale=1.0):
    img, a = img_a
    S_ = img.shape[0] // 2
    M = cv2.getRotationMatrix2D((S_, S_), deg, scale)
    ix, iy = int(np.floor(c[0])), int(np.floor(c[1]))
    M[0, 2] += c[0] - ix; M[1, 2] += c[1] - iy
    im = cv2.warpAffine(img, M, (2 * S_, 2 * S_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(a, M, (2 * S_, 2 * S_), flags=cv2.INTER_LINEAR)[..., None]
    reg = f[iy - S_:iy + S_, ix - S_:ix + S_]
    f[iy - S_:iy + S_, ix - S_:ix + S_] = reg * (1 - al) + im * al


def bar(f, K, p0, p1, width):
    """A brass bar from p0 to p1, textured from the master's rod, with a soft shadow."""
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    L = float(np.hypot(*(p1 - p0)))
    tex = K["rod_tex"]
    th, tw = tex.shape[:2]
    reps = int(np.ceil(L / th)) + 1
    strip = np.vstack([tex if i % 2 == 0 else tex[::-1] for i in range(reps)])[:int(np.ceil(L)) + 2]
    strip = cv2.resize(strip, (width, strip.shape[0]), interpolation=cv2.INTER_AREA)
    a = np.ones(strip.shape[:2], np.float32); a[:, :1] = 0.4; a[:, -1:] = 0.4
    ang = np.degrees(np.arctan2(p1[1] - p0[1], p1[0] - p0[0])) - 90.0
    hs, ws = strip.shape[:2]
    src = np.float32([[ws / 2, 0], [ws / 2, hs - 2], [0, 0]])
    d = (p1 - p0) / L
    nrm = np.array([d[1], -d[0]])                                       # the strip's left edge stays on the bar's left
    dst = np.float32([p0, p0 + d * (hs - 2), p0 + nrm * (ws / 2)])
    M = cv2.getAffineTransform(src, dst)
    x0 = int(max(0, min(p0[0], p1[0]) - width - 20)); x1 = int(min(W, max(p0[0], p1[0]) + width + 20))
    y0 = int(max(0, min(p0[1], p1[1]) - width - 20)); y1 = int(min(H, max(p0[1], p1[1]) + width + 20))
    M[0, 2] -= x0; M[1, 2] -= y0
    im = cv2.warpAffine(strip, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    sh = bl(np.roll(al, (10, 7), (0, 1)), 5)[..., None]
    reg = f[y0:y1, x0:x1]
    reg *= 1 - 0.45 * sh
    al = al[..., None]
    f[y0:y1, x0:x1] = reg * (1 - al) + im * al


def fan(f, K, psi, rattle=0.0, t=0.0):
    """Fold the fan leaf by leaf: each leaf turns rigidly about the pivot toward the middle and slides
    under the one inside it, casting a thin shadow on it. The right-hand leaf is the driven one: it
    turns exactly as the rod says; the others in proportion to how far they sit from the middle."""
    drive = psi - TL.ATT_A0                                             # degrees the driven leaf has turned
    ref = TL.ATT_A0 + 90.0
    x0, y0, x1, y1 = 40, 20, 1040, 600
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - PV[0], yy - PV[1]
    r = np.hypot(dx, dy)
    al = np.degrees(np.arctan2(dy, dx))
    al = np.where(al > 90, al - 360, al)
    leaves = []
    for i in range(len(LEAF_EDGES) - 1):
        a0, a1 = LEAF_EDGES[i], LEAF_EDGES[i + 1]
        m = (a0 + a1) / 2
        rot = drive * (m + 90.0) / ref
        if i == len(LEAF_EDGES) - 2:
            rot = drive
        if rattle:
            rot += rattle * np.sin(i * 2.3 + t * 1.9) * (abs(m + 90) / 90.0 + 0.3)
        leaves.append((abs(m + 90), a0, a1, rot))
    leaves.sort(key=lambda z: -z[0])                                    # outer leaves first: inner ones lie on top
    for _, a0, a1, rot in leaves:
        th = al - rot                                                   # where this pixel was on the drawn fan
        inside = np.clip(np.minimum(th - a0 + 0.6, a1 + 0.6 - th) / 0.8, 0, 1)
        if inside.max() <= 0:
            continue
        tr = np.radians(th)
        mx = (PV[0] + r * np.cos(tr)).astype(np.float32); my = (PV[1] + r * np.sin(tr)).astype(np.float32)
        a = cv2.remap(K["fan_a"], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * inside
        if a.max() <= 0.01:
            continue
        img = cv2.remap(K["fan_img"], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        # this leaf's shadow on what is under it (the leaf beside it, or the wall), toward the outside
        side = 1.0 if (a0 + a1) / 2 > -90 else -1.0
        sh = bl(np.roll(np.roll(a, 4, 0), int(5 * side), 1), 3.5)[..., None]
        reg = f[y0:y1, x0:x1]
        reg *= 1 - 0.42 * sh * (1 - a[..., None])
        # its edge catches the light where it overlaps
        edge = np.clip(a - bl(a, 1.5), 0, 1)[..., None]
        a3 = a[..., None]
        f[y0:y1, x0:x1] = reg * (1 - a3) + (img * (1 + 0.25 * edge)) * a3
    # the whole fan's shadow on the wall
    return


def fan_shadow(f, K, psi):
    drive = psi - TL.ATT_A0
    x0, y0, x1, y1 = 40, 20, 1040, 600
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - PV[0], yy - PV[1]
    r = np.hypot(dx, dy)
    al = np.degrees(np.arctan2(dy, dx)); al = np.where(al > 90, al - 360, al)
    # the folded outline: the leaves' span shrinks with the drive
    sp = (TL.ATT_A0 + 90.0 + drive) / (TL.ATT_A0 + 90.0)
    th = -90.0 + (al + 90.0) / max(sp, 1e-3)
    tr = np.radians(th)
    mx = (PV[0] + r * np.cos(tr)).astype(np.float32); my = (PV[1] + r * np.sin(tr)).astype(np.float32)
    a = cv2.remap(K["fan_a"], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a[np.abs(th + 90) > 92] = 0
    sh = bl(np.roll(np.roll(a, 14, 0), 9, 1), 9)[..., None]
    f[y0:y1, x0:x1] *= 1 - 0.55 * sh


def crank_disc(f, K, deg):
    """A brass disc on the rotor hub, open between three spokes so the blades show through. It turns
    with the rotor and carries the rod's pin on its rim."""
    R = DISC_R + 6
    hx, hy = TL.HUB
    S_ = 4
    n = 2 * R * S_
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) + 0.5) / S_ - R
    rr = np.hypot(xx, yy)
    an = np.degrees(np.arctan2(yy, xx)) - deg
    ring = (rr > DISC_R - 17) & (rr < DISC_R)
    spoke = (np.abs(((an + 30) % 120) - 30) * np.pi / 180 * rr < 7) & (rr < DISC_R - 10)
    boss = rr < 30
    m = (ring | spoke | boss).astype(np.float32)
    m = cv2.resize(m, (2 * R, 2 * R), interpolation=cv2.INTER_AREA)
    # brass, lit from the upper left, bevelled at its edges
    gx, gy = (np.mgrid[0:2 * R, 0:2 * R].astype(np.float32) - R)[::-1]
    h = bl(m, 2.0)
    nx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); ny = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    lit = np.clip(0.78 - 1.6 * (nx * -0.6 + ny * -0.8), 0.35, 1.5)
    tone = lit * (1.08 - 0.25 * (gx + gy + 2 * R) / (4 * R))
    brass = K["brass"][None, None, :] * tone[..., None]
    brass += K["brass_grain"][:2 * R, :2 * R] * 0.6
    ix, iy = int(hx) - R, int(hy) - R
    sh = bl(np.roll(np.roll(m, 6, 0), 5, 1), 3)[..., None]
    reg = f[iy:iy + 2 * R, ix:ix + 2 * R]
    reg *= 1 - 0.5 * sh
    a = m[..., None]
    f[iy:iy + 2 * R, ix:ix + 2 * R] = reg * (1 - a) + brass * a


def rotor(f, K, deg):
    R = ROTOR_R
    hx, hy = int(TL.HUB[0]), int(TL.HUB[1])
    grain, light = K["rotor"]
    M = cv2.getRotationMatrix2D((R, R), -deg, 1.0)
    g = cv2.warpAffine(grain, M, (2 * R, 2 * R), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    reg = f[hy - R:hy + R, hx - R:hx + R]
    a = K["rotor_a"]
    f[hy - R:hy + R, hx - R:hx + R] = reg * (1 - a) + g * light * a


def lungs(K, fl, swell):
    """Bellows: emptying, each lung narrows toward its collar (up to 15 %) and its folds close up from
    the bottom fold upward, the deep folds darkening; the collars stay fixed. A held breath swells
    them a little past full."""
    e = float(np.clip(1.0 - fl, -0.15, 1.15))
    y0, y1 = 1180, 1860
    yy, xx = np.mgrid[y0:y1, 0:W].astype(np.float32)
    yn = np.clip((yy - 1225) / (1830 - 1225), 0, 1)
    ey = np.clip(e * 1.45 - (1 - yn) * 0.45, -0.15, 1.15)               # the bottom empties first
    ey = np.where((ey > 0) & (ey < 1), ey * ey * (3 - 2 * ey), ey)
    w = TL.sstep(1222, 1300, yy) * (1 - TL.sstep(1640, 1742, yy) * ((xx > 325) & (xx < 755)))   # anchored to the base
    belly = 0.55 + 0.45 * np.sin(np.pi * yn)                           # a bag empties most at its belly
    k = 1 + (-0.21 * ey * belly + 0.03 * swell) * w
    cx = np.where(xx < 540, LUNG_CX[0], LUNG_CX[1]).astype(np.float32)
    mx = (cx + (xx - cx) / k).astype(np.float32)
    my = (yy - y0).astype(np.float32)                                   # bottoms stay on their base
    img = cv2.remap(K["lung_img"][y0:y1].astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    aL = cv2.remap(K["lung_aL"][y0:y1], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    aR = cv2.remap(K["lung_aR"][y0:y1], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = np.where(xx < 540, aL, aR)                                      # each half shows only its own lung
    lum = img.mean(2, keepdims=True)
    deep = np.clip(1 - lum / 90.0, 0, 1)                                # the folds' own shadows
    eyc = np.clip(ey, 0, 1)[..., None]
    img = img * (1 - 0.45 * eyc * deep) * (1 - 0.07 * eyc)
    hp = img - bl(img, 5)
    img = img + hp * 0.35 * eyc
    return img, a, (y0, y1)


def hairs(f, t, sway, tremble, whip):
    """Four tapered hairs rooted in the nostril, drawn: they sway with the air, tremble while the
    breath is held, and whip out to the left on the sneeze."""
    x0, y0, x1, y1 = 60, 900, 380, 1130
    S_ = 4
    lay = np.zeros(((y1 - y0) * S_, (x1 - x0) * S_), np.float32)
    col = np.zeros(lay.shape + (3,), np.float32)
    spec = [  # root x, root y, length, rest angle (deg, 90 = straight down, 180 = left), base width, curl
        (297, 964, 104, 118, 2.4, -0.55),
        (306, 968, 78, 104, 2.0, -0.35),
        (290, 967, 66, 132, 1.8, -0.7),
        (312, 972, 52, 96, 1.6, -0.25)]
    tones = [(132, 168, 196), (112, 146, 172), (146, 180, 204), (100, 130, 156)]   # the master hair's cream
    for j, (rx, ry, L, a0, wd, curl) in enumerate(spec):
        jit = tremble * 7.0 * np.sin(t * (3.1 + 0.7 * j) + j * 1.7)
        ang = a0 + sway * (0.8 + 0.1 * j) + jit + whip * (60.0 + 6 * j)
        cu = curl * (1 - 0.5 * min(abs(whip), 1.0)) - 0.25 * whip          # whipped, they bend back like hair, not needles
        pts = []
        p = np.array([rx, ry], float)
        n = 22
        for k in range(n + 1):
            u = k / n
            th = np.radians(ang + cu * 60.0 * u * u)
            pts.append(p.copy())
            p = p + (L / n) * np.array([np.cos(th), np.sin(th)])
        for k in range(len(pts) - 1):
            u = k / n
            wdt = max(0.35, wd * (1 - u) ** 0.8)
            q0 = ((pts[k] - [x0, y0]) * S_).astype(int); q1 = ((pts[k + 1] - [x0, y0]) * S_).astype(int)
            cv2.line(lay, tuple(int(v) for v in q0), tuple(int(v) for v in q1), 1.0, max(1, int(round(wdt * S_))), cv2.LINE_AA)
            cv2.line(col, tuple(int(v) for v in q0), tuple(int(v) for v in q1), tones[j], max(1, int(round(wdt * S_))), cv2.LINE_AA)
    lay = cv2.resize(lay, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    col = cv2.resize(col, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    al = np.clip(lay, 0, 1)[..., None] * 0.85
    colr = col / np.maximum(lay[..., None], 1e-3)
    reg = f[y0:y1, x0:x1]
    sh = bl(np.roll(np.roll(lay, 3, 0), 2, 1), 1.5)[..., None]          # each hair's faint shadow on the wall
    reg *= 1 - 0.35 * sh
    f[y0:y1, x0:x1] = reg * (1 - al) + colr * al


def hair(f, K, deg, tuft=False):
    img, a = K["tuft"] if tuft else K["hair"]
    root = TUFT_ROOT if tuft else HAIR_ROOT
    x0, y0, x1, y1 = (20, 900, 420, 1130)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - HAIR_ROOT[0], yy - HAIR_ROOT[1]
    r = np.hypot(dx, dy)
    t = np.radians(-deg * np.clip(r / 140.0, 0, 1.3))                   # bends more toward the tip
    sx = HAIR_ROOT[0] + dx * np.cos(t) - dy * np.sin(t) + (root[0] - HAIR_ROOT[0])
    sy = HAIR_ROOT[1] + dx * np.sin(t) + dy * np.cos(t) + (root[1] - HAIR_ROOT[1])
    im = cv2.remap(img, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    al = cv2.remap(a, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[..., None]
    reg = f[y0:y1, x0:x1]
    f[y0:y1, x0:x1] = reg * (1 - al) + im * al


def mist(f, t):
    """The sneeze leaves the nostril as a dense burst blown left and a little down, with a few fine
    droplets flying further; thinned out in half a second."""
    if t is None or t > 24:
        return
    rng = np.random.default_rng(5)
    x0, y0, x1, y1 = 0, 760, 460, 1260
    lay = np.zeros((y1 - y0, x1 - x0), np.float32)
    n = 420                                                              # v2: a burst a phone can see
    ang = np.radians(rng.normal(194, 14, n)); sp = rng.uniform(40, 135, n); r0 = rng.uniform(4, 10, n)
    for i in range(n):
        d = sp[i] * (1 - np.exp(-t / 2.6)) * 2.6
        x = 290 + d * np.cos(ang[i]); y = 982 + d * np.sin(ang[i]) + 0.18 * t * t
        rad = r0[i] * 0.7 + t * 0.8                                        # v2: fine spray, not a cloud
        if 0 <= x < x1 and y0 <= y < y1:
            ln = 10 + 22 * np.exp(-t / 4.0)                                  # drawn out along its flight while it is fast
            cv2.ellipse(lay, (int(x - x0), int(y - y0)), (int(rad + ln), int(max(1, rad * 0.6))), float(np.degrees(ang[i])), 0, 360,
                        0.30, -1, cv2.LINE_AA)
    lay = bl(lay, 2.5) * 0.80 * np.exp(-t / 7.5) * TL.sstep(0, 1.0, t)
    drops = np.zeros_like(lay)
    for i in range(140):
        d = rng.uniform(60, 230) * (1 - np.exp(-t / 2.0)) * 1.6
        a = np.radians(rng.normal(196, 9))
        x = 290 + d * np.cos(a); y = 982 + d * np.sin(a) + 0.5 * t * t
        if 0 <= x < x1 and y0 <= y < y1:
            cv2.circle(drops, (int(x - x0), int(y - y0)), 1, 1.0, -1, cv2.LINE_AA)
    drops = bl(drops, 0.6) * 0.9 * np.exp(-t / 6.0)
    lay = np.clip(lay + drops, 0, 0.70)[..., None]
    reg = f[y0:y1, x0:x1]
    f[y0:y1, x0:x1] = reg * (1 - lay) + np.array([212, 218, 224], np.float32) * lay


NOSTRIL = (352.0, 930.0)          # centre of the nostril wing: it flares out from here
NOSETIP = (222.0, 868.0)


def nose(f, K, fl):
    """The nostril wing flares (fl > 0) or pinches (fl < 0) and the tip lifts: a warp of the drawing."""
    if abs(fl) < 0.003:
        return
    x0, y0, x1, y1 = 120, 720, 520, 1080
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = gx - NOSTRIL[0], gy - NOSTRIL[1]
    w = np.exp(-(dx * dx + dy * dy) / (2 * 78.0 ** 2))
    s = 1 + 0.06 * fl * w                                               # 6 % wider at the wing
    mx = NOSTRIL[0] + dx / s; my = NOSTRIL[1] + dy / (1 + 0.035 * fl * w)
    wt = np.exp(-((gx - NOSETIP[0]) ** 2 + (gy - NOSETIP[1]) ** 2) / (2 * 70.0 ** 2))
    my = my + 5.0 * fl * wt                                             # the tip lifts with the "ah..."
    f[y0:y1, x0:x1] = cv2.remap(np.ascontiguousarray(f), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC)


def frame(c, K):
    psi, fl = TL.psi(c), TL.fill(c)
    held, frz, bt = TL.held(c), TL.frozen(c), TL.blast(c)
    f = K["base_lungs"].copy()
    img, a, (y0, y1) = lungs(K, TL.lung(c), held)
    reg = f[y0:y1]
    f[y0:y1] = reg * (1 - a[..., None]) + img * a[..., None]
    rattle = 0.0 if bt is None else 3.2 * np.exp(-max(bt - 3, 0) / 5.0) * TL.sstep(2, 3.5, bt)
    fan_shadow(f, K, psi)
    fan(f, K, psi, rattle, c)
    turn = 360.0 * TL.turns(c)
    rotor(f, K, turn)
    crank_disc(f, K, turn)
    paste(f, K["hubcap"], TL.HUB)
    q = TL.pin(c)
    att = TL.att(psi)
    bar(f, K, att, q, 30)                                               # the rod
    paste(f, K["knob_pin"], q, scale=1.3)
    paste(f, K["knob_top"], att)
    paste(f, K["knob_pivot"], PV)
    # hairs: drawn by the air, trembling while the breath is held, still in the freeze, whipped by the sneeze
    air = TL.airflow(c)
    sway = 26.0 * np.tanh(air * 8.0)
    whip = 0.0
    if bt is not None:
        whip = TL.sstep(0, 1.2, bt) * np.exp(-max(bt - 3, 0) / 4.0) * np.cos(max(bt - 3, 0) * 0.75)
    nose(f, K, TL.flare(c))
    hairs(f, c, sway, held * (1 - frz), whip)
    mist(f, bt)
    j = TL.jolt(c)
    if abs(j) > 0.05:                                                   # the machine kicks inside its frame
        x0, x1, y0, y1 = 44, 1036, 34, 1886
        M = np.float32([[1, 0, j], [0, 1, -0.35 * j]])
        f[y0:y1, x0:x1] = cv2.warpAffine(f[y0:y1, x0:x1], M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(f, 0, 255).astype(np.uint8)


def credit_plate(img, cx=196, cy=1134, text="PROMPTANATOMY.APP", size=17):
    """The maker's plate (docs/rules-loops.md): oxidised brass, two rivets, engraved Roman capitals,
    on the wall under the nose. Painted once, so it cannot drift."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rng = np.random.default_rng(11)
    f = ImageFont.truetype(FONT, size); tr = 1.9
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]
    tw = sum(ws) + tr * (len(text) - 1)
    pw, ph = int(tw + 40), 33
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    under = cv2.GaussianBlur(img[y0:y0 + ph, x0:x0 + pw].mean(2), (0, 0), 14)
    light = 0.80 + 0.20 * under / (under.mean() + 1e-6)
    mott = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 5)
    mott = mott / (np.abs(mott).max() + 1e-6)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 0.8) * 0.05
    tone = (0.92 + 0.14 * mott + fine) * light * (1.06 - 0.16 * yy / ph) * (1.0 - 0.18 * xx / pw)   # lit from the upper left
    brass = np.stack([46 * tone, 82 * tone, 120 * tone], 2)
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
        d.text((x, ph / 2 - 12.5), ch, font=f, fill=255); x += w + tr
    ta = np.asarray(t).astype(np.float32) / 255
    lip = np.clip(np.roll(ta, (1, 1), (0, 1)) - ta, 0, 1)[..., None]
    shade = np.clip(np.roll(ta, (-1, -1), (0, 1)) - ta, 0, 1)[..., None]
    brass = brass * (1 + 0.68 * lip) * (1 - 0.30 * shade)                       # v2: engraving harder, as on the heart and pain
    brass = brass * (1 - 0.97 * ta[..., None]) + np.array([6, 11, 18], np.float32) * 0.97 * ta[..., None]
    for sx in (10, pw - 11):
        cv2.circle(brass, (sx, ph // 2), 4, (30, 54, 80), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx - 1, ph // 2 - 1), 2, (96, 150, 190), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx, ph // 2), 5, (16, 28, 40), 1, cv2.LINE_AA)
    sh = np.zeros(img.shape[:2], np.float32); sh[y0 + 2:y0 + ph + 2, x0 + 1:x0 + pw + 1] = al
    img = img * (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 2.2))[..., None]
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
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--range", nargs=2, type=int, default=(0, N))
    ap.add_argument("--fps", type=int, default=30, choices=[30, 60])
    ap.add_argument("--part", default="0/1", help="k/n: every n-th picture from k, for parallel runs")
    a = ap.parse_args()
    K = load()
    finish_plate(K, a.credit == "plate")
    os.makedirs(a.out, exist_ok=True)
    if a.stills is not None:
        for c in (a.stills or [0, 21.5, 26, 32, 100, 172]):
            cv2.imwrite("%s/still_%05.1f.png" % (a.out, c), frame(c, K))
        raise SystemExit
    sub = a.fps // 30                                                       # 60 fps: the same clock, drawn at every half frame
    fd = os.path.join(a.out, "f" if sub == 1 else "f60"); os.makedirs(fd, exist_ok=True)
    hh = a.size * 16 // 9
    k0, kn = (int(x) for x in a.part.split("/"))
    for i in range(a.range[0] * sub + k0, a.range[1] * sub, kn):
        c = i / sub
        im = frame(c, K)
        if a.size != W:
            im = cv2.resize(im, (a.size, hh), interpolation=cv2.INTER_AREA)
        cv2.imwrite("%s/f%03d.png" % (fd, i), im)
    print(fd)
