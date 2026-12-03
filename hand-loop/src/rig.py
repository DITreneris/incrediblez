"""SNOOZE rig: hand_01 is the master. Index (3 phalanges) and thumb (2) are cut-outs
turned about their joints; clapper turns about its stem top; cords are drawn in code."""
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'build')
FONT = os.path.join(HERE, '..', '..', '..', 'fonts', 'Cinzel.ttf')
H, W = 1920, 1080
PLATE = cv2.imread(os.path.join(B, 'plate.png')).astype(np.float32)
_spr = lambda n: cv2.imread(os.path.join(B, n + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
IDX, THB, CLP, BRN, TSL = _spr('index'), _spr('thumb'), _spr('clapper'), _spr('brain'), _spr('tassel')
CD = np.load(os.path.join(HERE, '..', 'data', 'cords.npz'))
J = dict(i_mcp=(480, 1180), i_pip=(474, 1077), i_dip=(493, 968), i_ring=(583, 932),
         t_base=(283, 1350), t_ip=(262, 1215), t_ring=(245, 1217),
         pulley=(818, 657), knot=(190, 676), clap_top=(184, 470), red_top=(478, 552), knob=(545, 532))
PULLEY_R = 24
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def _side(p, d):  # pixels on the positive side of the line through p with normal d
    return ((xx - p[0]) * d[0] + (yy - p[1]) * d[1]) > 0

def _split(spr, cuts):
    """cuts: list of (point, normal) from base to tip; returns per-segment RGBA."""
    a = spr[..., 3] / 255; segs = []; prev = np.ones((H, W), bool)
    for p, d in cuts:                   # a parent runs 3 px past its cut, under the child, so no seam opens
        s = _side(p, d); dd = np.asarray(d, float) / np.hypot(*d)
        over = _side((p[0] + 3 * dd[0], p[1] + 3 * dd[1]), d)
        segs.append(prev & ~over); prev = prev & s
    segs.append(prev)
    out = []
    for m in segs:
        mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)
        out.append(np.dstack([spr[..., :3], a * mm * 255]))
    return out

def _caps(segs, spr, cuts, radii):
    """a rounded end for each child phalanx: inside a disc at the joint, on the parent's side,
    the child's own surface mirrored across the cut. It covers the wedge a bend opens,
    so the parent keeps its true outline (no ghost of the old child left standing)."""
    caps = []
    for k, ((p, d), r) in enumerate(zip(cuts, radii)):
        d = np.asarray(d, float); d /= np.hypot(*d)
        s_ = (xx - p[0]) * d[0] + (yy - p[1]) * d[1]
        mx = (xx - 2 * s_ * d[0]).astype(np.float32); my = (yy - 2 * s_ * d[1]).astype(np.float32)
        child = segs[k + 1]
        mir = cv2.remap(child, mx, my, cv2.INTER_LINEAR, borderValue=0)
        disc = np.clip(r - np.hypot(xx - p[0], yy - p[1]), 0, 1) * (s_ < 0)
        mir[..., 3] *= disc
        mean = (child[..., :3] * child[..., 3:]).sum((0, 1)) / max(1.0, child[..., 3].sum())
        mir[..., :3] = 0.7 * mir[..., :3] + 0.3 * mean * 0.94       # an even ivory dome, not a dark crescent
        caps.append(mir)
    return caps

I_CUTS = [(J['i_pip'], (0, -1)), (J['i_dip'], (0.57, -0.82))]
T_CUTS = [(J['t_ip'], (0.40, -0.92))]
I_SEG = _split(IDX, I_CUTS); I_CAP = _caps(I_SEG, IDX, I_CUTS, [46, 42])
T_SEG = _split(THB, T_CUTS); T_CAP = _caps(T_SEG, THB, T_CUTS, [56])

def _rot(p, c, deg):  # screen rotation, positive = clockwise
    t = np.deg2rad(deg); dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * np.cos(t) - dy * np.sin(t), c[1] + dx * np.sin(t) + dy * np.cos(t))

def _A(c, deg):
    return cv2.getRotationMatrix2D((float(c[0]), float(c[1])), -deg, 1.0)

def _compose(A2, B2):  # A2 after B2 (2x3 affines)
    a = np.vstack([A2, [0, 0, 1]]); b = np.vstack([B2, [0, 0, 1]]); return (a @ b)[:2]

