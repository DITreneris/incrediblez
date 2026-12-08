"""RAT RACE: one clock drives everything. frame(c) for any c in [0,225); returns BGR uint8, 1080x1920.
Order: the plate without the arm -> the devil's shake (a smooth local pull toward the handle) and faces -> slats ->
runner (inside the wheel) -> gear -> post and hub -> lever and arm -> maker's plate -> title.
Not yet here: the belt and the skull's gears."""
import cv2, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import build
import timeline as TL, wheel as Wh, gear as G, runner as R, look as L, arm as A
H, W = 1920, 1080
yy, xx = np.mgrid[:H, :W].astype(np.float32)
PANIC = cv2.imread(build('devil_panic.png')).astype(np.float32); SMILE = cv2.imread(build('smile.png')).astype(np.float32)
def zone(x0, y0, x1, y1, s):
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1; return cv2.GaussianBlur(m, (0, 0), s)[..., None]
HEAD = zone(585, 205, 735, 465, 8); FACE = zone(120, 1180, 720, 1720, 14)
# the shake: how much of the pull each pixel takes. Full on his chest and head, none at his feet (planted) or at the
# left hand on the rim; the wall takes none, so only the devil's own pixels move (he is darker than the wall behind).
_dev = (A.BASE.max(2) < 105).astype(np.float32); _dev[:, :560] = 0; _dev[:200] = 0; _dev[960:] = 0
_dev = cv2.GaussianBlur(cv2.dilate(_dev, np.ones((25, 25), np.uint8)), (0, 0), 12)
_fall = np.clip((900 - yy) / 330, 0, 1) * np.clip((xx - 610) / 110, 0, 1)
PULL = (_dev * _fall * _fall * (3 - 2 * _fall))
SHAKE = 13.0                                                  # px at full runaway
STEP_SLATS = 6                                                # slats per step: 26 steps a loop, each of the four poses in turn
def smile(c):
    c = c % TL.N
    return float(TL.ss((c - 186) / 14.0)) if c >= 186 else float(1 - TL.ss((c - TL.T_FAST) / (TL.T_TIRE - TL.T_FAST)))
def panic(c): c = c % TL.N; return c < 104                    # one frame in, on the hit; one frame out, as he gets the crank back
def pull(c):
    """the devil's body dragged after the handle: a vector, px"""
    r = TL.runaway(c); t = TL.crank(c); a = np.radians(-50.0 + 360.0 * (t - 0.06))       # the body lags the handle a little
    return SHAKE * r * np.float32([np.cos(a), np.sin(a) * 0.7])
def frame(c):
    c = c % TL.N; t = TL.crank(c); r = TL.runaway(c)
    o = A.BASE.copy()
    if panic(c): o = o * (1 - HEAD) + PANIC * HEAD
    s = smile(c)
    if s > 0: o = o * (1 - FACE * s) + SMILE * (FACE * s)
    d = pull(c)
    if abs(d[0]) + abs(d[1]) > 0.05:
        o = cv2.remap(o, xx - d[0] * PULL, yy - d[1] * PULL, cv2.INTER_LINEAR)
    o = G.clear(Wh.slats(o, TL.slats(c)))
    ph = (TL.slats(c) / STEP_SLATS) % 1.0
    o = R.put(o, int(ph * 4) % 4, dx=-16.0 * r, dy=-6.0 * r)                              # running flat out he gains a little on the wheel
    o = G.gear(o, t); o = A.post(o)
    Sx, Sy = int(A.S0[0]), int(A.S0[1]); o = A.arm(o, t, S=A.S0 + d * PULL[Sy, Sx])
    o = L.maker(o); o = L.title(o)
    return o.clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for c in sys.argv[2:]: cv2.imwrite(os.path.join(out, 'f%03d.png' % int(c)), frame(float(c)))
