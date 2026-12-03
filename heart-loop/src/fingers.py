"""v05: the four fingers as jointed chains cut from the master (A), turned about their own joints.
The half-closed drawing (D) gives the direction and size of each joint's turn; the closed pose
continues it. One drawing all the way: no pose switch, so nothing pops."""
import cv2, numpy as np
H, W = 1920, 1080
# joints measured on A: base (palm socket), knuckle, second joint, tip
CH = {
 1: [(405, 800), (332, 727), (298, 668), (262, 620)],
 2: [(416, 800), (350, 717), (331, 644), (326, 580)],
 3: [(430, 802), (380, 725), (368, 656), (371, 594)],
 4: [(458, 802), (428, 735), (441, 679), (451, 630)],
}
# clockwise degrees each segment turns (relative to its parent) by the half-closed pose, measured A -> D
HALF = {1: (4.0, 11.0, 25.0), 2: (1.6, 8.5, 7.0), 3: (1.6, 17.0, 7.5), 4: (4.4, 14.6, 12.0)}
# closed: every fingertip lands on the heart, spread apart (the two left fingers reach across from their base joints)
FULL = {1: (31.0, 16.0, 24.0), 2: (25.0, 13.0, 16.0), 3: (15.0, 22.0, 15.0), 4: (9.0, 26.0, 22.0)}
RAD = {1: (27, 25, 23), 2: (27, 25, 23), 3: (28, 26, 24), 4: (28, 27, 25)}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
RY0, RY1, RX0, RX1 = 440, 880, 180, 700        # everything the fingers can reach
_T0 = np.array([[1, 0, RX0], [0, 1, RY0], [0, 0, 1]], float); _T1 = np.array([[1, 0, -RX0], [0, 1, -RY0], [0, 0, 1]], float)

def _dseg(a, b):
    a = np.array(a, np.float32); b = np.array(b, np.float32); d = b - a
    t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(xx - (a[0] + t * d[0]), yy - (a[1] + t * d[1])), t

def build(A):
    """sprites per (finger, segment) and the mask of everything cut."""
    b, g, r = A[..., 0], A[..., 1], A[..., 2]
    ivory = ((b > 95) & (g > 120) & (r > 140) & (r - b < 110)).astype(np.uint8)
    roi = np.zeros((H, W), np.uint8); roi[540:830, 235:500] = 1
    D = {}; best = np.full((H, W), 1e9, np.float32); owner = np.zeros((H, W), np.int32)
    for f, pts in CH.items():
        for s in range(3):
            d, t = _dseg(pts[s], pts[s + 1])
            if s == 0: d = np.where(t < 0.12, 1e9, d)            # the socket end stays with the palm
            if s == 2: d = np.where(t >= 1.0, d * 0.75, d); D[f] = t >= 1.0   # the fingertip reaches past the last joint
            dn = d / RAD[f][s]
            key = f * 10 + s; upd = dn < best
            best[upd] = dn[upd]; owner[upd] = key
    spr = {}; cut = np.zeros((H, W), np.uint8)
    sock = np.ones((H, W), np.uint8)
    for f in CH: sock[np.hypot(xx - CH[f][0][0], yy - CH[f][0][1]) < 22] = 0     # the palm's sockets stay
    for f in CH:
        for s in range(3):
            key = f * 10 + s
            m = ((owner == key) & (best < 1.0)).astype(np.uint8)
            jd = np.minimum(np.hypot(xx - CH[f][s][0], yy - CH[f][s][1]) + (1e9 if s == 0 else 0), np.hypot(xx - CH[f][s + 1][0], yy - CH[f][s + 1][1]) + (1e9 if s == 2 else 0))
            near = ((jd < 13) | ((best < 0.6) & ~(D[f] & (s == 2)))) & (owner == key)   # the core and the brass screws are finger whatever their colour
            m = ((m & ivory) | near.astype(np.uint8)) & roi & sock
            m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
            cut |= m
            a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)
            spr[key] = np.dstack([A, a * 255]).astype(np.float32)[RY0:RY1, RX0:RX1].copy()
    return spr, cut

