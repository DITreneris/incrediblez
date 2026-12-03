"""FULL DISCLOSURE: layout to 1080x1920, title, maker's plate, candle, finish. Imported by the still and the frames."""
import cv2, numpy as np, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from PIL import Image, ImageDraw, ImageFilter
import rig, plate_title_lib as PT
H,W=rig.H,rig.W; yy,xx=rig.yy,rig.xx
# ---- maker's plate: on the ledge under the brain box, left of the pointer's recess (wood, still, lit like the ledge)
PBOX=(252,377,436,399)
for name in ("UNDER","PL"):
    setattr(rig,name,PT.maker_plate(getattr(rig,name),box=PBOX,text="PROMPTANATOMY.APP"))
# ---- candle: the flame flickers (a sway and a stretch of the flame only) and its light breathes on the left
FL=(rig.PL.mean(2)>200).astype(np.float32)*rig.rect(15,15,75,175); FL=rig.soft(cv2.dilate(FL,np.ones((9,9),np.uint8)),3)
FC=(45.,150.)
LIGHT=np.exp(-(((xx-40)/420)**2+((yy-150)/600)**2)).astype(np.float32)
def candle(img,t):
    """t in loop units (0..1): sums of whole cycles per loop, so frame 225 = frame 0"""
    sway=1.6*np.sin(2*np.pi*(3*t))+0.9*np.sin(2*np.pi*(7*t+0.3))+0.5*np.sin(2*np.pi*(13*t+0.1))
    st=1+0.05*np.sin(2*np.pi*(5*t+0.2))+0.03*np.sin(2*np.pi*(11*t))
    k=np.clip((FC[1]-yy)/120,0,1)
    mx=(xx-sway*k*FL).astype(np.float32); my=(FC[1]+(yy-FC[1])/(1+(st-1)*FL)).astype(np.float32)
    img=cv2.remap(img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    b=0.035*np.sin(2*np.pi*(5*t+0.2))+0.02*np.sin(2*np.pi*(11*t))
    return img*(1+b*LIGHT[...,None])
# ---- layout: the painting at 0.80, lifted so the bowl ends near y 1524; outside the cabinet the room goes dark
S=0.80; OX=int(round((1080-W*S)/2)); OY=100
def layout(img):
    sm=cv2.resize(img,(int(round(W*S)),int(round(H*S))),interpolation=cv2.INTER_AREA)
    h,w=sm.shape[:2]
    can=cv2.copyMakeBorder(sm,OY,1920-OY-h,OX,1080-OX-w,cv2.BORDER_REFLECT)
    # the margins: the reflected cabinet blurred and sunk into darkness (no second candle, no second bowl)
    m=np.zeros((1920,1080),np.float32); m[OY:OY+h,OX:OX+w]=1
    d=cv2.distanceTransform((1-m).astype(np.uint8),cv2.DIST_L2,5)
    blur=cv2.GaussianBlur(can,(0,0),22)
    fade=np.exp(-d/70.0)[...,None]*0.40
    # the painting's own edge sinks into the dark over ~34 px (sides, top), 60 px at the base: no pasted rectangle
    di=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)
    yb=np.arange(1920,dtype=np.float32)[:,None]
    a=np.minimum(np.clip(di/34.0,0,1),np.clip((OY+h-yb)/60.0,0,1)); a=a*a*(3-2*a)
    inner=can*(0.25+0.75*a[...,None])
    out=inner*m[...,None]+blur*fade*(1-m[...,None])
    return out
# ---- title FULL / DISCLOSURE: one layer, same pixels every frame
TX,TY=680,1131           # centre of the block, on the dark wall between the tap (moves to x 501) and the ajar door (2 Dec, for the bigger DISCLOSURE)
def title_layer(k=1.0):                                     # k: scale for the cover (the title shrinks with the picture)
    ink=Image.new("L",(1080,1920),0); d=ImageDraw.Draw(ink)
    f1=PT.font(int(round(92*k)),"Black"); f2=PT.font(int(round(46*k)),"Bold")          # DISCLOSURE 38 -> 46 (2 Dec): 10 px tall at phone width was borderline
    def width(t,f,tr): return sum(d.textlength(ch,font=f)*(1+tr) for ch in t)-d.textlength(t[-1],font=f)*tr
    w1=width("FULL",f1,0.10); w2=width("DISCLOSURE",f2,0.05)
    PT.tracked(d,(TX-w1/2,TY),"FULL",f1,255,0.10)
    PT.tracked(d,(TX-w2/2,TY+102*k),"DISCLOSURE",f2,255,0.05)
    I=np.asarray(ink,np.float32)/255
    r=np.random.default_rng(21); low=cv2.GaussianBlur(r.uniform(0,1,(1920,1080)).astype(np.float32),(0,0),9); low=(low-low.min())/(low.max()-low.min())
    fine=cv2.GaussianBlur(r.uniform(0,1,(1920,1080)).astype(np.float32),(0,0),1.3); fine=(fine-fine.min())/(fine.max()-fine.min())
    edge=cv2.GaussianBlur(I,(0,0),1.6); a=np.clip(cv2.GaussianBlur(I,(0,0),0.5)*1.05-0.55*np.clip(fine-0.62,0,1)*(1.25-edge),0,1)
    sh=lambda dx,dy,s_: cv2.GaussianBlur(np.roll(np.roll(I,dy,0),dx,1),(0,0),s_)
    col=np.array([210,186,137],np.float32)[None,None,:]*(0.94+0.12*low[...,None])
    under=[(sh(3,3,1.3)*0.85,np.array([28,18,9],np.float32)),(sh(-1,-1,0.6)*0.55,np.array([240,224,184],np.float32))]
    ys,xs=np.where(I>0.1); blk=np.zeros((1920,1080),np.float32); blk[ys.min()-20:ys.max()+22,xs.min()-26:xs.max()+26]=1
    dark=cv2.GaussianBlur(blk,(0,0),32)[...,None]*0.38
    return a[...,None],col,under,dark,(xs.min(),ys.min(),xs.max(),ys.max())
TA,TC,TU,TD,TBOX=title_layer()
rng=np.random.default_rng(7); GR=cv2.GaussianBlur(rng.normal(0,1,(1920,1080)).astype(np.float32)*18,(0,0),0.7)
def finish(can):
    im=Image.fromarray(np.clip(can,0,255).astype(np.uint8)); o=np.asarray(im.filter(ImageFilter.UnsharpMask(1.0,70,2)),np.float32)
    o=o*(1-TD)
    for m,cc in TU: o=o*(1-m[...,None])+cc*m[...,None]
    o=o*(1-TA)+TC*TA+GR[...,None]*0.34
    return np.clip(o,0,255).astype(np.uint8)
def frame(img,t): return finish(layout(candle(img,t)))
