"""Plate and cut-outs from the master (archive_01) and the generated empty plate (keys/plate_empty.png).
    python3 src/cut.py      # data/cut.npz and build/board/cut_*.png"""
import numpy as np, cv2
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[1]
def load(p): return np.array(Image.open(R / p).convert("RGB")).astype(np.float32)
F1 = load("sources/archive_01.png")
g = lambda a: cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)

# ---- the empty plate, upscaled and registered on everything outside the press
P = load("sources/keys/plate_empty.png"); P = cv2.resize(P, (1080, round(P.shape[0] * 1080 / P.shape[1])), interpolation=cv2.INTER_CUBIC)
Pp = np.zeros_like(F1); Pp[:min(1920, P.shape[0])] = P[:1920]
reg = np.ones((1920, 1080), np.uint8); reg[600:1250, 250:1000] = 0
W = np.eye(2, 3, dtype=np.float32)
_, W = cv2.findTransformECC(g(F1), g(Pp), W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), reg, 5)
E_ = cv2.warpAffine(P, W, (1080, 1920), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
# match its colour to the master locally (the generator re-graded it a little)
ratio = cv2.GaussianBlur(F1 + 1, (0, 0), 25) / cv2.GaussianBlur(E_ + 1, (0, 0), 25)
E_ = E_ * np.clip(ratio, 0.7, 1.4)

# ---- what the press adds to the master
d = cv2.GaussianBlur(np.abs(E_ - F1).mean(-1), (0, 0), 1.5)
press = (d > 24).astype(np.uint8); press[:640] = 0; press[1070:] = 0; press[:, :395] = 0; press[:, 880:] = 0
press = cv2.morphologyEx(press, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))

# ---- the scholar: robe, skin, hair, in his box, in the master and in the empty plate (a different pose there)
def figure(img):
    h = cv2.cvtColor(img.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    robe = ((h[..., 0] < 10) | (h[..., 0] > 170)) & (h[..., 1] > 90) & (h[..., 2] > 50)
    skin = (h[..., 0] < 22) & (h[..., 1] > 40) & (h[..., 1] < 170) & (h[..., 2] > 130)
    hair = (h[..., 1] < 50) & (h[..., 2] > 150); hair[:, :] &= False; hair[630:700, 345:420] = ((h[..., 1] < 50) & (h[..., 2] > 150))[630:700, 345:420]
    m = np.zeros((1920, 1080), np.uint8); box = (slice(605, 960), slice(312, 465))
    m[box] = (robe | skin | hair)[box]
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, 4]); m = (lab == k).astype(np.uint8)
    ff = m.copy(); cv2.floodFill(ff, np.zeros((1922, 1082), np.uint8), (0, 0), 1); m[ff == 0] = 1   # fill holes
    return m
fig1, fig0 = figure(F1), figure(E_)
# the hand and the forearm on the bar are skin over wood: grow the master's figure to take them
fig1 = cv2.dilate(fig1, np.ones((3, 3), np.uint8))

