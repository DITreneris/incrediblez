# v05 shutter (run from blackout-loop/): a round brass-rimmed blade that covers the eye but for a thin crescent, the push from behind at 4.0 s,
# and the two hits (snap: small; push: big). Stage between link (out4) and post; the shake goes on after post.
import numpy as np, cv2, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
H,W=1920,1080; N=225
yy,xx=np.mgrid[:H,:W].astype(np.float32)
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
KC=2.7
def disc_k(c):                                   # the old schedule, unchanged: slow start, snap, bounce, hold, fast lift
    if c<58: return 1.0
    if c<72: p=(c-58)/14; return 1+(KC-1)*p**3
    if c<82: p=(c-72)/10; return KC+0.10*np.sin(np.pi*p)*np.exp(-2.5*p)
    if c<156: return KC
    if c<174: p=(c-156)/18; return KC-(KC-1)*(1-(1-p)**3)
    return 1.0
shut=lambda c: (disc_k(c)-1)/(KC-1)
def hinge_x(y): return 803.0-(y-705.0)*(18.0/226.0)
HX=hinge_x(yy)
EC=(455.0,822.0); EA=(200.0,217.0)          # the eyeball inside its ring (slightly oval), measured on the shut frame
ER=207.0
PUSH=120                                       # 4.0 s, on the beat
def rattle(c):
    t=c-PUSH
    if t<-1 or t>14: return 0.0
    if t<0: return -0.35                       # it gives a hair before
    return np.exp(-t/3.2)*np.cos(1.7*t)
# ---- the blade, face-on (as it is when shut): a domed cap that fits inside the eye's ring, a little smaller and shifted
# right (a crescent of white stays on the left), on a tapered arm out to the hinge
CC=(EC[0]+8,EC[1]); CA=(EA[0]-4,EA[1]-5)
B=np.zeros((H,W),np.uint8)
cv2.ellipse(B,(int(CC[0]),int(CC[1])),(int(CA[0]),int(CA[1])),0,0,360,1,-1)
cv2.fillConvexPoly(B,np.array([[620,745],[620,850],[790,822],[800,762]],np.int32),1)
cv2.circle(B,(796,792),26,1,-1)
blade=cv2.GaussianBlur(B.astype(np.float32),(0,0),1.0)*(xx<HX+3)
rng=np.random.default_rng(4)
def nz(s):
    n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),s); return n/np.abs(n).max()
