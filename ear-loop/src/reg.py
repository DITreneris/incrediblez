import sys, numpy as np, cv2
from PIL import Image
P=open(sys.argv[1]).read().split()
G=[cv2.cvtColor(np.asarray(Image.open(p).convert("RGB")),cv2.COLOR_RGB2GRAY).astype(np.float32) for p in P]
ref=G[0]
def zone(g,x0,y0,x1,y1): return g[y0:y1,x0:x1]
print("frame  cabinet shift vs ear_01 (dx,dy)  scale-ish(L/R pillar x)  residual after shift")
for i,g in enumerate(G):
    (dx,dy),r=cv2.phaseCorrelate(zone(ref,0,0,1080,400),zone(g,0,0,1080,400))
    # pillar edges: strongest vertical gradient column left and right in y 900-1300
    col=np.abs(np.diff(g[900:1300].mean(axis=0)))
    lx=int(np.argmax(col[60:200]))+60; rx=int(np.argmax(col[880:1040]))+880
    M=np.float32([[1,0,-dx],[0,1,-dy]]); w=cv2.warpAffine(g,M,(1080,1920))
    res=float(np.abs(w[0:300,100:980]-ref[0:300,100:980]).mean())
    print("ear_%02d  (%5.1f,%5.1f)   pillars %4d %4d   top-arch residual %.1f"%(i+1,dx,dy,lx,rx,res))
