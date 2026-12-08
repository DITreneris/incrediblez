"""The stand's gear, turned on the clock.
A colour key could not cut it out (its left half is brass in shadow over the dark wheel: the key left flakes), and a
gear's light must stay put while its shape turns. So the gear is DRAWN: 51 teeth, a ring, 6 spokes, measured on the
still; its colour is the still's own brass, low-passed, so the light stays where the candle puts it; a bevel comes
from the shape. Behind it: inside the wheel, the wheel's own rim and slats turned in from a clean part of the wheel
(the rim is a circle about the wheel's centre); outside it, the wall filled in. The hub, the post and the fist are
in front and are put back by the caller."""
import cv2, numpy as np
from paths import build
H, W = 1920, 1080
C = (644.0, 697.0); R_TIP, R_ROOT, R_IN, R_HUB = 87.0, 80.5, 66.0, 30.0
TEETH, SPOKES, SPOKE_W, SPOKE0 = 51, 6, 6.0, 35.0
WHEEL_C = (423.0, 684.0)
_P = cv2.imread(build('plate.png')).astype(np.float32)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
S = 4                                                         # supersampling of the drawn shape
def shape(turn):
    """alpha of the gear turned by `turn` turns (+ = clockwise on screen), 1080x1920"""
    x0, y0, n = int(C[0] - 100), int(C[1] - 100), 200
    v, u = np.mgrid[0:n * S, 0:n * S].astype(np.float32); u = u / S + x0 - C[0] + 0.5 / S; v = v / S + y0 - C[1] + 0.5 / S
    r = np.hypot(u, v); th = np.degrees(np.arctan2(v, u)) - 360.0 * turn
    tooth = (np.abs(((th * TEETH / 360.0) % 1.0) - 0.5) < 0.27)
    m = ((r <= R_ROOT) & (r >= R_IN)) | ((r <= R_TIP) & (r > R_ROOT) & tooth)
    for k in range(SPOKES):
        a = np.radians(SPOKE0 + 360.0 * turn + 60.0 * k)
        along = u * np.cos(a) + v * np.sin(a); across = -u * np.sin(a) + v * np.cos(a)
        m |= (np.abs(across) < SPOKE_W * (1.0 + 0.25 * (1 - along / R_IN))) & (along > R_HUB - 4) & (along < R_IN + 1)
    m = cv2.resize(m.astype(np.float32), (n, n), interpolation=cv2.INTER_AREA)
    out = np.zeros((H, W), np.float32); out[y0:y0 + n, x0:x0 + n] = m; return out
def _phase():
    """the still's own tooth phase: the turn (within one tooth) whose shape best matches the still's brass edges"""
    g = cv2.cvtColor(_P.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    sel = (np.hypot(xx - C[0], yy - C[1]) > R_ROOT - 3) & (np.hypot(xx - C[0], yy - C[1]) < R_TIP + 3) & (xx < C[0] - 20)   # the free left half
    best = max(((float(np.corrcoef(shape(t)[sel], g[sel])[0, 1]), t) for t in np.linspace(0, 1 / TEETH, 13)[:-1]))
    return best[1]
T0 = _phase()
def _back():
    A0 = shape(T0); disc = (np.hypot(xx - C[0], yy - C[1]) < R_TIP + 4)
    hole = cv2.dilate(((A0 > 0.02) | disc * ((_P[..., 2] - _P[..., 0] > 45) & (_P[..., 2] > 105))).astype(np.uint8), np.ones((7, 7), np.uint8)) * disc.astype(np.uint8)
    wall = cv2.inpaint(_P.astype(np.uint8), hole, 9, cv2.INPAINT_TELEA).astype(np.float32)
    turned = cv2.warpAffine(_P, cv2.getRotationMatrix2D(WHEEL_C, 52.0, 1.0), (W, H), flags=cv2.INTER_CUBIC)     # the wheel at 28..76 degrees brought to the gear
    inside = cv2.GaussianBlur((np.hypot(xx - WHEEL_C[0], yy - WHEEL_C[1]) < 238).astype(np.float32), (0, 0), 1.5)[..., None]
    fill = turned * inside + wall * (1 - inside)
    m = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.5)[..., None]
    return _P * (1 - m) + fill * m
def _paint():
    """the still's brass with the shape taken out: only the light is left"""
    A0 = shape(T0); k = (A0 > 0.6).astype(np.float32)
    num = cv2.GaussianBlur(_P * k[..., None], (0, 0), 9); den = cv2.GaussianBlur(k, (0, 0), 9)[..., None]
    return num / np.maximum(den, 1e-3)
BACK, PAINT = _back(), _paint()
def clear(o):
    """o with the still's gear taken out (do this first: the runner is behind the gear)"""
    disc = (np.hypot(xx - C[0], yy - C[1]) < R_TIP + 10)[..., None]
    return np.where(disc, BACK, o)
def gear(o, turn):
    """o (already cleared, with whatever is behind the gear drawn) with the gear turned by `turn` turns"""
    a = shape(T0 + turn)
    hi = np.clip(a - np.roll(np.roll(a, 2, 0), 2, 1), 0, 1); lo = np.clip(a - np.roll(np.roll(a, -2, 0), -2, 1), 0, 1)   # light from upper left
    c = PAINT * (1 + 0.38 * hi - 0.34 * lo)[..., None]
    sh = cv2.GaussianBlur(np.roll(np.roll(a, 4, 0), 3, 1), (0, 0), 2.5)[..., None] * 0.30
    o = o * (1 - sh)
    a = cv2.GaussianBlur(a, (0, 0), 0.6)[..., None]
    return o * (1 - a) + c * a
if __name__ == '__main__':
    print('tooth phase %.4f turn' % T0)
    cv2.imwrite(build('gear_strip.png'), cv2.resize(np.hstack([_P[590:805, 535:755]] + [gear(clear(_P), t)[590:805, 535:755] for t in (0, 1/24, 2/24)]).clip(0, 255).astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
    print('join after 1/3 turn: %.3f' % float(np.abs(gear(clear(_P), 1/3) - gear(clear(_P), 0)).mean()))
