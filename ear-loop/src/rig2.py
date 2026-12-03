"""ECHO CHAMBER rig v2 (master space 1449x2576), after the mechanical audit:
 - bell and lever one rigid body on one axle C (option A); yoke, post and pan bracket fixed
 - pan + brain + stirrup rock about the pan pin P; malleus and incus are rigid bones solved by IK
 - rope of constant length: for each pan angle the bell angle is solved so the rope neither stretches nor slacks
 - clapper: a damped pendulum driven by the bell, with strike and rebound; pulley turns by the rope's travel"""
import numpy as np, cv2, os
HERE=os.path.dirname(os.path.abspath(__file__)); Z=np.load(os.path.join(HERE,"..","build","stageA.npz"))
PL=Z['plate'].astype(np.float32); M=Z['master'].astype(np.float32); PR=Z['pressed'].astype(np.float32)
H,W=PL.shape[:2]
E0=np.array((760,586.)); J1=np.array((696,780.)); J2=np.array((474,966.)); F=np.array((500,1130.))
P=(696.,1500.); C=(680.,1837.); KP=np.array((996,1470.)); KL=np.array((1210,1830.)); PUL=np.array((1234,734.)); PR_=50.0
CLP=(684.,1905.)                                     # hung from the crown inside the bell                                     # the clapper hangs from inside the crown
def poly(pts):
    z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.array(pts,np.int32)],1); return z
def band(a,b,w):
    z=np.zeros((H,W),np.uint8); cv2.line(z,tuple(map(int,a)),tuple(map(int,b)),1,int(w)); return z
def disc(c,r):
    z=np.zeros((H,W),np.uint8); cv2.circle(z,tuple(map(int,c)),int(r),1,-1); return z
soft=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
lum=M.mean(axis=2); ivory=(lum>70)&(M[...,1]>0.80*M[...,0])&(M[...,0]-M[...,2]>18)
def clean(m,k=5):
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8); keep=np.zeros_like(m)
    for i in range(1,n):
        if st[i,4]>400: keep[lab==i]=1
    return keep
def fill(m):
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); z=np.zeros_like(m)
    cs=[c for c in cs if cv2.contourArea(c)>300]; cv2.drawContours(z,cs,-1,1,-1); return z
B1=(fill((band(E0,J1,60)>0)&ivory)|disc(J1,20)).astype(np.uint8)
B2=(fill((band(J1,J2,84)>0)&ivory)|disc(J2,20)).astype(np.uint8); B2[disc(J1,18)>0]=0
STI=fill((poly([(425,975),(545,975),(590,1150),(415,1150)])>0)&ivory)|disc(J2,10)
GC=np.load(os.path.join(HERE,"..","build","bones_gc.npz")); U=np.maximum(GC['B1'],GC['B2'])
def segd(a,b):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=b-a; t=np.clip(((xx-a[0])*v[0]+(yy-a[1])*v[1])/(v@v),0,1)
    return np.hypot(xx-(a[0]+t*v[0]),yy-(a[1]+t*v[1]))