def _paste(img, rgba, M):
    w = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=0)
    a = np.clip(w[..., 3:] / 255, 0, 1)
    return img * (1 - a) + w[..., :3] * a, a[..., 0]

def _shadow(img, alpha, off=(7, 9), blur=7, k=0.42):
    s = cv2.GaussianBlur(np.roll(alpha, off, (1, 0)), (0, 0), blur)
    return img * (1 - k * s)[..., None]

def finger(img, angs, segs, joints, shadow=True, caps=()):
    """angs: cumulative chain of clockwise degrees per segment; joints: pivot per segment."""
    Ms = []; M = np.eye(2, 3, dtype=np.float32); pts = list(joints)
    for k, a in enumerate(angs):
        c = pts[k]
        R = _A(c, a); M = _compose(R, M) if k else R
        pts = [tuple(_rot(p, c, a)) for p in pts]
        Ms.append(M.copy())
    if shadow:
        al = sum(cv2.warpAffine(s[..., 3] / 255, m, (W, H)) for s, m in zip(segs, Ms))
        img = _shadow(img, np.clip(al, 0, 1))
    for k, (s, m) in enumerate(zip(segs, Ms)):
        if k and k - 1 < len(caps) and abs(angs[k]) > 0.3:       # the cap fades in as the joint bends
            c = caps[k - 1].copy(); c[..., 3] *= min(1.0, abs(angs[k]) / 6.0)
            img, _ = _paste(img, c, m)
        img, _ = _paste(img, s, m)
    return img, Ms

def apply(M, p):
    return (M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2])

# ---- cords ------------------------------------------------------------------
def _qfit(P):
    P = np.asarray(P, float); p0, p2 = P[0], P[-1]
    t = np.linspace(0, 1, len(P))[:, None]; w = 2 * t * (1 - t)
    base = (1 - t) ** 2 * p0 + t ** 2 * p2
    p1 = ((w * (P - base)).sum(0) / (w * w).sum()); return p0, p1, p2

def qlen(p0, p1, p2, n=80):
    t = np.linspace(0, 1, n)[:, None]; q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2
    return np.sum(np.hypot(*np.diff(q, axis=0).T))

FIT = {k: _qfit(CD[k]) for k in ('red', 'A', 'B')}
LEN = {k: qlen(*FIT[k]) for k in FIT}
_d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
LEN['A'] += _d(J['knot'], FIT['A'][0]) + _d(FIT['A'][2], J['pulley'])
LEN['B'] += _d(J['pulley'], FIT['B'][0]) + _d(FIT['B'][2], J['i_ring'])

def hang(p0, p2, length, bow=(0.0, 1.0)):
    """control point for a cord of given length between p0, p2, sagging along bow."""
    p0 = np.asarray(p0, float); p2 = np.asarray(p2, float); c = np.hypot(*(p2 - p0))
    mid = (p0 + p2) / 2; d = np.asarray(bow, float); d /= np.hypot(*d)
    lo, hi = 0.0, 600.0
    for _ in range(40):
        s = (lo + hi) / 2
        if qlen(p0, mid + d * s, p2) < length: lo = s
        else: hi = s
    return mid + d * lo, max(0.0, c - length)

def rope(img, p0, p1, p2, kind):
    t = np.linspace(0, 1, 400)[:, None]
    q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2
    pts = (q * 4).astype(np.int32)
    sh = np.zeros((H, W), np.float32); cv2.polylines(sh, [(q + [5, 7]).astype(np.int32)], False, 1, 5, cv2.LINE_AA)
    img = img * (1 - 0.35 * cv2.GaussianBlur(sh, (0, 0), 3))[..., None]
    lay = img.copy()
    if kind == 'red':
        cv2.polylines(lay, [pts], False, (22, 24, 70), 9, cv2.LINE_AA, 2)
        cv2.polylines(lay, [pts], False, (60, 70, 170), 6, cv2.LINE_AA, 2)
        seg = np.cumsum(np.r_[0, np.hypot(*np.diff(q, axis=0).T)])
        for i in range(1, len(q)):
            if int(seg[i] / 5) % 2:
                cv2.line(lay, tuple(pts[i - 1]), tuple(pts[i]), (110, 120, 205), 2, cv2.LINE_AA, 2)
    else:
        cv2.polylines(lay, [pts], False, (30, 50, 70), 7, cv2.LINE_AA, 2)
        seg = np.cumsum(np.r_[0, np.hypot(*np.diff(q, axis=0).T)])
        for i in range(1, len(q)):
            c = (175, 222, 238) if int(seg[i] / 4.5) % 2 else (70, 120, 160)
            cv2.line(lay, tuple(pts[i - 1]), tuple(pts[i]), c, 4, cv2.LINE_AA, 2)
    hl = np.zeros((H, W), np.float32); cv2.polylines(hl, [((q + [-1.2, -1.6]) * 4).astype(np.int32)], False, 1, 1, cv2.LINE_AA, 2)
    lay = lay + (60 * cv2.GaussianBlur(hl, (0, 0), 0.5))[..., None]
    return cv2.GaussianBlur(lay, (0, 0), 0.6)

