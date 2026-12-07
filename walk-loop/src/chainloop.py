# AUTOPILOT chain: one closed loop round three wheels, so the two runs never lie on each other.
# Crank hub H (top) -> idler I on the marble block (right) -> treadmill sprocket S (bottom) -> back up to H.
# The loop is the outer hull of the three pitch circles; the chain texture flows along it. The idler is the
# treadmill's own sprocket, cut out once and reused smaller, on an iron post bolted to the block.
import numpy as np, cv2
H_, RH = np.array([470., 876.]), 24.0
S_, RS = np.array([760., 1484.]), 47.0
I_, RI = np.array([951., 1300.]), 33.0
def _tangent(c1, r1, c2, r2):
    d = c2 - c1; L = np.hypot(*d); u = d / L; p = np.array([u[1], -u[0]])          # outward for a clockwise loop
    k = (r1 - r2) / L; n = k * u + np.sqrt(1 - k * k) * p
    return c1 + r1 * n, c2 + r2 * n
def _arc(c, r, a, b):
    a0 = np.arctan2(a[1] - c[1], a[0] - c[0]); a1 = np.arctan2(b[1] - c[1], b[0] - c[0])
    while a1 < a0: a1 += 2 * np.pi
    t = np.linspace(a0, a1, max(2, int(r * (a1 - a0)) + 1))
    return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)
def _loop():
    hi, ih = _tangent(H_, RH, I_, RI); is_, si = _tangent(I_, RI, S_, RS); sh, hs = _tangent(S_, RS, H_, RH)
    seg = lambda a, b: np.linspace(a, b, max(2, int(np.hypot(*(b - a))) + 1))
    P = np.vstack([seg(hi, ih), _arc(I_, RI, ih, is_), seg(is_, si), _arc(S_, RS, si, sh), seg(sh, hs), _arc(H_, RH, hs, hi)])
    global RUN0, RUN1
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    RUN0, RUN1 = 0.0, float(np.hypot(*(ih - hi)))
    L = s[-1]; t = np.arange(0, L, 1.0)
    X = np.interp(t, s, P[:, 0]); Y = np.interp(t, s, P[:, 1])
    gx = np.gradient(X); gy = np.gradient(Y); g = np.hypot(gx, gy)
    return X.astype(np.float32), Y.astype(np.float32), (-gy / g).astype(np.float32), (gx / g).astype(np.float32), L
X, Y, NX, NY, LOOP = _loop()
HIDE = np.clip((np.hypot(X - H_[0], Y - H_[1]) - 26) / 8, 0, 1).astype(np.float32)   # it runs into the hub
# ---- the idler: the treadmill sprocket's iron, cut from the plate, at 0.7 scale, on a post on the block
def make_idler(B):
    yy, xx = np.mgrid[:B.shape[0], :B.shape[1]].astype(np.float32)
    r = np.hypot(xx - S_[0], yy - S_[1]); hsv = cv2.cvtColor(np.clip(B, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    iron = (hsv[..., 1] < 140) | (hsv[..., 2] < 70)
    a = ((r < 27) | ((r < 52) & iron)).astype(np.float32); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), 0.7) * (r < 54)
    y0, x0 = int(S_[1]) - 56, int(S_[0]) - 56
    return B[y0:y0 + 112, x0:x0 + 112].copy(), a[y0:y0 + 112, x0:x0 + 112].copy()
SCALE = RI / RS * 1.08
from paths import data
_b = np.load(data('idler_bracket.npz')); BRGB = _b['rgb'].astype(np.float32); BA = (_b['a'].astype(np.float32) / 255)[..., None]; BX, BY = [int(v) for v in _b['org']]
def draw_idler(o, B, spr, alp, ang):
    W_, H2 = o.shape[1], o.shape[0]
    # the post: Gemini's painted iron bracket (data/walk01_idler_bracket.jpg), cut out below its T-bar; the idler's hub sits on its top
    o[BY:BY + BA.shape[0], BX:BX + BA.shape[1]] = o[BY:BY + BA.shape[0], BX:BX + BA.shape[1]] * (1 - BA) + BRGB * BA
    M = cv2.getRotationMatrix2D((56, 56), float(np.degrees(ang)), SCALE); M[0, 2] += I_[0] - 56; M[1, 2] += I_[1] - 56
    s = cv2.warpAffine(spr, M, (W_, H2), flags=cv2.INTER_LINEAR); a = cv2.warpAffine(alp, M, (W_, H2))[..., None]
    return o * (1 - a) + s * a

def whip(kicks):
    """the path with the long right run displaced sideways: kicks = list of frames since each puff"""
    t = np.arange(len(X), dtype=np.float32) * (LOOP / len(X)); on = (t >= RUN0) & (t <= RUN1)
    u = np.clip((t - RUN0) / (RUN1 - RUN0), 0, 1); a = 0.0
    for k in kicks:
        if 0 <= k < 18: a += 5.0 * np.exp(-k / 4.5) * np.sin(2 * np.pi * k / 4.0)
    d = (a * np.sin(np.pi * u) * on).astype(np.float32)
    return X + NX * d, Y + NY * d