n1,n2,n3=nz(26),nz(1.6),nz(6)
u=(xx-CC[0])/CA[0]; v=(yy-CC[1])/CA[1]; rr=np.clip(u*u+v*v,0,1)
nzz=np.sqrt(np.clip(1-0.55*rr,0,1)); nxx=0.75*u; nyy=0.75*v                        # a shallow dome
nn=np.sqrt(nxx**2+nyy**2+nzz**2); nxx,nyy,nzz=nxx/nn,nyy/nn,nzz/nn
Ld=np.array([0.62,-0.38,0.69]); Hd=(Ld+np.array([0,0,1.]))/np.linalg.norm(Ld+np.array([0,0,1.]))
dif=np.clip(nxx*Ld[0]+nyy*Ld[1]+nzz*Ld[2],0,1); spec=np.clip(nxx*Hd[0]+nyy*Hd[1]+nzz*Hd[2],0,1)**28
lathe=0.05*np.sin(np.sqrt(rr)*CA[0]/2.4)+0.03*np.sin(np.sqrt(rr)*CA[0]/6.1+1.0)
capm=(rr<1).astype(np.float32)
base=np.array([50.,35.,22.])
cap=base*((0.30+1.05*dif)*(1+0.12*n1+0.09*n2+0.05*n3+lathe))[...,None]+np.array([210.,160.,100.])*(0.55*spec)[...,None]
armshade=(0.55+0.45*np.clip((820-yy)/80,0,1))*(1+0.12*n1+0.08*n2)
arm=np.array([70.,50.,32.])*armshade[...,None]+np.array([120.,90.,55.])*(np.exp(-((yy-760)/5.0)**2)*0.5)[...,None]
tex=cap*capm[...,None]+arm*(1-capm[...,None])
Bu=(blade>0.5).astype(np.uint8); dist=cv2.distanceTransform(Bu,cv2.DIST_L2,5)
gx=cv2.Sobel(cv2.GaussianBlur(blade,(0,0),3),cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(cv2.GaussianBlur(blade,(0,0),3),cv2.CV_32F,0,1,ksize=5)
gn=np.hypot(gx,gy)+1e-6; ex,ey=-gx/gn,-gy/gn
rim=np.clip(1-np.abs(dist-5.0)/2.5,0,1)*capm
tex=tex*(1-rim[...,None])+np.array([125.,90.,60.])[None,None,:]*(0.45+0.9*np.clip(ex*0.8-ey*0.4,0,1))[...,None]*rim[...,None]
edge=np.clip(1-dist/2.2,0,1); le=np.clip(ex*0.9-ey*0.3,0,1)**1.3
tex=tex*(1-edge[...,None])+(np.array([185.,140.,90.])*le[...,None]+np.array([18.,13.,8.])*(1-le[...,None]))*edge[...,None]
for (cx,cy) in ((796,792),(640,797)):                                               # the pivot boss and the rivet where cap meets arm
    r=np.hypot(xx-cx,yy-cy); d=np.clip(1-r/(13 if cx>700 else 10),0,1)**0.5; hl=np.exp(-(((xx-cx-3)/3.5)**2+((yy-cy+3)/3.5)**2))
    tex=tex*(1-d[...,None])+(np.array([70.,50.,32.])+np.array([170.,130.,85.])*hl[...,None])*d[...,None]
BR=[(795,835,675,740),(768,815,905,965),(797,816,540,940)]      # the hinge's own brass stays in front
keep=np.zeros((H,W),np.float32)
for (x0,x1,y0,y1) in BR: keep[y0:y1,x0:x1]=1
keep=cv2.GaussianBlur(keep,(0,0),1.5)
eyeM=(((xx-EC[0])/(EA[0]+3))**2+((yy-EC[1])/(EA[1]+3))**2)<1
F0=0.20                                        # edge-on: as wide as the old paddle
# ---- the stretched old paddle has to go. The paddle as IMG_01 draws it (edge-on, beside the rod) stays: it is the fixed leaf
# the cap swings out from. Behind the stretched one: IMG_01 itself (eye and ring open, the leaf edge-on), relit to each frame.
POLY=np.array([(751,588),(733,598),(715,615),(704,635),(700,655),(698,680),(699,705),(702,735),(707,760),(715,785),(725,810),(735,832),
               (745,855),(752,878),(760,900),(770,925),(780,936),(795,931),(793,900),(795,840),(799,800),(801,765),(803,705),(801,680),(795,660),
               (788,637),(780,615),(768,597)],np.int32)
dm=np.zeros((H,W),np.uint8); cv2.fillPoly(dm,[POLY],1); dmask=dm.astype(np.float32)
I1=np.load('data/keys.npz')['01'].astype(np.float32); CLEAN=I1
def unpaddle(img,c):
    k=disc_k(c)
    if k<=1.0001: return img
    sx=(HX-(HX-xx)/k).astype(np.float32)
    old=cv2.remap(dmask,sx,yy,cv2.INTER_LINEAR)
    old=np.maximum(old,cv2.GaussianBlur(np.roll(old,-28,1),(0,0),14)*((xx<803)&(xx>250)))      # and the shadow it threw on the eye
    old=cv2.GaussianBlur(cv2.dilate((old>0.03).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32),(0,0),2.0)
    w=(old<0.01).astype(np.float32)
    ratio=(cv2.GaussianBlur(img*w[...,None],(0,0),40)+3)/(cv2.GaussianBlur(I1*w[...,None],(0,0),40)+3)
    return img*(1-old[...,None])+CLEAN*ratio*old[...,None]
def draw(img,c):
    s=shut(c)
    if s<=0.005: return img,0.0
    img=unpaddle(img,c)
    f=F0+(1-F0)*s
    r=rattle(c); f*=1+0.010*r
    sx=(HX-(HX-xx)/f).astype(np.float32); sy=(yy+2.0*r).astype(np.float32)
    a=cv2.remap(blade,sx,sy,cv2.INTER_LINEAR); t=cv2.remap(tex,sx,sy,cv2.INTER_LINEAR)
    turn=0.55+0.45*s                           # darker while it is still edge-on
    t=t*turn
    al=a*ss((s-0.02)/0.10)                     # takes over from the old paddle while it is still thin
    # it throws a shadow left onto the white
    sh=cv2.GaussianBlur(np.roll(a,-10,1),(0,0),7)*al.max()
    o=img*(1-(0.45*sh*eyeM*(1-a))[...,None])
    o=o*(1-al[...,None])+t*al[...,None]
    o=o*(1-keep[...,None])+img*keep[...,None]
    return o,al
def push_eye(img,c):                           # the eye bulges into the blade; the crescent shows it and flashes wet
    t=c-PUSH
    if t<0 or t>10: return img
    b=np.exp(-t/2.5)*(1 if t>0 else 0.5)
    M=cv2.getRotationMatrix2D(EC,0,1+0.03*b)
    w=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.GaussianBlur(eyeM.astype(np.float32),(0,0),3)[...,None]
    o=img*(1-m)+w*m
    wet=np.clip((o.mean(2)-95)/60,0,1)*eyeM*(xx<EC[0]-120)
    return o+(wet*38*b)[...,None]
BC=(440.0,300.0); brainM=cv2.GaussianBlur(np.pad(np.ones((335,430),np.float32),((120,H-455),(225,W-655))),(0,0),14)[...,None]
def flinch(img,c):                             # the brain answers three frames late
    t=c-(PUSH+3)
    if t<0 or t>12: return img
    k=0.035*np.exp(-t/3.0)*(1 if t>0 else 0.6)
    M=np.float32([[1+0.4*k,0,-BC[0]*0.4*k],[0,1-k,BC[1]*k]])
    w=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return img*(1-brainM)+w*brainM
SNAP=72
SHAKE={SNAP:(2,-1),SNAP+1:(-1,1),PUSH:(4,-3),PUSH+1:(-3,3),PUSH+2:(2,-2),PUSH+3:(-1,1)}
LAMP=(950.,800.); flameM=cv2.GaussianBlur(((np.abs(xx-948)<45)&(yy>700)&(yy<880)).astype(np.float32),(0,0),10)
lampW=np.exp(-(np.hypot(xx-LAMP[0],yy-LAMP[1])/430.)**2)
def after_post(o,c):
    t=c-SNAP
    if 0<=t<6:                                 # the snap ducks the flame
        d=np.exp(-t/2.0); o=o*(1-(0.35*d*flameM+0.08*d*lampW))[...,None]
    if c in SHAKE:
        dx,dy=SHAKE[c]; o=cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return o
def frame(c,src='build/out4'):
    argv=sys.argv; sys.argv=['x']; import post; sys.argv=argv
    img=np.asarray(Image.open(f'{src}/f{c:03d}.png')).astype(np.float32)
    img=push_eye(img,c)
    img,_=draw(img,c)
    img=flinch(img,c)
    o=post.post(np.clip(img,0,255).astype(np.uint8),c)
    return np.clip(after_post(o,c),0,255)
if __name__=='__main__':
    # python3 src/shutter.py build/out4 build/out6 0 1 2 ...   (replaces post.py as the last picture stage)
    src,dst=sys.argv[1],sys.argv[2]; cs=[int(x) for x in sys.argv[3:]]; os.makedirs(dst,exist_ok=True)
    for c in cs: Image.fromarray(frame(c,src).astype(np.uint8)).save(f'{dst}/f{c:03d}.png')
