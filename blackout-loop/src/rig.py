import numpy as np, cv2, os, shutil, subprocess
from PIL import Image
K={k:v.astype(np.float32) for k,v in np.load('data/keys.npz').items()}
WM=np.load('data/wheel_median.npy').astype(np.float32)
I1=K['01']; H,W=1920,1080
yy,xx=np.mgrid[:H,:W].astype(np.float32)
N=225
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
# ---------------- timing (30 fps, bar = 45 frames) ----------------
T=[('01',0),('02',12),('03',24),('04',36),('05',50),('05a',60),('06',66),('06a',70),('06b',72),('07',75),('07a',78),('08',82),
   ('08a',100),('09',112),('10',125),('11',140),('12',150),('13',158),('13a',164),('13b',170),('14',180),('15',200),('01',225)]
KC=2.7
def disc_k(c):
    # 1 = open (IMG_01); KC = closed, far edge just past the pupil
    if c<58: return 1.0
    if c<72: p=(c-58)/14; return 1+(KC-1)*p**3                       # ease-in: slow start, snaps shut
    if c<82: p=(c-72)/10; return KC+0.10*np.sin(np.pi*p)*np.exp(-2.5*p)  # bounce on landing
    if c<156: return KC
    if c<174: p=(c-156)/18; return KC-(KC-1)*(1-(1-p)**3)            # ease-out: lifts fast, settles
    return 1.0
# ---------------- shutter: IMG_01 disc, stretched about its hinge ----------------
# paddle outline traced on IMG_01 (it is a teardrop paddle seen almost edge-on)
POLY=np.array([(751,588),(733,598),(715,615),(704,635),(700,655),(698,680),(699,705),(702,735),(707,760),(715,785),(725,810),(735,832),
               (745,855),(752,878),(760,900),(770,925),(780,936),(795,931),(793,900),(795,840),(799,800),(801,765),(803,705),(801,680),(795,660),
               (788,637),(780,615),(768,597)],np.int32)
dmask=np.zeros((H,W),np.uint8); cv2.fillPoly(dmask,[POLY],1)
dmask=cv2.GaussianBlur(dmask.astype(np.float32),(0,0),0.9)
# hinge axis: the knob on the rod (803,705) and the foot pivot (785,931)
def hinge_x(y): return 803.0-(y-705.0)*(18.0/226.0)
HX=hinge_x(yy)
lum1=I1.mean(2)
brass=np.zeros((H,W),np.float32)
for (x0,x1,y0,y1) in [(795,835,675,740),(768,815,905,965),(797,816,540,940)]:
    brass[y0:y1,x0:x1]=lum1[y0:y1,x0:x1]>85
brass=cv2.GaussianBlur(brass,(0,0),1.0)[...,None]
def draw_disc(img,k,light):
    # rotate the paddle about its hinge axis: x' = h - (h - x)*k, so sample x = h - (h - x')/k
    sx=(HX-(HX-xx)/k).astype(np.float32)
    tex=cv2.remap(I1,sx,yy,cv2.INTER_LINEAR)
    a=cv2.remap(dmask,sx,yy,cv2.INTER_LINEAR)
    shade=1.0-0.20*(k-1)/(KC-1)
    tex=tex*light*shade
    out=img*(1-a[...,None])+tex*a[...,None]
    out=out*(1-brass)+I1*light*brass
    return out,a
# ---------------- static linkage + shutter zone from IMG_01, relit ----------------
def box(x0,y0,x1,y1,f=10):
    m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; return cv2.GaussianBlur(m,(0,0),f)
EYE_C=(475,796); EYE_R=212
eye=((xx-EYE_C[0])**2+(yy-EYE_C[1])**2)<EYE_R**2
Z=np.maximum.reduce([box(560,530,872,1010,20), box(740,230,850,540,20), box(700,1000,872,1110,20)])*(1-eye)
R=(eye&(xx>528)).astype(np.float32); R=cv2.GaussianBlur(R,(0,0),8)*eye
Zm=(Z>0.02)|(R>0.02)
def relight_map(frame):
    w=(~Zm).astype(np.float32)
    nf=np.stack([cv2.GaussianBlur(frame[...,i]*w,(0,0),40) for i in range(3)],2)/(cv2.GaussianBlur(w,(0,0),40)[...,None]+1e-4)
    n1=np.stack([cv2.GaussianBlur(I1[...,i]*w,(0,0),40) for i in range(3)],2)/(cv2.GaussianBlur(w,(0,0),40)[...,None]+1e-4)
    return (nf+3)/(n1+3)