def _ivory(X):
    return ((X[..., 0] > 95) & (X[..., 1] > 120) & (X[..., 2] > 140) & (X[..., 2] - X[..., 0] < 110)).astype(np.uint8)

def sockets(A):
    """the palm's finger sockets as drawn in the master: painted back over the turning bone ends."""
    m = np.zeros((H, W), np.float32)
    for f in CH: cv2.circle(m, CH[f][0], 17, 1.0, -1, cv2.LINE_AA)
    below = np.clip((yy - (795 - 0.25 * (xx - 400))) / 6.0, 0, 1)       # only the lower lip of each socket
    return A.copy(), (cv2.GaussianBlur(m, (0, 0), 1.5) * below)[..., None]

def clean(A, cut, others=()):
    """the picture without the fingers: wood from the clean boards below, heart by inpainting."""
    hole = cv2.dilate(cut, np.ones((25, 25), np.uint8)).astype(bool)
    for f in CH: hole[np.hypot(xx - CH[f][0][0], yy - CH[f][0][1]) < 24] = False   # not the sockets
    hole[:540] = False
    out = A.copy()
    edge = np.interp(np.arange(H), [540, 600, 650, 700, 750, 800], [330, 352, 380, 395, 430, 470])   # heart's left edge
    onheart = xx > edge[:, None]
    wood = hole & ~onheart
    SH = 300
    src = np.roll(A, -SH, axis=0)                                # boards 300 px lower, same columns: same grain
    # tone: match the fill to the wood that still shows around the hole (normalised blur of both, wood only)
    iv = cv2.dilate(_ivory(A), np.ones((21, 21), np.uint8)).astype(bool)
    ok = (~hole & ~onheart & ~iv & (yy > 480) & (yy < 900) & (xx > 232) & (xx < 520)).astype(np.float32)
    bl = lambda X: cv2.GaussianBlur(X, (0, 0), 28)
    den = bl(ok)[..., None] + 1e-3
    gain = np.clip((bl(A * ok[..., None]) / den + 1) / (bl(src * ok[..., None]) / den + 1), 0.5, 1.8)
    out[wood] = np.clip(src[wood] * gain[wood], 0, 255)
    hh = (hole & onheart).astype(np.uint8)
    for X in others:                                             # the heart under the fingers, from a drawing where they are elsewhere
        Xb = cv2.GaussianBlur(X, (0, 0), 2)
        free = (cv2.dilate(_ivory(X), np.ones((17, 17), np.uint8)) == 0) & (hh > 0) & (Xb[..., 2] - Xb[..., 1] > 45) & (Xb[..., 2] > 90)   # only where that drawing shows lit heart
        out[free] = X[free]; hh[free] = 0
    out = cv2.inpaint(np.clip(out, 0, 255).astype(np.uint8), hh, 7, cv2.INPAINT_TELEA).astype(np.float32)
    out = out + 0.6 * (hole & onheart)[..., None] * (out - cv2.GaussianBlur(out, (0, 0), 1.5))      # the patched heart, as crisp as the rest
    a = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.5)[..., None]
    return A * (1 - a) + np.clip(out, 0, 255) * a

def _rot(p, c, deg):
    t = np.deg2rad(deg); dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * np.cos(t) - dy * np.sin(t), c[1] + dx * np.sin(t) + dy * np.cos(t))

def _M(c, deg):
    return np.vstack([cv2.getRotationMatrix2D((float(c[0]), float(c[1])), -deg, 1.0), [0, 0, 1]])

def angles(k):
    """k: 0 open .. 1 half (as drawn in D) .. 2 closed."""
    out = {}
    for f in CH:
        h, fl = np.array(HALF[f]), np.array(FULL[f])
        out[f] = tuple(h * k if k <= 1 else h + (fl - h) * (k - 1))
    return out

