"""MEMORY ARCHIVE: draws a frame from the clock (timeline.py) over the clean plate (data/cut.npz).

    python3 src/rig.py                       # build/f540 (review)
    python3 src/rig.py --size 1080 [--fps 60]
"""
import os, sys, numpy as np, cv2
from PIL import Image
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
from look import put_title, put_dark
R = Path(__file__).resolve().parents[1]
D = dict(np.load(R / "data/cut.npz"))
from plate import maker_plate
PLATE = maker_plate(D["plate"].astype(np.float32))      # the maker's plate on the bench rail
N = T.N
YY, XX = np.mgrid[:1920, :1080].astype(np.float32)


def over(img, rgba, M=None, at=None):
    """composite an RGBA sprite: by an affine M (2x3, sprite -> world) or at an offset"""
    if M is None:
        M = np.float32([[1, 0, at[0]], [0, 1, at[1]]])
    w = cv2.warpAffine(rgba.astype(np.float32), M, (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = w[..., 3:] / 255.0
    return img * (1 - a) + w[..., :3] * a, a[..., 0]


def rot_M(center_sprite, center_world, deg, sx=1.0, sy=1.0):
    """sprite -> world: rotate clockwise by deg about the sprite point, landing on the world point"""
    t = np.radians(deg); c, s = np.cos(t), np.sin(t)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]], np.float32)
    b = np.array(center_world, np.float32) - A @ np.array(center_sprite, np.float32)
    return np.hstack([A, b[:, None]]).astype(np.float32)


