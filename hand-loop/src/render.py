"""render frames: python3 render.py STEP [OUTDIR]  (STEP 3 = 10 fps review, 1 = all 225)"""
import os, sys, cv2, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL, rig
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 3
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(rig.B, 'f')
os.makedirs(OUT, exist_ok=True)
def one(f):
    cv2.imwrite(os.path.join(OUT, '%03d.png' % f), rig.frame(TL.pose(f))); return f
if __name__ == '__main__':
    fs = list(range(0, TL.N, STEP))
    with Pool(min(8, os.cpu_count())) as p: p.map(one, fs)
    print(len(fs), 'frames ->', OUT)
