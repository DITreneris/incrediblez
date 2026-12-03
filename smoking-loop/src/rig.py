"""LAST ONE: the smoking machine. One master (smoking_01), every motion a function of the clock.

Chain: brain on the beam -> beam tips about the hub -> rod -> fork -> caps -> bellows unfold.
The ember is the drawing's own ember (smoking_09) faded in; the exhale is Gemini video 4's smoke,
which is the same picture at 1.5x (registered: scale 1.5003, offset < 0.3 px).
"""
import os, sys, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from timeline import N, state

FONT = os.path.join(ROOT, "..", "..", "fonts", "Cinzel.ttf")
SRC = lambda n: os.path.join(ROOT, "sources", n)
V4 = os.path.join(ROOT, "build", "v4")              # video 4 frames, dumped by build.sh

HUB = (382.0, 306.0)                                 # beam pivot
TIP = (1000, 428, 1044, 478)                         # ember box
LIFT = 68.0                                          # fork lift at full breath: frame 09's 36 px plus one more fold opened
SHIFT = 60                                           # picture moved down: room for the title
EYE = np.array([(590, 274), (599, 266), (611, 262), (624, 260), (636, 260), (650, 261), (661, 263),
                (661, 267), (655, 275), (646, 279), (632, 282), (617, 283), (605, 281)], np.int32)
IRIS = (607, 272)


def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- once
def beam_mask(a):
    x0, y0, x1, y1 = 250, 180, 540, 330
    hsv = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_BGR2HSV).astype(np.float32)
    brass = (hsv[..., 0] > 12) & (hsv[..., 0] < 32) & (hsv[..., 1] > 90) & (hsv[..., 2] > 110)
    m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = brass * 255
    m[316:, 352:420] = 0                                                   # the bracket under the hub stays
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 150: keep[lab == i] = 255
    L = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    br = np.zeros_like(m); cv2.ellipse(br, (471, 240), (66, 50), 0, 0, 360, 255, -1)
    br = ((br > 0) & (L > 95)).astype(np.uint8) * 255
    br = cv2.morphologyEx(br, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    posts = np.zeros_like(m); posts[272:300, 420:468] = 255; posts = ((posts > 0) & (L > 70)).astype(np.uint8) * 255
    m = cv2.dilate(keep | br | posts, np.ones((3, 3), np.uint8))
    return m


def eye_forward(a, dx=12, dy=0):
    """The rest pose looks ahead at the smoke; the drawing's own sideways eye is the 'caught' glance.
    The iris slides 12 px forward; the place it leaves is the eye's own white, taken from beside it."""
    H, W = a.shape[:2]
    af = a.astype(np.float32)
    e = np.zeros((H, W), np.uint8); cv2.fillPoly(e, [EYE], 255)
    ef = cv2.GaussianBlur((e > 0).astype(np.float32), (0, 0), 0.9)
    white = cv2.warpAffine(af, np.float32([[1, 0, -30], [0, 1, 0]]), (W, H))      # sclera 621-651 -> 591-621
    xx = np.arange(W, dtype=np.float32)[None, :, None]
    white *= 0.70 + 0.30 * np.clip((xx - 590) / 28, 0, 1)                          # the corner is in shadow
    hole = np.zeros((H, W), np.float32); cv2.circle(hole, IRIS, 13, 1.0, -1, cv2.LINE_AA)
    hole = cv2.GaussianBlur(hole, (0, 0), 1.5)[..., None] * ef[..., None]
    out = af * (1 - hole) + white * hole
    ir = np.zeros((H, W), np.float32); cv2.circle(ir, IRIS, 11, 1.0, -1, cv2.LINE_AA)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    yy = np.arange(H, dtype=np.float32)[:, None]
    lid = smooth((yy - 263.5) / 5.0)                                               # the upper lid covers the iris top, as in the drawing
    al = (cv2.GaussianBlur(cv2.warpAffine(ir, M, (W, H)), (0, 0), 1.6) * ef * lid)[..., None]
    out = out * (1 - al) + cv2.warpAffine(af, M, (W, H)) * al
    return out, cv2.GaussianBlur(cv2.dilate(e, np.ones((7, 7), np.uint8)).astype(np.float32) / 255, (0, 0), 2)


def wall_fill(img, S):
    """The picture moves down S px; the rows above are the wall, continued: the colour of the top
    rows, blurred along the row, plus the wall's own grain."""
    H, W = img.shape[:2]
    out = np.zeros_like(img); out[S:] = img[:H - S]
    base = cv2.GaussianBlur(img[0:10].mean(0, keepdims=True), (0, 0), 30)
    tex = img[0:S, 600:1080]; tex = tex - cv2.GaussianBlur(tex, (0, 0), 6)
    tex = np.concatenate([tex[:, ::-1], tex, tex[:, ::-1]], 1)[:, :W]
    top = np.repeat(base, S, 0) + tex[::-1]
    top *= np.linspace(0.92, 1.0, S, dtype=np.float32)[:, None, None]
    out[:S] = top
    k = 10
    for i in range(k):
        t = (i + 1) / (k + 1)
        out[S + i] = out[S + i] * t + top[-1] * (1 - t)
    return out


def load():
    a = cv2.imread(SRC("smoking_01.png"))
    e9 = cv2.imread(SRC("smoking_09.png"))
    K = {"a": a.astype(np.float32)}
    bm = beam_mask(a)
    K["beam_a"] = cv2.GaussianBlur(bm.astype(np.float32) / 255, (0, 0), 0.8)
    arm, knob = crank_masks(a, bm)
    K["arm_a"] = cv2.GaussianBlur(arm.astype(np.float32) / 255, (0, 0), 0.8)
    K["knob_a"] = cv2.GaussianBlur(knob.astype(np.float32) / 255, (0, 0), 0.8)
    cav = np.zeros(a.shape[:2], np.float32); cv2.ellipse(cav, (400, 255), (165, 85), 0, 0, 360, 1, -1)
    K["cavity"] = cv2.GaussianBlur(cav, (0, 0), 10)
    K["rod_prof"] = a[420:600, 404:422].astype(np.float32).mean(0)
    L = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); br = np.zeros(a.shape[:2], np.uint8)
    cv2.ellipse(br, (471, 240), (68, 52), 0, 0, 360, 255, -1); br = ((br > 0) & (L > 95)).astype(np.uint8) * 255
    br = cv2.morphologyEx(br, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); br[283:, :] = 0
    K["brain_a"] = cv2.GaussianBlur(br.astype(np.float32) / 255, (0, 0), 0.8) * K["beam_a"]
    clean = cv2.inpaint(a, cv2.dilate(bm, np.ones((7, 7), np.uint8)), 9, cv2.INPAINT_TELEA)
    K["clean"] = clean.astype(np.float32)
    hub = np.zeros(a.shape[:2], np.float32); cv2.circle(hub, (382, 305), 19, 1.0, -1, cv2.LINE_AA)
    K["hub_a"] = cv2.GaussianBlur(hub, (0, 0), 0.8)
    K["eye_fwd"], K["eye_m"] = eye_forward(a)
    K["eye_crave"], _ = eye_forward(a, 16, 3)                                  # withdrawal: the eye slides down to the ember
    K["a"] = lid_shadow(K["a"]); K["eye_fwd"] = lid_shadow(K["eye_fwd"]); K["eye_crave"] = lid_shadow(K["eye_crave"])
    em = np.zeros(a.shape[:2], np.float32)
    x0, y0, x1, y1 = TIP; em[y0:y1, x0:x1] = 1
    K["ember_m"] = cv2.GaussianBlur(em, (0, 0), 4) * em
    K["e9"] = e9.astype(np.float32)
    K["plate"] = credit_plate(K["a"].copy())
    return K


