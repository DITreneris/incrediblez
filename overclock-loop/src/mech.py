#!/usr/bin/env python3
"""COFFEE FIX.: the coffee machine's moving parts, cut from the plate (data/plate.npz), plate coordinates.

  pot      the copper pot as a sprite that tips about its hinge on the arm; the wall behind it rebuilt
  gears    the toothed rings of the three gears on the arm (the left one completed off the canvas's edge from
           its own teeth); the links lying over them stay as they are
  tube     the red tube in the head, made coffee brown, and its centre line for the pulse
    python3 src/mech.py          # data/mech.npz
"""
import os, numpy as np, cv2
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = np.load("data/plate.npz"); P = D["plate"].astype(np.float32); H, W = P.shape[:2]; A = D["A"]
def mp(x, y): return tuple((A @ np.array([x, y, 1.0])).tolist())     # master px -> plate px

# ---------------------------------------------------------------- the pot
POT_POLY = np.array([(0, 640), (430, 640), (610, 975), (610, 1045), (430, 1120), (300, 1208), (245, 1220), (200, 1205), (150, 1172), (125, 1140), (90, 1110), (0, 1050)], np.int32)   # down to the pot's rim, not the arm
poly = np.zeros((H, W), np.uint8); cv2.fillPoly(poly, [POT_POLY], 1)
b, g, r = cv2.split(P)
copper = ((r - g > 14) | ((r + g + b) / 3 > 95)) & (poly > 0)
copper = cv2.morphologyEx(copper.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(copper)
keep = np.zeros_like(copper); keep[lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])] = 1      # the pot, not specks of steam
keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
fill = keep.copy(); cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(fill, cnts, -1, 1, -1)
POT_A = cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 1.0)
ys, xs = np.where(POT_A > 0.01); PY0, PY1, PX0, PX1 = ys.min() - 4, ys.max() + 5, max(xs.min() - 4, 0), xs.max() + 5
POT = np.dstack([P[PY0:PY1, PX0:PX1], POT_A[PY0:PY1, PX0:PX1] * 255]).astype(np.uint8)
POT_PIVOT = np.array([103.0, 1157.0]); SPOUT = np.array([566.0, 1000.0])   # the knob it sits on, the spout tip


