# AUTOPILOT rig: walk_01's front leg cut into thigh (with its upper bar), shin (knee disc, lower bar, cuff) and foot,
# posed by IK from a treadmill gait; the far leg is the same leg half a cycle later, in shadow.
import numpy as np, cv2
from PIL import Image
from paths import data, build
from PIL import Image
H,W=1920,1080; yy,xx=np.mgrid[:H,:W].astype(np.float32)
S=np.load(build('src.npy'),mmap_mode='r'); B=S[0].astype(np.float32)
PL=np.load(build('plate_raw.npy')).astype(np.float32)
# the plate's smears where the rods, the drum's hanging strap and the chain were taken out of the hem: each strip is
# rebuilt from the clean tunic of walk_01 between the two rods (x 366-436), toned to the strip's own surround
_ok=np.zeros((H,W),np.float32); _ok[860:985,366:436]=1
for (_x0,_x1,_dx) in ((312,366,62),(436,496,-70),(496,560,-128)):
    _hole=np.zeros((H,W),np.float32); _hole[850:982,_x0:_x1]=1; _hole=cv2.GaussianBlur(_hole,(0,0),3)[...,None]
    _src=np.roll(B,-_dx,axis=1)
    _r=np.zeros((H,W),np.float32); _r[850:982,max(_x0-40,250):_x1+40]=1; _r=(_r*(_hole[...,0]<0.05))[...,None]
    _low=lambda I: cv2.GaussianBlur(I*_r,(0,0),14)/(cv2.GaussianBlur(_r[...,0],(0,0),14)[...,None]+1e-4)
    PL=PL*(1-_hole)+_src*np.clip((_low(PL)+2)/(_low(_src)+2),0.75,1.3)*_hole
