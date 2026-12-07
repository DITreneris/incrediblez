"""DID YOU HEAR? rig v4: wall/ear/clasp background, the hoop as its own layer (spin rivets, swing about the
piercing), the figure placed by its contact point on the ring and carried by the swing, contact shadows only on
what she touches, sweat, title."""
import numpy as np, cv2, sys, os
from PIL import Image
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from look import put_title, put_dark
from timeline import state, N, ring, local, C as HC, A as HA, PIV
R = Path(__file__).resolve().parents[1]
D = dict(np.load(R / "data/cut.npz"))
BG = D["bg"].astype(np.float32); PLATE = D["plate"].astype(np.float32)
HOOP_A = D["hoop_a"].astype(np.float32) / 255
HOOP = np.dstack([PLATE * HOOP_A[..., None], HOOP_A * 255])          # premultiplied-free: rgb + alpha
EAR = D["ear"].astype(np.float32)[..., None] / 255
LOBE = (700, 470)

def ear_fx(img, flush, twitch):
    if abs(twitch) > 0.02:
        M = cv2.getRotationMatrix2D(LOBE, twitch, 1.0)
        w = cv2.warpAffine(img, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        m = cv2.GaussianBlur(cv2.dilate(EAR[..., 0], np.ones((15, 15), np.uint8)), (0, 0), 8)[..., None]
        img = img * (1 - m) + w * m
    m = EAR * flush
    return img * (1 - m * np.array([0.0, 0.16, 0.20])) + m * np.array([22, 0, 0])

def rivets(rgba, ang, speed):
    """three rivets 120 deg apart on the ring's face; a fading trail when it spins fast"""
    m = np.zeros(rgba.shape[:2], np.float32); trail = int(min(speed / 3, 5))
    for r0 in (0, 120, 240):
        for j in range(trail + 1):
            t = np.radians(105.6 + r0 + ang - j * speed / (trail + 1) * 0.8)
            x, y = HC[0] + HA[0] * np.cos(t), HC[1] + HA[1] * np.sin(t)
            if 690 < x < 800 and y < 660: continue
            box = cv2.boxPoints(((x, y), (12, 18), np.degrees(t) + 90)).astype(np.int32)
            k = np.zeros_like(m); cv2.fillPoly(k, [box], 1); m = np.maximum(m, k * (1 - j / (trail + 1)))
    m = cv2.GaussianBlur(m, (0, 0), 0.9)[..., None] * (rgba[..., 3:] / 255)
    out = rgba.copy(); out[..., :3] = rgba[..., :3] * (1 - m * 0.85) + np.array([28, 28, 30]) * m * 0.85
    return out

def swing_pt(p, deg):
    t = np.radians(deg); x, y = p[0] - PIV[0], p[1] - PIV[1]
    return (PIV[0] + x * np.cos(t) - y * np.sin(t), PIV[1] + x * np.sin(t) + y * np.cos(t))

def hoop_layer(spin, speed, deg):
    h = rivets(HOOP, spin, speed)
    if abs(deg) > 1e-3:
        M = cv2.getRotationMatrix2D(PIV, -deg, 1.0)       # +deg = clockwise on screen, same as swing_pt
        h = cv2.warpAffine(h, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=0)
    return h

_SKIN = {}
def hoop_shadow(img, hl):
    """the hoop's own shadow: tight and dark on the neck and jaw (close), a soft far ghost on the wall"""
    if not _SKIN:
        hv = cv2.cvtColor(BG.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        wall = ((hv[..., 0] > 75) & (hv[..., 0] < 110) & (hv[..., 1] > 70)).astype(np.float32)
        _SKIN["wall"] = cv2.GaussianBlur(wall, (0, 0), 3); _SKIN["skin"] = 1 - _SKIN["wall"]
    a = hl[..., 3] / 255.0
    near = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 12], [0, 1, 16]]), (1080, 1920)), (0, 0), 4) * (1 - a)
    far = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 46], [0, 1, 64]]), (1080, 1920)), (0, 0), 22)
    k = near * _SKIN["skin"] * 0.42 + far * _SKIN["wall"] * 0.16
    return img * (1 - k[..., None]) + np.array([20, 10, 8], np.float32) * k[..., None]

def over(img, rgba):
    a = rgba[..., 3:] / 255; return img * (1 - a) + rgba[..., :3] * a