def normconv(img, m, s):
    num = cv2.GaussianBlur(img * m[..., None], (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)[..., None]
    return num / np.maximum(den, 1e-4)


def fill_multi(img, src, sigmas=(18, 40, 90, 200)):
    out = np.zeros_like(img); got = np.zeros(img.shape[:2], np.float32)
    for sg in sigmas:
        num = cv2.GaussianBlur(img * src[..., None], (0, 0), sg); den = cv2.GaussianBlur(src, (0, 0), sg)
        est = num / np.maximum(den, 1e-6)[..., None]; w = np.clip(den / 0.15, 0, 1) * (1 - got)
        out += est * w[..., None]; got += w
    return out / np.maximum(got, 1e-6)[..., None]

# the wall behind: a smooth fill from the wall around it, with the canvas grain of a clean wall patch on top
hole = cv2.dilate(fill, np.ones((25, 25), np.uint8)).astype(np.float32)
wall = (1 - hole); wall[:, :] *= 1.0
hvW = cv2.cvtColor(P.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
smooth = fill_multi(P, wall * ((hvW[..., 2] < 120) & (hvW[..., 1] < 140)).astype(np.float32))
tile = P[60:560, 20:620]; grain = tile - cv2.GaussianBlur(tile, (0, 0), 6)
gy = np.tile(grain, (H // 500 + 1, W // 600 + 1, 1))[:H, :W]
BG = P * (1 - cv2.GaussianBlur(hole, (0, 0), 4)[..., None]) + (smooth + gy) * cv2.GaussianBlur(hole, (0, 0), 4)[..., None]
BG = BG.clip(0, 255)
# where the pot's arm meets its hinge, keep the arm (it does not tip)
arm = np.zeros((H, W), np.float32); cv2.circle(arm, (103, 1157), 26, 1.0, -1); arm = cv2.GaussianBlur(arm, (0, 0), 3)[..., None]
BG = BG * (1 - arm) + P * arm


# ---------------------------------------------------------------- the goblet's arm: goblet, upper link, lower arm (with its piston)
ARM_POLYS = {
    "gob": np.array([(594, 1282), (690, 1283), (762, 1300), (784, 1328), (792, 1372), (706, 1496), (672, 1580), (612, 1706), (438, 1706), (436, 1584),
                     (515, 1488), (560, 1488), (590, 1476), (552, 1440), (556, 1380), (586, 1290)], np.int32),
    "link": np.array([(632, 1572), (672, 1556), (802, 1686), (794, 1750), (733, 1750), (622, 1610)], np.int32),
    "lower": np.array([(686, 1686), (748, 1696), (764, 1760), (700, 1862), (640, 1962), (632, 1975), (556, 2112), (516, 2152), (458, 2152), (428, 2100),
                       (470, 2048), (560, 1898), (638, 1756)], np.int32),
}
ROD = np.array([(582, 1950), (634, 1958), (542, 2138), (500, 2130)], np.int32)
allm = np.zeros((H, W), np.uint8)
for q in ARM_POLYS.values(): cv2.fillPoly(allm, [q], 1)
cv2.fillPoly(allm, [ROD], 1)
hvA = cv2.cvtColor(P.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
skin = ((hvA[..., 0] < 25) | (hvA[..., 0] > 160)) & (hvA[..., 1] > 70) & (hvA[..., 2] > 60)
FACE = np.zeros((H, W), np.uint8)                                  # his mouth and chin, right of the goblet's rim: never moved
cv2.fillPoly(FACE, [np.array([(690, 1225), (905, 1225), (905, 1525), (700, 1525), (742, 1424), (775, 1362), (776, 1340), (768, 1310),
                              (740, 1300), (700, 1288), (690, 1280)], np.int32)], 1)
skin_lips = FACE > 0
wall_src = ((hvA[..., 2] < 150) & ~cv2.dilate(skin.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).astype(np.float32) * (1 - cv2.dilate(allm, np.ones((15, 15), np.uint8)))
wallA = fill_multi(P, wall_src)
diff = np.abs(P - wallA).max(2)
arm_sprites = {}; anyA = np.zeros((H, W), np.float32)
for k, q in ARM_POLYS.items():
    pm = np.zeros((H, W), np.uint8); cv2.fillPoly(pm, [q], 1)
    if k == "lower": cv2.fillPoly(pm, [ROD], 1)
    a = (diff > 24).astype(np.uint8) & pm & (1 - skin_lips.astype(np.uint8))  # his lips stay his
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    f2 = a.copy(); cn, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(f2, cn, -1, 1, -1)
    f2 = cv2.morphologyEx(f2, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) & pm
    al = cv2.GaussianBlur(f2.astype(np.float32), (0, 0), 0.9); anyA = np.maximum(anyA, al)
    ys, xs = np.where(al > 0.01); y0, y1, x0, x1 = ys.min() - 3, ys.max() + 4, xs.min() - 3, xs.max() + 4
    arm_sprites[k] = (np.dstack([P[y0:y1, x0:x1], al[y0:y1, x0:x1] * 255]).astype(np.uint8), np.array([x0, y0]))
holeA = cv2.dilate((anyA > 0.05).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32) * (1 - cv2.dilate(skin_lips.astype(np.uint8), np.ones((3, 3), np.uint8)))
hs = cv2.GaussianBlur(holeA, (0, 0), 3)[..., None]
BG = BG * (1 - hs) + (wallA + gy).clip(0, 255) * hs
LIP, JOINT, ELBOW, BASE = (775.0, 1335.0), (645.0, 1555.0), (750.0, 1715.0), (455.0, 2115.0)

# ---------------------------------------------------------------- the gears: rings of teeth that turn; links stay on top
GEARS = {"left": ((62.0, 1626.0), 70, 104), "bottom": ((366.0, 2140.0), 66, 98), "small": ((492.0, 2175.0), 34, 56)}
LINKS = [np.array([(40, 1450), (165, 1450), (175, 1725), (95, 1740), (40, 1600)], np.int32),        # the arm over the left gear
         np.array([(225, 1905), (320, 1905), (470, 2050), (470, 2185), (300, 2185), (290, 2100), (225, 2000)], np.int32),   # the crank plate and links
         np.array([(470, 1960), (560, 1960), (560, 2120), (515, 2210), (470, 2200)], np.int32)]
links = np.zeros((H, W), np.float32); cv2.fillPoly(links, LINKS, 1.0); LINK_M = cv2.GaussianBlur(links, (0, 0), 2)


def ring(c, r0, r1):
    """the gear's ring as a square patch; angles off the canvas are filled from the teeth that are on it"""
    cx, cy = c; R = r1 + 6; y0, x0 = int(cy - R), int(cx - R)
    pad = cv2.copyMakeBorder(P.astype(np.float32), R + 2, R + 2, R + 2, R + 2, cv2.BORDER_CONSTANT, value=(-1, -1, -1))
    patch = pad[y0 + R + 2:y0 + R + 2 + 2 * R, x0 + R + 2:x0 + R + 2 + 2 * R].copy()
    pol = cv2.warpPolar(patch, (R, 720), (R, R), R, cv2.WARP_POLAR_LINEAR)          # rows: angle, cols: radius
    have = (pol[..., 0] >= 0).all(1)
    if not have.all():
        band = pol[have][:, r0:r1].mean((1, 2)); band -= band.mean()
        f = np.abs(np.fft.rfft(band)); f[:8] = 0; teeth = np.argmax(f) * 720 / band.size     # teeth per turn
        step = int(round(720 / teeth))
        for i in np.where(~have)[0]:
            for k in range(1, int(teeth)):
                j = (i + k * step) % 720
                if have[j]: pol[i] = pol[j]; break
    full = cv2.warpPolar(pol, (2 * R, 2 * R), (R, R), R, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP)
    yy, xx = np.mgrid[0:2 * R, 0:2 * R]; d = np.hypot(xx - R + 0.5, yy - R + 0.5)
    a = np.clip(d - r0 + 1, 0, 1) * np.clip(r1 + 4 - d, 0, 1)
    return full, a.astype(np.float32), (x0, y0)


rings = {k: ring(*v) for k, v in GEARS.items()}

# ---------------------------------------------------------------- the tube in the head: coffee, not blood
hv = cv2.cvtColor(P.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
op = D["open"]
redm = (((hv[..., 0] < 8) | (hv[..., 0] > 170)) & (hv[..., 1] > 110) & (hv[..., 2] > 60)).astype(np.float32) * (op > 0.5)
yy, xx = np.mgrid[0:H, 0:W]
lo = np.array(mp(380, 1110)); hi = np.array(mp(1080, 1520))
redm *= ((yy > lo[1]) & (yy < hi[1]) & (xx > lo[0])).astype(np.float32)
redm = cv2.morphologyEx(redm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
TUBE = cv2.GaussianBlur(redm, (0, 0), 1.2)
# its centre line, master px: from the throat up to the valve, and the two branches up to the cups
TUBE_IN = [mp(*p) for p in ((470, 1490), (560, 1440), (640, 1390), (680, 1330), (690, 1250), (690, 1200))]
TUBE_L = [mp(*p) for p in ((690, 1200), (640, 1230), (480, 1230), (445, 1190), (445, 1120))]
TUBE_R = [mp(*p) for p in ((690, 1200), (740, 1230), (900, 1230), (935, 1190), (935, 1120))]
SUN = (mp(690, 1165), 44 * np.hypot(A[0, 0], A[0, 1]))
CUPS = (mp(445, 1100), mp(935, 1100))

np.savez_compressed("data/mech.npz", bg=BG.astype(np.uint8), pot=POT, pot_at=np.array([PX0, PY0]), pot_pivot=POT_PIVOT, spout=SPOUT,
                    links=LINK_M, tube=TUBE, tube_in=np.array(TUBE_IN), tube_l=np.array(TUBE_L), tube_r=np.array(TUBE_R),
                    sun_c=np.array(SUN[0]), sun_r=SUN[1], cups=np.array(CUPS),
                    **{"gear_%s" % k: v[0].astype(np.uint8) for k, v in rings.items()},
                    **{"gear_%s_a" % k: v[1] for k, v in rings.items()},
                    **{"gear_%s_at" % k: np.array(v[2]) for k, v in rings.items()},
                    **{"arm_%s" % k: v[0] for k, v in arm_sprites.items()}, **{"arm_%s_at" % k: v[1] for k, v in arm_sprites.items()},
                    arm_pts=np.array([LIP, JOINT, ELBOW, BASE]),
                    gears=np.array([[*GEARS[k][0], GEARS[k][1], GEARS[k][2]] for k in ("left", "bottom", "small")]))
cv2.imwrite("build/board/mech_bg.png", BG.astype(np.uint8))
dbg = P.copy(); dbg[POT_A > 0.5] = dbg[POT_A > 0.5] * 0.5 + np.array([0, 255, 0]) * 0.5
dbg[TUBE > 0.5] = dbg[TUBE > 0.5] * 0.4 + np.array([255, 0, 255]) * 0.6
dbg[LINK_M > 0.5] = dbg[LINK_M > 0.5] * 0.6 + np.array([255, 200, 0]) * 0.4
for k_, (sp_, at_) in arm_sprites.items():
    a_ = sp_[..., 3] > 128; reg = dbg[at_[1]:at_[1] + a_.shape[0], at_[0]:at_[0] + a_.shape[1]]; reg[a_] = reg[a_] * 0.5 + np.array({'gob': (0, 255, 255), 'link': (255, 0, 0), 'lower': (0, 128, 255)}[k_]) * 0.5
for k, ((cx, cy), r0, r1) in GEARS.items(): cv2.circle(dbg, (int(cx), int(cy)), r0, (0, 0, 255), 2); cv2.circle(dbg, (int(cx), int(cy)), r1, (0, 0, 255), 2)
cv2.imwrite("build/board/mech_masks.png", cv2.resize(dbg.astype(np.uint8), (719, 1288)))
print("data/mech.npz")