# ---------------------------------------------------------------- books: one shape, aged by where it stands
B0 = D["book0"].astype(np.float32); B0_AT = D["book0_at"]
def _stats(s):
    lab = cv2.cvtColor((s[..., :3]).clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    m = s[..., 3] > 200; v = lab[m]; return v.mean(0), v.std(0) + 1e-3
AGES = [(0.0, _stats(D["book0"].astype(np.float32))), (1.5, _stats(D["book2"].astype(np.float32))), (3.5, _stats(D["book3"].astype(np.float32))), (5.2, _stats(D["book5"].astype(np.float32)))]
_LAB0 = cv2.cvtColor(B0[..., :3].clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
_M0, _S0 = _stats(B0)
_BOOKC = {}
def book(p):
    """the book sprite as it looks at shelf position p (red and fresh at the hopper, bleached at the far end)"""
    k = round(float(np.clip(p, 0, 6)) * 20) / 20
    if k in _BOOKC: return _BOOKC[k]
    for (pa, (ma, sa)), (pb, (mb, sb)) in zip(AGES, AGES[1:]):
        if k <= pb or pb == AGES[-1][0]:
            u = np.clip((k - pa) / (pb - pa), 0, 1); m = ma + (mb - ma) * u; s = sa + (sb - sa) * u; break
    lab = (_LAB0 - _M0) / _S0 * s + m
    rgb = cv2.cvtColor(lab.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
    out = np.dstack([rgb, B0[..., 3]]); _BOOKC[k] = out; return out
BOFF = np.array([T.MX0, T.BT]) - B0_AT                 # where the book's rectangle sits inside the sprite
BOOK_C = BOFF + [T.BW / 2, (T.BB - T.BT) / 2]           # the book's centre, in sprite pixels


def shadow(img, a, dx=4, dy=5, blur=4, k=0.45):
    sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (1080, 1920)), (0, 0), blur)
    return img * (1 - (sh * k)[..., None])


# ---------------------------------------------------------------- the scholar: his weight goes onto the lever
SCH = D["scholar"].astype(np.float32); SCH_AT = D["scholar_at"]
PADL, PADR = 50, 80
def scholar(img, s, strain, glance=0.0, hem=0.0, up=0.0, turn=0.0, br=0.0):
    h, w = SCH.shape[:2]; W = w + PADL + PADR
    sy, sx = np.mgrid[:h, :W].astype(np.float32); wx = sx - PADL + SCH_AT[0]; wy = sy + SCH_AT[1]
    wgt = np.clip((905 - wy) / 174, 0, 1) ** 1.3 * (0.45 + 0.55 * np.clip((wx - 330) / 120, 0, 1))
    dx = s * wgt + strain * np.sin(wy / 9) * wgt; dy = 0.12 * s * wgt
    hw = np.clip((wy - 830) / 80, 0, 1) * np.clip((wx - 315) / 60, 0, 1)          # the robe's hem trails the body
    dx = dx + hem * hw
    handw = np.clip((wx - 418) / 14, 0, 1) * np.clip((wy - 700) / 12, 0, 1)        # the hand stays on the lever
    tw = np.clip((790 - wy) / 110, 0, 1) * (1 - handw)                            # he comes upright off it
    dx = dx - up * 32 * tw; dy = dy - up * 9 * tw
    dy = dy - br * 0.018 * np.clip(905 - wy, 0, 230) * (1 - handw)                    # he breathes: chest and shoulders rise
    tq = np.radians(turn) * np.clip((815 - wy) / 90, 0, 1) * (1 - handw); rx, ry = wx - 372.0, wy - 815.0   # the upper body turns
    dx = dx + (rx * np.cos(tq) - ry * np.sin(tq) - rx); dy = dy + (rx * np.sin(tq) + ry * np.cos(tq) - ry)
    nk = np.array([395.0 - 32 * up, 702.0 - 9 * up]); hh = np.clip((702 - wy) / 45, 0, 1)   # the head turns toward the books
    t = np.radians(glance) * hh; rx, ry = wx - nk[0], wy - nk[1]
    dx = dx + (rx * np.cos(t) - ry * np.sin(t) - rx); dy = dy + (rx * np.sin(t) + ry * np.cos(t) - ry)
    src = np.pad(SCH, ((0, 0), (PADL, PADR), (0, 0)))
    warped = cv2.remap(src, (sx - dx).astype(np.float32), (sy - dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return over(img, warped, at=(SCH_AT[0] - PADL, SCH_AT[1]))


# ---------------------------------------------------------------- the fire: forge flicker, flare, glow, sparks
def _fire_mask():
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    m = ((hv[..., 0] < 30) & (hv[..., 1] > 120) & (hv[..., 2] > 190)).astype(np.float32)
    box = np.zeros_like(m); box[1600:1780, 760:950] = 1
    return cv2.GaussianBlur(m * box, (0, 0), 2)[..., None]
FIRE = _fire_mask()
GLOW = np.exp(-(((XX - 852) / 300) ** 2 + ((YY - 1690) / 380) ** 2))[..., None]
def wave(c, ks=(1, 3, 7, 11), seed=3):
    r = np.random.default_rng(seed); ph = r.uniform(0, 2 * np.pi, len(ks)); a = r.uniform(0.5, 1, len(ks))
    return sum(ai * np.sin(2 * np.pi * k * c / N + p) for k, p, ai in zip(ks, ph, a)) / sum(a)
SPARKS = np.random.default_rng(9).uniform(0, 1, (40, 4))
Y0F = 1080
def _flame_mask():
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    m = (((hv[..., 0] < 22) | (hv[..., 0] > 172)) & (hv[..., 1] > 140) & (hv[..., 2] > 120)).astype(np.float32)
    m[:Y0F] = 0; m[:, 760:960] *= (YY[:, 760:960] > 1630)            # not the chute
    m *= np.clip((1800 - YY) / 25, 0, 1)                             # nor the lit floor in front of the fire
    return cv2.GaussianBlur(m, (0, 0), 4)
FLAME = _flame_mask()[Y0F:]
_rng = np.random.default_rng(5)
def _wrapnoise(sg):                                               # periodic in y (840 rows), tiled twice for scrolling
    n = _rng.normal(0, 1, (840, 1080)).astype(np.float32)
    n = cv2.GaussianBlur(np.vstack([n, n, n]), (0, 0), sg)[840:1680]
    return np.vstack([n, n])
NZ = [_wrapnoise(sg) for sg in (14, 6)]
NZ = [n / n.std() for n in NZ]
def flames(img, c):
    """the flames move: the fire's own pixels pushed by noise that rises through the loop (whole cycles)"""
    sub = img[Y0F:]; h = sub.shape[0]
    def scroll(nz, k, up):                                      # sub-pixel scrolling, k whole cycles per loop
        f = (k * 840 * (c % N) / N) % 840; i = int(f); t = f - i
        if not up: f = (840 - f) % 840; i = int(f); t = f - i
        return (1 - t) * nz[i:i + h] + t * nz[i + 1:i + 1 + h]
    n1 = scroll(NZ[0], 2, True); n2 = scroll(NZ[1], 5, False)
    dx = (3.0 * n1 + 1.5 * n2) * FLAME; dy = (5.0 * n2 + 2.0) * FLAME
    gy, gx = np.mgrid[:h, :1080].astype(np.float32)
    w = cv2.remap(sub, gx - dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = w * (1 + 0.12 * n1[..., None] * FLAME[..., None])
    out = img.copy(); out[Y0F:] = w; return out

BONE = None
def _bone():
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    b = ((hv[..., 2] > 120) & (hv[..., 1] < 130) & (YY > 1040)).astype(np.float32); b[:, 760:960] *= (YY[:, 760:960] > 1640)
    mouth = ((hv[..., 2] < 50) & (XX > 420) & (XX < 900) & (YY > 1100) & (YY < 1560)).astype(np.float32)
    fall = np.exp(-(((XX - 852) / 520) ** 2 + ((YY - 1660) / 520) ** 2))
    return (cv2.GaussianBlur(b, (0, 0), 2) * fall)[..., None], (cv2.GaussianBlur(mouth, (0, 0), 8) * fall)[..., None]
BONE, MOUTH = _bone()
ASH = np.random.default_rng(12).uniform(0, 1, (34, 6))
def ash(img, c):
    """what the fire sends up: glowing flakes and a few burning scraps of page, rising and dying"""
    glow = np.zeros((1920, 1080), np.float32); col = np.zeros((1920, 1080, 3), np.float32)
    for i, (a, b, life, ph, sz, k) in enumerate(ASH):
        d = (c - 48 - ph * 30) % N; L = 70 + life * 70
        if d > L: continue
        u = d / L
        x = 852 + (a - 0.5) * 90 + (a - 0.5) * 160 * u + 22 * np.sin(d * (0.08 + 0.05 * k) + i)
        y = 1650 - (420 + b * 380) * (1 - (1 - u) ** 1.6)
        hot = np.clip(1 - u * 1.4, 0, 1); al = np.clip((1 - u) * 1.3, 0, 1) * (0.35 + 0.65 * hot)
        c_ = np.array([255, 150 + 60 * hot, 60 * hot]) * (0.4 + 0.6 * hot) + np.array([70, 60, 55]) * (1 - hot)
        if i < 4:                                                     # a scrap of page, turning
            r = 6 + sz * 6; t = d * (0.15 + 0.1 * k) + i
            pts = np.array([[np.cos(t + q) * r, np.sin(t + q) * r * (0.4 + 0.6 * abs(np.cos(d * 0.11 + i)))] for q in (0.6, 2.5, 3.7, 5.6)]) + [x, y]
            m = np.zeros((1920, 1080), np.float32); cv2.fillPoly(m, [pts.astype(np.int32)], al, cv2.LINE_AA)
        else:
            m = np.zeros((1920, 1080), np.float32); cv2.circle(m, (int(x), int(y)), 1 + int(sz * 2.5), al, -1, cv2.LINE_AA)
        glow = np.maximum(glow, m); col += m[..., None] * c_
    glow = cv2.GaussianBlur(glow, (0, 0), 0.8); col = cv2.GaussianBlur(col, (0, 0), 0.8)
    return img * (1 - glow[..., None]) + col

def fire(img, c):
    img = flames(img, c)
    fl = T.flare(c); fk0 = 0.5 + 0.5 * wave(c, (5, 9, 13, 17), 4)
    img = img + BONE * np.array([110, 55, 15]) * (0.05 + 0.04 * fk0 + 0.75 * fl) + MOUTH * np.array([55, 12, 0]) * (0.1 + 0.9 * fl)
    fl = T.flare(c); fk = 0.5 + 0.5 * wave(c, (5, 9, 13, 17), 4)
    img = img * (1 + FIRE * (0.18 * fk + 0.6 * fl)) + FIRE * np.array([60, 25, 0]) * fl
    img = img + GLOW * np.array([70, 30, 6]) * (0.10 + 0.07 * fk + 0.55 * fl)
    m = np.zeros((1920, 1080), np.float32)
    for x0, sp, life, ph in SPARKS:                       # sparks only after the flare
        d = (c - 47 - ph * 25) % N
        if d > 30 + life * 20: continue
        u = d / (30 + life * 20); x = 820 + x0 * 70 + 18 * np.sin(d * 0.3 + ph * 6); y = 1660 - (120 + sp * 260) * u - 30 * u * u
        cv2.circle(m, (int(x), int(y)), 1 + int(sp * 1.5), (1 - u) * (0.4 + 0.6 * life), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None]
    return img * (1 - m) + np.array([255, 190, 90]) * m


# ---------------------------------------------------------------- the chute's rims (foreground), his feet's shadow, dust
def _rim():
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    brass = (hv[..., 0] >= 10) & (hv[..., 0] <= 32) & (hv[..., 1] > 70) & (hv[..., 2] > 90)
    m = np.zeros((1920, 1080), np.float32)
    for y in range(800, 1632):
        u = np.clip((y - 850) / (1590 - 850), 0, 1)
        a, b, d = T.CHUTE; cx = ((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * d)[0]
        row_ = brass[y, int(cx) - 48:int(cx) + 48]; xs = np.arange(int(cx) - 48, int(cx) + 48)
        m[y, xs] = row_ & (np.abs(xs - cx) > 25)
    m[1590:1640, 790:930] = np.maximum(m[1590:1640, 790:930], brass[1590:1640, 790:930])   # the lip
    return cv2.GaussianBlur(m, (0, 0), 0.8)
RIM_FG = _rim(); PLATE_FIRE = PLATE
FEET = cv2.GaussianBlur(np.exp(-(((XX - 372) / 42) ** 2 + ((YY - 948) / 7) ** 2)).astype(np.float32), (0, 0), 2)
DUST = np.random.default_rng(31).uniform(0, 1, (70, 6))
def dust(img, c):
    m = np.zeros((1920, 1080), np.float32); t = 2 * np.pi * c / N
    for x0, y0, a, k, ph, br in DUST:
        x = 230 + x0 * 700 + 18 * a * np.sin(t * (1 + int(k * 2)) + ph * 6)
        y = 330 + y0 * 290 + 14 * a * np.sin(t * (1 + int(k * 3)) + ph * 9) - 6 * np.sin(t + ph)
        if y < 300 or (x < 560 and y < 330): continue
        tw = 0.5 + 0.5 * np.sin(t * (2 + int(k * 4)) + ph * 3)
        cv2.circle(m, (int(x), int(y)), 1, 0.25 + 0.45 * br * tw, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None]
    return img * (1 - m) + np.array([255, 225, 170]) * m


# ---------------------------------------------------------------- the top: the feed into the funnel
from look import title_layer
_TL = title_layer(); LETTERS = cv2.GaussianBlur(cv2.dilate((_TL["a"][..., 0] > 0.05).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 4)
def _brass_near(P, r):
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    m = np.zeros((1920, 1080), np.uint8); cv2.polylines(m, [P.astype(np.int32)], False, 1, int(2 * r))
    return cv2.GaussianBlur((m * ((hv[..., 0] >= 8) & (hv[..., 0] <= 35) & (hv[..., 1] > 50))).astype(np.float32), (0, 0), 3)
PIPE_M = _brass_near(T.PIPE, 30); NECK_M = _brass_near(T.NECK, 52)
PILE_M = np.zeros((1920, 1080), np.float32); PILE_M[118:212, 448:735] = 1
PILE_M = cv2.GaussianBlur(PILE_M, (0, 0), 5) * np.clip((212 - YY) / 14, 0, 1) * (1 - LETTERS)
def _bone_top():
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    b = ((hv[..., 2] > 150) & (hv[..., 1] < 120) & (YY < 125)).astype(np.float32)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    above = np.zeros_like(b)                                     # everything above the rim's lower edge, in each column
    for x in range(560, 720):
        ys = np.where(b[:, x] > 0)[0]
        if len(ys): above[:ys.max() + 1, x] = 1
    return cv2.GaussianBlur(np.maximum(b, above), (0, 0), 1)
BONE_TOP = _bone_top(); FUNNEL_LIP = 206
def _sky():
    """the dark above the skull's crown where the book falls in, column by column down to the bone's outer edge"""
    hv = cv2.cvtColor(PLATE.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    b = cv2.medianBlur(np.ascontiguousarray(hv[..., 2]).astype(np.uint8), 5) > 70; crown = np.full(1080, 0, int); m = np.zeros((1920, 1080), np.float32)
    for x in range(700, 860):
        ys = np.where(b[20:160, x])[0]; crown[x] = ys.min() + 20 if len(ys) else 0; m[:crown[x] + 1, x] = 1
    return cv2.GaussianBlur(m, (0, 0), 1.0) * (1 - LETTERS), crown
SKY, CROWN = _sky(); PUFF = np.random.default_rng(44).uniform(0, 1, (16, 3))
FUN_M = np.zeros((1920, 1080), np.float32); FUN_M[112:575, 438:745] = 1
FUN_M = cv2.GaussianBlur(FUN_M, (0, 0), 8) * (1 - LETTERS)
def bulge(img, p, sig, k, m):
    """a lump passing under the brass: the metal swells around p and its crown catches the light"""
    g = np.exp(-(((XX - p[0]) ** 2 + (YY - p[1]) ** 2) / sig ** 2)) * m * (1 - LETTERS)
    mx = XX - (XX - p[0]) * k * g; my = YY - (YY - p[1]) * k * g
    w = cv2.remap(img.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    hl = np.exp(-(((XX - p[0] + sig * 0.25) ** 2 + (YY - p[1] + sig * 0.25) ** 2) / (0.45 * sig) ** 2)) * m * (1 - LETTERS)
    return w * (1 - 0.18 * g[..., None]) + hl[..., None] * np.array([120, 95, 55])
def shift(img, dx, dy, m):
    return cv2.remap(img.astype(np.float32), (XX - dx * m).astype(np.float32), (YY - dy * m).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def feed_fx(img, c):
    f = T.feed(c)
    if 88 <= c % N < 96:
        k = np.exp(-(c % N - 88) / 2) * np.sin((c % N - 88) * 2.2) * 3.0
        sp = np.zeros((1920, 1080), np.float32); sp[548:645, 540:640] = 1; img = shift(img, 0.0, k, cv2.GaussianBlur(sp, (0, 0), 3))
    if f.get("jostle"):                                   # the lump lands in the funnel: the books there jump, the funnel shudders
        j = f["jostle"]; img = shift(img, 0.0, 0.35 * j, FUN_M)
        img = shift(img, 0.4 * j * np.sin(XX / 37), 1.8 * j, PILE_M)
    if "neck" in f: img = bulge(img, f["neck"], 46, 0.4, NECK_M)
    if "pipe" in f: img = bulge(img, f["pipe"], 36, 0.75, PIPE_M)
    if 46 <= c % N < 54:                                   # the pipe's mouth jumps as the book goes in
        k = np.exp(-(c % N - 46) / 2) * np.sin((c % N - 46) * 2.0) * 3.0
        mm = np.zeros((1920, 1080), np.float32); mm[120:215, 735:830] = 1; img = shift(img, 0.0, k, cv2.GaussianBlur(mm, (0, 0), 6) * (1 - LETTERS))
    if "drop" in f:                                       # the falling book: seen only against the dark above the skull's crown
        x, y, deg = f["drop"]; bk = book(0.0)
        M = rot_M(BOOK_C, (x, y), deg, 0.8, 0.8)
        layer = cv2.warpAffine(bk, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = layer[..., 3] / 255.0 * SKY
        img = img * (1 - a[..., None]) + layer[..., :3] * a[..., None]
    if "puff" in f:                                       # bone dust where it goes in
        u = f["puff"]; m = np.zeros((1920, 1080), np.float32)
        for k, (a1, a2, a3) in enumerate(PUFF):
            px = T.DROP_X - 4 + (a1 - 0.5) * 70 * (0.3 + u); py = CROWN[int(T.DROP_X)] - 4 - (8 + 30 * a2) * u ** 0.6 + 14 * u * u
            cv2.circle(m, (int(px), int(py)), 1 + int(a3 * 2.5), (1 - u) ** 1.5 * (0.5 + 0.4 * a3), -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; img = img * (1 - m) + np.array([225, 205, 170]) * m
    return img


# ---------------------------------------------------------------- the painted people: they breathe, and two of them react
# (centre, radii, feet y, breath amplitude, breaths per loop, phase, extra mask strokes)
FIGS = {
    "scribe_tl":  ((350, 292), (46, 34), 318, 0.022, 2, 0.10, []),
    "scribe_tr":  ((838, 304), (42, 38), 335, 0.022, 2, 0.55, []),
    "ladder_l":   ((437, 486), (30, 80), 560, 0.018, 3, 0.30, []),
    "ladder_r":   ((822, 486), (34, 82), 565, 0.018, 3, 0.75, []),
    "desk_l":     ((262, 524), (52, 56), 578, 0.022, 2, 0.40, []),
    "seat_r":     ((912, 600), (24, 22), 618, 0.025, 3, 0.90, []),
    "forge_1":    ((557, 1728), (42, 90), 1815, 0.018, 3, 0.20, []),
    "forge_2":    ((660, 1745), (44, 95), 1830, 0.018, 2, 0.65, [((612, 1722), (700, 1736))]),
    "shoveler":   ((750, 1770), (50, 100), 1860, 0.018, 3, 0.45, [((755, 1742), (846, 1770))]),
    "forge_4":    ((898, 1775), (42, 95), 1865, 0.018, 2, 0.05, []),
}
def _fig_masks():
    out = {}
    for k, ((cx, cy), (rx, ry), feet, *_ , strokes) in FIGS.items():
        x0, x1 = int(cx - rx - 40), int(cx + rx + 40); y0, y1 = int(cy - ry - 30), int(feet + 12)
        if strokes: x1 = max(x1, max(int(max(a[0], b[0])) for a, b in strokes) + 20)
        if strokes: x0 = min(x0, min(int(min(a[0], b[0])) for a, b in strokes) - 20)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        m = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1).astype(np.float32)
        for a, b in strokes: cv2.line(m, (int(a[0] - x0), int(a[1] - y0)), (int(b[0] - x0), int(b[1] - y0)), 1.0, 14)
        m = cv2.GaussianBlur(m, (0, 0), 6) * (yy < feet + 4)
        m = m * (1 - LETTERS[y0:y1, x0:x1])
        out[k] = (x0, y0, xx, yy, m)
    return out
FMASK = _fig_masks()
HEAD_TR = (np.array([826.0, 287.0]), np.array([838.0, 301.0]))     # the top right scribe's head, his neck
def lift(c):
    """the top right scribe hears the book go down the pipe behind him: he looks up, then back to his page"""
    c = c % N; return sm_((c - 49) / 6) * (1 - sm_((c - 84) / 12))
def sm_(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def figures(img, c):
    fl = T.flare(c - 2)
    for k, ((cx, cy), (rx, ry), feet, amp, cyc, ph, _) in FIGS.items():
        x0, y0, xx, yy, m = FMASK[k]
        b = T.breath(c, cyc, ph)
        dy = -(feet - yy) * amp * b * np.clip((feet - yy) / (feet - cy + ry), 0, 1) ** 0.7     # chest and shoulders rise
        dx = np.zeros_like(dy); ang = 0.0; piv = (cx, feet)
        if k == "shoveler": ang = -7.0 * fl                                       # he leans back from the flare
        if k == "forge_4": ang = 7.5 * fl                                         # he flinches away from it
        if k == "forge_2": ang = -2.5 * fl
        if ang:
            t = np.radians(ang); rx_, ry_ = xx - piv[0], yy - piv[1]
            dx = dx + rx_ * np.cos(t) - ry_ * np.sin(t) - rx_; dy = dy + rx_ * np.sin(t) + ry_ * np.cos(t) - ry_
        dx, dy = dx * m, dy * m
        if k == "scribe_tr":                                                      # his head comes up
            hc, nk = HEAD_TR; hm = cv2.GaussianBlur(((xx - hc[0]) ** 2 + (yy - hc[1]) ** 2 < 17 ** 2).astype(np.float32), (0, 0), 4)
            t = np.radians(16 * lift(c)) * hm; rx_, ry_ = xx - nk[0], yy - nk[1]
            dx = dx + rx_ * np.cos(t) - ry_ * np.sin(t) - rx_; dy = dy + rx_ * np.sin(t) + ry_ * np.cos(t) - ry_
        sub = img[y0:y0 + m.shape[0], x0:x0 + m.shape[1]].astype(np.float32)
        img[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = cv2.remap(sub, (xx - x0 - dx).astype(np.float32), (yy - y0 - dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img


# ---------------------------------------------------------------- one frame
RAM = D["ram"].astype(np.float32); RAM_AT = D["ram_at"]
WHEEL = D["wheel"].astype(np.float32); WHEEL_AT = D["wheel_at"]
_lum = WHEEL[..., :3].mean(-1, keepdims=True); _m = (_lum * (WHEEL[..., 3:] > 128)).sum() / max((WHEEL[..., 3] > 128).sum(), 1)
WHEEL[..., :3] = WHEEL[..., :3] * (0.5 + 0.5 * _m / np.maximum(_lum, 1))            # half the painted light and shade
WC_ = np.array([636.0, 934.0])
GLINT = np.exp(-(((XX - (WC_[0] - 62)) / 40) ** 2 + ((YY - (WC_[1] - 78)) / 40) ** 2))[..., None]
RIM = np.exp(-(((XX - WC_[0]) / 90) ** 2 + ((YY - (WC_[1] + 118)) / 45) ** 2))[..., None]
ROD = D["rod"].astype(np.float32); ROD_AT = D["rod_at"]; RP, KN = D["rod_ends"]
PIN = None
def pin_sprite():
    """the crank pin: the round pin of the ram's own joint, cut from the rod's top"""
    y0, x0 = int(RP[1] - ROD_AT[1]), int(RP[0] - ROD_AT[0]); r = 13
    p = ROD[y0 - r:y0 + r + 1, x0 - r:x0 + r + 1].copy()
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; p[..., 3] *= (np.hypot(xx, yy) < r - 1)
    return p
PIN = pin_sprite()


def frame(c, title=True):
    img = figures(feed_fx(fire(PLATE.copy(), c), c), c); global PLATE_FIRE; PLATE_FIRE = img.copy(); img = ash(img, c)
    s = T.ram(c); ang = T.crank(c)
    # the wheel, turned about its hub; its crank pin on a spoke
    wc_s = T.WC - WHEEL_AT
    Mw = rot_M(wc_s, T.WC, ang)
    img = shadow(img, cv2.warpAffine(WHEEL[..., 3] / 255, Mw, (1080, 1920)), 7, 9, 6, 0.4)
    img, wa = over(img, WHEEL, Mw)
    img = img + wa[..., None] * (GLINT * np.array([90, 78, 55]) + RIM * np.array([90, 40, 8]) * (0.25 + 0.9 * T.flare(c)))
    t = np.radians(180 + ang); pin = T.WC + T.RC * np.array([np.cos(t), np.sin(t)])
    rp = T.RAMPIN0 + [s, 0.0]
    # the rod: its own picture laid from the ram's pin to the crank pin (stretched along its length only)
    a0, b0 = RP - ROD_AT, KN - ROD_AT; L0 = np.linalg.norm(b0 - a0); u0 = (b0 - a0) / L0; n0 = np.array([-u0[1], u0[0]])
    L1 = np.linalg.norm(pin - rp); u1 = (pin - rp) / L1; n1 = np.array([-u1[1], u1[0]])
    A = np.outer(u1, u0) * (L1 / L0) + np.outer(n1, n0); b = rp - A @ a0
    img = shadow(img, cv2.warpAffine(ROD[..., 3] / 255, np.hstack([A, b[:, None]]).astype(np.float32), (1080, 1920)), 3, 4, 3, 0.35)
    img, _ = over(img, ROD, np.hstack([A, b[:, None]]).astype(np.float32))
    img, _ = over(img, PIN, at=(pin[0] - 13, pin[1] - 13))
    # the ram
    sr = s + T.RAM_REST
    img = shadow(img, cv2.warpAffine(RAM[..., 3] / 255, np.float32([[1, 0, RAM_AT[0] + sr], [0, 1, RAM_AT[1]]]), (1080, 1920)), 3, 5, 3, 0.4)
    img, ra = over(img, RAM, at=(RAM_AT[0] + sr, RAM_AT[1]))
    # the books on the shelf
    for p, x, tl, lf in T.books(c):                       # tilted about the middle of its bottom edge
        piv_s = BOFF + [T.BW / 2, T.BB - T.BT]; piv_w = np.array([x + T.BW / 2, T.BB + lf])
        M = rot_M(piv_s, piv_w, tl)
        img = shadow(img, cv2.warpAffine(B0[..., 3] / 255, M, (1080, 1920)), 4, 2, 3, 0.45)
        img, ba = over(img, book(p), M)
    nb = T.new_book(c)
    if nb is not None:                                    # out of the hopper's spout: only what is below its lip shows
        bk = book(0.0).copy()
        layer, la = over(np.zeros_like(img), bk, at=(T.X0 - T.MX0 + B0_AT[0], nb - T.BT + B0_AT[1]))
        la = la * (YY >= T.HOPPER_Y)
        img = img * (1 - la[..., None]) + layer * la[..., None] / np.maximum(la[..., None], 1e-6) * la[..., None]
    tp = T.tip(c)
    if tp is not None:                                    # the overhanging book, turning about the shelf's corner
        x, y, deg = tp; pa = T.EDGE - np.array([x - T.X0 + B0_AT[0], B0_AT[1]]) - [0, 0]
        pa = np.array([T.EDGE[0] - (x - T.MX0 + B0_AT[0]), T.EDGE[1] - B0_AT[1]])
        img, _ = over(img, book(5.2), rot_M(pa, T.EDGE, deg))
    fb = T.falling(c)
    if fb is not None:
        x, y, deg, al = fb; bk = book(5.2).copy(); bk[..., 3] *= al
        if 15 <= c % N < 44: bk[..., :3] *= 0.82                  # down in the trough: out of the window light
        M = rot_M(BOOK_C, (x, y), deg)
        img = shadow(img, cv2.warpAffine(bk[..., 3] / 255, M, (1080, 1920)), 5, 6, 4, 0.5)
        img, _ = over(img, bk, M)
        img = img * (1 - RIM_FG[..., None]) + PLATE_FIRE * RIM_FG[..., None]   # the trough's rims stay in front of it
    img = dust(img, c)
    if title: img = put_dark(img)
    img = img * (1 - FEET[..., None] * 0.35)
    img, _ = scholar(img, s, T.effort(c), T.glance(c), 0.35 * (T.ram(c - 3) - s), T.upright(c), T.turn(c), T.sigh(c))
    return put_title(img, dark=False) if title else img


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--fps", type=int, default=30, choices=[30, 60]); ap.add_argument("--size", type=int, default=540, choices=[540, 1080])
    a = ap.parse_args(); sub = a.fps // 30
    out = R / "build" / ("f540" if a.size == 540 else ("f" if sub == 1 else "f60")); out.mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    def one(i):
        im = frame(i / sub)
        if a.size == 540: im = cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA)
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(out / f"{i:04d}.png")
    with ProcessPoolExecutor(os.cpu_count()) as ex: list(ex.map(one, range(N * sub)))