d1,d2=segd(E0,J1),segd(J1,J2)
B1=((U>0)&(d1<=d2)).astype(np.uint8); B2=((U>0)&(d1>d2)).astype(np.uint8); B1[disc(J1,19)>0]=U[disc(J1,19)>0]
STI=GC['ST'].astype(np.uint8)
PLL=np.mean(PL,axis=2)
PAN=((PLL>66)&(poly([(320,995),(1150,995),(1150,1580),(320,1580)])>0)).astype(np.uint8)
PAN=cv2.morphologyEx(PAN,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); PAN=clean(PAN,9); PAN[(B2>0)|(B1>0)]=0
PAN[1555:]=0
cs,_=cv2.findContours(PAN,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); PAN=np.zeros_like(PAN); cv2.drawContours(PAN,cs,-1,1,-1)
PAN=cv2.dilate(PAN,np.ones((5,5),np.uint8)); PAN[STI>0]=0
KNOT=disc(KP,30)
BRACKET=poly([(660,1468),(734,1468),(734,1720),(660,1720)])
YOKE=poly([(640,1560),(745,1560),(745,1715),(905,1715),(905,1875),(845,1875),(845,1765),(535,1765),(535,1875),(455,1875),(455,1715),(640,1715)])
STATIC=np.maximum(BRACKET,YOKE)
CLM=np.maximum(cv2.ellipse(np.zeros((H,W),np.uint8),(684,2188),(36,50),0,0,360,1,-1), poly([(668,2070),(700,2070),(700,2160),(668,2160)]))
CLAP=soft(CLM,1.1)
BM=cv2.inpaint(M.astype(np.uint8),cv2.dilate(CLM,np.ones((9,9),np.uint8)),7,cv2.INPAINT_TELEA).astype(np.float32)   # the bell without its clapper
BELL=(Z['bell_a'].astype(np.float32)/255)*(1-soft(cv2.dilate(CLM,np.ones((5,5),np.uint8))*(np.mgrid[0:H,0:W][0]>2150),1.5))
PULLEY=disc(PUL,PR_-3)
# underlay: the plate with everything that moves inpainted, so a rotation never shows a hole
hole=cv2.dilate(np.maximum.reduce([PAN,B1,B2,STI,KNOT]),np.ones((9,9),np.uint8))
_eb=cv2.dilate(B1,np.ones((23,23),np.uint8)); _eb[800:]=0; hole=np.maximum(hole,_eb)      # inside the ear the bone's edge and shadow go too: left in, they showed as red hairs beside the moving bone
sm=cv2.resize(PL.astype(np.uint8),(W//2,H//2),interpolation=cv2.INTER_AREA); hs=cv2.resize(hole,(W//2,H//2),interpolation=cv2.INTER_NEAREST)
inp=cv2.resize(cv2.inpaint(sm,hs,15,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
grain=(PL-cv2.GaussianBlur(PL,(0,0),3))[260:900,140:330]                         # wood grain from the left wall
reps=np.tile(grain,(H//grain.shape[0]+1,W//grain.shape[1]+1,1))[:H,:W]
_gw=np.clip((np.mgrid[0:H,0:W][0]-780)/60.0,0,1).astype(np.float32)[...,None]                     # wood grain only on the wood, not on skin
UNDER=PL*(1-hole[...,None])+(inp+reps*0.9*_gw)*hole[...,None]
SPR={k:soft(v,1.1) for k,v in dict(B1=B1,B2=B2,STI=STI,PAN=PAN,KNOT=KNOT,STATIC=STATIC,PULLEY=PULLEY).items()}
def R(c,deg): return cv2.getRotationMatrix2D((float(c[0]),float(c[1])),deg,1.0)
def tp(Mx,p): return np.array([Mx[0,0]*p[0]+Mx[0,1]*p[1]+Mx[0,2],Mx[1,0]*p[0]+Mx[1,1]*p[1]+Mx[1,2]])
def warp(img,Mx,inter=cv2.INTER_CUBIC): return cv2.warpAffine(img,Mx,(W,H),flags=inter,borderMode=cv2.BORDER_CONSTANT)
def over(b,col,a): return b*(1-a[...,None])+col*a[...,None]
def rigid(a0,b0,a1,b1):
    """the rotation+translation mapping segment a0b0 onto a1b1"""
    ang=np.degrees(np.arctan2(*(b1-a1)[::-1])-np.arctan2(*(b0-a0)[::-1]))
    Mx=cv2.getRotationMatrix2D((float(a0[0]),float(a0[1])),-ang,1.0); Mx[:,2]+=a1-a0; return Mx
# ---- rope geometry
def tangent(Q,side):
    v=Q-PUL; d=np.hypot(*v); phi=np.arctan2(v[1],v[0]); b=np.arccos(PR_/d)
    pts=[PUL+PR_*np.array([np.cos(phi+s*b),np.sin(phi+s*b)]) for s in (1,-1)]
    return min(pts,key=lambda p:p[0]) if side=="L" else max(pts,key=lambda p:p[0])
def rope_len(kp,kl):
    tl,tr=tangent(kp,"L"),tangent(kl,"R")
    a1=np.arctan2(*(tl-PUL)[::-1]); a2=np.arctan2(*(tr-PUL)[::-1]); arc=(a2-a1)%(2*np.pi)
    return np.hypot(*(kp-tl))+np.hypot(*(kl-tr))+PR_*arc, np.hypot(*(kp-tl))
L0,LEFT0=rope_len(KP,KL)
def bell_angle(alpha):
    kp=tp(R(P,alpha),KP); lo,hi=-20.0,20.0
    for _ in range(40):
        m=(lo+hi)/2; L,_=rope_len(kp,tp(R(C,m),KL))
        if L>L0: lo=m
        else: hi=m
    return (lo+hi)/2
def draw_rope(img,pts,w=19):
    pts=np.array(pts,np.float32); lay=np.zeros((H,W),np.float32); col=np.zeros_like(img)
    cv2.polylines(lay,[pts.astype(np.int32)],False,1.0,w,cv2.LINE_AA); cv2.polylines(col,[pts.astype(np.int32)],False,(206,172,124),w,cv2.LINE_AA)
    acc=0.0
    for i in range(len(pts)-1):
        p0,p1=pts[i],pts[i+1]; v=p1-p0; L=float(np.hypot(*v))
        if L<0.5: continue
        u=v/L; n=np.array([-u[1],u[0]])
        cv2.line(col,tuple((p0+n*w*0.33).astype(int)),tuple((p1+n*w*0.33).astype(int)),(128,98,66),4,cv2.LINE_AA)
        cv2.line(col,tuple((p0-n*w*0.2).astype(int)),tuple((p1-n*w*0.2).astype(int)),(232,204,160),2,cv2.LINE_AA)
        t=(-acc)%(w*0.62)
        while t<L:
            c=p0+u*t; a=c-n*w*0.48-u*w*0.28; b=c+n*w*0.48+u*w*0.28
            cv2.line(col,tuple(a.astype(int)),tuple(b.astype(int)),(120,90,58),2,cv2.LINE_AA); t+=w*0.62
        acc+=L
    lay=cv2.GaussianBlur(lay,(0,0),0.9); col=cv2.GaussianBlur(col,(0,0),0.7)
    sh=cv2.GaussianBlur(np.roll(np.roll(lay,7,0),6,1),(0,0),4); img=img*(1-0.38*sh[...,None])
    return over(img,col,lay)
BRW=None; BRC=np.array((696.,1440.),np.float32)
def pose(alpha=0.0, clap=0.0, press=None, free=0.0, swell=0.0, shiver=0.0):
    """alpha: pan angle in degrees (negative = the stirrup's side down); clap: clapper angle relative to the bell"""
    if press is None: press=float(np.clip(alpha/3.5,0,1))
    th_t=bell_angle(alpha); th=th_t+free; MP=R(P,alpha); MC=R(C,th)
    img=UNDER.copy()
    # eardrum: one membrane, pulled by the one bone. Its rays follow the bone's tip (e0) and gather toward it when
    # pressed; shaded deeper. (The pressed drawing has its own bone in another place: cross-fading it showed two.)
    e0_=E0+0.5*(tp(MP,J2)-J2); dv=e0_-E0
    if press>0 or np.hypot(*dv)>0.2:
        x0,y0,x1,y1=735-110,535-110,735+110,535+110
        gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
        w=np.clip(1-((gx-735)**2+(gy-535)**2)/(92.0**2),0,1)**1.5; k=0.10*press
        mx=(gx-w*dv[0]+w*k*(gx-E0[0])).astype(np.float32); my=(gy-w*dv[1]+w*k*(gy-E0[1])).astype(np.float32)
        img[y0:y1,x0:x1]=cv2.remap(img,mx,my,cv2.INTER_LINEAR)*(1-0.16*press*w[...,None])
    # pulley turns by the left strand's travel
    _,left=rope_len(tp(MP,KP),tp(MC,KL)); pang=np.degrees((left-LEFT0)/PR_)
    img=over(img,warp(M,R(PUL,pang)),warp(SPR['PULLEY'],R(PUL,pang),cv2.INTER_LINEAR))
    # bell: shadow, clapper, body+lever (one body on the axle), then the fixed yoke
    sh=cv2.GaussianBlur(np.roll(np.roll(warp(BELL,MC,cv2.INTER_LINEAR),22,0),16,1),(0,0),14); img*= (1-0.33*sh[...,None])
    cp=tp(MC,CLP); MK=R(cp,clap)@np.vstack([MC,[0,0,1]])
    img=over(img,warp(M,MK),warp(CLAP,MK,cv2.INTER_LINEAR))
    img=over(img,warp(BM,MC),warp(BELL,MC,cv2.INTER_LINEAR))
    # pan + brain + stirrup + knot on the pan pin
    pan_a=np.maximum.reduce([SPR['PAN'],SPR['STI'],SPR['KNOT']])
    pan_c=PL*(1-SPR['KNOT'][...,None])+M*SPR['KNOT'][...,None]
    if swell>0 and BRW is not None:                       # the brain swells from its seat on the pan; nothing is uncovered
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); k=swell*BRW
        mx=(xx-k*(xx-BRC[0])).astype(np.float32); my=(yy-k*1.5*(yy-BRC[1])).astype(np.float32)
        pan_c=cv2.remap(pan_c,mx,my,cv2.INTER_LINEAR); pan_a=cv2.remap(pan_a,mx,my,cv2.INTER_LINEAR)
    img=over(img,warp(pan_c,MP),warp(pan_a,MP,cv2.INTER_LINEAR))
    img=over(img,M,SPR['STATIC'])
    # bones: J2 rides on the pan; J1 from two circles (malleus about the eardrum pin, incus to J2)
    j2=tp(MP,J2); e0=E0+0.5*(j2-J2)                  # the eardrum gives half the stirrup's travel (it is pressed in, then springs back)
    l1=np.hypot(*(J1-E0)); l2=np.hypot(*(J1-J2)); d=np.hypot(*(j2-e0))
    if d < 1.0:
        raise RuntimeError("ear linkage: eardrum and stirrup coincide (pan %.2f deg)" % alpha)
    a=(l1*l1-l2*l2+d*d)/(2*d); h2=l1*l1-a*a
    if h2 < -1.0:
        raise RuntimeError("ear linkage: the two circles miss by %.1f px (pan %.2f deg)" % ((-h2) ** 0.5, alpha))
    h=np.sqrt(max(h2,0.0)); base=e0+a*(j2-e0)/d; perp=np.array([-(j2-e0)[1],(j2-e0)[0]])/d
    j1=min([base+h*perp,base-h*perp],key=lambda p:np.hypot(*(p-J1))); gap=abs(np.hypot(*(j2-j1))-l2)
    if gap > 1.0:
        raise RuntimeError("ear linkage: incus length is off by %.2f px (pan %.2f deg)" % (gap, alpha))
    M1=rigid(E0,J1,e0,j1); M2=rigid(J1,J2,j1,j1+(j2-j1)*l2/np.hypot(*(j2-j1)))
    img=over(img,warp(M,M2),warp(SPR['B2'],M2,cv2.INTER_LINEAR))
    img=over(img,warp(M,M1),warp(SPR['B1'],M1,cv2.INTER_LINEAR))
    # rope over the pulley
    kp=tp(MP,KP); kl=tp(MC,KL); tl,tr=tangent(kp,"L"),tangent(kl,"R")
    a1=np.arctan2(*(tl-PUL)[::-1]); a2=a1+((np.arctan2(*(tr-PUL)[::-1])-a1)%(2*np.pi))
    arc=[PUL+PR_*np.array([np.cos(t),np.sin(t)]) for t in np.linspace(a1,a2,14)]
    L,_=rope_len(kp,kl)
    if L > L0 + 1.0:
        raise RuntimeError("ear rope stretches by %.1f px (pan %.2f deg, bell %.2f deg)" % (L - L0, alpha, th))
    slack=max(L0-L,0.0)
    seg=[tr+(kl-tr)*t for t in np.linspace(0,1,16)]
    if slack>0.5:                                         # spare rope hangs: straight down from the pulley, a loop below the knot
        target=np.hypot(*(kl-tr))+slack; ts=np.linspace(0,1,28)[:,None]
        def bez(d):
            p1=np.array([tr[0],kl[1]+d]); p2=np.array([kl[0]+0.35*d,kl[1]+d])
            return (1-ts)**3*tr+3*(1-ts)**2*ts*p1+3*(1-ts)*ts**2*p2+ts**3*kl
        ln=lambda q: float(np.hypot(*np.diff(q,axis=0).T).sum())
        a_,b_=0.0,400.0
        for _ in range(30):
            m_=(a_+b_)/2
            if ln(bez(m_))<target: a_=m_
            else: b_=m_
        seg=list(bez(a_))
    left=[kp+(tl-kp)*t for t in np.linspace(0,1,12)]
    if shiver:                                            # the sound passing shakes the long strand
        v=tl-kp; n=np.array([-v[1],v[0]])/np.hypot(*v)
        left=[p+n*shiver*np.sin(np.pi*t)*np.sin(3*np.pi*t) for p,t in zip(left,np.linspace(0,1,12))]
    img=draw_rope(img,left[:-1]+arc+seg[1:])
    hub=soft(disc(PUL,21),1.0); img=over(img,warp(M,R(PUL,pang)),hub)
    return img, dict(j1move=float(np.hypot(*(j1-J1))),e0move=float(np.hypot(*(e0-E0))),gap=gap,slack=slack,theta=th,j1=j1,j2=j2,pulley=pang)
