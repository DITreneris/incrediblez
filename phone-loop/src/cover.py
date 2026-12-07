"""COLD CALL cover (7 Dec): frame 0 without its film title; the painting's own black bands (y 0-191, 1688-1920) filled
by continuing the dark wall above and the table below; the two small men (the salesman in the glass, top-hat at the
horn) lifted a little against a slightly darker painting; COLD CALL in one large line low on the table front, inside
both grid crops (TikTok 3:4 y 240-1680, Instagram 4:5 y 285-1635). python3 src/cover.py [OUT.png] [SIZE]"""
import os, sys, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else "cold_call_cover.png"; SIZE=int(sys.argv[2]) if len(sys.argv)>2 else 150
import look as L
L.TA=np.zeros_like(L.TA); L.TD=np.zeros_like(L.TD); L.TU=[]                     # frame 0, no film title
L.PBOX=(456,1648,624,1673)                                                     # the maker's plate centred under the title, on the table front
from frame import frame
f=np.clip(frame(0),0,255).astype(np.float32); H,W=f.shape[:2]
Y0,Y1=191,1688
# ---- the bands: the wall continued upward, the table continued downward (mirrored strokes, softened, falling to dark)
rng=np.random.default_rng(3)
def band(rows,ref_rows,fall_to):
    """a band filled with the colour the painting has at its edge (per column, softened), falling towards dark, with grain"""
    ref=cv2.GaussianBlur(f[ref_rows].mean(0,keepdims=True).repeat(8,0),(0,0),sigmaX=60,sigmaY=1)[0]   # one colour per column, wide blur
    n=rows.stop-rows.start; t=np.linspace(0,1,n)[:,None,None]
    g=cv2.GaussianBlur(rng.normal(0,1,(n,W)).astype(np.float32),(0,0),1.2)[...,None]*3.0
    return ref[None]*(1-(1-fall_to)*t)+g
wall=f[Y0+4:Y0+40].copy()                                                       # the wall at the top edge, but not the brain
# The painting itself stops at y 191 and 1688 (its brain is cut by that edge), so the cover makes the edge a frame:
# a thin gilt fillet on both edges, a deep warm dark outside it, nothing invented.
dark=np.array([24,15,11],np.float32)
g=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.0)[...,None]*2.0
yy_=np.arange(H)[:,None,None].astype(np.float32)
f[:Y0]=(dark*(0.75+0.25*(yy_[:Y0]/Y0))+g[:Y0])
f[Y1:]=(dark*(1.0-0.25*((yy_[Y1:]-Y1)/(H-Y1)))+g[Y1:])
gold=np.array([196,160,96],np.float32); hi=np.array([246,222,160],np.float32)
for y in (Y0,Y1):
    f[y-3:y+3]=gold; f[y-1 if y==Y0 else y+1]=hi
    f[y+3 if y==Y0 else y-4]=f[y+3 if y==Y0 else y-4]*0.55                     # a hair of shadow inside the fillet
# ---- the two small men lifted: the painting a touch darker, a soft light on each
lift=np.zeros((H,W),np.float32)
cv2.ellipse(lift,(80,790),(85,190),0,0,360,1,-1)                               # the salesman in the glass
cv2.ellipse(lift,(790,1300),(120,210),0,0,360,1,-1)                            # top-hat at the horn
lift=cv2.GaussianBlur(lift,(0,0),40)[...,None]
f=f*(0.90+0.22*lift)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=1-0.22*np.clip(((xx-540)/700)**2+((yy-940)/800)**2,0,1); inside=((yy>=Y0+3)&(yy<Y1-3)); f=np.where(inside[...,None],f*v[...,None],f)
# ---- the title: one line, the film's gilt, bottom of the letters at y 1622
I,C,U,D,box=L.title_layer(SIZE)
dy=1622-box[3]
sh=lambda a: np.roll(a,dy,0)
I=sh(I); D=sh(D); U=[(sh(m),c) for m,c in U]
o=f*(1-D*1.4)
for m,c in U: o=o*(1-m[...,None])+c*m[...,None]
o=np.clip(o*(1-I)+C*I,0,255)
box=(box[0],box[1]+dy,box[2],box[3]+dy)
cv2.imwrite(OUT,cv2.cvtColor(o.astype(np.uint8),cv2.COLOR_RGB2BGR)); print(OUT,"title box",box)