def tips(lag):
    """where each fingertip is at these closures."""
    out = {}
    for f in CH:
        ang = angles(lag[f])[f]; cur = [np.array(p, float) for p in CH[f]]
        for s in range(3):
            cur = [np.array(_rot(p, cur[s], ang[s])) if i > s else p for i, p in enumerate(cur)]
        out[f] = cur[3]
    return out

def draw(img, spr, k, lag=None, brass=(52, 96, 140), socket=None):
    """paint the fingers at closure k (per finger closure in lag, if given). Works in place on a crop."""
    reg = img[RY0:RY1, RX0:RX1].copy(); hh, ww = reg.shape[:2]
    for f in (1, 2, 3, 4):
        kk = k if lag is None else lag[f]
        ang = angles(kk)[f]; cur = [np.array(p, float) for p in CH[f]]
        M = np.eye(3); Ms = []
        for s in range(3):
            R = _M(cur[s], ang[s]); M = R @ M
            cur = [np.array(_rot(p, cur[s], ang[s])) if i > s else p for i, p in enumerate(cur)]
            Ms.append((_T1 @ M @ _T0)[:2])
        lay = [cv2.warpAffine(spr[f * 10 + s], Ms[s], (ww, hh), flags=cv2.INTER_CUBIC, borderValue=0) for s in range(3)]
        al = np.zeros((hh, ww), np.float32)
        for w in lay: al = np.maximum(al, w[..., 3] / 255)
        sh = cv2.GaussianBlur(np.roll(al, (10, 7), (0, 1)), (0, 0), 7) * (1 - al)
        reg = reg * (1 - 0.38 * np.clip(kk, 0, 1.5) / 1.5 * sh)[..., None]
        for w in lay:
            a = np.clip(w[..., 3:] / 255, 0, 1); reg = reg * (1 - a) + w[..., :3] * a
        for s in (1, 2):                                         # a brass pin over each turning joint
            c = (int(round((cur[s][0] - RX0) * 4)), int(round((cur[s][1] - RY0) * 4)))
            cv2.circle(reg, c, 24, (30, 60, 92), -1, cv2.LINE_AA, 2); cv2.circle(reg, c, 17, brass, -1, cv2.LINE_AA, 2)
            cv2.circle(reg, (c[0] - 6, c[1] - 7), 5, (150, 205, 235), -1, cv2.LINE_AA, 2)
    if socket is not None:                                       # the palm's own sockets close over the bone ends
        a = socket[1][RY0:RY1, RX0:RX1]; reg = reg * (1 - a) + socket[0][RY0:RY1, RX0:RX1] * a
    out = img.copy(); out[RY0:RY1, RX0:RX1] = reg
    return out

if __name__ == '__main__':
    A = cv2.imread('build/A_1080.png').astype(np.float32)
    spr, cut = build(A); P = clean(A, cut, [cv2.imread('build/%s_1080.png' % n).astype(np.float32) for n in 'DB'])
    cv2.imwrite('build/v05/plate_nofingers.png', np.clip(P, 0, 255).astype(np.uint8))
    box = (slice(520, 860), slice(230, 620))
    row1 = [cv2.imread('build/%s_1080.png' % n)[box] for n in 'ADB']
    row2 = [np.clip(draw(P, spr, k), 0, 255).astype(np.uint8)[box] for k in (0, 1, 2)]
    for im, t in zip(row1 + row2, ['drawing: open', 'drawing: half', 'drawing: closed', 'rig: open', 'rig: half', 'rig: closed']):
        cv2.putText(im, t, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.imwrite('build/v05/fingers_rig.png', np.vstack([np.hstack(row1), np.hstack(row2)]))
    v = A.copy().astype(np.uint8)
    for f, pts in CH.items(): cv2.polylines(v, [np.array(pts, np.int32)], False, (0, 255, 0), 1); [cv2.circle(v, p, 3, (0, 0, 255), -1) for p in pts]
    v[cut > 0] = v[cut > 0] // 2 + np.array([80, 0, 80], np.uint8)
    cv2.imwrite('/tmp/skel.png', cv2.resize(v[540:840, 230:520], None, fx=3, fy=3))