FIST = [None]
def paste(img, s_, hoop_a):
    key = s_["key"]; nm = f"fig{key}" if isinstance(key, str) else f"fig{key:02d}"
    spr = D[nm].astype(np.float32); x0, y0 = D[nm.replace("fig", "off")].astype(np.float32)
    if s_.get("flip"): spr = spr[:, ::-1]
    h, w = spr.shape[:2]; (hx, hy), (sx, sy), _ = local(key)
    if s_.get("flip"): sx = w - 1 - sx
    px, py = sx, sy                                         # everything pivots about the soles ...
    if s_.get("pivot") == "fist":                           # ... except on the strand: about the top fist
        fx_, fy_ = D[f"rope{key}"][1], D[f"rope{key}"][2]
        px, py = ((w - 1 - fx_) if s_.get("flip") else fx_), fy_
    if s_["ringpt"] is not None: tgt = ring(*s_["ringpt"])
    elif s_["place"] is not None: tgt = s_["place"]
    else: tgt = (x0 + sx + s_["dx"], y0 + sy + s_["dy"])
    rot = s_["rot"]
    if s_["onhoop"]: tgt = swing_pt(tgt, s_["swing"]); rot += s_["swing"]
    x0, y0 = tgt[0] - px, tgt[1] - py
    pad = int(max(h, w) * 0.75) + 20; Wc, Hc = w + 2 * pad, h + 2 * pad; cx, cy = px + pad, py + pad
    th = np.radians(rot); k = s_["squash"]
    kx = s_.get("sx", 1.0)
    Am = np.array([[np.cos(th) * kx, -np.sin(th) * k], [np.sin(th) * kx, np.cos(th) * k]], np.float32)
    off = np.array([cx, cy], np.float32) - Am @ np.array([cx, cy], np.float32)
    big = np.zeros((Hc, Wc, 4), np.float32); big[pad:pad + h, pad:pad + w] = spr
    fx, fy = x0 - pad, y0 - pad; X, Y = int(np.floor(fx)), int(np.floor(fy))
    M = np.hstack([Am, (off + [fx - X, fy - Y])[:, None]]).astype(np.float32)
    big = cv2.warpAffine(big, M, (Wc + 1, Hc + 1), flags=cv2.INTER_LINEAR)
    FIST[0] = None
    if f"fist{key}" in D:
        fm = D[f"fist{key}"].astype(np.float32) / 255
        if s_.get("flip"): fm = fm[:, ::-1]
        fb = np.zeros((Hc, Wc), np.float32); fb[pad:pad + fm.shape[0], pad:pad + fm.shape[1]] = fm
        FIST[0] = cv2.GaussianBlur(cv2.warpAffine(fb, M, (Wc + 1, Hc + 1), flags=cv2.INTER_LINEAR), (0, 0), 1.0)
    h, w = big.shape[:2]
    xa, ya, xb, yb = max(X, 0), max(Y, 0), min(X + w, 1080), min(Y + h, 1920)
    big = big[ya - Y:yb - Y, xa - X:xb - X]
    if FIST[0] is not None: FIST[0] = FIST[0][ya - Y:yb - Y, xa - X:xb - X]
    X, Y = xa, ya; h, w = big.shape[:2]
    a = big[..., 3:] / 255
    # contact shadow: only on a surface she touches (the ring, or the ear/clasp at the top), only near the contact
    yy, xx = np.mgrid[Y:Y + h, X:X + w]; near = np.exp(-((xx - tgt[0]) ** 2 + (yy - tgt[1]) ** 2) / (2 * 26 ** 2))
    surf = np.clip(hoop_a[Y:Y + h, X:X + w] + (EAR[Y:Y + h, X:X + w, 0] if str(s_["key"])[0] in "wge" else 0), 0, 1)
    sh = np.roll(cv2.GaussianBlur(a[..., 0], (0, 0), 2.5), 3, 0) * 0.75 * near * surf * (1 if s_["onhoop"] or s_["ringpt"] else 0)
    reg = img[Y:Y + h, X:X + w]; reg[:] = reg * (1 - sh[..., None] * (1 - a))
    reg[:] = reg * (1 - a) + big[..., :3] * a
    return img, (X, Y, a, tgt)

def sweat(img, head, g):
    out = img
    for b in range(0, 10, 5):
        t = g - b
        if not (0 <= t < 8): continue
        for j, (vx, vy) in enumerate([(-6, -8), (5, -9), (8, -5), (-3, -10)]):
            x = head[0] + vx * t * 2.2 + (j - 1.5) * 12; y = head[1] - 10 + vy * t * 1.5 + 1.2 * t * t
            m = np.zeros(img.shape[:2], np.float32); cv2.ellipse(m, (int(x), int(y)), (5, 7), 0, 0, 360, 1, -1)
            rim_ = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)) - m, (0, 0), 0.7)[..., None] * (1 - t / 8)
            m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None] * (1 - t / 8)
            out = out * (1 - rim_ * 0.5) + np.array([40, 60, 70]) * rim_ * 0.5
            out = out * (1 - m * 0.85) + np.array([225, 240, 248]) * m * 0.85
    return out