# ---- the clean plate: the master, with the press and both scholars taken out
WC = (636.0, 934.0); WR = 120
yy, xx = np.mgrid[:1920, :1080]; disc = (np.hypot(xx - WC[0], yy - WC[1]) < WR).astype(np.uint8)
boxes = np.zeros((1920, 1080), np.uint8); boxes[645:799, 528:875] = 1
hole = cv2.dilate(((press > 0) | (fig1 > 0) | (fig0 > 0) | (boxes > 0) | (disc > 0)).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
plate = F1.copy()
use_e = hole & ~cv2.dilate(((fig1 > 0) | (fig0 > 0)).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
plate[use_e] = E_[use_e]                                   # the table, the shelf back, the wall behind the wheel
fill = cv2.dilate((hole & ~use_e).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & hole                                       # where a scholar stood: no clean source; fill from around
w = (~fill).astype(np.float32)
acc = None
for sg in (40, 14, 5):
    cw = cv2.GaussianBlur(w, (0, 0), sg)[..., None]; f = cv2.GaussianBlur(plate * w[..., None], (0, 0), sg) / (cw + 1e-6)
    k = np.clip((cw - 0.05) / 0.3, 0, 1); acc = f if acc is None else acc * (1 - k) + f * k
hp = F1 - cv2.GaussianBlur(F1, (0, 0), 2.5)
# wall grain: a clean patch of the shelf's back wall (above the ram, right of his hand), tiled with mirroring
pt = hp[648:706, 462:522]; pt = np.concatenate([pt, pt[:, ::-1]], 1); pt = np.concatenate([pt, pt[::-1]], 0)
grain = np.tile(pt, (1920 // pt.shape[0] + 1, 1080 // pt.shape[1] + 1, 1))[:1920, :1080]
plate[fill] = (acc + grain * 0.8)[fill]  # with the wall's grain
# behind the wheel and the books: tiles of the master's own clean back wall, mirrored, shaded to their surroundings
def tile(patch, shape):
    p = np.concatenate([patch, patch[:, ::-1]], 1); p = np.concatenate([p, p[::-1]], 0)
    return np.tile(p, (shape[0] // p.shape[0] + 2, shape[1] // p.shape[1] + 2, 1))[:shape[0], :shape[1]]
def put(region, patch, ring_w=6):
    patch = patch.copy(); v = patch.mean(-1); hi = v > np.percentile(v, 96); patch[hi] = np.median(patch.reshape(-1, 3), 0)   # no rivets in the tile
    ys, xs = np.where(region); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    t = tile(patch, (y1 - y0, x1 - x0))
    t = t * (np.median(plate[max(y0 - ring_w, 0):y0, x0:x1].reshape(-1, 3), 0) / np.median(t.reshape(-1, 3), 0)) ** 0 # keep the patch's tone
    r = region[y0:y1, x0:x1].astype(np.float32); r = cv2.GaussianBlur(r, (0, 0), 2.5)[..., None]
    ring = cv2.dilate(region.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~region
    t = t * (np.median(plate[ring].reshape(-1, 3), 0) / np.maximum(np.median(t.reshape(-1, 3), 0), 1))   # the surroundings' tone
    plate[y0:y1, x0:x1] = plate[y0:y1, x0:x1] * (1 - r) + t * r
disc_fill = (disc > 0) & (yy > 832) & (yy < 1040)
put(cv2.dilate(disc_fill.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool), F1[858:990, 762:828])
books_fill = np.zeros((1920, 1080), bool); books_fill[641:799, 528:876] = True
put(books_fill, F1[648:706, 458:524])
# where the scholar stood (in either picture): the back wall, except where the master shows bone beside him
hvm = cv2.cvtColor(F1.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
bone = (hvm[..., 2] > 140) & (hvm[..., 1] < 110) & (fig1 == 0)
stood = cv2.dilate(((fig1 > 0) | (fig0 > 0)).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~bone
stood &= ~books_fill; stood[:, 520:] = False; stood[960:] = False
put(stood, F1[648:706, 458:524])
edge = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.5)[..., None]
plate = F1 * (1 - edge) + plate * edge

# ---- sprites (RGBA, cut from the master), each with its offset
def sprite(mask, pad=2):
    ys, xs = np.where(mask > 0); y0, y1, x0, x1 = ys.min() - pad, ys.max() + pad + 1, xs.min() - pad, xs.max() + pad + 1
    a = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 0.7)[y0:y1, x0:x1]
    return np.dstack([F1[y0:y1, x0:x1], a * 255]).astype(np.uint8), np.array([x0, y0])
out = {"plate": plate.clip(0, 255).astype(np.uint8), "empty": E_.clip(0, 255).astype(np.uint8)}
BOOKS = [(536, 585), (593, 640), (650, 697), (706, 752), (761, 808), (817, 866)]; BT, BB = 650, 797
for i, (xa, xb) in enumerate(BOOKS):
    m = np.zeros((1920, 1080), np.uint8); cv2.rectangle(m, (xa, BT + 3), (xb, BB), 1, -1)
    cv2.ellipse(m, ((xa + xb) // 2, BT + 4), ((xb - xa) // 2, 4), 0, 180, 360, 1, -1)
    out[f"book{i}"], out[f"book{i}_at"] = sprite(m)
m = np.zeros((1920, 1080), np.uint8); m[708:790, 398:534] = press[708:790, 398:534]; out["ram"], out["ram_at"] = sprite(m)
link = (np.hypot(xx - WC[0], yy - WC[1]) > 55) & (xx < 572) & (abs(yy - WC[1]) < 34)
rot = cv2.warpAffine(F1, cv2.getRotationMatrix2D(WC, -60, 1.0), (1080, 1920), flags=cv2.INTER_CUBIC)
comp = F1.copy(); lk = cv2.GaussianBlur(link.astype(np.float32), (0, 0), 2)[..., None]; comp = comp * (1 - lk) + rot * lk
hv = cv2.cvtColor(comp.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
brassm = ((hv[..., 0] >= 8) & (hv[..., 0] <= 32) & (hv[..., 1] > 60) & (hv[..., 2] > 80)).astype(np.uint8) * disc
brassm = cv2.morphologyEx(cv2.morphologyEx(brassm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
hub = (np.hypot(xx - WC[0], yy - WC[1]) < 30).astype(np.uint8); brassm |= hub
wheel = np.dstack([comp, cv2.GaussianBlur(brassm.astype(np.float32), (0, 0), 0.8) * 255])
ys, xs = np.where(disc > 0); out["wheel"] = wheel[ys.min():ys.max() + 1, xs.min():xs.max() + 1].clip(0, 255).astype(np.uint8)
out["wheel_at"] = np.array([xs.min(), ys.min()]); out["wheel_c"] = np.array(WC)
# the connecting rod: the long straight part, from the ram pin down to the knee
rp, kn = np.array([445.0, 765.0]), np.array([485.0, 920.0])
t = (np.stack([xx, yy], -1) - rp) @ ((kn - rp) / np.linalg.norm(kn - rp)); dist = np.abs(((np.stack([xx, yy], -1) - rp) @ np.array([-(kn - rp)[1], (kn - rp)[0]])) / np.linalg.norm(kn - rp))
rodm = ((t > -14) & (t < np.linalg.norm(kn - rp) - 2) & (dist < 10)).astype(np.uint8) * press
out["rod"], out["rod_at"] = sprite(rodm); out["rod_ends"] = np.array([rp, kn])
out["scholar"], out["scholar_at"] = sprite(fig1)
np.savez_compressed(R / "data/cut.npz", **out)

# ---- boards
def on(bg, s, at):
    a = s[..., 3:] / 255.0; x, y = at; h, w_ = s.shape[:2]; o = bg.copy(); o[y:y + h, x:x + w_] = o[y:y + h, x:x + w_] * (1 - a) + s[..., :3] * a; return o
crop = lambda a: a[560:1150, 280:980]
Image.fromarray(np.hstack([crop(F1), crop(plate)]).clip(0, 255).astype(np.uint8)).save(R / "build/board/cut_plate.png")
grey = np.full((1920, 1080, 3), 90.0)
for k in ["ram", "rod", "scholar"] + [f"book{i}" for i in range(6)]: grey = on(grey, out[k], out[k + "_at"])
grey = on(grey, out["wheel"], out["wheel_at"])
Image.fromarray(crop(grey).clip(0, 255).astype(np.uint8)).save(R / "build/board/cut_sprites.png")
print("ok", {k: v.shape for k, v in out.items() if v.ndim == 3})