# ---------------------------------------------------------------- per frame
SEAT = (468.0, 288.0)                                 # where the brain sits on its posts
JOINT = (287.5, 274.0)                                # crank: the handle hangs from this joint on its shaft
KNOB = (275.0, 314.0)


def crank_masks(a, bm):
    """The handle (arm + knob) is cut from the beam sprite; it turns about the shaft, which runs
    left-right in the picture, so the turn shows as the handle foreshortening and swinging over."""
    H, W = a.shape[:2]
    arm = np.zeros((H, W), np.uint8); arm[279:328, 263:293] = 255
    arm &= bm
    cv2.circle(arm, (int(JOINT[0]), int(JOINT[1])), 8, 0, -1)
    knob = np.zeros((H, W), np.uint8); cv2.circle(knob, (int(KNOB[0]), int(KNOB[1])), 12, 255, -1); knob &= bm
    arm &= ~knob
    return arm, knob


def beam(img, K, ang, crank=0.0, dx=0.0, dy=0.0, pulse=0.0):
    """Brain, beam and crank turn about the hub; ang > 0 lifts the brain. crank: the handle's turn (deg)."""
    M = cv2.getRotationMatrix2D(HUB, ang, 1.0); M[0, 2] += dx; M[1, 2] += dy
    H, W = img.shape[:2]
    ba = K["beam_a"]; arm_a = K["arm_a"]; knob_a = K["knob_a"]
    rest = np.clip(ba - arm_a - knob_a, 0, 1)
    base = img * (1 - ba[..., None]) + K["clean"] * ba[..., None]
    # the handle, in the beam's own frame: foreshortened by cos, the knob stays round
    c = np.cos(np.radians(crank))
    Jx, Jy = JOINT
    A = np.float32([[1, 0, 0], [0, c if abs(c) > 0.06 else 0.06 * np.sign(c or 1), Jy * (1 - (c if abs(c) > 0.06 else 0.06 * np.sign(c or 1)))]])
    arm_l = cv2.warpAffine(K["a"], A, (W, H)); arm_m = cv2.warpAffine(arm_a, A, (W, H))
    ky = Jy + (KNOB[1] - Jy) * c
    T = np.float32([[1, 0, 0], [0, 1, ky - KNOB[1]]])
    knob_l = cv2.warpAffine(K["a"], T, (W, H)); knob_m = cv2.warpAffine(knob_a, T, (W, H))
    lay = K["a"] * rest[..., None]; lm = rest.copy()
    if abs(pulse) > 1e-3:                                                     # the brain squeezes (pulse > 0) about its seat on the posts
        sc = 1 - 0.05 * pulse
        Sm = cv2.getRotationMatrix2D(SEAT, 0, sc)
        bm_ = K["brain_a"]
        b_l = cv2.warpAffine(K["a"] * bm_[..., None], Sm, (W, H), flags=cv2.INTER_CUBIC)
        b_m = cv2.warpAffine(bm_, Sm, (W, H))
        keep = np.clip(rest - bm_, 0, 1)
        lay = K["a"] * keep[..., None] + b_l; lm = np.clip(keep + b_m, 0, 1)
    lay = lay * (1 - arm_m[..., None]) + arm_l * arm_m[..., None]; lm = np.maximum(lm, arm_m)
    lay = lay * (1 - knob_m[..., None]) + knob_l * knob_m[..., None]; lm = np.maximum(lm, knob_m)
    spr = cv2.warpAffine(lay, M, (W, H), flags=cv2.INTER_CUBIC)
    al = cv2.warpAffine(lm, M, (W, H))
    sh = cv2.GaussianBlur(cv2.warpAffine(al, np.float32([[1, 0, 3], [0, 1, 7]]), (W, H)), (0, 0), 3.5)
    sh = np.clip(sh - al, 0, 1) * 0.30 * K["cavity"]                       # its shadow on the cavity wall moves with it
    base = base * (1 - sh[..., None])
    base = base * (1 - al[..., None]) + np.where(al[..., None] > 1e-3, spr / np.maximum(al[..., None], 1e-3), 0) * al[..., None]
    h = K["hub_a"][..., None]
    return base * (1 - h) + K["a"] * h