# ---------------- flywheel: spokes from IMG_01 over the median plate, one turn per loop ----------------
WC=(505.0,1325.0); WR=208
inner=((xx-WC[0])**2+(yy-WC[1])**2)<(WR-12)**2
p0=np.load('data/wheel_dark.npy'); plateW=I1.copy(); plateW[1100:1550,280:730]=p0
bg=(np.abs(I1-plateW).max(2)<18)&inner
def nb(a,m,s): return np.stack([cv2.GaussianBlur(a[...,i]*m,(0,0),s) for i in range(3)],2)/(cv2.GaussianBlur(m,(0,0),s)[...,None]+1e-4)
plateW=plateW*(nb(I1,bg.astype(np.float32),25)+4)/(nb(plateW,bg.astype(np.float32),25)+4)
plateW[~inner]=I1[~inner]
_ks=np.zeros((H,W),np.uint8)
cv2.circle(_ks,(622,1300),60,1,-1); cv2.circle(_ks,(672,1312),24,1,-1); cv2.line(_ks,(672,1312),(777,1177),1,28)
keep_static=_ks>0        # eccentric, pin and rod stay put
lumI=I1.mean(2); lumP=plateW.mean(2)
hsv1=cv2.cvtColor(I1.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
rW=np.hypot(xx-WC[0],yy-WC[1])
spk=np.clip((lumI-np.maximum(lumP,35)-6)/20,0,1)*np.clip((hsv1[...,1]-60)/40,0,1)*(rW<200)*(~keep_static)
spk*=~((np.abs(xx-WC[0])<46)&(yy>WC[1]+62))          # pedestal column behind stays
spk=cv2.morphologyEx(spk.astype(np.float32),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
spk=cv2.morphologyEx(spk,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
spk=np.maximum(spk,(rW<58).astype(np.float32))
spkA=cv2.GaussianBlur(spk,(0,0),1.0)

def draw_wheel(img,ang,light):
    M=cv2.getRotationMatrix2D(WC,-np.degrees(ang),1.0)
    l=cv2.warpAffine(I1,M,(W,H),flags=cv2.INTER_LINEAR); a=cv2.warpAffine(spkA,M,(W,H))[...,None]
    reg=inner[...,None]&~keep_static[...,None]
    base=np.where(reg,plateW*light,img)
    out=base*(1-a)+l*light*a
    rim=np.clip((rW-189)/3,0,1)[...,None]*(rW<215)[...,None]
    out=out*(1-rim)+img*rim
    return np.where(reg|(a>0.01),out,img)
# ---------------- brain pulse and flame ----------------
BC=(440.0,300.0)
brainM=cv2.GaussianBlur(box(225,120,655,455,1),(0,0),14)[...,None]
def brain(img,c):
    t=c/N
    s=1+0.010*np.sin(2*np.pi*t*5)            # five breaths a loop, one per bar
    s-=0.022*ss((c-40)/30)*(1-ss((c-100)/30)) # tightens while the pupil pinches
    M=cv2.getRotationMatrix2D(BC,0,s); M[1,1]*=1/s**0.5; M[1,2]=BC[1]-M[1,1]*BC[1]
    w=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return img*(1-brainM)+w*brainM
FL=(948.0,800.0); flameM=cv2.GaussianBlur(box(905,700,995,880,1),(0,0),10)[...,None]
def flame(img,c,lean):
    t=c/N
    f=1+0.06*np.sin(2*np.pi*(13*t))+0.04*np.sin(2*np.pi*(29*t+.3))+0.03*np.sin(2*np.pi*(47*t+.7))
    dx=4*np.sin(2*np.pi*(7*t))+lean
    sh=np.float32([[1,dx/100,-dx/100*FL[1]],[0,1,0]])
    w=cv2.warpAffine(img,sh,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*f
    return img*(1-flameM)+w*flameM
# ---------------- soft in-betweens for everything else ----------------
g=lambda a: cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
def flow(a,b):
    d=cv2.DISOpticalFlow_create(2); d.setFinestScale(1); d.setPatchSize(12); d.setPatchStride(4)
    h=lambda x: cv2.resize(g(x),(W//2,H//2),interpolation=cv2.INTER_AREA)
    f=cv2.resize(d.calc(h(a),h(b),None),(W,H))*2
    return cv2.GaussianBlur(f,(0,0),4)
def morph(a,b,fab,fba,t):
    wa=cv2.remap(a,xx-t*fab[...,0],yy-t*fab[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    wb=cv2.remap(b,xx-(1-t)*fba[...,0],yy-(1-t)*fba[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    w=ss(t); return (1-w)*wa+w*wb
def frame(c,base):
    L=relight_map(base)
    k=disc_k(c); k_prev=disc_k((c-1)%N)
    out=base*(1-Z[...,None])+I1*L*Z[...,None]
    edge=803-(803-699)*k
    wgt=np.clip((c-48)/8,0,1)*np.clip((182-c)/8,0,1)
    if wgt>0:   # under and just left of our disc: from a clean key, so the generated discs never show
        src=K['05a'] if c<120 else K['13b']
        Ls=relight_map(src)
        Re=(R*np.clip((xx-(edge-60))/35,0,1)*wgt)[...,None]
        out=out*(1-Re)+(src*L/Ls)*Re
    # the paddle stands between lamp and eye: a soft paddle-shaped shadow falls on the eye, to its left
    sx=(HX-(HX-xx)/k).astype(np.float32)
    da=cv2.remap(dmask,sx,yy,cv2.INTER_LINEAR)
    shd=cv2.GaussianBlur(np.roll(da,-28,1),(0,0),14)*np.clip((k-1)/0.6,0,1)
    out=out*(1-0.5*shd*eye)[...,None]
    out,_=draw_disc(out,k,L)
    out=draw_wheel(out,2*np.pi*c/N,L)
    out=brain(out,c)
    out=flame(out,c,lean=-6*(k-k_prev)*10)
    return np.clip(out,0,255)
if __name__=='__main__':
    import sys
    only=[int(x) for x in sys.argv[1:]] or list(range(N))
    os.makedirs('build/out3',exist_ok=True)
    cache={}
    for (ka,ta),(kb,tb) in zip(T,T[1:]):
        cs=[c for c in range(ta,tb) if c in only]
        if not cs: continue
        a,b=K[ka],K[kb]; fab,fba=flow(a,b),flow(b,a)
        for c in cs:
            t=(c-ta)/(tb-ta); base=a if t==0 else morph(a,b,fab,fba,t)
            Image.fromarray(frame(c,base).astype(np.uint8)).save(f'build/out3/f{c:03d}.png')
