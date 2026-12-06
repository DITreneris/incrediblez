"""Step 1 of the build: the locked plate, the move zone, the bell cut-out and its angle per key, and the two
Gemini pose edits registered onto their keys. Reads sources/inv_01..15.png and edits/*.jpg, writes build/."""
import cv2, numpy as np, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda p: os.path.join(R, p)
os.makedirs(P('build'), exist_ok=True)
F = [cv2.imread(P(f'sources/inv_{i:02d}.png')).astype(np.float32) for i in range(1, 16)]
H, W = F[0].shape[:2]
m = np.array([f.mean() for f in F])

# ---- locked plate: brightness-evened median of keys 01-15 ---------------------------------------------------------
plate = np.median(np.stack([f * (m.mean() / mi) for f, mi in zip(F, m)]), 0)
cv2.imwrite(P('build/plate_median.png'), np.clip(plate, 0, 255).astype(np.uint8))

# ---- move zone: where the keys move (guards, bell, lever, gate, rope, basket, germs), 31 % of the frame.
# Kept as an asset: it was made from the plate difference (>60 after a 3 px blur, opened 9x9, dilated 25x25,
# parts over 3000 px), and the exact first recipe was not kept; recomputing gives a zone 4 % different.
import shutil; shutil.copy(P('assets/move_zone.png'), P('build/move_zone.png'))

# ---- bell: hand-traced outline in key 01, turned on its ring; each key's tilt found by matching ---------------------
OX, OY = 650, 150
poly = np.array([(110,195),(130,150),(185,128),(192,104),(214,104),(220,128),(270,150),(298,190),(300,222),(268,222),
                 (277,262),(292,330),(322,375),(352,400),(354,428),(332,448),(282,458),(228,462),(226,474),(206,474),
                 (204,462),(150,458),(95,442),(64,417),(74,385),(114,345),(130,280),(138,222),(112,222)], np.int32) + (OX, OY)
ba = np.zeros((H, W), np.uint8); cv2.fillPoly(ba, [poly], 255, cv2.LINE_AA)
cv2.imwrite(P('build/bell_alpha.png'), ba)
PIV = (853.0, 255.0)
rot = lambda img, a: cv2.warpAffine(img, cv2.getRotationMatrix2D(PIV, a, 1.0), (W, H))
g1 = cv2.cvtColor(F[0].astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
ang = []
for f in F:
    g = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); best = None
    for a in np.arange(-25, 25.1, 0.5):
        mm = rot(ba, a) > 128; s = np.abs(rot(g1, a)[mm] - g[mm]).mean()
        if best is None or s < best[0]: best = (s, a)
    ang.append(best[1])
np.save(P('build/bell_angles.npy'), np.array(ang))
print('bell angles', ang)

# ---- Gemini pose edits, registered (affine ECC) onto the key they were made from -------------------------------------
def register(edit, key, out):
    k = cv2.imread(P(f'sources/inv_{key:02d}.png')); e = cv2.resize(cv2.imread(P(edit)), (W, H), interpolation=cv2.INTER_AREA)
    g1 = cv2.cvtColor(k, cv2.COLOR_BGR2GRAY).astype(np.float32); g2 = cv2.cvtColor(e, cv2.COLOR_BGR2GRAY).astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    _, M = cv2.findTransformECC(cv2.resize(g1, None, fx=.5, fy=.5), cv2.resize(g2, None, fx=.5, fy=.5), M, cv2.MOTION_AFFINE,
                                (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    M[:, 2] *= 2
    cv2.imwrite(P(out), cv2.warpAffine(e, M, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP))
register('edits/captain_shock.jpg', 10, 'build/capt_shock_B.png')
register('edits/netter_sigh.jpg', 12, 'build/net_sigh_A.png')
