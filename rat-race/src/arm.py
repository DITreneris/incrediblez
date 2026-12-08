"""The devil's right arm on the crank.
Two Gemini edits of the plate (8 Dec): `noarm` (arm, lever and handle taken out: his ribs, the wall and a whole gear
with its hub behind) and `arm_down` (the fist low on the handle, the arm nearly straight). Both came back soft
(Laplacian variance 5.4 against the plate's 35), so they are used only inside their zones and sharpened there.

The master's arm is 175 px long and the shoulder is 268 px from the axle: it cannot follow a crank round. The
arm_down edit drew a 380 px arm, which can: shoulder to axle 268 + lever <= 380. So the rig is that arm, cut at the
elbow into upper arm and forearm (with fist and handle), posed by two-bone IK on the handle's circle; the lever is
drawn from the axle to the handle; the hub goes back on top."""
import cv2, numpy as np
from paths import build
import gear as G
H, W = 1920, 1080
yy, xx = np.mgrid[:H, :W].astype(np.float32)
_P = cv2.imread(build('plate.png')).astype(np.float32)
def _sharp(im, amt=1.3, s=1.6): return np.clip(im + amt * (im - cv2.GaussianBlur(im, (0, 0), s)), 0, 255)
_N = _sharp(cv2.imread(build('noarm.png')).astype(np.float32)); _D = _sharp(cv2.imread(build('arm_down.png')).astype(np.float32))
S0, E0, F0 = np.float32([800, 447]), np.float32([775, 640]), np.float32([722, 818])     # shoulder, elbow, the fist on the handle (read on arm_down)
L1, L2 = float(np.hypot(*(E0 - S0))), float(np.hypot(*(F0 - E0)))
C = np.float32(G.C)
def _base():
    """the plate with the arm, lever and handle gone: noarm inside the zone they covered"""
    d = cv2.GaussianBlur(np.abs(cv2.imread(build('noarm.png')).astype(np.float32) - _P).max(2), (0, 0), 2)
    z = (d > 24).astype(np.uint8); z[:430] = 0; z[735:] = 0; z[:, :600] = 0; z[:, 880:] = 0
    z = cv2.dilate(cv2.morphologyEx(z, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((17, 17), np.uint8))
    z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 4)[..., None]
    return _P * (1 - z) + _N * z
BASE = _base()
def _sprites():
    d = cv2.GaussianBlur(np.abs(cv2.imread(build('arm_down.png')).astype(np.float32) - cv2.imread(build('noarm.png')).astype(np.float32)).max(2), (0, 0), 1.5)
    m = (d > 20).astype(np.uint8); m[:430] = 0; m[930:] = 0; m[:, :590] = 0; m[:, 930:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); m[:] = 0; cv2.drawContours(m, cs, -1, 1, -1)      # no holes
    m = cv2.erode(m, np.ones((5, 5), np.uint8))                    # the mask's fringe carries wall: it showed as a pale wedge at the bent elbow
    lever = np.zeros((H, W), np.uint8); cv2.line(lever, (int(C[0]), int(C[1])), (700, 800), 1, 26)                               # the edit's own lever is not part of the arm
    m = m & ~((lever > 0) & (yy < 790) & (xx < 712)).astype(np.uint8)
    u = (E0 - S0) / L1; v = (F0 - E0) / L2; k = u + v; k /= np.hypot(*k)
    side = (xx - E0[0]) * k[0] + (yy - E0[1]) * k[1]
    cap = np.hypot(xx - E0[0], yy - E0[1]) < 15
    up = (m > 0) & ((side < 0) | cap); fo = (m > 0) & ((side >= 0) | cap)
    soft = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.9)
    return soft(up), soft(fo)
