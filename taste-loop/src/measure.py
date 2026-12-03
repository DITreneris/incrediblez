"""taste loop: measure the 16 generated frames before any plan.  python3 src/measure.py IN_DIR (taste_01..16.png)"""
import sys, numpy as np, cv2
D=sys.argv[1] if len(sys.argv)>1 else "in"
F=[cv2.imread(f"{D}/taste_{i:02d}.png") for i in range(1,17)]
g=[cv2.resize(f,(266,473),interpolation=cv2.INTER_AREA).astype(np.float32) for f in F]
print("steps", [round(float(abs(g[(i+1)%16]-g[i]).mean()),1) for i in range(16)])
print("frame k vs 17-k max diff", [int(abs(F[k-1].astype(int)-F[16-k].astype(int)).max()) for k in range(1,9)])
f0=np.mean([f.astype(np.float32) for f in F],0)
for n,(x0,y0,x1,y1) in {"arch":(0,0,1080,330),"base":(0,1400,1080,1920),"wall":(230,620,400,1000),"tongue":(350,1150,680,1370)}.items():
    print(n,[round(float(abs(F[i][y0:y1,x0:x1]-f0[y0:y1,x0:x1]).mean()),1) for i in range(16)])
