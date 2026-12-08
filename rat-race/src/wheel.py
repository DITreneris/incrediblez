"""The hamster wheel's slats, moved on the clock. The wheel is seen a little from the right, so its inner face shows as a
band of radial slats under the brass rim. Unwrapped about the rim's centre the slats are stripes with one period;
turning the wheel is a shift along the angle. A hand-painted band is not exactly periodic, so over the last fifth of
each slat the band moved by d fades into the band moved by d - one period (the two are then aligned, so nothing
doubles) and the wrap never pops. An even cross-fade doubled the slats at the half period: rejected."""
import cv2, numpy as np
from paths import build
H, W = 1920, 1080
C = (423.0, 684.0); RMAX = 300; NT = 2880                    # centre of the rim (fitted), polar size
GEAR_C = (640.0, 692.0); GEAR_R = 92.0
_P = cv2.imread(build('plate.png')).astype(np.float32)
_pol = cv2.warpPolar(_P, (RMAX, NT), C, RMAX, cv2.WARP_POLAR_LINEAR)
def _period():
    band = cv2.cvtColor(_pol[int(NT*0.30):int(NT*0.70), 190:222].astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32).mean(1)
    band -= cv2.GaussianBlur(band[:, None], (1, 0), 60, sigmaY=60)[:, 0] if False else np.convolve(band, np.ones(201)/201, 'same')
    ac = np.correlate(band, band, 'full')[len(band)-1:]
    lo = 40; return lo + int(np.argmax(ac[lo:200]))
PERIOD = _period()                                            # polar rows per slat
SLATS = NT / PERIOD
def _mask():
    """where the slats are: strong change along the angle, under the rim, away from the gear and the devil's hand"""
    g = cv2.cvtColor(_pol.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    hf = np.abs(g - cv2.blur(g, (1, PERIOD)))
    e = cv2.blur(hf, (9, PERIOD * 2)); m = (e > 5.0).astype(np.float32)
    m[:, :150] = 0; m[:, 232:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((PERIOD * 2, 7), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((PERIOD, 5), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 2.0)
    img = cv2.warpPolar(m, (W, H), C, RMAX, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    keep = (np.hypot(xx - GEAR_C[0], yy - GEAR_C[1]) > GEAR_R + 6) & ~((xx > 560) & (yy < 560))
    keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.5)
    return (img * keep)[..., None]
MASK = _mask()
def slats(o, turn):
    """o with the slats moved by `turn` slats (any real number; whole numbers give the plate back)"""
    u = turn % 1.0; d = u * PERIOD
    a = np.roll(_pol, -int(round(d)), 0); b = np.roll(_pol, -int(round(d - PERIOD)), 0)     # content moves to smaller angles: anticlockwise on screen
    w = np.clip((u - 0.8) / 0.2, 0, 1); w = w * w * (3 - 2 * w)
    pol = a * (1 - w) + b * w
    img = cv2.warpPolar(pol, (W, H), C, RMAX, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP)
    return o * (1 - MASK) + img * MASK
if __name__ == '__main__':
    print('period', PERIOD, 'rows; slats per turn %.1f' % SLATS)
    cv2.imwrite(build('wheel_mask.png'), (MASK[..., 0] * 255).astype(np.uint8)[400:1000, 150:700])
    cv2.imwrite(build('wheel_strip.png'), np.hstack([slats(_P, t)[430:950, 170:680] for t in (0, .25, .5, .75)]).astype(np.uint8))