HAIR = np.array([46, 32, 22], np.float32); HAIR_HI = np.array([168, 118, 70], np.float32)
STRANDS = [(-3.5, 0.0, 0.85), (-1.5, 1.3, 1.0), (0.0, 2.1, 1.0), (1.6, 3.7, 0.95), (3.4, 5.2, 0.8)]   # 5 hairs
def strand_mask(c):
    """a lock of the wearer's own hair: five hairs fanning out of the hair mass at the root, thick at the top,
    thinning to one fine tip"""
    from timeline import strand_pts, STRAND_TOP
    P = strand_pts(c); m = np.zeros((1920, 1080), np.float32); hi = np.zeros_like(m)
    n = len(P); u = np.linspace(0, 1, n)
    bend = 14 * np.exp(-((P[:, 1] - STRAND_TOP[1] - 80) / 34) ** 2)            # the little loop where it leaves the hair
    for dx, ph, op in STRANDS:
        spread = dx * (0.35 + 2.2 * (1 - u) ** 3) + 0.7 * np.sin(P[:, 1] / 23 + ph * 2)   # fans out at the root, joins at the tip
        q = P.copy(); q[:, 0] += bend + spread
        for a0, a1, w_ in ((0, 0.35, 3), (0.35, 0.7, 2), (0.7, 1.0, 1)):       # thinner down the length
            seg = q[int(a0 * (n - 1)):int(a1 * (n - 1)) + 1]
            if len(seg) > 1:
                t = np.zeros_like(m); cv2.polylines(t, [seg.astype(np.int32)], False, 1.0, w_, cv2.LINE_AA); m = np.maximum(m, t * op)
    q = P.copy(); q[:, 0] += bend + 1.2 + 0.8 * np.sin(P[:, 1] / 41)
    cv2.polylines(hi, [q[: int(0.8 * n)].astype(np.int32)], False, 1.0, 2, cv2.LINE_AA)
    hi *= 0.45 + 0.55 * np.sin(np.arange(1920)[:, None] / 55.0) ** 2
    yy = np.arange(1920)[:, None]
    taper = np.clip((yy - STRAND_TOP[1]) / 45, 0, 1)                          # rooted in the hair: a short fade, not a long one
    return cv2.GaussianBlur(m, (0, 0), 0.6) * taper, cv2.GaussianBlur(hi, (0, 0), 0.7) * taper

def put_strand(img, m, hi, where=None):
    w = m if where is None else m * where
    img = img * (1 - w[..., None] * 0.95) + HAIR * w[..., None] * 0.95
    h = hi if where is None else hi * where
    return img * (1 - h[..., None] * 0.6) + HAIR_HI * h[..., None] * 0.6

