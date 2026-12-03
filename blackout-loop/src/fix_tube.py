# v03b: the generated tube changes shape in keys 04-07 (S-curve straightens) and doubles against the IMG_01 brain patch.
# Lock brain + whole tube to IMG_01, relit per frame; then re-apply the brain pulse.
import numpy as np, cv2, sys, os
from PIL import Image
H,W=1920,1080; N=225
yy,xx=np.mgrid[:H,:W].astype(np.float32)
I1=np.load('data/keys.npz')['01'].astype(np.float32)
def box(x0,y0,x1,y1,f):
    m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; return cv2.GaussianBlur(m,(0,0),f)
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
eyeS=np.clip((226-np.hypot(xx-475,yy-796))/8,0,1)           # eyeball stays from the frame; brass ring comes with the patch
TB=np.maximum(box(225,120,655,455,14), box(50,400,480,890,12))*(1-eyeS)
TB3=TB[...,None]
q=lambda a: cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA)
wq=q((TB<0.02).astype(np.float32))                           # measure light only outside the patch
def low(a):
    aq=q(a); n=cv2.GaussianBlur(aq*wq[...,None],(0,0),12)/(cv2.GaussianBlur(wq,(0,0),12)[...,None]+1e-4)
    return cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
L1=low(I1)
# brain beat driven by the tube wave: the crest reaches the brain when 5c/N = 0.25 (mod 1)
BC=(440.0,400.0); brainM=cv2.GaussianBlur(box(225,120,655,455,1),(0,0),14)[...,None]
R_,B_=I1[...,0],I1[...,2]; pink=cv2.GaussianBlur(((R_>90)&(B_/(R_+1)>0.5)).astype(np.float32),(0,0),6)[...,None]*brainM
def beat(c):
    ph=(5*c/N-0.25)%1.0
    p=(1-np.exp(-ph/0.06))*np.exp(-ph/0.28)          # quick swell on arrival, slow relax
    return p/0.62
def brain(img,c):
    p=beat(c)
    s=1+0.020*p-0.012*ss((c-40)/30)*(1-ss((c-100)/30))   # beat + slow tightening while the pupil pinches
    M=cv2.getRotationMatrix2D(BC,0,s)                 # anchored at the stem, so the swell goes up and out
    w=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o=img*(1-brainM)+w*brainM
    return o*(1+0.05*p*pink)                          # a touch brighter as the energy lands
os.makedirs('build/out3b',exist_ok=True)
for c in [int(x) for x in sys.argv[1:]]:
    f=np.asarray(Image.open(f'build/out3/f{c:03d}.png')).astype(np.float32)
    L=(low(f)+3)/(L1+3)
    o=f*(1-TB3)+I1*L*TB3
    o=brain(o,c)
    Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(f'build/out3b/f{c:03d}.png')
