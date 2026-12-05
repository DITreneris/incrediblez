"""HOLD THE FORT cover: frame 0 without its film title, with HOLD THE FORT in one large centred line low on the dark
velvet of the lap, under the resting hand and inside both grid crops (TikTok 3:4 y 240-1680, Instagram 4:5 y 285-1635).
Nothing else changes: face, fort and spider are frame 0's. python3 src/cover.py [OUT.png]"""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else "hold_the_fort_cover.png"
import look as L
for k in ("TI","TS","THI","TD"): setattr(L,k,np.zeros((L.H,L.W),np.float32))   # frame 0, no film title
from frame import frame
f=np.clip(frame(0),0,255).astype(np.float32); H,W=f.shape[:2]
size=int(sys.argv[2]) if len(sys.argv)>2 else 90
I,C,S,HI,D,box=L.title_layer(("HOLD THE FORT",),x=0,y=0,size=size)
w=box[2]-box[0]; h=box[3]-box[1]; x=int((W-w)/2-box[0]); y=1622-h-box[1]          # bottom of the letters at y 1622
I,C,S,HI,D,box=L.title_layer(("HOLD THE FORT",),x=x,y=y,size=size)
o=f*(1-0.75*D[...,None])
o=o*(1-0.9*S[...,None])+np.array([20,10,6],np.float32)*0.9*S[...,None]
o=o*(1-0.5*HI[...,None])+np.array([250,234,192],np.float32)*0.5*HI[...,None]
a=cv2.GaussianBlur(I,(0,0),0.5)[...,None]; o=np.clip(o*(1-a)+C*a,0,255)
cv2.imwrite(OUT,cv2.cvtColor(o.astype(np.uint8),cv2.COLOR_RGB2BGR)); print(OUT,"title box",box)
