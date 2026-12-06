#!/usr/bin/env python3
"""COFFEE FIX.: everything the rig needs, in the coordinates of the wide plate (1438 x 2576).

  plate    Gemini's wide picture (the copper pot on its brass arm, the goblet, the robe) with the master frame's
           cut-open head registered into it (the master scaled 0.742); the clock's hand and the painted stream taken out
  poses    the smiths' seven poses: A wait (01), B drink (04), C red up (06), D red strikes (07), E alarm (12),
           F asleep (13), W waking (Gemini's in-between), each only inside the workshop box
  hand     the clock hand as a sprite, turned about the clock's centre by the rig
  eyes     the man's eye, open by degrees: awake (eye_4), wide (eye_3), bloodshot (eye_1)

    python3 src/plate.py         # data/plate.npz
"""
import os, numpy as np, cv2
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
S = "sources/"


def gray(a): return cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
SIFT = cv2.SIFT_create(8000)


def register(src, dst, keep=None, thr=2.5):
    """similarity src -> dst from SIFT; keep(x, y) limits which src points vote"""
    k1, d1 = SIFT.detectAndCompute(gray(src), None); k2, d2 = SIFT.detectAndCompute(gray(dst), None)
    mt = [m for m, n in cv2.BFMatcher().knnMatch(d1, d2, k=2) if m.distance < 0.75 * n.distance]
    p1 = np.float32([k1[m.queryIdx].pt for m in mt]); p2 = np.float32([k2[m.trainIdx].pt for m in mt])
    if keep is not None:
        s = np.array([keep(*p) for p in p1]); p1, p2 = p1[s], p2[s]
    A, inl = cv2.estimateAffinePartial2D(p1, p2, ransacReprojThreshold=thr)
    return A, int(inl.sum())


# ---------------------------------------------------------------- the head, from the master, into the wide picture
M = cv2.imread(S + "overclock_01.png"); Z = cv2.imread(S + "keys/gemini_zoomout.jpg"); H, W = Z.shape[:2]
OPEN = np.array([(210, 130), (330, 60), (560, 20), (800, 15), (1080, 40), (1080, 1390), (900, 1420), (700, 1445),
                 (560, 1475), (470, 1505), (430, 1445), (415, 1330), (330, 1230), (300, 1000), (290, 700), (300, 450), (250, 250)], np.int32)
OPEN_F = OPEN.reshape(-1, 1, 2).astype(np.float32)
A, n = register(M, Z, keep=lambda x, y: cv2.pointPolygonTest(OPEN_F, (float(x), float(y)), True) > -40)
print("master -> plate: scale %.4f, %d matches" % (np.hypot(A[0, 0], A[0, 1]), n))


def to_plate(img, flags=cv2.INTER_CUBIC): return cv2.warpAffine(img, A, (W, H), flags=flags, borderMode=cv2.BORDER_REFLECT)
def mask_to_plate(m): return cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


m = np.zeros(M.shape[:2], np.float32); cv2.fillPoly(m, [OPEN], 1.0)
OPEN_P = cv2.GaussianBlur(mask_to_plate(m), (0, 0), 5)
ring = (cv2.GaussianBlur((OPEN_P > 0.02).astype(np.float32), (0, 0), 25) > 0.05).astype(np.float32)[..., None]


def grade(img_p):
    """match the master's grade to Gemini's around the cut, smoothly"""
    r = cv2.GaussianBlur(Z.astype(np.float32) * ring, (0, 0), 60) / (cv2.GaussianBlur(img_p.astype(np.float32) * ring, (0, 0), 60) + 1)
    return np.clip(img_p * np.clip(r, 0.8, 1.25), 0, 255)
RATIO = None

