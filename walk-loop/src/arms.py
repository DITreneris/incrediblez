# AUTOPILOT arms. The near sleeve is bent by a warp about the shoulder (no hole to fill); the two hands are sprites
# over a cleaned wall, so they can pass each other. Each hand finishes its swing one frame after its forearm.
import numpy as np, cv2
from PIL import Image
from paths import data, build
H,W=1920,1080; yy,xx=np.mgrid[:H,:W].astype(np.float32)
S=np.load(build('src.npy'),mmap_mode='r'); B=S[0].astype(np.float32); PL=np.load(build('plate_raw.npy')).astype(np.float32)   # PL: no chain, no bars
def poly(pts):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return m>0
soft=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
SH=np.array([522.,462.]); WN=np.array([578.,790.]); WF=np.array([612.,792.])
EDGE=[(595,778),(601,792),(606,804),(612,816),(619,828),(625,840),(630,850),(631,870),(630,882),(626,890),(622,898),(614,904)]   # measured: the brightness drop at the near hand's back edge            # where the near hand meets the far one
NEARP=[(552,786),(560,780)]+EDGE+[(600,908),(588,908),(576,898),(566,872),(558,845),(552,815)]
FARP=[(600,776),(625,788),(642,812),(668,858),(684,886),(694,910),(693,935),(684,952),(666,962),(645,964),(628,956),(620,934),(614,908)]+EDGE[::-1]
# the wall behind the hands: copied along its grain from the plain wall to the right, toned by the wall around the hole
src=cv2.warpAffine(PL,np.float32([[1,0,-110],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)   # dst(x)=PL(x+110): the plain wall to the right
zone=cv2.dilate(poly(NEARP+[]).astype(np.uint8)|poly(FARP).astype(np.uint8),np.ones((15,15),np.uint8))>0
ring=(cv2.dilate(zone.astype(np.uint8),np.ones((45,45),np.uint8))>0)&~zone&(xx>600)
r=ring.astype(np.float32)[...,None]
low=lambda I: cv2.GaussianBlur(I*r,(0,0),25)/(cv2.GaussianBlur(r[...,0],(0,0),25)[...,None]+1e-4)
WALL=src*(low(PL)+2)/(low(src)+2)
diff=np.abs(B-WALL).sum(2)
skin=(B[...,0]>B[...,2]+18)&(B[...,1]>0.6*B[...,0])&(B.mean(2)>55)     # skin, not the red tunic
def cut(pts):
    m=poly(pts)&((diff>38)|skin)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); m=((lab==k)&poly(pts)).astype(np.uint8)
    cnt,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(m); cv2.drawContours(f,cnt,-1,1,-1)
    return (f>0)&poly(pts)                                           # solid: a hand is not see-through
HN=cut(NEARP); HF=cut(FARP)
# the far hand's edge hidden by the near hand: mirror its own texture leftwards across its visible edge, a shade darker
FSRC=B.copy(); HF2=HF.copy(); RAMP=np.zeros((H,W),np.float32)
for y in range(786,902):
    xs=np.where(HF[y,560:720])[0]
    if len(xs)==0: continue
    xl=560+xs[0]
    if not poly(NEARP)[y,max(xl-3,0)]: continue                 # only where the near hand covers it
    k=np.arange(1,17); FSRC[y,xl-k]=B[y,xl+k]*0.86; HF2[y,xl-16:xl]=True; RAMP[y,xl-k]=1-(k/17.0)**2
AN_=soft(HN,0.9); RAMP=cv2.GaussianBlur(RAMP,(0,0),2.0); AF_=np.maximum(soft(HF,0.9),RAMP)
# what the hands leave: wall where the wall is, the tunic/sleeve inpainted where the hand sat over cloth
box=(xx>=548)&(xx<=700)&(yy>=764)&(yy<=972)
near_h=cv2.dilate((poly(NEARP)|poly(FARP)).astype(np.uint8),np.ones((21,21),np.uint8))>0
gone=cv2.dilate((HN|HF2|(skin&box&near_h&~poly([(500,700),(600,700),(600,776),(552,790),(500,790)]))).astype(np.uint8),np.ones((9,9),np.uint8))
cloth=(xx<588+0.06*(yy-780))&(yy<912)
inp=cv2.inpaint(np.clip(PL,0,255).astype(np.uint8),gone*255,7,cv2.INPAINT_TELEA).astype(np.float32)
cw=soft(cloth,3)[...,None]
tsrc=cv2.warpAffine(B,np.float32([[1,0,44],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)   # tunic from 46 px to the left
tz=cloth&(cv2.dilate(gone,np.ones((31,31),np.uint8))>0)&~(gone>0); tr=tz.astype(np.float32)[...,None]
tl=lambda I: cv2.GaussianBlur(I*tr,(0,0),12)/(cv2.GaussianBlur(tr[...,0],(0,0),12)[...,None]+1e-4)
TUN=tsrc*np.clip((tl(PL)+2)/(tl(tsrc)+2),0.75,1.35)
FILL=TUN*cw+WALL*(1-cw)
GONE=soft(gone,1.5)[...,None]
SLEEVE=soft(poly([(498,436),(550,436),(578,560),(598,700),(604,772),(600,796),(552,796),(538,760),(534,716),(500,600),(488,500)]),9)
def M_about(c,deg): return cv2.getRotationMatrix2D((float(c[0]),float(c[1])),float(deg),1.0)
def chain_(M2,M1): return (np.vstack([M2,[0,0,1]])@np.vstack([M1,[0,0,1]]))[:2]
def draw(o,thN,thN_lag,thF,thF_lag):
    """+deg moves a hand forward (+x). thN: the near forearm now; thN_lag: its angle one frame ago (the hand's)."""
    o=o*(1-GONE)+FILL*GONE
    # bend the near sleeve: backward map, angle weighted by the sleeve mask
    a=-np.radians(thN)*SLEEVE                       # cv2 +deg is counter-clockwise on screen; under the shoulder that is +x
    dx=xx-SH[0]; dy=yy-SH[1]; ca=np.cos(-a); sa=np.sin(-a)
    mx=SH[0]+ca*dx-sa*dy; my=SH[1]+sa*dx+ca*dy
    o=cv2.remap(o.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    Ma=M_about(SH,thN); wn=Ma[:,:2]@WN+Ma[:,2]; Mn=chain_(M_about(wn,thN_lag-thN),Ma)
    Mf=M_about(SH,thF); wf=Mf[:,:2]@WF+Mf[:,2]; Mff=chain_(M_about(wf,thF_lag-thF),Mf)
    af=cv2.warpAffine(AF_,Mff,(W,H))[...,None]; o=o*(1-af)+cv2.warpAffine(FSRC,Mff,(W,H))*af
    an=cv2.warpAffine(AN_,Mn,(W,H))[...,None]; o=o*(1-an)+cv2.warpAffine(B,Mn,(W,H))*an
    return o
if __name__=='__main__':
    from PIL import Image
    cr=lambda f:Image.fromarray(np.clip(f,0,255).astype(np.uint8)).crop((460,600,740,1000))
    t=Image.new('RGB',(5*290,400))
    t.paste(cr(PL*(1-GONE)+FILL*GONE),(0,0))
    for j,(a,b) in enumerate(((-3,-3),(-3,-1.5),(0,0),(3,1.5),(3,3))[1:]):
        t.paste(cr(draw(PL.copy(),a,b,-a,-b)),((j+1)*290,0))
    t.save(build('check/arms.png')); print(HN.sum(),HF.sum(),HF2.sum())