_WALL = {}
def wall_grade(img, c):
    """the wall gets depth: a darker emerald toward the bottom-left, and two soft light pools drifting 5-10 px per loop"""
    if not _WALL:
        hv = cv2.cvtColor(BG.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        m = ((hv[..., 0] > 75) & (hv[..., 0] < 110) & (hv[..., 1] > 70)).astype(np.float32)
        _WALL["m"] = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
        yy, xx = np.mgrid[:1920, :1080].astype(np.float32)
        _WALL["grad"] = (0.92 + 0.10 * (1 - yy / 1920) * 0.6 + 0.04 * (xx / 1080))[..., None]
        _WALL["yy"], _WALL["xx"] = yy, xx
    t = 2 * np.pi * (c % N) / N; yy, xx = _WALL["yy"], _WALL["xx"]
    pool = 0.06 * np.exp(-(((xx - 300 - 8 * np.cos(t)) / 260) ** 2 + ((yy - 1250 - 6 * np.sin(t)) / 380) ** 2)) \
         + 0.04 * np.exp(-(((xx - 820 + 6 * np.sin(t)) / 200) ** 2 + ((yy - 1650 - 5 * np.cos(t)) / 260) ** 2))
    tint = np.array([0.94, 1.02, 0.97], np.float32)                     # a touch toward emerald
    graded = img * _WALL["grad"] * tint * (1 + pool[..., None])
    return img * (1 - _WALL["m"]) + graded * _WALL["m"]

FLY = [(470, 40, 1.0), (520, 90, 1.3), (610, 20, 0.8), (700, 10, 1.1), (430, 140, 0.9), (880, 30, 1.2), (950, 70, 0.7)]
def flyaways(img, c):
    """a few loose hairs standing off the hairline, swaying a little on the loop"""
    m = np.zeros((1920, 1080), np.float32); t = 2 * np.pi * (c % N) / N
    for i, (x0, y0, k) in enumerate(FLY):
        pts = []
        for j in range(26):
            u = j / 25; sw = 6 * k * np.sin(t + i) * u * u
            pts.append((x0 + 40 * k * u * np.cos(1.1 + i) + sw, y0 - 30 * k * u + 18 * k * u * u * np.sin(i)))
        cv2.polylines(m, [np.array(pts, np.int32)], False, 1.0, 1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.5)[..., None] * 0.7
    return img * (1 - m) + HAIR * m

def red_bounce(img, X, Y, a, tgt, hoop_a):
    """the red suit warms the metal right under her feet"""
    h, w = a.shape[:2]; yy, xx = np.mgrid[Y:Y + h, X:X + w]
    g = np.exp(-((xx - tgt[0]) ** 2 / (2 * 30 ** 2) + (yy - tgt[1] - 6) ** 2 / (2 * 10 ** 2)))
    k = (g * hoop_a[Y:Y + h, X:X + w] * (1 - a[..., 0]) * 0.18)[..., None]
    img[Y:Y + h, X:X + w] = img[Y:Y + h, X:X + w] * (1 - k) + np.array([200, 40, 30]) * k
    return img

def frame(c, title=True):
    s = state(c); s1 = state(c + 1)
    img = ear_fx(wall_grade(BG.copy(), c), s["flush"], s["twitch"])
    img = flyaways(img, c)
    speed = abs(s1["spin"] - s["spin"]) % 360
    hl = hoop_layer(s["spin"], speed, s["swing"]); img = over(hoop_shadow(img, hl), hl)
    sm_, shi = strand_mask(c); img = put_strand(img, sm_, shi)
    if title: img = put_dark(img)
    if s.get("cross"):                              # her own shadow on the band while she swings in front of it
        _, (X0, Y0, a0, _t) = paste(img.copy(), s, hl[..., 3] / 255)
        fa = np.zeros((1920, 1080), np.float32); h0, w0 = a0.shape[:2]
        ys0, ye0, xs0, xe0 = max(Y0, 0), min(Y0 + h0, 1920), max(X0, 0), min(X0 + w0, 1080)
        fa[ys0:ye0, xs0:xe0] = a0[ys0 - Y0:ye0 - Y0, xs0 - X0:xe0 - X0, 0]
        sh = cv2.GaussianBlur(cv2.warpAffine(fa, np.float32([[1, 0, 10], [0, 1, 14]]), (1080, 1920)), (0, 0), 5)
        k = (sh * hl[..., 3] / 255 * 0.45 * s["cross"])[..., None]
        img = img * (1 - k) + np.array([25, 18, 15], np.float32) * k
    img, (X, Y, a, tgt) = paste(img, s, hl[..., 3] / 255)
    if s["onhoop"] or s["ringpt"]: img = red_bounce(img, X, Y, a, tgt, hl[..., 3] / 255)
    if s.get("skid"):                               # the skid: pale scuffs on the metal behind her sliding heel
        x0, y0, L = s["skid"]; m = np.zeros((1920, 1080), np.float32)
        for j in (-3, 0, 3): cv2.line(m, (int(x0), int(y0 + j)), (int(x0 + L), int(y0 + j + L * 0.3)), 1.0, 1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None] * (hl[..., 3:] / 255) * 0.6
        img = img * (1 - m) + np.array([240, 236, 228]) * m
    if str(s["key"])[0] in "cl" and s.get("pivot") == "fist" and not s.get("hang"):       # in her hands: the strand runs in front, the fists over it
        fm = FIST[0]
        if fm is not None:
            front = np.ones((1920, 1080), np.float32); h, w = fm.shape; front[Y:Y + h, X:X + w] = 1 - fm
            img = put_strand(img, sm_, shi, front)
    if s.get("sweat") is not None:
        ys, xs = np.where(a[..., 0] > 0.5); top = ys < ys.min() + (ys.max() - ys.min()) * 0.25
        img = sweat(img, (X + xs[top].mean(), Y + ys[top].mean()), s["sweat"])
    from timeline import breath
    dy = breath(c)
    img = cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, dy]]), (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return put_title(img, dark=False) if title else img

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="render the frames: build/f540 (review), build/f (1080, 30 fps), build/f60 (1080, 60 fps)")
    ap.add_argument("--fps", type=int, default=30, choices=[30, 60]); ap.add_argument("--size", type=int, default=540, choices=[540, 1080])
    a = ap.parse_args()
    sub = a.fps // 30
    out = R / "build" / ("f540" if a.size == 540 else ("f" if sub == 1 else "f60")); out.mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    def one(i):
        im = frame(i / sub)
        if a.size == 540: im = cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA)
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(out / f"{i:04d}.png")
    with ProcessPoolExecutor(os.cpu_count()) as ex: list(ex.map(one, range(N * sub)))
