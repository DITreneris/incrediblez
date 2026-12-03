import sys, numpy as np
from PIL import Image
P=open(sys.argv[1]).read().split()
F=[np.asarray(Image.open(p).convert("RGB"),np.float32) for p in P]
print("size",F[0].shape)
sm=[np.asarray(Image.open(p).convert("RGB").resize((266,266),Image.LANCZOS),np.float32) for p in P]
st=[float(np.abs(sm[i+1]-sm[i]).mean()) for i in range(15)]; j=float(np.abs(sm[15]-sm[0]).mean())
print("steps:"," ".join("%.1f"%s for s in st)); print("median %.2f  join 16->01 %.2f"%(np.median(st),j))
R={"frame L":(0,300,90,1600),"frame top":(150,0,930,60),"base":(100,1700,980,1900),"back wall":(130,620,300,980),
   "ear":(260,80,700,560),"brain":(230,770,820,1080),"bell":(300,1300,760,1620),"rope":(760,480,1010,1380)}
for k,(x0,y0,x1,y1) in R.items():
    s=[float(np.abs(F[i+1][y0:y1,x0:x1]-F[i][y0:y1,x0:x1]).mean()) for i in range(15)]
    print("%-10s median step %.2f"%(k,np.median(s)))
print("luma:"," ".join("%.1f"%f.mean() for f in F))
# bell: centroid x of dark bell mouth region & clapper; measure bell's horizontal mass centre in band y 1350-1620
for i,f in enumerate(F):
    g=f[1330:1640,250:820].mean(axis=2); m=(np.abs(f[1330:1640,250:820]-np.median(np.stack(F),0)[1330:1640,250:820]).max(axis=2))
    # bell pixels: greenish bronze, darker than bg? use rough: not the dark background
    bell=(g>55)&(f[1330:1640,250:820,1]>f[1330:1640,250:820,2]-5)
    ys,xs=np.where(bell)
    # beam tilt: rope knot y on right end of seesaw near x 740-800
    print("ear_%02d bell cx %.0f  bottom-left/right extent x %d-%d"%(i+1,xs.mean()+250,xs.min()+250,xs.max()+250))