def rope_pts(img, q, kind):
    """a cord along any polyline (wrap over the pulley)."""
    q = np.asarray(q, float); lay = img.copy(); pts = (q * 4).astype(np.int32)
    cv2.polylines(lay, [pts], False, (30, 50, 70), 7, cv2.LINE_AA, 2)
    seg = np.cumsum(np.r_[0, np.hypot(*np.diff(q, axis=0).T)])
    for i in range(1, len(q)):
        c = (175, 222, 238) if int(seg[i] / 4.5) % 2 else (70, 120, 160)
        cv2.line(lay, tuple(pts[i - 1]), tuple(pts[i]), c, 4, cv2.LINE_AA, 2)
    return cv2.GaussianBlur(lay, (0, 0), 0.6)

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
    brass = brass * (1 + 0.55 * lip) * (1 - 0.30 * shade)
    brass = brass * (1 - 0.88 * ta[..., None]) + np.array([10, 17, 26], np.float32) * 0.88 * ta[..., None]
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


# ---- painted hardware (scene metal sampled from the master) --------------------
BRASS = np.array([40, 105, 165], np.float32)          # BGR mid brass of the bell
IVORY = PLATE[1205:1235, 440:520].reshape(-1, 3).mean(0)

def _lit(img, mask, base, light=(-0.6, -0.8), relief=1.0, gloss=0.35):
    """shade a flat mask as a rounded relief lit from the upper left."""
    m = mask.astype(np.float32)
    h = cv2.GaussianBlur(m, (0, 0), 3.0)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    sh = np.clip(1.0 + relief * 2.2 * (gx * light[0] + gy * light[1]), 0.45, 1.6)
    col = base[None, None, :] * sh[..., None]
    col += gloss * 255 * np.clip(sh - 1.25, 0, 1)[..., None]
    a = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None]
    return img * (1 - a) + col * a

