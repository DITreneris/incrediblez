"""Plate and sprites from hand_01 (master). Gemini keys are pose guides only."""
import cv2, numpy as np, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'build'); os.makedirs(B, exist_ok=True)
M = cv2.imread(os.path.join(HERE, '..', 'sources', 'hand_01.png')); H, W = M.shape[:2]   # the master frame (not in the repo)
lab = cv2.cvtColor(M, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
b, g, r = [M[..., i].astype(np.int16) for i in range(3)]

def poly(pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m

def part(pts, thr=70):
    m = (poly(pts) & (L > thr)).astype(np.uint8)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lbl == k).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros_like(m); cv2.drawContours(f, cs, -1, 1, -1); return f

INDEX = part([(428,1184),(424,960),(465,918),(560,896),(590,905),(601,922),(602,948),(580,990),(548,1002),(546,1184)])
cv2.circle(INDEX, (583, 932), 17, 1, -1)   # the brass eyelet stays, the cord stub tied to it does not
INDEX_HOLE = part([(428,1184),(424,960),(465,918),(560,896),(630,903),(642,945),(612,976),(580,990),(548,1002),(546,1184)]) | INDEX
THUMB = part([(206,1190),(240,1168),(330,1108),(382,1082),(412,1094),(406,1132),(332,1202),(326,1290),(332,1345),(300,1368),(255,1372),(228,1332),(208,1260)], thr=45)
cv2.circle(THUMB,(245,1217),25,1,-1)

# cords traced once (trace_cords.py -> build/cords.npz); masked as bands
CD = np.load(os.path.join(HERE, '..', 'data', 'cords.npz'))
CORD = np.zeros((H, W), np.uint8)
cv2.polylines(CORD, [CD['red'].astype(np.int32)], False, 1, 13)
for k in ('A', 'B'): cv2.polylines(CORD, [CD[k].astype(np.int32)], False, 1, 15)
CORD[:, :] &= ~(INDEX | THUMB).astype(bool)

def pivots():  # joints in master coordinates (measured on hand_01)
    return dict(i_mcp=(480,1182), i_pip=(474,1077), i_dip=(493,968), i_ring=(583,932),
                t_base=(283,1352), t_ip=(258,1212), t_ring=(245,1217),
                bracket=(805,657), clapper=(188,660), brain_knot=(490,528), bell_hang=(185,400))

if __name__ == '__main__':
    grow = np.ones((9, 9), np.uint8)
    hole_i = cv2.dilate(INDEX_HOLE, grow); hole_i[1176:] = 0
    hole_t = cv2.dilate(THUMB, np.ones((17, 17), np.uint8))
    yy_, xx_ = np.mgrid[0:H, 0:W]                     # the palm starts right of the crease under the thumb: keep it
    palm_side = ((xx_ - 263) * (1317 - 1377) - (yy_ - 1377) * (313 - 263)) < 0
    hole_t[(yy_ > 1300) & palm_side] = 0; hole_t[1392:] = 0
    CLAP = np.zeros((H, W), np.uint8)
    cv2.circle(CLAP, (181, 617), 22, 1, -1); CLAP[553:600, 177:193] = 1
    cv2.fillPoly(CLAP, [np.array([(175, 636), (204, 636), (206, 664), (198, 682), (180, 682), (174, 664)], np.int32)], 1)
    hole_c = cv2.dilate(CLAP, np.ones((5, 5), np.uint8))
    TAS = (poly([(892,296),(952,296),(968,452),(880,456)]) & (L > 45)).astype(np.uint8)
    TAS = cv2.morphologyEx(TAS, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    hole_s = cv2.dilate(TAS, np.ones((15, 15), np.uint8)); hole_s[:302] = 0
    hole = (hole_i | hole_t | CORD | hole_c | hole_s).astype(bool)
    out = M.astype(np.float32).copy()
    PER = 77; done = np.zeros_like(hole)
    ys, xs = np.nonzero(hole & (np.arange(W)[None, :] >= 452) & (np.arange(W)[None, :] <= 650))
    for y, x in zip(ys, xs):
        for k in (1, -1, 2, -2, 3, -3, 4):
            sy = y - k * PER
            if 0 <= sy < 1176 and not hole[sy, x]:
                out[y, x] = M[sy, x]; done[y, x] = True; break
    for y in range(548, 640):           # inside the bell mouth and its rim: interpolate along the row
        xs_ = np.nonzero(hole_c[y])[0]
        if len(xs_) == 0: continue
        x0_, x1_ = xs_.min() - 1, xs_.max() + 1
        for x in xs_:
            t = (x - x0_) / (x1_ - x0_); out[y, x] = M[y, x0_] * (1 - t) + M[y, x1_] * t
        done[y, xs_] = True
    rest = hole & ~done
    # wall: normalized convolution of wall-only pixels, plus tiled grain
    wall = ((L < 34) & ~hole).astype(np.float32)
    num = cv2.GaussianBlur(M.astype(np.float32) * wall[..., None], (0, 0), 18)
    den = cv2.GaussianBlur(wall, (0, 0), 18)[..., None] + 1e-4
    low = num / den
    patch = M[1000:1400, 40:200].astype(np.float32); hp = patch - cv2.GaussianBlur(patch, (0, 0), 6)
    grain = np.tile(hp, (H // 400 + 1, W // 160 + 1, 1))[:H, :W]
    a = cv2.GaussianBlur(rest.astype(np.float32), (0, 0), 1.2)[..., None]
    out = out * (1 - a) + (low + grain) * a
    sd = cv2.GaussianBlur(done.astype(np.float32), (0, 0), 1.0)[..., None] * 0.6
    out = out * (1 - sd) + cv2.GaussianBlur(out, (0, 0), 0.7) * sd
    # the collar's lower tooth pokes out past the palm edge (x < 441) onto the wall: give it back to the wall
    lum = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB)[..., 0]
    tooth = np.zeros((H, W), np.uint8); tooth[1196:1238, 408:441] = 1; tooth &= (lum > 40).astype(np.uint8)
    tooth = cv2.dilate(tooth, np.ones((3, 3), np.uint8)); tooth[:, 441:] = 0
    ta = cv2.GaussianBlur(tooth.astype(np.float32), (0, 0), 0.8)[..., None]
    out = out * (1 - ta) + (low + grain) * ta
    cv2.imwrite(os.path.join(B, 'plate.png'), np.clip(out, 0, 255).astype(np.uint8))
    # brain + cap sprite: cut along the top edge of the brass cradle so it breathes from its seat
    xs_ = np.arange(W, dtype=np.float32)
    arc_top = np.polyval(np.polyfit([300, 520, 790], [452, 497, 444], 2), xs_)
    BR = poly([(160,430),(158,300),(250,180),(350,118),(450,98),(462,40),(560,8),(760,12),(905,80),(952,200),(948,292),(888,296),(880,420),(820,470),(220,470)])
    BR = (BR & (np.arange(H)[:, None] < arc_top[None, :])).astype(np.uint8)
    BR[380:, :300] = 0
    TAS[:296] = 0
    for n, m in (('index', INDEX), ('thumb', THUMB), ('clapper', CLAP), ('brain', BR), ('tassel', TAS)):
        a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)
        cv2.imwrite(os.path.join(B, n + '.png'), np.dstack([M, (a * 255).astype(np.uint8)]))
    print('index px', INDEX.sum(), 'thumb px', THUMB.sum(), 'cord px', CORD.sum())
