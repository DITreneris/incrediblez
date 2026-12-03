import os, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
B = rig.B
POSES = {
 'rest':   dict(i=(0, 0, 0),       t=(0, 0),     clap=0),
 'mid':    dict(i=(4, 16, 18),  t=(0, 0),     clap=-10, a_taut=0.6, take=0, turn=-20),
 'pull':   dict(i=(8, 32, 36),  t=(0, 0),     clap=-33, a_taut=1.0, take=0, turn=-60),
 'snooze': dict(i=(8, 32, 36),  t=(32, -4),   clap=-31, a_taut=1.0, red_taut=1.0, lever=40, turn=-60),
}
out = {}
for n, p in POSES.items():
    out[n] = rig.frame(p); cv2.imwrite(os.path.join(B, 'still_%s.png' % n), out[n])
crop = lambda a: a[520:1420, 110:860]
strip = np.hstack([crop(out[n]) for n in POSES])
for i, n in enumerate(POSES):
    cv2.putText(strip, n, (i * 750 + 14, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
cv2.imwrite(os.path.join(B, 'poses_strip.png'), cv2.resize(strip, None, fx=0.55, fy=0.55, interpolation=cv2.INTER_AREA))
