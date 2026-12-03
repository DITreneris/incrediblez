# LULLABY: frame(c) for any moment c of the loop (30 fps picture clock, 0..225, fractional allowed). Stepped pushes, one devil
# face that morphs, the dark window, the hand on the glass and its drying print, brain pulse, breathing light, dust,
# maker's plate. Run from data/:  python3 ../src/lullaby.py OUT FPS START k k k ...
import numpy as np, cv2, sys, os
from PIL import Image
import build as b
from build import *
ST=np.load('states.npz')
# the glass only: the old mask ran along the OUTER edge of the brass ring, so everything painted in the window also repainted the ring
M=np.load('glass08_v3.npy')[...,0]; refl=np.clip(B8-cv2.GaussianBlur(B8,(0,0),25)-22,0,80)*cv2.erode(M,np.ones((9,9),np.uint8))[...,None]
# ---------------- timing: 5 bars of 45; the 4th push is held for one bar ----------------
HIT=180
def rock2(u,A):
    if u<0.40: return A*np.sin(0.5*np.pi*u/0.40)**2
    if u<0.84: return A*np.cos(0.5*np.pi*(u-0.40)/0.44)**2
    return 0.07*A*np.sin(np.pi*(u-0.84)/0.16)**2
HOLD=0.84
def pose(c):
    c=c%N
    if c<45:  return rock2(c/45.0,0.42)
    if c<90:  return rock2((c-45)/45.0,0.62)
    if c<135: return rock2((c-90)/45.0,0.80)
    if c<152: return HOLD*np.sin(0.5*np.pi*(c-135)/17.0)**2
    if c<HIT: return HOLD-0.03*np.sin(np.pi*(c-152)/28.0)**2
    if c<199:
        t=c-HIT; return HOLD+(1-HOLD)*np.exp(-t/5.0)*np.cos(t*1.05)               # the blow throws the cradle the rest of the way; it rings down
    return pose(198)*np.cos(0.5*np.pi*(c-199)/26.0)**2
fogB_w=lambda c: 0.70*bell(c,8,30,8,10)+0.45*bell(c,49,58,5,6)+0.40*bell(c,95,103,6,5)+0.35*bell(c,140,148,6,5)
fogA_w=lambda c: 0.0
shadow_w=lambda c: bell(c,97,129,8,9)+bell(c,140,163,7,6)
horns_w=lambda c: 0.92*bell(c,55,80,7,8)
env3=lambda c: bell(c,100,127,6,6)
env4=lambda c: bell(c,144,160,6,6)
m3=lambda c: float(ss((c-104)/15.0))
eyes_w=lambda c: 0.0
lean=lambda c: float(ss((c-144)/22.0))
flinch=lambda c: bell(c,HIT+3,HIT+6,2,10)
fist_w=lambda c: bell(c,156,198,5,7)
b.flinch=flinch; b.fist_w=fist_w; b.DRIP=203
# ---------------- faces: the same oxblood and the same light on every one ----------------
def tone(a,k=1.0):
    a=f32(a)*(1-(1-k)*facem)
    a=a*(1-0.55*facem)+a*np.array([1.06,0.74,0.80])*0.55*facem
    return a*(1-0.22*np.clip((xx-540)/120,0,1)[...,None])*(1-0.18*np.clip((yy-1030)/120,0,1)[...,None])
F={'dev':dev,'closed':tone(ST['closed'],1.06),'turnB':tone(ST['turnB']),'up':tone(ST['up'],1.10),'pressed':tone(ST['pressed'],0.74)}
HORNS=f32(ST['horns'])
PL=np.load('palms.npz'); PC=(540,1040)
ring=np.exp(-(((xx-540)/125)**2+((yy-985)/190)**2))
palmb=np.exp(-(((xx-540)/62)**2+((yy-1045)/66)**2))[...,None]
warm=np.array([1.04,0.97,0.88])
def _warm(a): a=f32(a); return a*(1-0.5*ring[...,None])+a*np.array([1.03,0.98,0.92])*0.5*ring[...,None]
PALE=_warm(PL['pale']); PALE=PALE*(1-palmb)+PALE*0.85*warm*palmb                      # the pressed palm: 15% down, warmed to the room
BROWN=_warm(PL['brown']); PADS=_warm(PL['pads']); TILT=_warm(PL['tilt'])
def _smoke():
    a=f32(PL['pads']); o=a.copy()
    src=a[1130:1400][::-1]                                                           # the top is the same smoke as below, turned over: no hand, no pale patch
    o[860:1130]=cv2.GaussianBlur(src,(0,0),4)*np.linspace(0.68,1.0,270,dtype=np.float32)[:,None,None]
    w=np.clip((1125-yy)/40,0,1)[...,None]
    o=a*(1-w)+o*w; o[:860]=o[:860]*(1-w[:860])+cv2.GaussianBlur(o,(0,0),30)[:860]*0.6*w[:860]
    return o