# ---------------------------------------------------------------- the clock: take the hand off, keep it as a sprite
CC = np.array([759.0, 310.0])                                     # the clock's centre, master px
hv = cv2.cvtColor(M, cv2.COLOR_BGR2HSV)
hand = np.zeros(M.shape[:2], np.uint8); hand[138:300, 738:782] = 255
hand &= ((hv[..., 2] < 95).astype(np.uint8) * 255)
hand = cv2.dilate(hand, np.ones((5, 5), np.uint8))
HAND_RGBA = np.dstack([M, cv2.GaussianBlur(hand, (0, 0), 0.8)])[120:330, 720:800]   # pointing up, centre at (39, 190)
face = M.copy()                                                   # the strip under the hand: the 6 o'clock strip, turned
strip = M[324:482, 739:779][::-1, ::-1].astype(np.float32)        # (its bar becomes the 12)
sm = np.zeros((158, 40), np.float32); sm[4:-4, 6:-6] = 1; sm = cv2.GaussianBlur(sm, (0, 0), 2.5)[..., None]
face[138:296, 739:779] = (face[138:296, 739:779] * (1 - sm) + strip * sm).astype(np.uint8)
hub = np.zeros(M.shape[:2], np.uint8); cv2.circle(hub, (759, 310), 18, 255, -1)
HUB_RGBA = np.dstack([M, cv2.GaussianBlur(hub, (0, 0), 0.8)])[290:330, 739:779]

# ---------------------------------------------------------------- the plate
WP = grade(to_plate(face)); RAT = None
plate = Z * (1 - OPEN_P[..., None]) + WP * OPEN_P[..., None]
# the painted stream comes out: the rig pours its own
pc = plate.clip(0, 255).astype(np.float32); b_, g_, r_ = pc[..., 0], pc[..., 1], pc[..., 2]
win = np.zeros((H, W), np.uint8); cv2.fillPoly(win, [np.array([(548, 1010), (600, 1000), (660, 1150), (650, 1285), (590, 1285), (545, 1120)], np.int32)], 1)
st = ((((r_ - g_) > 9) & ((r_ - b_) > 18)) | (r_ + g_ + b_ < 60)) & (win > 0)
st = cv2.dilate(st.astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
cv2.line(st, (566, 1000), (590, 1120), 255, 22); cv2.line(st, (590, 1120), (600, 1290), 255, 18)
plate = cv2.inpaint(plate.clip(0, 255).astype(np.uint8), st, 9, cv2.INPAINT_TELEA)

# the painted steam comes out too: the rig draws its own, rising
pf = plate.astype(np.float32); hvp = cv2.cvtColor(plate, cv2.COLOR_BGR2HSV).astype(np.float32)
air = np.zeros((H, W), np.uint8)
cv2.fillPoly(air, [np.array([(300, 520), (680, 520), (660, 860), (600, 960), (590, 1095), (645, 1140), (668, 1272), (560, 1300), (420, 1320), (300, 1150)], np.int32)], 1)
skin_or_metal = (hvp[..., 1] > 90).astype(np.uint8)
air &= (1 - cv2.dilate(skin_or_metal, np.ones((7, 7), np.uint8)))
potz = np.zeros((H, W), np.uint8); cv2.fillPoly(potz, [np.array([(0, 620), (400, 620), (432, 700), (442, 905), (470, 962), (560, 978), (612, 992), (612, 1050), (432, 1128), (250, 1230), (0, 1230)], np.int32)], 1)
air &= (1 - potz)                                                  # the pot's highlights are not steam
gp_ = cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY).astype(np.float32)
src = ((air > 0) & (gp_ < cv2.GaussianBlur(gp_, (0, 0), 25) + 2)).astype(np.float32)          # the darker, steam-free wall
srcw = src + (1 - air) * ((hvp[..., 2] < 90) & (hvp[..., 1] < 120)).astype(np.float32)
est = np.zeros_like(pf); got = np.zeros((H, W), np.float32)
for sg in (10, 25, 60, 140):
    num = cv2.GaussianBlur(pf * srcw[..., None], (0, 0), sg); den = cv2.GaussianBlur(srcw, (0, 0), sg)
    w_ = np.clip(den / 0.2, 0, 1) * (1 - got); est += num / np.maximum(den, 1e-6)[..., None] * w_[..., None]; got += w_