def _texture(base, src_box, shape):
    y0, y1, x0, x1 = src_box; p = PLATE[y0:y1, x0:x1]
    hp = p - cv2.GaussianBlur(p, (0, 0), 5)
    return np.tile(hp, (shape[0] // hp.shape[0] + 1, shape[1] // hp.shape[1] + 1, 1))[:shape[0], :shape[1]]

def pulley(img, turn=0.0):
    c = J['pulley']; r = PULLEY_R
    m = np.zeros((H, W), np.float32); cv2.circle(m, c, r, 1, -1, cv2.LINE_AA)
    img = img * (1 - 0.5 * cv2.GaussianBlur(np.roll(m, (6, 5), (0, 1)), (0, 0), 3))[..., None]
    dx, dy = (xx - c[0]) / r, (yy - c[1]) / r; rr = np.sqrt(dx * dx + dy * dy)
    lam = np.clip(0.55 - 0.45 * (dx * 0.6 + dy * 0.8) * (rr > 0.72) + 0.25 * (dx * 0.6 + dy * 0.8) * (rr <= 0.72), 0, 1)
    groove = np.exp(-((rr - 0.86) / 0.07) ** 2)
    col = BRASS[None, None, :] * (0.5 + 0.8 * lam)[..., None] * (1 - 0.65 * groove)[..., None]
    img = img * (1 - m[..., None]) + col * m[..., None]
    for k in range(5):                                                                 # spokes show the turn
        t = np.deg2rad(turn + 72 * k); p = (c[0] + 0.55 * r * np.cos(t), c[1] + 0.55 * r * np.sin(t))
        cv2.circle(img, (int(round(p[0] * 4)), int(round(p[1] * 4))), 13, (14, 26, 40), -1, cv2.LINE_AA, 2)
    cv2.circle(img, c, 5, (20, 40, 60), -1, cv2.LINE_AA); cv2.circle(img, (c[0] - 1, c[1] - 2), 2, (130, 200, 235), -1, cv2.LINE_AA)
    return img

def tangent(p, c, r, pick):
    p = np.asarray(p, float); c = np.asarray(c, float); d = p - c; L = np.hypot(*d)
    a = np.arctan2(d[1], d[0]); b = np.arccos(min(1.0, r / L))
    pts = [c + r * np.array([np.cos(a + s * b), np.sin(a + s * b)]) for s in (1, -1)]
    return min(pts, key=pick)

def lever(img, deg):
    """brass snooze lever on the brain-cradle knob; returns the tie point."""
    k = np.array(J['knob'], float); tie0 = np.array([478.0, 553.0])
    tie = np.array(_rot(tie0, k, deg))
    img, _ = bar(img, k, tie, 20, 13, BRASS * 0.85)
    cv2.circle(img, tuple(tie.astype(int)), 7, (20, 45, 70), 2, cv2.LINE_AA)
    kn = np.zeros((H, W), np.float32); cv2.circle(kn, J['knob'], 27, 1, -1, cv2.LINE_AA)   # knob dome back on top
    kn = cv2.GaussianBlur(kn, (0, 0), 0.8)[..., None]
    return img * (1 - kn) + PLATE * kn, tie

def knuckle(img, c, w, h, ang, pins=(), src=(0, 1)):
    """ivory socket housing over a turning joint: a dome cut from the palm surface just below it,
    lit from the upper left, solid on top and blended into the palm underneath."""
    t = np.deg2rad(ang); dx, dy = xx - c[0], yy - c[1]
    u = (dx * np.cos(t) + dy * np.sin(t)) / (w / 2); v = (-dx * np.sin(t) + dy * np.cos(t)) / (h / 2)
    r2 = u * u + v * v; z = np.sqrt(np.clip(1 - r2, 0, 1))
    lam = np.clip(-0.42 * u - 0.55 * v + 0.72 * z, 0, 1)
    shade = (0.86 + 0.28 * lam)[..., None]
    src = cv2.remap(img.astype(np.float32), xx + src[0] * h * 0.95, yy + src[1] * h * 0.95, cv2.INTER_LINEAR)
    col = src * shade
    inside = np.clip((1 - r2) * 12, 0, 1)
    a = inside * np.clip(2.6 - np.maximum(v, 0) * 2.2, 0, 1)
    seam = np.clip(1 - np.abs(np.sqrt(r2) - 0.97) / 0.05, 0, 1) * (v < 0.25)
    sh = cv2.GaussianBlur((inside * (v < 0.3)).astype(np.float32), (0, 0), 3)
    img = img * (1 - 0.12 * np.roll(sh, 3, 0) * (1 - inside))[..., None]
    img = img * (1 - a[..., None]) + col * a[..., None]
    img = img * (1 - 0.28 * cv2.GaussianBlur(seam.astype(np.float32), (0, 0), 0.6))[..., None]
    for p in pins:
        cv2.circle(img, p, 6, (25, 50, 80), -1, cv2.LINE_AA); cv2.circle(img, p, 4, (55, 110, 160), -1, cv2.LINE_AA)
        cv2.circle(img, (p[0] - 1, p[1] - 2), 2, (150, 210, 240), -1, cv2.LINE_AA)
    return img

def bar(img, p0, p1, w0, w1, base):
    """a brass bar with round ends, shaded as a cylinder lit from the upper left."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; L = np.hypot(*d); e = d / L; n = np.array([-e[1], e[0]])
    s = np.clip(((xx - p0[0]) * e[0] + (yy - p0[1]) * e[1]) / L, 0, 1)
    cx = p0[0] + d[0] * s; cy = p0[1] + d[1] * s
    across = ((xx - cx) * n[0] + (yy - cy) * n[1]); half = (w0 + (w1 - w0) * s) / 2
    dist = np.hypot(xx - cx, yy - cy)
    m = np.clip(half - dist + 0.5, 0, 1)
    k = np.clip(across / np.maximum(half, 1), -1, 1)
    side = n[0] * -0.6 + n[1] * -0.8
    lam = np.clip(0.55 + 0.45 * k * np.sign(side) * -1 + 0.0, 0, 1)
    lam = np.clip(np.sqrt(1 - k * k) * 0.7 + (-k * np.sign(side)) * 0.35, 0, 1.2)
    col = base[None, None, :] * (0.30 + 0.80 * lam)[..., None] + 260 * np.clip(lam - 0.92, 0, 1)[..., None]
    shm = cv2.GaussianBlur(np.roll(m, (6, 4), (0, 1)), (0, 0), 3)
    img = img * (1 - 0.45 * shm)[..., None]
    return img * (1 - m[..., None]) + col * m[..., None], m

def _bellclip():
    m = np.ones((H, W), np.float32)
    x = np.arange(W, dtype=np.float32); inside = np.abs(x - 183) < 100
    top = 590 - 35 * np.sqrt(np.clip(1 - ((x - 183) / 100) ** 2, 0, 1))
    m[(yy < top[None, :]) & inside[None, :]] = 0; m[:, :] *= 1; m[:540] = 0
    return cv2.GaussianBlur(m, (0, 0), 0.8)
BELLCLIP = _bellclip()
BELLM = np.zeros((H, W), np.float32)
cv2.fillPoly(BELLM, [np.array([(165, 380), (208, 380), (214, 420), (246, 440), (276, 520), (294, 600), (288, 638), (72, 638), (68, 600), (90, 520), (122, 440), (158, 420)], np.int32)], 1)
BELLM = cv2.GaussianBlur(BELLM, (0, 0), 1.0)[..., None]
RIMM = np.zeros((H, W), np.float32); cv2.ellipse(RIMM, (183, 600), (106, 36), 0, 0, 360, 1, 7, cv2.LINE_AA)
RIMM = cv2.GaussianBlur(RIMM, (0, 0), 2.5)[..., None] * BELLM

# the other three fingers lean with the index: a smooth warp of the plate, nothing is cut
_fd = np.hypot((xx - 735) / 215.0, (yy - 1150) / 205.0)
FW = np.clip(1.25 - _fd, 0, 1); FW = FW * FW * (3 - 2 * FW)
FW *= np.clip((xx - 575) / 45.0, 0, 1)                          # leave the spine and the index socket alone
FPIV = (745.0, 1345.0)

def lean(img, deg):
    t = np.deg2rad(-deg); dx, dy = xx - FPIV[0], yy - FPIV[1]
    sx = FPIV[0] + dx * np.cos(t) - dy * np.sin(t); sy = FPIV[1] + dx * np.sin(t) + dy * np.cos(t)
    return cv2.remap(img, (xx + FW * (sx - xx)).astype(np.float32), (yy + FW * (sy - yy)).astype(np.float32), cv2.INTER_CUBIC)

# ---- one picture from a pose ----------------------------------------------
def frame(pose):
    """pose: dict(i=(mcp,pip,dip), t=(base,ip), clap=deg (neg = toward the pulley), lever=deg, red_taut=0..1)"""
    img = PLATE.copy()
    if abs(pose.get('fingers', 0.0)) > 0.02: img = lean(img, pose['fingers'])
    # brain and cap breathe from their seat on the cradle; the tassel hangs from the cap tip
    sc = pose.get('brain', (1.0, 1.0)); seat = (520.0, 497.0)
    if not isinstance(sc, tuple): sc = (sc, sc)
    if abs(sc[0] - 1) + abs(sc[1] - 1) > 1e-4:
        Mb = np.float32([[sc[0], 0, seat[0] * (1 - sc[0])], [0, sc[1], seat[1] * (1 - sc[1])]])
        img, _ = _paste(img, BRN, Mb)
        for c, r in (((310, 462), 22), ((772, 448), 22)):          # cradle end knobs stay in front
            m = np.zeros((H, W), np.float32); cv2.circle(m, c, r, 1, -1, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None]; img = img * (1 - m) + PLATE * m
        bm = np.zeros((H, W), np.float32)
        cv2.fillPoly(bm, [np.array([(165, 380), (208, 380), (214, 420), (246, 440), (276, 472), (104, 472), (134, 440), (158, 420)], np.int32)], 1)
        bm = cv2.GaussianBlur(bm, (0, 0), 0.8)[..., None]; img = img * (1 - bm) + PLATE * bm
    else:
        Mb = np.eye(2, 3, dtype=np.float32)
    piv = apply(Mb, (922, 298))
    Mt_ = _A(piv, pose.get('tassel', 0.0)); Mt_[:, 2] += np.array(piv) - np.array([922, 298]) @ np.eye(2)
    Mt_ = _compose(_A(piv, pose.get('tassel', 0.0)), np.float32([[1, 0, piv[0] - 922], [0, 1, piv[1] - 298]]))
    img, _ = _paste(img, TSL, Mt_)
    # a struck bell shivers in place and its rim flashes
    dx = pose.get('bell_dx', 0.0)
    if abs(dx) > 0.05:
        sh = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        m = cv2.warpAffine(BELLM, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H))[..., None]
        img = img * (1 - m) + sh * m
    if pose.get('flash', 0) > 0:
        img = img + RIMM * pose['flash'] * np.array([60, 110, 150], np.float32)
    # clapper: rod from its hidden pivot in the crown, clipped by the bell body
    Mc = _A(J['clap_top'], pose.get('clap', 0.0))
    lay = img.copy()
    top = apply(Mc, (184, 540)); bot = apply(Mc, (184, 600))
    cv2.line(lay, (int(top[0] * 4), int(top[1] * 4)), (int(bot[0] * 4), int(bot[1] * 4)), (25, 60, 95), 6, cv2.LINE_AA, 2)
    lay, _ = _paste(lay, CLP, Mc)
    img = img * (1 - BELLCLIP[..., None]) + lay * BELLCLIP[..., None]
    knot = apply(Mc, J['knot'])
    # index, then its socket housing
    img, Mi = finger(img, pose['i'], I_SEG, [J['i_mcp'], J['i_pip'], J['i_dip']], caps=I_CAP)
    img = knuckle(img, (474, 1194), 150, 76, 3, pins=[(452, 1198), (532, 1199)])
    ring = apply(Mi[2], J['i_ring'])
    # gold cord over the pulley: B hangs first, A takes the rest
    C = np.array(J['pulley'], float); r = PULLEY_R
    tA = tangent(knot, C, r, lambda p: p[1]); tB = tangent(ring, C, r, lambda p: -p[0])
    total = LEN['A'] + LEN['B']
    LB = max(np.hypot(*(np.array(ring) - tB)) + 0.5, LEN['B'] - pose.get('take', 0.0))
    cA = np.hypot(*(np.array(knot) - tA)) + 0.5
    LA = max(cA, total - LB)
    LA = LA + (cA - LA) * pose.get('a_taut', 0.0)      # the index's pull takes A's slack (clapper follows the cord)
    img = pulley(img, pose.get('turn', 0.0))
    p1, _ = hang(tB, ring, LB, (-0.4, 1)); img = rope(img, tB, p1, np.array(ring), 'gold')
    p1, _ = hang(knot, tA, LA, (0, 1)); img = rope(img, np.array(knot), p1, tA, 'gold')
    a0, a1 = [np.arctan2(*(t - C)[::-1]) for t in (tA, tB)]
    if a1 < a0: a1 += 2 * np.pi
    arc = [C + (r - 1) * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(a0, a1, 30)]
    img = rope_pts(img, arc, 'gold')
    # thumb and its base housing
    img, Mt = finger(img, pose['t'], T_SEG, [J['t_base'], J['t_ip']], caps=T_CAP)
    tr = apply(Mt[0], J['t_ring'])
    # red thread from the snooze lever; the bow eases straight as the lever pulls
    img, tie = lever(img, pose.get('lever', 0.0))
    p0, p1r, p2 = FIT['red']; k = pose.get('red_taut', 0.0)
    a0p = np.array(tie); a2 = np.array(tr)
    bow = (p1r - (p0 + p2) / 2) * (1 - 0.85 * k)
    dv = a2 - a0p; nv = np.array([-dv[1], dv[0]]) / max(1.0, np.hypot(*dv))
    img = rope(img, a0p, (a0p + a2) / 2 + bow + nv * 2 * pose.get('red_vib', 0.0) * k, a2, 'red')
    if pose.get('plate', True):
        img = credit_plate(img, cx=510, cy=pose.get('plate_y', 1800), size=20)
    dim, fl = pose.get('light', (0.0, 0.0))
    if dim > 1e-3 or fl > 1e-3:
        lum = img @ np.array([0.114, 0.587, 0.299], np.float32)
        w = cv2.GaussianBlur(np.clip((95 - lum) / 45, 0, 1), (0, 0), 2)[..., None]      # dark wood only
        img = img * (1 - dim * w) + img * fl * np.array([0.7, 1.0, 1.25], np.float32)
    jx, jy = pose.get('jolt', (0.0, 0.0))
    if abs(jx) + abs(jy) > 0.05:
        img = cv2.warpAffine(img, np.float32([[1, 0, jx], [0, 1, jy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return np.clip(img, 0, 255).astype(np.uint8)