legs=np.load(build('legs_mask.npy')); chain=np.load(build('chain_mask.npy')); barsm=np.load(build('bars_mask.npy'))
# ---- joints of the front leg in walk_01 (read on the frame)
H0=np.array([448.,917.]); K0=np.array([540.,1060.]); A0=np.array([504.,1307.]); PIN0=np.array([462.,870.]); BARLOW0=np.array([532.,1030.])
L1=np.hypot(*(K0-H0)); L2=np.hypot(*(A0-K0))
# ---- the front leg's alpha: its component of the leg mask, the chain cut out and the hole it leaves closed
fl=(legs>0)&(xx>415)&(yy<1374); fl=fl.astype(np.uint8)
fl=fl&(1-chain)
hull=np.zeros_like(fl); cs,_=cv2.findContours(fl,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
fl=cv2.morphologyEx(fl,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
fl=cv2.morphologyEx(fl,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(fl); fl=(lab==1+st[1:,4].argmax()).astype(np.uint8)
# the leg's own paint under the chain: inpaint from the leg only (wall pixels pushed to leg colour first)
under=(fl>0)&(chain>0)
legpaint=B.copy(); outside=(fl==0)
legpaint=cv2.inpaint(legpaint.astype(np.uint8),(under|((cv2.dilate(fl,np.ones((15,15),np.uint8))>0)&outside)).astype(np.uint8),9,cv2.INPAINT_TELEA).astype(np.float32)
legpaint[(fl>0)&~under]=B[(fl>0)&~under]
# the thigh's top, in the hem's shadow, is darker than the mask threshold: take the convex hull of the upper thigh
up=(fl>0)&(yy<1045); cs,_=cv2.findContours(up.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
if cs:
    hullm=np.zeros_like(fl); cv2.fillConvexPoly(hullm,cv2.convexHull(np.vstack(cs)),1); hullm[:960]=0; fl=np.maximum(fl,hullm)
    yt=int(yy[hullm>0].min()); fl[960:yt+1]=np.maximum(fl[960:yt+1],hullm[yt+4][None,:]*np.ones((yt+1-960,1),np.uint8))
# extend the thigh up under the hem: replicate its top rows (the hem covers them)
top_y=int(yy[fl>0].min())
ext=np.zeros_like(fl); 
for y in range(top_y-1,890,-1):
    ext[y]=fl[top_y+6]; legpaint[y]=legpaint[top_y+6]
fl=np.maximum(fl,ext*((xx>420)&(xx<560)).astype(np.uint8))
# the upper bar (in front of the tunic) from the original frame
bar=np.zeros((H,W),np.uint8); cv2.line(bar,tuple(PIN0.astype(int)),tuple(BARLOW0.astype(int)),1,24); cv2.circle(bar,tuple(PIN0.astype(int)),15,1,-1); cv2.circle(bar,tuple(BARLOW0.astype(int)),15,1,-1)
ivory=(B.mean(2)>95)
bar=(bar>0)&(ivory|(np.hypot(xx-PIN0[0],yy-PIN0[1])<15)|(np.hypot(xx-BARLOW0[0],yy-BARLOW0[1])<15))
bar=cv2.morphologyEx(bar.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(np.float32)
# split by projection: knee line, ankle line
def side(P,d):  return (xx-P[0])*d[0]+(yy-P[1])*d[1]
dth=(K0-H0)/L1; dsh=(A0-K0)/L2; dk=(dth+dsh); dk/=np.hypot(*dk)
thigh=(fl>0)&(side(K0,dk)<0)
skin=(B[...,0]>B[...,2]+18)&(B.mean(2)>88)
foot=(fl>0)&(side(A0+dsh*6,dsh)>0)&(skin|(yy<1335))          # skin only near the sole: not the belt or its shadow under the heel
foot=cv2.morphologyEx(foot.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool)
shin=(fl>0)&~thigh&(side(A0+dsh*6,dsh)<=0)
soft=lambda m: cv2.GaussianBlur(m.astype(np.float32),(0,0),0.8)
TH,SH,FT,BR=soft(thigh),soft(cv2.dilate(shin.astype(np.uint8),np.ones((5,5),np.uint8))>0),soft(cv2.dilate(foot.astype(np.uint8),np.ones((3,3),np.uint8))>0),soft(bar)
# the hem: tunic pixels of the plate just above the legs, drawn over the thighs
hem=((PL[...,0]>PL[...,1]+28)&(yy>880)&(yy<1012)&(xx>230)&(xx<600)).astype(np.uint8)
hem=cv2.morphologyEx(hem,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); HEM=soft(hem)
def M_rot(c,ang,t):     # rotate about c by ang (deg, image coords), then move c to t
    M=cv2.getRotationMatrix2D((float(c[0]),float(c[1])),-ang,1.0); M[:,2]+=t-c; return M
ang=lambda v: np.degrees(np.arctan2(v[1],v[0]))
def warp(img,M,flags=cv2.INTER_LINEAR): return cv2.warpAffine(img,M.astype(np.float32),(W,H),flags=flags,borderMode=cv2.BORDER_CONSTANT)
def ik(A):
    d=A-H0; L=np.hypot(*d); L=min(L,L1+L2-0.5)
    a=(L1**2-L2**2+L*L)/(2*L); h=np.sqrt(max(L1**2-a*a,0)); u=d/np.hypot(*d); nrm=np.array([u[1],-u[0]])
    K=H0+u*a+nrm*h
    if K[0]<H0[0]+u[0]*a: K=H0+u*a-nrm*h          # knee bends forward (+x)
    return K
def draw_leg(o,A,phi,shade=1.0,bar_on_top=None):
    K=ik(A)
    Mt=M_rot(H0,ang(K-H0)-ang(K0-H0),H0)
    Ms=M_rot(K0,ang(A-K)-ang(A0-K0),K)
    Mf=M_rot(A0,phi,A)
    lp=legpaint*shade
    for M,m in ((Mt,TH),(Mf,FT),(Ms,SH)):
        a=warp(m,M)[...,None]; o=o*(1-a)+warp(lp,M)*a
    return o,Mt,K
def bar_draw(o,Mt,shade=1.0):
    a=warp(BR,Mt)[...,None]; return o*(1-a)+warp(B*shade,Mt)*a