UP, FO = _sprites()
def _rot(c, deg, t):
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), -deg, 1.0); M[:, 2] += np.asarray(t, np.float32) - np.asarray(c, np.float32); return M.astype(np.float32)
_ang = lambda v: float(np.degrees(np.arctan2(v[1], v[0])))
def _warp(img, M): return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
def ik(T, S=S0):
    """elbow for the fist at T: it bends away from the wheel (to the right)"""
    d = np.float32(T) - S; L = float(np.hypot(*d)); L = min(max(L, abs(L1 - L2) + 1), L1 + L2 - 0.5)
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L); h = np.sqrt(max(L1 * L1 - a * a, 0.0)); u = d / max(float(np.hypot(*d)), 1e-6)
    n = np.float32([-u[1], u[0]]); E = S + u * a + n * h
    if E[0] < (S + u * a - n * h)[0]: E = S + u * a - n * h
    return E
def handle(turn, L):
    """the handle's pin for the crank at `turn` turns (clockwise on screen; 0 = pointing up-right as in the master)"""
    a = np.radians(-50.0 + 360.0 * turn); return C + L * np.float32([np.cos(a), np.sin(a)])
def lever(o, T):
    m = np.zeros((H, W), np.uint8); cv2.line(m, (int(round(C[0] * 8)), int(round(C[1] * 8))), (int(round(T[0] * 8)), int(round(T[1] * 8))), 255, 13, cv2.LINE_AA, 3)
    cv2.circle(m, (int(round(T[0] * 8)), int(round(T[1] * 8))), 9 * 8, 255, -1, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 0.7)
    d = np.float32(T) - C; n = np.float32([-d[1], d[0]]) / max(float(np.hypot(*d)), 1e-6)
    if n[0] + n[1] > 0: n = -n                                     # the lit edge faces up-left, to the candle
    across = ((xx - C[0]) * n[0] + (yy - C[1]) * n[1]) / 6.5
    col = G.PAINT[int(C[1]) - 60, int(C[0]) + 40] * (0.62 + 0.55 * np.clip(0.5 + 0.5 * across, 0, 1))[..., None]      # the gear's own brass, lit edge up-left
    sh = cv2.GaussianBlur(np.roll(np.roll(a, 4, 0), 3, 1), (0, 0), 2.5)[..., None] * 0.35
    o = o * (1 - sh); return o * (1 - a[..., None]) + col * a[..., None]
_HUB = cv2.GaussianBlur((np.hypot(xx - C[0], yy - C[1]) <= 15).astype(np.float32), (0, 0), 0.8)[..., None]
_POST = cv2.GaussianBlur(((np.hypot(xx - C[0], yy - C[1]) <= 34) | ((np.abs(xx - 643) <= 13) & (yy > C[1]))).astype(np.float32), (0, 0), 0.8)[..., None]
def post(o): return o * (1 - _POST) + BASE * _POST                # the hub and the stand, in front of the gear
LEVER = 105.0                                                     # picked 8 Dec over 75: the bigger sweep shows he is being dragged
_ELBOW = _D[int(E0[1]) - 4:int(E0[1]) + 5, int(E0[0]) - 4:int(E0[0]) + 5].reshape(-1, 3).mean(0)
def arm(o, turn, L=LEVER, S=S0):
    T = handle(turn, L); E = ik(T, S)
    o = lever(o, T); o = o * (1 - _HUB) + BASE * _HUB              # the axle's cap over the lever's root
    j = cv2.GaussianBlur((np.hypot(xx - E[0], yy - E[1]) <= 12.5).astype(np.float32), (0, 0), 1.0)[..., None]
    o = o * (1 - j) + _ELBOW * j                                   # the joint: skin under the two pieces, so a bent elbow opens on skin, not on the wall
    Mu = _rot(S0, _ang(E - S) - _ang(E0 - S0), S); Mf = _rot(E0, _ang(T - E) - _ang(F0 - E0), E)
    for M, m in ((Mu, UP), (Mf, FO)):
        a = _warp(m, M)[..., None]; o = o * (1 - a) + _warp(_D, M) * a
    return o