def rod_x(y): return 412.5 + 0.0096 * (y - 400)


def brass_band(profile, w, h, rim=True):
    """A brass band cut from the rod's own cross-section, widened to w: the same metal, the same light."""
    xs = np.linspace(0, len(profile) - 1, w)
    row = np.stack([np.interp(xs, np.arange(len(profile)), profile[:, k]) for k in range(3)], 1)
    band = np.repeat(row[None], h, 0).astype(np.float32)
    if rim:
        band[0] *= 1.25; band[1] *= 1.10; band[-1] *= 0.45; band[-2] *= 0.70
    return band


def rod_parts(img, K, stroke):
    """The rod slides through a bearing at the collar: two collars clamped to it and a glint ride up
    and down with the stroke; the bearing stays. stroke: px, + up."""
    prof = K["rod_prof"]
    img = img.copy()
    def put(band, cx, y0, shadow=0.45):
        h, w = band.shape[:2]; x0 = int(round(cx - w / 2)); y0 = int(round(y0))
        m = np.zeros(img.shape[:2], np.float32); m[y0:y0 + h, x0:x0 + w] = 1
        sm_ = cv2.GaussianBlur(np.roll(np.roll(m, 4, 0), 3, 1), (0, 0), 2.2)
        img[:] = img * (1 - shadow * np.clip(sm_ - m, 0, 1)[..., None])
        e = cv2.GaussianBlur(m, (0, 0), 0.6)[y0 - 2:y0 + h + 2, x0 - 2:x0 + w + 2, None]
        pad = np.zeros((h + 4, w + 4, 3), np.float32); pad[2:-2, 2:-2] = band
        pad = cv2.GaussianBlur(pad, (0, 0), 0.6) / np.maximum(e, 1e-3)
        reg = img[y0 - 2:y0 + h + 2, x0 - 2:x0 + w + 2]
        img[y0 - 2:y0 + h + 2, x0 - 2:x0 + w + 2] = reg * (1 - e) + pad * e
    # glint: a short highlight painted on the rod, carried with it
    for gy in (500.0, 880.0):
        y = gy - stroke; cx = rod_x(y)
        yy = np.arange(int(y) - 30, int(y) + 30)
        for yv in yy:
            k = np.exp(-((yv - y) / 13.0) ** 2) * 0.55
            xa = int(round(rod_x(yv))) - 2
            img[yv, xa:xa + 4] = img[yv, xa:xa + 4] * (1 - k) + np.array([170, 225, 245], np.float32) * k
    for cy in (585.0, 790.0):                                                 # clamped collars
        y = cy - stroke
        put(brass_band(prof, 21, 9), rod_x(y), y - 4)
        cv2.circle(img, (int(round(rod_x(y))) + 1, int(round(y))), 2, (40, 72, 100), -1, cv2.LINE_AA)
    put(brass_band(prof, 33, 40), rod_x(660), 640, shadow=0.55)               # the bearing at the collar
    fl = brass_band(prof, 52, 7)                                              # its flange, bolted to the breastbone
    put(fl * 0.85, rod_x(682), 680, shadow=0.5)
    for sx in (-20, 20):
        cv2.circle(img, (int(rod_x(683)) + sx, 683), 2, (28, 52, 76), -1, cv2.LINE_AA)
        cv2.circle(img, (int(rod_x(683)) + sx - 1, 682), 1, (120, 170, 210), -1, cv2.LINE_AA)
    return img