est /= np.maximum(got, 1e-6)[..., None]
steam_m = cv2.GaussianBlur(cv2.dilate(((gp_ - cv2.cvtColor(est.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)) > 1.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32) * air, (0, 0), 3)
steam_m = np.clip(steam_m * 2.0, 0, 1)[..., None]
tile_ = pf[80:480, 40:520]; grain_ = tile_ - cv2.GaussianBlur(tile_, (0, 0), 5)
gy_ = np.tile(grain_, (H // 400 + 1, W // 480 + 1, 1))[:H, :W]
plate = (pf * (1 - steam_m) + (est + gy_) * steam_m).clip(0, 255).astype(np.uint8)

# ---------------------------------------------------------------- the poses, inside the workshop box only
BOX = np.zeros(M.shape[:2], np.float32); cv2.rectangle(BOX, (335, 560), (1045, 1170), 1.0, -1)
BOX_P = cv2.GaussianBlur(mask_to_plate(BOX), (0, 0), 4)
ys, xs = np.where(BOX_P > 0.003); BY0, BY1, BX0, BX1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
poses = {}
for k, f in (("A", "01"), ("B", "04"), ("C", "06"), ("D", "07"), ("E", "12"), ("F", "13")):
    im = cv2.imread(S + "overclock_%s.png" % f)
    poses[k] = grade(to_plate(im))[BY0:BY1, BX0:BX1].clip(0, 255).astype(np.uint8)
Wk = cv2.imread(S + "keys/gemini_waking.jpg")
Aw, nw = register(Wk, M, keep=lambda x, y: True)
wk_m = cv2.warpAffine(Wk, Aw, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
wk_m = (wk_m.astype(np.float32) * cv2.GaussianBlur(M.astype(np.float32), (0, 0), 40) / (cv2.GaussianBlur(wk_m.astype(np.float32), (0, 0), 40) + 1)).clip(0, 255).astype(np.uint8)
poses["W"] = grade(to_plate(wk_m))[BY0:BY1, BX0:BX1].clip(0, 255).astype(np.uint8)
print("waking -> master: %d matches" % nw)
# the plate's own box is pose A, so a pose drawn over it changes only the smiths
plate[BY0:BY1, BX0:BX1] = (plate[BY0:BY1, BX0:BX1] * (1 - BOX_P[BY0:BY1, BX0:BX1, None]) + poses["A"] * BOX_P[BY0:BY1, BX0:BX1, None]).astype(np.uint8)

# ---------------------------------------------------------------- the eyes, registered to the plate
EYE_C = (825, 905); eyes = {}
em = np.zeros((H, W), np.float32); cv2.ellipse(em, EYE_C, (92, 68), -8, 0, 360, 1.0, -1); em = cv2.GaussianBlur(em, (0, 0), 9)
EY0, EY1, EX0, EX1 = EYE_C[1] - 110, EYE_C[1] + 110, EYE_C[0] - 130, EYE_C[0] + 130
for k, f in (("awake", "eye_4.jpg"), ("wide", "eye_3.jpg"), ("red", "eye_1.png")):
    E = cv2.imread(S + "keys/" + f)
    Ae, ne = register(E, plate, keep=lambda x, y, s=E.shape: True)
    R = cv2.warpAffine(E, Ae, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    R = R * cv2.GaussianBlur(plate.astype(np.float32), (0, 0), 30) / (cv2.GaussianBlur(R, (0, 0), 30) + 1)   # same light as the plate
    eyes[k] = R[EY0:EY1, EX0:EX1].clip(0, 255).astype(np.uint8); print("eye %s: %d matches" % (k, ne))

os.makedirs("data", exist_ok=True)
np.savez_compressed("data/plate.npz", plate=plate, A=A, CC=CC, hand=HAND_RGBA, hub=HUB_RGBA, box=BOX_P[BY0:BY1, BX0:BX1],
                    box_at=np.array([BX0, BY0]), eye_mask=em[EY0:EY1, EX0:EX1], eye_at=np.array([EX0, EY0]),
                    open=OPEN_P, **{"pose_" + k: v for k, v in poses.items()}, **{"eye_" + k: v for k, v in eyes.items()})
cv2.imwrite("build/board/plate_clean.png", plate)
print("data/plate.npz")
