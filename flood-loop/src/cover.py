"""WATERWORKS cover: frame 0 without its film title, lowered 330 px so the dome and float lever sit inside the TikTok
3:4 (y 240-1680) and Instagram 4:5 (y 285-1635) grid crops, with WATERWORKS large and centred in the wall above the
dome (inside both crops), and the cavalier lifted out of the ruff (light and local contrast on him only).
The wall above is the plate's own top wall, mirror-tiled (no stretch, no seam) and blended into the picture.
python3 src/cover.py [OUT.png]"""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else "waterworks_cover.png"
import look as L
for k in ("TI","TS","THI","TD"): setattr(L,k,np.zeros((L.H,L.W),np.float32))   # frame 0 with the plate, no title
from frame import frame
f=np.clip(frame(0),0,255).astype(np.float32); H,W=f.shape[:2]
DY, WALL = 330, 118                        # the shift; rows above the dome that are only wall
strip=f[:WALL]; tiles=[]
while sum(t.shape[0] for t in tiles)<DY+WALL: tiles.append(strip if len(tiles)%2 else strip[::-1])
top=np.vstack(tiles)[-(DY+WALL):]           # ends with the strip itself, so it meets the picture's own top
cov=np.vstack([top[:DY],f[:H-DY]])
# soften the joins of the mirrored strips with a vertical blur only there
for y in range(0,DY,WALL):
    a,b=max(y-6,0),min(y+6,H); cov[a:b]=cv2.GaussianBlur(cov[a:b],(0,0),3)
# the cavalier: a little light and local contrast, nothing else
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
m=np.clip(1.2-np.sqrt(((xx-170)/150)**2+((yy-(1050+DY))/190)**2),0,1); m=cv2.GaussianBlur(m,(0,0),12)[...,None]
blur=cv2.GaussianBlur(cov,(0,0),6); lifted=np.clip((cov+0.6*(cov-blur))*1.12+6,0,255)
cov=cov*(1-m)+lifted*m
# the title: one word, centred above the dome
size=112
I,C,S,HI,D,box=L.title_layer(("WATERWORKS",),x=0,y=0,size=size)
w=box[2]-box[0]; x=int((W-w)/2-box[0]); y=338-box[1]
I,C,S,HI,D,box=L.title_layer(("WATERWORKS",),x=x,y=y-0,size=size)
o=cov*(1-0.6*D[...,None])
o=o*(1-0.9*S[...,None])+np.array([22,10,6],np.float32)*0.9*S[...,None]
o=o*(1-0.5*HI[...,None])+np.array([244,226,186],np.float32)*0.5*HI[...,None]
a=cv2.GaussianBlur(I,(0,0),0.5)[...,None]; o=np.clip(o*(1-a)+C*a,0,255)
cv2.imwrite(OUT,cv2.cvtColor(o.astype(np.uint8),cv2.COLOR_RGB2BGR)); print(OUT,"title",box,"dome top at y",130+DY)