def chest(img, lift, depth=None):
    """Fork and caps rise by `lift` (px); the bellows below unfold between the caps and the fixed base rings.
    depth: lifts (px) sampled at fold depths 0..1 - the lower folds follow late on the way out and lead on
    the way in, so the opening travels down the folds as a wave."""
    if depth is None: depth = np.full(9, lift, np.float32)
    if max(abs(lift), float(np.abs(depth).max())) < 0.05: return img
    x0, x1, y0, y1 = 150, 712, 980, 1560
    reg = img[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ax = np.abs(xx - 418)                                                     # the arms are rigid: only the wood above them gives
    yarm = 1135 + 70 * np.clip(ax / 160, 0, 1)
    ytop = np.where(ax > 178, 1150.0, yarm - 100)
    ytop = cv2.GaussianBlur(ytop.astype(np.float32), (0, 0), 8)
    up = smooth((yy - ytop) / 88.0)
    down = (1 - np.clip((yy - 1285) / (1552 - 1285), 0, 1)) ** 1.8         # the top folds open most, the bases stay
    w = np.minimum(up, down)
    side = smooth((xx - 168) / 8) * smooth((704 - xx) / 8)
    w *= side
    td = np.clip((yy - 1285) / (1552 - 1285), 0, 1)
    Ly = np.interp(td[:, 0], np.linspace(0, 1, len(depth)), depth)[:, None].astype(np.float32)
    mapy = (yy + Ly * w).astype(np.float32)
    # each bellows also swells sideways, most at mid height (+6.5 % at full breath)
    t = np.clip((yy - 1270) / (1552 - 1270), 0, 1)
    k = 0.065 * (lift / LIFT) * np.sin(np.pi * t) * smooth((np.abs(xx - 418) - 20) / 30)
    c = np.where(xx < 418, 252.0, 587.0)
    mapx = (c + (xx - c) / (1 + k)).astype(np.float32)
    img = img.copy()
    img[y0:y1, x0:x1] = cv2.remap(img, mapx, mapy, cv2.INTER_CUBIC)
    return img


EMBER = (1022.0, 453.0)


def ember(img, K, e):
    """A pinprick of orange inside a narrow ash rim, always alive; it brightens with the draw (e 0..1).
    Drawn at 4x so the rim stays a rim."""
    S = 4; x0, y0, x1, y1 = 986, 417, 1060, 491
    cx, cy = (EMBER[0] - x0) * S, (EMBER[1] - y0) * S
    yy, xx = np.mgrid[0:(y1 - y0) * S, 0:(x1 - x0) * S].astype(np.float32)
    r = np.hypot((xx - cx) / 1.0, (yy - cy) / 1.12)
    rng = np.random.default_rng(3)
    speck = cv2.GaussianBlur(rng.uniform(0, 1, r.shape).astype(np.float32), (0, 0), 2.2)
    speck = (speck - speck.min()) / (speck.max() - speck.min())
    lvl = 0.35 + 0.65 * e
    reg = img[y0:y1, x0:x1].copy()
    big = cv2.resize(reg, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    ash = np.clip((r - 7.9 * S) / (0.8 * S), 0, 1) * np.clip((10.2 * S - r) / (0.8 * S), 0, 1) * (0.35 + 0.65 * speck)
    ashc = np.array([96, 104, 110], np.float32) * (0.7 + 0.6 * speck[..., None])
    big = big * (1 - 0.7 * ash[..., None]) + ashc * 0.7 * ash[..., None]
    core = np.clip((8.0 * S - r) / (1.4 * S), 0, 1) * (0.55 + 0.45 * speck)
    hot = np.exp(-(r / (2.6 * S)) ** 2) * (0.2 + 0.8 * e)                    # the hot centre only with the draw; at rest it sinks to dark red
    corec = np.array([30, 92, 205], np.float32) * (1 - hot[..., None]) + np.array([120, 215, 255], np.float32) * hot[..., None]
    ca = (core * (0.55 + 0.45 * lvl))[..., None]
    big = big * (1 - ca) + corec * (0.45 + 0.55 * lvl) * ca
    glow = np.exp(-(r / (21 * S)) ** 2) * (lvl - 0.3) * 1.1
    big += glow[..., None] * np.array([10, 45, 150], np.float32)
    img = img.copy()
    img[y0:y1, x0:x1] = cv2.resize(big, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    return img


def smoke_gain(K, vf):
    """Video 4's smoke at frame vf (24 fps), as the gain over the video's own first frame (cached)."""
    key = round(float(vf), 3)
    cache = K.setdefault("sm_cache", {})
    if key in cache: return cache[key]
    i0 = int(np.floor(vf)); t = vf - i0
    def get(i):
        p = os.path.join(V4, "%03d.png" % max(1, min(240, i)))
        return cv2.resize(cv2.imread(p), (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    f = get(i0) * (1 - t) + get(i0 + 1) * t
    if "v4_0" not in K: K["v4_0"] = get(1)
    g = f - K["v4_0"]
    g = g - cv2.GaussianBlur(g, (0, 0), 30)                                   # the video's slow light drift is not smoke
    lum = g.mean(2); sat = f.max(2) - f.min(2)
    w = smooth((lum - 7) / 24) * smooth((70 - sat) / 40)
    if "smoke_allow" not in K:
        a = K["a"]; hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2HSV)
        wall = ((hsv[..., 2] < 80) & (hsv[..., 0] > 160) | (hsv[..., 0] < 8) & (hsv[..., 2] < 70)).astype(np.float32)
        wall = cv2.morphologyEx(wall, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        mouth = np.zeros_like(wall); cv2.rectangle(mouth, (700, 380), (1080, 520), 1, -1)
        allow = np.clip(cv2.GaussianBlur(np.maximum(wall, mouth), (0, 0), 6), 0, 1)
        allow[:, :690] = 0                                                  # nothing of the video left of the face
        L = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        cig = np.zeros_like(allow); cig[415:472, 700:1050] = (L[415:472, 700:1050] > 150)
        cig = cv2.dilate(cig, np.ones((9, 9), np.uint8)); cv2.line(cig, (705, 452), (1046, 460), 1.0, 52)
        allow *= 1 - cv2.GaussianBlur(cig, (0, 0), 2)                       # the cigarette is the picture's, not smoke
        K["smoke_allow"] = cv2.GaussianBlur(allow, (0, 0), 8)
    grey = g.mean(2, keepdims=True) * np.array([1.03, 1.0, 0.97], np.float32)   # smoke is grey; the video's tint stays out
    out = grey * (w * K["smoke_allow"])[..., None]
    if len(cache) > 8: cache.clear()
    cache[key] = out
    return out


def tip_smoke(img, K, vf, sg):
    """The cigarette's own thin wisp (video 4), only the column above the tip: it never merges with the breath."""
    if vf is None or sg <= 0: return img
    g = smoke_gain(K, vf)
    if "tip_m" not in K:
        m = np.zeros(img.shape[:2], np.float32); m[150:432, 965:1080] = 1                           # not up into the title band
        K["tip_m"] = cv2.GaussianBlur(m, (0, 0), 22)
    return img + g * (K["tip_m"] * sg * 2.0)[..., None]


LIPS = (712.0, 437.0)
EXH = {}


def burst(img, t, origin, ang_deg, n, v, emit, life, rad0, grow, op0, seed, clear_y=None, buoy=26):
    """Smoke from one emitter: a narrow jet that brakes, turns to cloud and wisps. Deterministic in t (s).
    Splats add, the density is turned to alpha softly, and the alpha is eaten by streaks that run with
    the flow, so the edges tear into strands instead of a soft blob."""
    if t <= 0 or t > emit + life: return img
    H, W = img.shape[:2]; h2, w2 = H // 2, W // 2
    r = np.random.default_rng(seed)
    tb = emit * (np.arange(n) / n) ** 1.7
    ang = np.radians(ang_deg + r.normal(0, 6, n))
    v0 = (v - 0.5 * v * tb / max(emit, 1e-3)) * r.uniform(0.75, 1.1, n)
    tau = r.uniform(0.22, 0.42, n)
    ph1, ph2 = r.uniform(0, 6.3, n), r.uniform(0, 6.3, n)
    acc = np.zeros((h2, w2), np.float32)
    for i in range(n):
        age = t - tb[i]
        if age <= 0 or age > life: continue
        d = v0[i] * tau[i] * (1 - np.exp(-age / tau[i]))
        x = origin[0] + d * np.cos(ang[i]) + 20 * age * np.sin(1.6 * age + ph1[i])
        y = origin[1] + d * np.sin(ang[i]) - buoy * age ** 1.6 + 11 * age * np.sin(2.1 * age + ph2[i])
        rad = rad0 + grow * age ** 0.85
        op = op0 * (1 - np.exp(-age / 0.04)) * np.exp(-age / (0.38 * life))
        cx, cy, sg_ = x / 2, y / 2, max(1.5, rad / 2 * 0.7)
        R = int(3 * sg_) + 1
        x0, x1, y0, y1 = int(cx) - R, int(cx) + R + 1, int(cy) - R, int(cy) + R + 1
        if x1 <= 0 or x0 >= w2 or y1 <= 0 or y0 >= h2: continue
        gx = np.exp(-((np.arange(x0, x1) - cx) / sg_) ** 2 / 2)[None, :]
        gy = np.exp(-((np.arange(y0, y1) - cy) / sg_) ** 2 / 2)[:, None]
        ax0, ay0 = max(x0, 0), max(y0, 0); ax1, ay1 = min(x1, w2), min(y1, h2)
        acc[ay0:ay1, ax0:ax1] += (op * gy * gx)[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
    acc = cv2.GaussianBlur(acc, (0, 0), 1.5)
    key = ("nz", seed, ang_deg)
    if key not in EXH:                                                        # streaks along the flow direction
        q = np.random.default_rng(seed + 1).uniform(0, 1, (h2 + 200, w2 + 600)).astype(np.float32)
        q = cv2.GaussianBlur(q, (0, 0), sigmaX=16, sigmaY=3)
        q2 = cv2.GaussianBlur(np.random.default_rng(seed + 2).uniform(0, 1, q.shape).astype(np.float32), (0, 0), 6)
        q = 0.65 * (q - q.min()) / (q.max() - q.min()) + 0.35 * (q2 - q2.min()) / (q2.max() - q2.min())
        M = cv2.getRotationMatrix2D(((w2 + 600) / 2, (h2 + 200) / 2), -ang_deg, 1.0)
        EXH[key] = cv2.warpAffine(q, M, (w2 + 600, h2 + 200), borderMode=cv2.BORDER_REFLECT)
    q = EXH[key]
    sh = int(t * 50)
    dx, dy = int(sh * np.cos(np.radians(ang_deg))), int(sh * np.sin(np.radians(ang_deg)))
    ox, oy = (300 - dx) % 600, (100 - dy) % 200
    nz = np.clip((q[oy:oy + h2, ox:ox + w2] - 0.5) * 2.6 + 0.5, 0, 1)
    a = 0.8 * (1 - np.exp(-2.3 * acc * (0.12 + 1.6 * nz ** 1.6)))
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    if clear_y is not None:
        yy = np.arange(H, dtype=np.float32)[:, None]
        a *= smooth((yy - clear_y + 12) / 46) ** 1.5                          # a soft roof under the title, not a shelf
    a = a[..., None]
    col = np.array([146, 154, 172], np.float32)                              # warm grey, burgundy under it
    return img * (1 - a) + col * a


def exhale(img, ue):
    return burst(img, ue, LIPS, -7, 420, 700, 0.75, 2.0, 3, 34, 0.11, 9, buoy=62)


def brain_puff(img, t, seed):
    """A short ball of smoke out of the brain cavity, up and back over the hair, never into the title."""
    return burst(img, t, VENT, -174, 170, 300, 0.10, 1.7, 8, 44, 0.30, seed, clear_y=168, buoy=18)


MOUTH = (762.0, 444.0)
VENT = (440.0, 205.0)                                                       # top of the head cutout, over the brain


TIPROOT = (1010.0, 438.0)


def head_smoke(img, K, k):
    """The gag: the drag goes the wrong way and leaks out of the brain cavity. The same video's
    single wisp off the cigarette tip, re-rooted in the cavity and leaning back over the dark hair;
    its tip fades out under the title, never into the letters. k: 0..1 life."""
    if k <= 0 or k >= 1: return img
    vf = 100 + 10 * k
    g = smoke_gain(K, vf).copy()
    box = np.zeros(g.shape[:2], np.float32); box[40:428, 900:1080] = 1
    box = cv2.GaussianBlur(box, (0, 0), 8)
    g *= box[..., None]
    M = cv2.getRotationMatrix2D(TIPROOT, 64.0, 0.95)                         # up -> up and back (left)
    M[0, 2] += VENT[0] - TIPROOT[0]; M[1, 2] += VENT[1] - TIPROOT[1]
    hs = cv2.warpAffine(g, M, (img.shape[1], img.shape[0]))
    H, W = hs.shape[:2]                                                      # the upper tip bends flatter, over the hair
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bend = 0.006 * np.clip(VENT[1] - yy, 0, None) ** 2
    hs = cv2.remap(hs, xx + bend, yy + 0.25 * np.clip(VENT[1] - yy, 0, None), cv2.INTER_LINEAR)
    env = smooth(k / 0.08) * (1 - smooth((k - 0.45) / 0.45))
    clear = smooth((yy - 166) / 22)[..., None]
    hs = np.maximum(hs, cv2.GaussianBlur(hs, (0, 0), 3.5) * 2.6)              # a phone has to see it: a fuller body, same shape
    return img + np.minimum(hs * 2.6, 150) * env * clear


PIVOTS = [(418.0, 1154.0), (268.0, 1225.0), (585.0, 1225.0)]          # fork hub and the two cap pins


def snap_flash(img, k):
    """The crank's handle catches the light as it snaps over: a short star on the joint."""
    if k < 0.02: return img
    x, y = 287, 272
    x0, y0 = x - 40, y - 40
    yy, xx = np.mgrid[y0:y0 + 80, x0:x0 + 80].astype(np.float32)
    dx, dy = xx - x, yy - y
    star = np.exp(-(dx / 2.2) ** 2 - (dy / 16) ** 2) + np.exp(-(dx / 16) ** 2 - (dy / 2.2) ** 2) + 1.4 * np.exp(-(dx ** 2 + dy ** 2) / 30)
    out = img.copy()
    out[y0:y0 + 80, x0:x0 + 80] += (star * k * 0.9)[..., None] * np.array([170, 225, 250], np.float32)
    return out


def pivot_glints(img, stroke, speed):
    """A point of light on each pin, carried with the fork; it flares while the linkage moves."""
    k = float(np.clip(abs(speed) / 4.0, 0, 1))
    if k < 0.02: return img
    out = img.copy()
    for (x, y) in PIVOTS:
        y = y - stroke
        x0, y0 = int(x) - 14, int(y) - 14
        yy, xx = np.mgrid[y0:y0 + 28, x0:x0 + 28].astype(np.float32)
        g = np.exp(-(((xx - x + 3) / 3.2) ** 2 + ((yy - y + 3) / 3.2) ** 2)) * 0.85 * k
        out[y0:y0 + 28, x0:x0 + 28] += g[..., None] * np.array([150, 215, 245], np.float32)
    return out


BROW = (664.0, 228.0)                                                      # inner end of the brow, over the nose


def brow(img, k):
    """Craving: the inner brow pulls down and in a few px, its crease deepens."""
    if k < 0.01: return img
    x0, y0, x1, y1 = 600, 180, 720, 280
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    f = np.exp(-(((xx - BROW[0]) / 30) ** 2 + ((yy - BROW[1]) / 20) ** 2))
    out = img.copy()
    out[y0:y1, x0:x1] = cv2.remap(img, (xx + 3.0 * k * f).astype(np.float32), (yy - 4.5 * k * f).astype(np.float32), cv2.INTER_CUBIC)
    out[y0:y1, x0:x1] *= (1 - 0.10 * k * f)[..., None]
    return out


CHEEK = (640.0, 372.0)


def cheek(img, k):
    """k > 0: the cheek is drawn in by the drag (3-4 px pinch and its shadow); k = 0 relaxed."""
    if abs(k) < 0.01: return img
    x0, y0, x1, y1 = 590, 322, 692, 424
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - CHEEK[0], yy - CHEEK[1]
    r = np.hypot(dx / 1.0, dy / 1.25)
    f = np.exp(-(r / 30) ** 2)
    pull = 6.0 * k * f
    rn = np.maximum(r, 1e-3)
    out = img.copy()
    out[y0:y1, x0:x1] = cv2.remap(img, (xx + dx / rn * pull).astype(np.float32), (yy + dy / rn * pull).astype(np.float32), cv2.INTER_CUBIC)
    out[y0:y1, x0:x1] *= (1 - 0.18 * k * f)[..., None]
    return out


def lid_shadow(img):
    """The upper lid's warm shadow carried across the white, fading toward the outer corner: no boxy edge."""
    H, W = img.shape[:2]
    up = EYE[:7]
    xs = np.arange(W, dtype=np.float32)
    ylid = np.interp(xs, up[:, 0], up[:, 1]).astype(np.float32)[None, :]
    yy = np.arange(H, dtype=np.float32)[:, None]
    e = np.zeros((H, W), np.uint8); cv2.fillPoly(e, [EYE], 255)
    ef = cv2.GaussianBlur((e > 0).astype(np.float32), (0, 0), 1.2)
    d = np.clip(yy - ylid, 0, None)
    sh = np.exp(-d / 4.5) * ef * (0.55 + 0.15 * np.clip((xs[None, :] - 620) / 30, 0, 1))
    tint = np.array([44, 62, 96], np.float32)                                  # warm lid shadow, BGR
    out = img * (1 - sh[..., None]) + tint * sh[..., None]
    corner = ef * np.clip((xs[None, :] - 640) / 22, 0, 1) * 0.22               # the white dims into the outer corner
    out = out * (1 - corner[..., None]) + cv2.GaussianBlur(out, (0, 0), 2.0) * 0.8 * corner[..., None]
    soft = cv2.GaussianBlur(out, (0, 0), 0.7)
    return out * (1 - ef[..., None] * 0.5) + soft * ef[..., None] * 0.5


def eye(img, K, g, lid=0.0, close=0.0, crave=0.0):
    """g = 1: the caught glance (the drawing's own eye); g = 0: looking ahead.
    lid: 0..1, the upper lid lifts 3 px one beat after the gaze - he sees, then knows he's seen."""
    m = (K["eye_m"] * (1 - g))[..., None]
    fwd = K["eye_fwd"] if crave < 0.01 else K["eye_fwd"] * (1 - crave) + K["eye_crave"] * crave
    out = img * (1 - m) + fwd * m
    if lid > 0.01 or close > 0.01:
        x0, y0, x1, y1 = 580, 238, 676, 292
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        fx = np.clip(1 - np.abs(xx - 626) / 42, 0, 1) ** 0.7
        fy = np.where(yy < 262, np.clip((yy - 240) / 22, 0, 1), np.clip((278 - yy) / 16, 0, 1))
        d = (4.0 * lid - 12.0 * close) * fx * fy                              # close: the lid drops half way, bliss
        out = out.copy()
        out[y0:y1, x0:x1] = cv2.remap(out, xx, (yy + d).astype(np.float32), cv2.INTER_CUBIC)
    return out


# ---------------------------------------------------------------- title, plate, finish
def title_layer():
    ink = Image.new("L", (1080, 1920), 0); d = ImageDraw.Draw(ink)
    f = ImageFont.truetype(FONT, 86)
    try: f.set_variation_by_name("Black")
    except Exception: pass
    text, tr = "LAST ONE.", 0.10
    w = sum(d.textlength(ch, font=f) * (1 + tr) for ch in text) - d.textlength(text[-1], font=f) * tr
    x = 540 - w / 2
    for ch in text:
        d.text((x, 122), ch, font=f, fill=255); x += d.textlength(ch, font=f) * (1 + tr)
    I = np.asarray(ink, np.float32) / 255
    r = np.random.default_rng(21)
    low = cv2.GaussianBlur(r.uniform(0, 1, (1920, 1080)).astype(np.float32), (0, 0), 9); low = (low - low.min()) / (low.max() - low.min())
    fine = cv2.GaussianBlur(r.uniform(0, 1, (1920, 1080)).astype(np.float32), (0, 0), 1.3); fine = (fine - fine.min()) / (fine.max() - fine.min())
    edge = cv2.GaussianBlur(I, (0, 0), 1.6)
    a = np.clip(cv2.GaussianBlur(I, (0, 0), 0.5) * 1.05 - 0.55 * np.clip(fine - 0.62, 0, 1) * (1.25 - edge), 0, 1)
    sh = lambda dx, dy, s_: cv2.GaussianBlur(np.roll(np.roll(I, dy, 0), dx, 1), (0, 0), s_)
    col = np.array([137, 186, 210], np.float32)[None, None, :] * (0.94 + 0.12 * low[..., None])
    under = [(sh(3, 3, 1.3) * 0.85, np.array([9, 18, 28], np.float32)), (sh(-1, -1, 0.6) * 0.55, np.array([184, 224, 240], np.float32))]
    ys, xs = np.where(I > 0.1); blk = np.zeros((1920, 1080), np.float32)
    blk[ys.min() - 20:ys.max() + 14, xs.min() - 26:xs.max() + 26] = 1
    dark = cv2.GaussianBlur(blk, (0, 0), 30)[..., None] * 0.40
    return a[..., None], col, under, dark, (xs.min(), ys.min(), xs.max(), ys.max())


def credit_plate(img, cx=418, cy=1013, text="PROMPTANATOMY.APP", size=14):
    """The maker's plate (docs/rules-loops.md), as on pain and nose: engraved brass across the crown rail of the chest
    cabinet, the rod passing behind it (the ledge at the bottom falls in the caption band)."""
    rng = np.random.default_rng(11)
    f = ImageFont.truetype(FONT, size); tr = 1.8
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    ws = [d0.textlength(ch, font=f) for ch in text]
    tw = sum(ws) + tr * (len(text) - 1)
    pw, ph = int(tw + 30), 24
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    under = cv2.GaussianBlur(img[y0:y0 + ph, x0:x0 + pw].mean(2), (0, 0), 14)
    light = 0.80 + 0.20 * under / (under.mean() + 1e-6)
    mott = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 4)
    mott = mott / (np.abs(mott).max() + 1e-6)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 0.8) * 0.05
    tone = (0.92 + 0.14 * mott + fine) * light * (1.06 - 0.16 * yy / ph)
    brass = np.stack([52 * tone, 88 * tone, 126 * tone], 2)
    green = np.clip(mott - 0.35, 0, 1)[..., None] * 0.55
    brass = brass * (1 - green) + np.array([58, 84, 70], np.float32) * green * light[..., None]
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 3, fill=255)
    al = np.asarray(m).astype(np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32) / 255
    brass *= (0.50 + 0.50 * np.clip(inner * 1.25, 0, 1))[..., None]
    brass[1, 3:-3] *= 1.35; brass[2:-2, 1] *= 1.2; brass[-2, 3:-3] *= 0.6; brass[2:-2, -2] *= 0.7
    t = Image.new("L", (pw, ph), 0); d = ImageDraw.Draw(t)
    x = (pw - tw) / 2
    for ch, w in zip(text, ws):
        d.text((x, ph / 2 - size * 0.72), ch, font=f, fill=255); x += w + tr
    ta = np.asarray(t).astype(np.float32) / 255
    lip = np.clip(np.roll(ta, (1, 1), (0, 1)) - ta, 0, 1)[..., None]
    shade = np.clip(np.roll(ta, (-1, -1), (0, 1)) - ta, 0, 1)[..., None]
    brass = brass * (1 + 0.68 * lip) * (1 - 0.30 * shade)
    brass = brass * (1 - 0.97 * ta[..., None]) + np.array([6, 11, 18], np.float32) * 0.97 * ta[..., None]
    for sx in (9, pw - 10):
        cv2.circle(brass, (sx, ph // 2), 3, (30, 54, 80), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx - 1, ph // 2 - 1), 1, (96, 150, 190), -1, cv2.LINE_AA)
        cv2.circle(brass, (sx, ph // 2), 4, (16, 28, 40), 1, cv2.LINE_AA)
    sh = np.zeros(img.shape[:2], np.float32); sh[y0 + 2:y0 + ph + 2, x0 + 1:x0 + pw + 1] = al
    img *= (1 - 0.6 * cv2.GaussianBlur(sh, (0, 0), 2.0))[..., None]
    reg = img[y0:y0 + ph, x0:x0 + pw]
    img[y0:y0 + ph, x0:x0 + pw] = reg * (1 - al[..., None]) + brass * al[..., None]
    return img


TL = None
GR = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (1920, 1080)).astype(np.float32) * 18, (0, 0), 0.7)


CAM_ANCHOR = (471.0, 240.0 + SHIFT)                     # the brain: the head holds still, the title gap holds


def finish(can, z=1.0):
    global TL
    if TL is None: TL = title_layer()
    TA, TC, TU, TD, _ = TL
    can = wall_fill(can, SHIFT)
    if abs(z - 1) > 1e-4:                                                      # every edge moves outward: nothing to paint
        ax, ay = CAM_ANCHOR
        M = np.float32([[z, 0, ax * (1 - z)], [0, z, ay * (1 - z)]])
        can = cv2.warpAffine(can, M, (can.shape[1], can.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(np.clip(can, 0, 255).astype(np.uint8))
    o = np.asarray(im.filter(ImageFilter.UnsharpMask(1.0, 60, 2)), np.float32)
    o = o * (1 - TD)
    for m, cc in TU: o = o * (1 - m[..., None]) + cc * m[..., None]
    o = o * (1 - TA) + TC * TA + GR[..., None] * 0.30
    return np.clip(o, 0, 255).astype(np.uint8)


def frame(c, K):
    s = state(c)
    img = K["plate"].copy()
    tau = np.linspace(0, 1, 9) * (0.20 if s["u"] < 2.85 or s["u"] > 5.6 else -0.12)   # in: lower folds late; out: lower folds first
    img = chest(img, LIFT * s["lift"], np.array([LIFT * state(c - 30 * t)["lift"] for t in tau], np.float32))
    img = rod_parts(img, K, LIFT * s["lift"])
    img = pivot_glints(img, LIFT * s["lift"], LIFT * (state(c + 0.5)["lift"] - state(c - 0.5)["lift"]))
    img = beam(img, K, s["beam"], s["crank"], 0.0, s["bdy"], s["pulse"])
    img = cheek(img, s["cheek"])
    img = brow(img, s["crave"])
    img = snap_flash(img, s["flash"])
    img = ember(img, K, s["ember"])
    img = eye(img, K, s["glance"], s["lid"], s["close"], s["crave"])
    img = tip_smoke(img, K, s["tvf"], s["tsg"])
    img = exhale(img, s["ue"])
    for t, sd in s["puffs"]:
        img = brain_puff(img, t, sd)
    z = 1 + 0.05 * float(np.clip((s["lift"] + 0.35) / 1.35, 0, 1))
    return finish(img, z)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "build"))
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--fps", type=int, default=30, choices=[30, 60])
    ap.add_argument("--part", default="0/1")
    a = ap.parse_args()
    K = load()
    os.makedirs(a.out, exist_ok=True)
    if a.stills is not None:
        for c in a.stills:
            cv2.imwrite(os.path.join(a.out, "still_%05.1f.png" % c), frame(c, K))
        raise SystemExit
    sub = a.fps // 30
    fd = os.path.join(a.out, "f" if sub == 1 else "f60"); os.makedirs(fd, exist_ok=True)
    k0, kn = (int(x) for x in a.part.split("/"))
    only = os.environ.get("ONLY")                                              # re-render a range: ONLY=105:225
    rng_ = range(*map(int, only.split(":"))) if only else range(N * sub)
    for i in [j for j in rng_ if j % kn == k0]:
        cv2.imwrite(os.path.join(fd, "%04d.png" % i), frame(i / sub, K))
