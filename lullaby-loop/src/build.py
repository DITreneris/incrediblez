# cradle loop builder: frame(c) for c in 0..224. Three rocks of 75 frames; the third stalls.
import numpy as np, cv2, sys, os
from PIL import Image
H,W=1920,1080; N=225
yy,xx=np.mgrid[:H,:W].astype(np.float32)
S=np.load('src.npy')[:8].astype(np.float32); FL=np.load('flows.npz'); WA=np.load('win_aff.npy')
G=np.load('gem.npz'); DV=np.load('devils.npz'); EY=np.load('eyes.npz'); M=np.load('glass08.npy')[...,0]
B8=S[7]
ss=lambda x: (lambda t: t*t*(3-2*t))(np.clip(x,0,1))
KP=np.array([0,3.7,12.5,29.4,47.5,62.5,69.8,71.2])/71.2          # how far each key has tipped (measured)
# ---------------- timing ----------------
def rock(u,A,up=0.42):
    """one push: up quicker than back, like something shoved and let go"""
    return A*(np.sin(0.5*np.pi*u/up)**2 if u<up else np.cos(0.5*np.pi*(u-up)/(1-up))**2)
def pose(c):
    c=c%N
    if c<45:  return rock(c/45.0,0.78)
    if c<90:  return rock((c-45)/45.0,0.84)
    if c<135: return rock((c-90)/45.0,0.90)
    if c<155: return np.sin(0.5*np.pi*(c-135)/20.0)**2                                   # the fourth push goes all the way
    if c<186:                                                                            # ... and jams: it strains against the stop, never still
        t=c-155; return 1.0-0.075*abs(np.sin(np.pi*t/6.2))*(0.55+0.45*np.cos(np.pi*t/31.0)**2)
    if c<203: return np.cos(0.5*np.pi*(c-186)/17.0)**2                                   # lets go
    return rock((c-203)/22.0,0.30,0.45)                                                  # one small settling rock into the start
