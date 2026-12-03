import sys, numpy as np
from PIL import Image
P=sys.argv[1:]
ims=[np.asarray(Image.open(p).convert("RGB"),np.float32) for p in P]
def reg(f,x0,y0,x1,y1): return f[y0:y1,x0:x1]
ROB=(220,1350,880,1800); FACE=(430,120,760,420); CHAIR=(80,400,260,1700)
for name,R in [("robe/lap",ROB),("head/face",FACE),("chair left",CHAIR)]:
    st=[float(np.abs(reg(ims[i+1],*R)-reg(ims[i],*R)).mean()) for i in range(len(ims)-1)]
    print("%-11s consecutive mean|diff|  median %5.2f  max %5.2f   (0 = identical pixels)" % (name,np.median(st),max(st)))
# global brightness drift
print("\nframe mean luma:", " ".join("%.1f"%im.mean() for im in ims))
