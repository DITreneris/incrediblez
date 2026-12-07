# AUTOPILOT propeller: Gemini edit of walk_01 (data/walk01_propeller.jpg, registered). The axle points along the
# picture, so the blades turn edge-on: a blade's height scales with cos(angle) about the axle (y 813) and it flips
# to the other side; at speed the frame's sweep is averaged into a blurred disc. The hub stays as drawn.
import numpy as np, cv2
from paths import data
_d = np.load(data('propeller.npz')); IMG = _d['img'][..., ::-1].astype(np.float32)   # stored BGR, frames are RGB
BL = cv2.GaussianBlur(_d['blades'].astype(np.float32), (0, 0), 0.8); HUB = cv2.GaussianBlur(_d['hub'].astype(np.float32), (0, 0), 0.8)
AY = 813.0; Y0, Y1, X0, X1 = 640, 1000, 200, 300
bl = BL[Y0:Y1, X0:X1]; im = IMG[Y0:Y1, X0:X1]
yy = np.arange(Y0, Y1, dtype=np.float32)[:, None].repeat(X1 - X0, 1); xx = np.arange(X0, X1, dtype=np.float32)[None, :].repeat(Y1 - Y0, 0)
def _blade(theta):
    k = np.cos(theta)
    if abs(k) < 0.04: return np.zeros_like(bl), np.zeros_like(im)
    sy = (AY + (yy - AY) / k - Y0).astype(np.float32); lx = (xx - X0).astype(np.float32)   # crop coordinates                                 # where each output row comes from in the drawing
    a = cv2.remap(bl, lx, sy, cv2.INTER_LINEAR, borderValue=0); c = cv2.remap(im, lx, sy, cv2.INTER_LINEAR)
    shade = 0.78 + 0.22 * abs(k) - 0.12 * (np.sin(theta) < 0)    # the turned face catches less light
    return a, c * shade
def draw(o, th0, th1):
    """o: frame (RGB float); th0..th1: the propeller's angle over this frame (sweep for the blur)"""
    n = int(np.clip(abs(th1 - th0) / 0.12, 1, 24)); A = 0; C = 0
    for t in np.linspace(th0, th1, n):
        a, c = _blade(t); A = A + a; C = C + c * a[..., None]
    A = A / n; C = C / n
    if n > 1:                                                 # the eye sees a spinning blade as a translucent disc
        g = min(3.2, 1 + n / 6.0); col = C / (A[..., None] + 1e-6)
        A = np.clip(A * g, 0, 0.75)
        fl = 1 + 0.45 * np.exp(-((th1 % np.pi) / 0.35) ** 2)    # a blade flashes as it passes upright, each half-turn
        C = np.clip(col * fl, 0, 255) * A[..., None]
    r = o[Y0:Y1, X0:X1]; o[Y0:Y1, X0:X1] = r * (1 - A[..., None]) + C
    h = HUB[..., None]; return o * (1 - h) + IMG * h

# ---- the puff: Gemini's painted cloud (data/walk01_propeller_puff.jpg), cut out by its difference from the
# propeller frame. It leaves the hem small, swells and drifts back through the blades, curls up and thins out.
_p = np.load(data('puff.npz')); PRGB = _p['rgb'].astype(np.float32); PA = _p['a'].astype(np.float32) / 255; PX, PY = [int(v) for v in _p['org']]
OUT = np.float32([26, 30])                                    # it leaves below the drum's frame, in the open
PH, PW = PA.shape; TIP = np.float32([PW - 4, PH * 0.47])     # the jet's tip, at the hem
WARM = np.float32([1.18, 1.04, 0.86]); PRGB = np.clip(PRGB * WARM + 18, 0, 255)   # warmer and lighter than the wall
def puff(o, age, life, size=1.6):
    """age in frames since the puff left the hem"""
    u = age / life
    if not 0 <= u < 1: return o
    s = (0.22 + 0.98 * u ** 0.4) * size; lag = 40 * u ** 1.3 * size           # bursts from under the hem, then drifts on past the blades
    M = np.float32([[s, 0, PX + OUT[0] + TIP[0] - s * TIP[0] - lag], [0, s * (1 + 0.25 * u), PY + OUT[1] + TIP[1] - s * (1 + 0.25 * u) * TIP[1] - 22 * u * u]])
    env = min(u / 0.08, 1.0) * (1 - u) ** 1.7 * 1.5           # a short, decisive burst; then it thins fast
    a = np.clip(cv2.warpAffine(PA, M, (o.shape[1], o.shape[0])) * env, 0, 0.9)[..., None]
    return o * (1 - a) + cv2.warpAffine(PRGB, M, (o.shape[1], o.shape[0])) * a
_hy, _hx = np.mgrid[860:960, 300:420].astype(np.float32)
_hw = np.exp(-(((_hx - 350) / 30) ** 2 + ((_hy - 938) / 20) ** 2))
def hem(o, k):
    """the tunic's back hem flicks as a puff leaves; k = frames since"""
    if not 0 <= k < 5: return o
    d = 8.0 * np.sin(np.pi * k / 5.0) * _hw
    o[860:960, 300:420] = cv2.remap(o, (_hx + 0.6 * d).astype(np.float32), (_hy + d).astype(np.float32), cv2.INTER_LINEAR); return o
