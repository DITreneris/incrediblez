"""SELF-MADE MAN cover, 1080x1920: the film's picture at clock 4 (the small man steps toward the mouth), framed so the
title, the face, the figure and the machine sit inside the centre crops the profile grids keep (3:4 on TikTok,
4:5 on Instagram). The title is the film's own layer, moved down into that zone.
   python3 cover.py WAKE F01..F16 [--cam z cx cy] [--ty dy] [--out path]"""
import sys, numpy as np, cv2
from PIL import Image, ImageFilter
a=sys.argv[1:]
def opt(name,n,default):
    if name in a: i=a.index(name); v=a[i+1:i+1+n]; del a[i:i+1+n]; return v
    return default
cam_=[float(v) for v in opt("--cam",3,["1.5","450","640"])]; dy=int(opt("--ty",1,["0"])[0]); dx=int(opt("--tx",1,["0"])[0]); out=opt("--out",1,["build/cover.png"])[0]
c=float(opt("--clock",1,["4"])[0])
sys.argv=["x","/tmp/cover_unused"]+a
import stage_b as B
cap={}
B.look=lambda b,sa,k: cap.update(b=b,sa=sa) or None
B.frame(c)
b,sa=cap["b"],cap["sa"]; k=tuple(cam_)
im=Image.fromarray(np.clip(B.cam(b,k),0,255).astype(np.uint8))
lo_=np.asarray(im.filter(ImageFilter.UnsharpMask(1.0,60,2)),np.float32); hi_=np.asarray(im.filter(ImageFilter.UnsharpMask(1.6,170,2)),np.float32)
tt=np.maximum(B.cam(B.T,k,cv2.INTER_LINEAR),0.70*B.cam(sa,k,cv2.INTER_LINEAR))[...,None]
o=lo_*(1-tt)+hi_*tt
top=int(max(0,round(960-k[0]*k[2])))+6                    # rows above the painting's top edge: plain wall, blurred so no mirror shows
if top>6:
    bl=cv2.GaussianBlur(o,(0,0),18); r=np.clip((top+24-np.arange(1920,dtype=np.float32))/48,0,1)[:,None,None]; o=o*(1-r)+bl*r
sh=lambda x: np.roll(np.roll(x,dy,0),dx,1)           # the film's title layer, moved by (dx, dy)
if B.TD is not None: o=o*(1-sh(B.TD))
for m,col in B.TU: o=o*(1-sh(m))+col*sh(m)
o=o*(1-sh(B.TA))+B.TC*sh(B.TA)+B.G[...,None]*0.32
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(out)
print("cover",out,"cam",k,"title +",dy)