SMOKE=_smoke()
_Mb=cv2.erode(M,np.ones((25,25),np.uint8)).astype(np.float32)
def _inside(img):
    num=cv2.GaussianBlur(img*_Mb[...,None],(0,0),28); den=cv2.GaussianBlur(_Mb,(0,0),28)[...,None]
    return img*_Mb[...,None]+(num/np.maximum(den,1e-3))*(1-_Mb[...,None])
BROWN=_inside(BROWN); PALE=_inside(PALE)
handm=np.exp(-((((xx-545)/118)**2+((yy-1015)/175)**2)**2))[...,None]
TIPS=[(554,855),(495,870),(597,889),(635,944),(449,971)]; padm=np.zeros((H,W),np.float32)
for (tx,ty) in TIPS:
    v=np.array([540-tx,1045-ty],np.float32); v/=np.hypot(*v); px,py=tx+34*v[0],ty+34*v[1]
    padm=np.maximum(padm,np.exp(-(((xx-px)/9.5)**2+((yy-py)/12.5)**2)**1.5))
padm=(0.8*padm)[...,None]; PADC=np.array([214.,196.,176.])
upper=(1-ss((yy-1140)/100))[...,None]                                                  # hand layers only replace the upper window: the smoke below never changes
_l=PALE.mean(2); ghost=np.clip(cv2.GaussianBlur(_l,(0,0),2)-cv2.GaussianBlur(_l,(0,0),16),-60,60)*ring
def _sc(d,sc,k=1.0):
    if abs(sc-1)>1e-3: d=cv2.warpAffine(d,cv2.getRotationMatrix2D(PC,0,sc),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return d*k
smoke_w=lambda c: float(ss((c-157)/16.0)*(1-ss((c-(HIT+18))/18.0)))
def palm(o,c):
    t=c-HIT; sw=smoke_w(c)
    if sw<=0 and not (0<bell(c,HIT+8,HIT+20,6,19)): return o
    d=SMOKE
    if -2<=t<0:                                                                         # coming up through the smoke: small and dark, then at the glass
        u=t+2; sc=np.interp(u,[0,1,2],[0.70,0.90,1.05]); k=np.interp(u,[0,1,2],[0.45,0.75,1.0]); al=min(1.0,0.8+0.2*u)
        h=_sc(BROWN,sc,k); he=_sc(handm[...,0],sc)[...,None]*al; d=SMOKE*(1-he)+h*he                       # only the hand comes up; the smoke around it stays
    elif 0<=t<12:
        bloom=float(ss(t/5.0)); pr=float(1-ss((t-1)/4.0))
        h=PALE*(1-pr*padm)+PADC*pr*padm
        h=_sc(h,float(np.interp(t,[0,1,2],[1.05,1.03,1.0]))); h=h*((0.50+0.50*bloom)*(1-palmb)+palmb)
        rel=float(ss((t-4)/5.0)); h=h*(1-rel)+BROWN*rel
        d=SMOKE*(1-upper)+h*upper
    elif 12<=t<=24:
        k=float(ss((t-11)/12.0)); h=_sc(BROWN,1-0.24*k,1-0.65*k)                         # the same hand, back into depth
        d=SMOKE*(1-upper*(1-k))+h*upper*(1-k)
    o=o*(1-sw)+d*sw
    e=bell(c,HIT+8,HIT+20,6,19)
    if e>0:
        al=np.clip(ring*1.5-(1-e)*1.25,0,1)
        o=o*(1-0.30*al[...,None])+np.array([200.,190.,180.])*0.30*al[...,None]+(ghost*al*0.9)[...,None]
    return o
def _flow(a,b_):
    ga=cv2.cvtColor(cv2.resize(np.clip(a,0,255).astype(np.uint8),(W//2,H//2)),cv2.COLOR_RGB2GRAY); gb=cv2.cvtColor(cv2.resize(np.clip(b_,0,255).astype(np.uint8),(W//2,H//2)),cv2.COLOR_RGB2GRAY)
    f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(ga,gb,None); return cv2.GaussianBlur(cv2.resize(f,(W,H))*2,(0,0),6)
FCL=F['closed']; FAB=_flow(FCL,dev); FBA=_flow(dev,FCL)
def face(t):
    if t<=1e-3: return FCL
    if t>=1-1e-3: return dev
    wa=cv2.remap(FCL,xx-t*FBA[...,0],yy-t*FBA[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    wb=cv2.remap(dev,xx-(1-t)*FAB[...,0],yy-(1-t)*FAB[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return (1-t)*wa+t*wb
def interior(c,base_peak):
    o=base_peak
    s=min(shadow_w(c),1.0); o=o*(1-s)+shA*s
    h=horns_w(c)
    if h>0: o=o*(1-h)+HORNS*h
    for bar,env in ((3,env3),(4,env4)):
        a=env(c)
        if a<=0: continue
        d=face(m3(c) if bar==3 else 1.0)
        if bar==4:
            k=lean(c); Mt=cv2.getRotationMatrix2D((528,1010),0,1+0.07*k); Mt[1,2]-=12*k                 # the same face, closer and higher
            d=cv2.warpAffine(d,Mt,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        o=o*(1-a)+d*a
    fb,fa=fogB_w(c),fogA_w(c)
    clear=1-0.6*max(env3(c),env4(c))*mouth
    o=o*(1-fb*clear)+fogB*fb*clear; o=o*(1-fa*clear)+fogA*fa*clear
    o=palm(o,c)
    return np.clip(o+refl,0,255)
# ---------------- light: breathes with each push, dims while the thing is at the glass ----------------
lightg=np.exp(-(np.hypot(xx-40,yy-40)/620)**2)[...,None]
dim=lambda c: 0.10*pose(c)+0.20*bell(c,150,196,10,12)+0.28*bell(c,HIT,HIT+1,1,5)
# dust in the beam: closed little paths, so the loop closes
rng=np.random.default_rng(7); ND=140
dx0=rng.uniform(0,400,ND); dy0=rng.uniform(0,520,ND); dax=rng.uniform(8,34,ND); day=rng.uniform(10,46,ND)
dkx=rng.integers(1,3,ND); dky=rng.integers(1,3,ND); dph=rng.uniform(0,6.28,(ND,3)); dr=rng.uniform(1.0,2.2,ND); db=rng.uniform(0.25,0.7,ND)
def beam_mask():
    l=B1.mean(2); m=np.clip((cv2.GaussianBlur(l,(0,0),30)-48)/50,0,1); m[:, 460:]=0; m[560:,:]=0
    return cv2.GaussianBlur(m,(0,0),25)
BEAM=beam_mask()
def dust(o,c):
    a=2*np.pi*c/N; add=np.zeros((600,480),np.float32)
    for k in range(ND):
        x=dx0[k]+dax[k]*np.sin(dkx[k]*a+dph[k,0]); y=dy0[k]+day[k]*np.sin(dky[k]*a+dph[k,1])+0.35*day[k]*np.sin(2*a+dph[k,2])
        tw=0.6+0.4*np.sin(3*a+dph[k,2]); xi,yi=int(round(x)),int(round(y))
        if 6<=xi<474 and 6<=yi<594:
            r=dr[k]; gx=np.exp(-((np.arange(xi-6,xi+7)-x)/r)**2); gy=np.exp(-((np.arange(yi-6,yi+7)-y)/r)**2)
            add[yi-6:yi+7,xi-6:xi+7]+=np.outer(gy,gx)*db[k]*tw
    add=add*BEAM[:600,:480]*(1-1.6*dim(c))
    o[:600,:480]+=add[...,None]*np.array([330.,285.,205.])
    return o
# the cradle's shadow on the wall, thrown down-right by the same light
SH=(46,58)
def cradle_shadow(o,c):
    l=o.mean(2); sil=((l>112)&(yy>50)&(yy<545)&(xx>250)|((l>112)&(yy>170)&(yy<545)&(xx>130)&(xx<=250))).astype(np.float32)
    sil=cv2.morphologyEx(sil,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    sh=cv2.GaussianBlur(cv2.warpAffine(sil,np.float32([[1,0,SH[0]],[0,1,SH[1]]]),(W,H)),(0,0),16)
    wall=np.clip((95-cv2.GaussianBlur(l,(0,0),2))/30,0,1)*(yy<640)            # only what is dark already: wall and shelf, never ivory, brain or brass
    return o*(1-0.34*(sh*wall)[...,None])
BASE=262
def pulse(c):
    if c<135:
        u=(c%45)/45.0; return (0.015,0.025,0.035)[int(c//45)]*np.sin(np.pi*min(u/0.8,1.0))**2
    if c<152: return 0.02*np.sin(np.pi*(c-135)/17.0)**2
    if c<HIT: return 0.014*np.sin(np.pi*(c-152)/7.0)**2                                   # fast and small while the window is dark
    return -0.06*bell(c,HIT+3,HIT+6,2,9)
_pk=lambda im: ((im[...,0]-im[...,1])>35).astype(np.float32)
def finish(o,c):
    a=pulse(c)
    if abs(a)>1e-4:
        Mt=np.float32([[1+0.6*a,0,-540*0.6*a],[0,1+a,-BASE*a]])                           # swells up out of the cradle, from its base
        w=cv2.warpAffine(o,Mt,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        m=cv2.GaussianBlur(np.maximum(_pk(o),_pk(w)),(0,0),2)[...,None]*brainm
        o=o*(1-m)+w*m
    t=c-b.DRIP
    if 0<t<14:
        y=1886+(0 if t<8 else 2.2*(t-8)**2); r=3+min(t,8)*0.7
        al=np.clip(1.2-np.hypot((xx-548)/r,(yy-y)/(r*1.5)),0,1)[...,None]*0.9
        o=o*(1-al)+np.array([70.,10.,14.])*al
    l=o.mean(2,keepdims=True); o=l+(o-l)*0.90
    return np.clip(o*np.array([0.97,0.98,1.02])*vig*0.96,0,255)
_pl=np.load('plate.npz'); PLATE=f32(_pl['rgb']); PLM=_pl['a'][...,None]
B8n=B8-refl; GL=M>0.5
def frame(c,fx=True):
    pw=pose(c); o=straighten(key_morph(pw))
    i=int(np.clip(np.searchsorted(KP,pw,side='right')-1,0,6)); t=float(np.clip((pw-KP[i])/(KP[i+1]-KP[i]),0,1))
    A=(1-t)*WA[i]+t*WA[i+1]
    peak=cv2.warpAffine(o,A.astype(np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    gain=np.array([peak[...,i][GL].mean()/B8n[...,i][GL].mean() for i in range(3)])            # the morph only sets the tone
    inn=interior(c,B8n*gain); Ai=cv2.invertAffineTransform(A).astype(np.float32)
    back=cv2.warpAffine(inn,Ai,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.warpAffine(M,Ai,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)[...,None]
    o=o*(1-m)+back*m
    o=fists(hand(o,pw),c,pw); o=o*(1-PLM)+PLATE*PLM
    if fx:
        o=o*(1-dim(c)*lightg); o=dust(o,c)
    o=finish(o,c); t=c-HIT
    if 0<=t<4:                                                                          # the whole board jumps with the blow
        dx,dy=((3,-4),(-3,3),(2,-2),(-1,1))[int(t)]
        o=cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return o
if __name__=='__main__':
    # python3 lullaby.py OUT FPS START k k k ...   frame k of a FPS render that starts at picture frame START (30 fps clock)
    out=sys.argv[1]; fps=float(sys.argv[2]); st=float(sys.argv[3]); os.makedirs(out,exist_ok=True)
    for k in [int(x) for x in sys.argv[4:]]:
        Image.fromarray(frame((st+k*30.0/fps)%N).astype(np.uint8)).save(f'{out}/f{k:03d}.png')
