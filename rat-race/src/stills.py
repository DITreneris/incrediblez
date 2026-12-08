"""Stills for review, before any motion: the parts and frame 0."""
import cv2, numpy as np, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from paths import build
import wheel as Wh, gear as G, runner as R, look as L, arm as A
P = A.BASE                                                    # the plate with the arm, lever and handle taken out
PANIC = cv2.imread(build('devil_panic.png')).astype(np.float32); SMILE = cv2.imread(build('smile.png')).astype(np.float32)
yy, xx = np.mgrid[:1920, :1080].astype(np.float32)
def zone(x0, y0, x1, y1, s=10):
    m = np.zeros((1920, 1080), np.float32); m[y0:y1, x0:x1] = 1; return cv2.GaussianBlur(m, (0, 0), s)[..., None]
HEAD = zone(585, 205, 735, 465, 8); FACE = zone(120, 1180, 720, 1720, 14)
def frame0(pose=3, panic=True, smile=False, turn=0.4, gturn=0.02, lever=75.0):
    o = P.copy()
    if panic: o = o * (1 - HEAD) + PANIC * HEAD
    if smile: o = o * (1 - FACE) + SMILE * FACE
    o = G.clear(Wh.slats(o, turn)); o = R.put(o, pose)          # the runner is inside the wheel, behind the gear
    o = G.gear(o, gturn); o = A.post(o); o = A.arm(o, gturn, lever); o = L.maker(o); o = L.title(o)
    return o.clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    f0 = frame0(); cv2.imwrite(build('frame0.png'), f0)
    cv2.imwrite(build('frame0_phone.png'), cv2.resize(f0, (270, 480), interpolation=cv2.INTER_AREA))
    row = [frame0(pose=i, panic=False, turn=t, gturn=t / 3)[430:950, 170:680] for i, t in enumerate((0, .25, .5, .75))]
    cv2.imwrite(build('runner_poses.png'), np.hstack(row).clip(0, 255).astype(np.uint8))
    cv2.imwrite(build('end_smile.png'), frame0(pose=1, panic=False, smile=True, turn=0.0, gturn=0.0))
    for L_ in (75, 105):
        cv2.imwrite(build('arm_%d.png' % L_), np.hstack([frame0(panic=False, pose=1, gturn=k / 8, lever=L_)[420:900, 560:900] for k in range(8)]))