def bell(c,a,b,ra=8,rb=8): return float(ss((c-a)/ra)*(1-ss((c-b)/rb)))
fogB_w=lambda c: 0.70*bell(c,8,30,8,10)+0.62*bell(c,53,76,8,10)+0.40*bell(c,96,104,6,5)+0.35*bell(c,141,152,6,5)
fogA_w=lambda c: 0.55*bell(c,150,162,5,7)+0.25*bell(c,186,195,4,8)
shadow_w=lambda c: bell(c,97,129,8,9)+bell(c,148,197,7,7)
grin_w=lambda c: bell(c,102,125,6,6)+bell(c,153,194,6,6)
face_w=lambda c: bell(c,162,189,7,6)
eyes_w=lambda c: bell(c,177,188,3,3)
lean=lambda c: 1+0.045*bell(c,160,189,10,6)
flinch=lambda c: bell(c,176,180,2,10)
fist_w=lambda c: bell(c,156,189,5,7)
DRIP=192
# ---------------- the machine: morph between measured keys ----------------
def key_morph(p):
    i=int(np.clip(np.searchsorted(KP,p,side='right')-1,0,6)); t=float(np.clip((p-KP[i])/(KP[i+1]-KP[i]),0,1))
    if t<1e-3: return S[i].copy()
    if t>1-1e-3: return S[i+1].copy()
    fab=FL['f%d'%i].astype(np.float32); fba=FL['b%d'%i].astype(np.float32)
    wa=cv2.remap(S[i],xx-t*fab[...,0],yy-t*fab[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    wb=cv2.remap(S[i+1],xx-(1-t)*fba[...,0],yy-(1-t)*fba[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return (1-t)*wa+t*wb
split=np.clip((yy-585)/70,0,1)[...,None]                         # above: cradle and crank; below: the womb, which leads by 3 frames
# ---------------- the rod: straighten what the generator bent ----------------
def straighten(img):
    y0,y1,x0,x1=500,1235,850,1015
    r=img[y0:y1,x0:x1]; brass=((r[...,1]-r[...,2])>42)&(r[...,0]>120)
    cnt=brass.sum(1); xs=np.arange(x0,x1,dtype=np.float32)
    cx=np.where(cnt>6,(brass*xs).sum(1)/np.maximum(cnt,1),np.nan); ys=np.arange(y0,y1,dtype=np.float32); ok=~np.isnan(cx)
    if ok.sum()<200: return img
    # straight line through the two ends, where the rod was never bent
    top=ok&(ys<y0+90); bot=ok&(ys>y1-90)
    xa,ya=np.median(cx[top]),np.median(ys[top]); xb,yb=np.median(cx[bot]),np.median(ys[bot])
    line=xa+(ys-ya)*(xb-xa)/(yb-ya)
    dx=np.where(ok,line-cx,0); dx=np.clip(dx,-30,30)
    k=cv2.getGaussianKernel(61,12)[:,0]; dx=np.convolve(np.pad(dx,30,mode='edge'),k,'valid')
    full=np.zeros(H,np.float32); full[y0:y1]=dx*np.clip((ys-y0)/40,0,1)*np.clip((y1-ys)/40,0,1)
    cxf=np.zeros(H,np.float32); cxf[y0:y1]=np.where(ok,cx,line)
    wgt=np.clip(1-(np.abs(xx-cxf[:,None])-16)/34,0,1); wgt=wgt*wgt*(3-2*wgt)
    return cv2.remap(img,(xx-full[:,None]*wgt).astype(np.float32),yy,cv2.INTER_LINEAR)
# ---------------- what is behind the glass (all painted layers are in the peak's coordinates) ----------------
f32=lambda a: a.astype(np.float32)
fogB=f32(G['5716e394']); fogA=f32(G['c8ecc88b']); shA=f32(G['3f033b8c']); dev=np.clip(f32(DV['7a5935fd']),0,255); eyeA=f32(EY['fbc522ab'])
_bad=cv2.dilate(((dev[...,1]>dev[...,0]+25)).astype(np.uint8),np.ones((5,5),np.uint8)); dev=cv2.inpaint(dev.astype(np.uint8),_bad,5,cv2.INPAINT_TELEA).astype(np.float32)   # wrapped pixels from the saved layer
facem=np.exp(-(((xx-528)/120)**2+((yy-985)/170)**2))[...,None]
ox=dev*np.array([1.06,0.74,0.80]); dev=dev*(1-0.55*facem)+ox*0.55*facem                 # oxblood, not brown
dev=dev*(1-0.22*np.clip((xx-540)/120,0,1)[...,None])*(1-0.18*np.clip((yy-1030)/120,0,1)[...,None])   # lit from the upper left like the room
mouth=np.clip(1.6*np.exp(-(((xx-530)/62)**2+((yy-1037)/30)**2)),0,1)[...,None]
teeth=((dev.mean(2)>95)&(mouth[...,0]>0.5)).astype(np.float32); teeth=cv2.GaussianBlur(teeth,(0,0),1.5)[...,None]
eyem=np.zeros((H,W),np.float32)
for ex in (505,574): eyem=np.maximum(eyem,np.exp(-(((xx-ex)/9)**2+((yy-992)/8)**2)))
eyem=eyem[...,None]
refl=np.clip(B8-cv2.GaussianBlur(B8,(0,0),25)-22,0,80)*cv2.erode(M,np.ones((9,9),np.uint8))[...,None]                       # the glass's own reflections stay on top
def interior(c,base_peak):
    """base_peak: the current machine frame's window content brought to peak coordinates."""
    o=base_peak
    s=min(shadow_w(c),1.0); o=o*(1-s)+shA*s
    gw=min(grin_w(c),1.0); fw=face_w(c)
    d=dev
    if fw>0 or gw>0:
        sc=lean(c)
        if sc>1.001: d=cv2.warpAffine(dev,cv2.getRotationMatrix2D((528,1010),0,sc),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        a=np.maximum(gw*mouth,fw)                                                        # the grin first, then the rest of the face
        dd=d*(1+0.20*gw*(1-fw)*teeth)                                                    # teeth lifted while only the grin shows
        ew=eyes_w(c)
        if ew>0: dd=dd*(1-ew*eyem)+(0.7*eyeA+0.3*dd)*ew*eyem
        o=o*(1-a)+dd*a
    fb,fa=fogB_w(c),fogA_w(c)
    clear=1-0.75*max(gw,fw)*mouth                                                        # the fog thins where it breathes
    o=o*(1-fb*clear)+fogB*fb*clear; o=o*(1-fa*clear)+fogA*fa*clear
    return np.minimum(o+refl*0.9,255)
# ---------------- fists, flinch, drip, grade ----------------
B1=S[0]; FI=f32(G['3d58e43f'])
_rb=(((FI[...,1]-FI[...,2])>42)&(FI[...,0]>120)&(xx>850)&(yy>820)&(yy<1080)).astype(np.uint8)
FI=cv2.inpaint(FI.astype(np.uint8),cv2.dilate(_rb,np.ones((9,9),np.uint8)),9,cv2.INPAINT_TELEA).astype(np.float32)   # the fist layer without its own piece of rod
fd=np.abs(cv2.GaussianBlur(FI,(0,0),3)-cv2.GaussianBlur(B1,(0,0),3)).max(2)
fm=cv2.GaussianBlur(cv2.dilate((fd>22).astype(np.uint8),np.ones((15,15),np.uint8)).astype(np.float32),(0,0),6)
def fists(o,c,pw):
    w=fist_w(c)
    if w<=0: return o
    for sl,(dx,dy) in (((slice(820,1080),slice(0,310)),FOFF[0]),):
        m=np.zeros((H,W),np.float32); m[sl]=fm[sl]
        Mt=np.float32([[1,0,dx*pw],[0,1,dy*pw]]); mm=(cv2.warpAffine(m,Mt,(W,H))*w)[...,None]
        o=o*(1-mm)+cv2.warpAffine(FI,Mt,(W,H))*mm
    return o
# ---------------- the right fringe is a hand on the rod: it travels with the rod, measured at the grip ----------------
HD=f32(np.load('hand1.npy'))
_hd=np.abs(cv2.GaussianBlur(HD,(0,0),3)-cv2.GaussianBlur(B1,(0,0),3)).max(2)
_hm=((_hd>18)&(xx>830)&(yy>720)&(yy<1130)).astype(np.uint8)
hm=cv2.GaussianBlur(cv2.dilate(_hm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51))).astype(np.float32),(0,0),9)
TOP=np.array([(0,0),(0,-2),(0,-6),(0,-11),(0,-16),(0,-20),(0,-21),(0,-21)],np.float32)      # crank joint, per key (tracked)
LEV=np.array([(0,0),(-2,-3),(-6,-9),(-10,-16),(-15,-23),(-18,-27),(-20,-29),(-20,-29)],np.float32)  # lever pin, per key
P_TOP=np.array([968.,464.]); P_LEV=np.array([888.,1272.])                                   # the rod's two pins at rest
def hand(o,p):
    i=int(np.clip(np.searchsorted(KP,p,side='right')-1,0,6)); t=float(np.clip((p-KP[i])/(KP[i+1]-KP[i]),0,1))
    a=P_TOP+(1-t)*TOP[i]+t*TOP[i+1]; b=P_LEV+(1-t)*LEV[i]+t*LEV[i+1]
    # the rigid motion that carries the rod at rest onto the rod now: the hand rides on it
    v0=P_LEV-P_TOP; v1=b-a; sc=np.hypot(*v1)/np.hypot(*v0); th=np.arctan2(v1[1],v1[0])-np.arctan2(v0[1],v0[0])
    c_,s_=sc*np.cos(th),sc*np.sin(th); R=np.array([[c_,-s_],[s_,c_]]); Mt=np.float32(np.hstack([R,(a-R@P_TOP)[:,None]]))
    m=cv2.warpAffine(hm,Mt,(W,H))[...,None]
    return o*(1-m)+cv2.warpAffine(HD,Mt,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*m
def tmatch(a,b,box,r=40):
    x0,y0,x1,y1=box; t=cv2.cvtColor(a[y0:y1,x0:x1].astype(np.uint8),cv2.COLOR_RGB2GRAY); s=cv2.cvtColor(b[max(y0-r,0):y1+r,max(x0-r,0):min(x1+r,W)].astype(np.uint8),cv2.COLOR_RGB2GRAY)
    res=cv2.matchTemplate(s,t,cv2.TM_CCOEFF_NORMED); _,_,_,mx=cv2.minMaxLoc(res); return mx[0]-(x0-max(x0-r,0)),mx[1]-r
FOFF=[tmatch(B1,B8,(20,870,220,1010)),tmatch(B1,B8,(930,880,1075,1010))]               # how far each fringe moves from rest to peak
brainm=cv2.GaussianBlur(((yy<300)&(xx>280)&(xx<800)).astype(np.float32),(0,0),12)[...,None]
vig=(1-0.34*np.clip((np.hypot((xx-540)/540,(yy-1000)/1000)-0.5)/0.7,0,1)**1.5)[...,None]
def finish(o,c):
    fl=flinch(c)
    if fl>0:
        pink=((o[...,0]-o[...,1])>35)[...,None]*brainm
        w=cv2.warpAffine(o,cv2.getRotationMatrix2D((540,230),0,1+0.035*fl),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        o=o*(1-pink)+w*pink
    t=c-DRIP                                                                              # one drop at the neck as it lets go
    if 0<t<14:
        y=1886+(0 if t<8 else 2.2*(t-8)**2); r=3+min(t,8)*0.7
        a=np.clip(1.2-np.hypot((xx-548)/r,(yy-y)/(r*1.5)),0,1)[...,None]*0.9
        o=o*(1-a)+np.array([70.,10.,14.])*a
    l=o.mean(2,keepdims=True); o=l+(o-l)*0.90                                             # a little colder and darker
    o=o*np.array([0.97,0.98,1.02])*vig*0.96
    return np.clip(o,0,255)
def frame(c):
    pc=pw=pose(c)
    o=key_morph(pc)
    o=straighten(o)
    # window: bring to peak coordinates, paint, send back
    i=int(np.clip(np.searchsorted(KP,pw,side='right')-1,0,6)); t=float(np.clip((pw-KP[i])/(KP[i+1]-KP[i]),0,1))
    A=(1-t)*WA[i]+t*WA[i+1]                                                              # peak coords -> current coords
    if shadow_w(c)+fogB_w(c)+fogA_w(c)>1e-3:
        peak=cv2.warpAffine(o,A.astype(np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        inn=interior(c,peak)
        Ai=cv2.invertAffineTransform(A).astype(np.float32)
        back=cv2.warpAffine(inn,Ai,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        m=cv2.warpAffine(M,Ai,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)[...,None]
        o=o*(1-m)+back*m
    o=hand(o,pw)
    o=fists(o,c,pw)
    return finish(o,c)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for c in [int(x) for x in sys.argv[2:]]:
        Image.fromarray(frame(c).astype(np.uint8)).save(f'{out}/f{c:03d}.png')
