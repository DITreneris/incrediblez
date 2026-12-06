# AUTOPILOT: one clock drives everything. frame(c) for any c in [0,225) (30 fps), fractional allowed.
import numpy as np, cv2
from PIL import Image
from paths import data, build
from PIL import Image
import rig as R, brain as BRN
H,W=1920,1080; yy,xx=R.yy,R.xx; B=R.B
from timeline import N, ss, bump, g, XF, XB, YG, D, BELT_PER_CYCLE, BALL, HEEL, rot, foot, lift, phases, arm_angle, CAX, CR, crank_pin, brain_state
assert YG==R.A0[1]
# ---------------- belt, rollers, sprocket, chain ----------------
PT=BELT_PER_CYCLE                                    # the top run's texture repeats once per cycle (416.7 px): six times a loop
smp=B[1346:1404,240:240+int(np.ceil(PT/2))+1]; topstrip=np.concatenate([smp,smp[:,::-1]],1)
PBOT=BELT_PER_CYCLE; _w=int(np.ceil(PBOT)); bsm=B[1508:1588,230:230+_w].copy(); fade=np.linspace(0,1,40)[None,:,None]; bsm[:,-40:]=bsm[:,-40:]*(1-fade)+B[1508:1588,190:230]*fade   # clear of both rollers
def run(o,y0,y1,x0,x1,tex,P,shift):
    xs=((np.arange(x0,x1)-x0+shift)%P).astype(np.float32); ys=np.arange(y1-y0,dtype=np.float32)
    mx,my=np.meshgrid(xs,ys); t=cv2.remap(tex,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    m=np.ones((y1-y0,x1-x0),np.float32); m[:, :12]=np.linspace(0,1,12); m[:,-12:]=np.linspace(1,0,12)
    o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-m[...,None])+t*m[...,None]; return o
RC={'L':(125.0,1490.0),'R':(760.0,1490.0)}; RR=96; REFF=BELT_PER_CYCLE*6/(2*np.pi*4)     # four turns a loop
stand=np.zeros((H,W),np.uint8)
for (cx,cy),(x0,x1) in ((RC['L'],(98,156)),(RC['R'],(730,792))):
    stand[int(cy):1615,x0:x1]=1
    cv2.circle(stand,(int(cx),int(cy)),21,1,-1)
STAND=cv2.GaussianBlur(stand.astype(np.float32),(0,0),1.0)[...,None]
# each roller's face without its stand: in polar coordinates the stand is a band of angles; fill it from the angles beside it
def clean_face(cx,cy):
    R=int(RR+4); pol=cv2.warpPolar(B,(R,720),(cx,cy),R,cv2.WARP_POLAR_LINEAR)        # rows: angle (0.5 deg), cols: radius
    st=cv2.warpPolar(stand.astype(np.float32),(R,720),(cx,cy),R,cv2.WARP_POLAR_LINEAR)>0.5
    out=pol.copy()
    for r in range(R):
        bad=st[:,r]
        if bad.any() and (~bad).any():
            good=np.where(~bad)[0]; idx=np.where(bad)[0]
            for ch in range(3): out[idx,r,ch]=np.interp(idx,good,pol[good,r,ch],period=720)
    return cv2.warpPolar(out,(W,H),(cx,cy),R,cv2.WARP_POLAR_LINEAR|cv2.WARP_INVERSE_MAP)
FACES={k:clean_face(*v) for k,v in RC.items()}
def rollers(o,dist):
    a=np.degrees(dist/REFF)                       # top of the belt moves left: the rollers turn counter-clockwise
    for k,(cx,cy) in RC.items():
        M=cv2.getRotationMatrix2D((cx,cy),a,1.0); r=cv2.warpAffine(FACES[k],M,(W,H),flags=cv2.INTER_LINEAR)
        disc=np.clip((RR-np.hypot(xx-cx,yy-cy))/2,0,1)[...,None]; o=o*(1-disc)+r*disc
    return o*(1-STAND)+B*STAND
CU=np.load(data('chain_unroll.npz')); X,Y,nx,ny,i0,i1=[CU[k] for k in ('X','Y','nx','ny','i0','i1')]; strip=CU['strip']
PC=float(i1-i0); ctex=strip[int(i0):int(i1)].copy(); fz=np.linspace(0,1,20)[:,None,None]; ctex[-20:]=ctex[-20:]*(1-fz)+strip[int(i0)-20:int(i0)]*fz
lumc=ctex.mean(2); wallc=np.median(lumc[:,[0,1,2,-3,-2,-1]],1,keepdims=True)
calpha=np.clip((lumc-wallc-6)/22,0,1); calpha[:,12:21]=np.maximum(calpha[:,12:21],0.55)
CHAIN_PER_LOOP=PC*5                              # 1230 px: the sprocket's four turns at r 49
TT=np.arange(-16,17,dtype=np.float32)
def chain(o,cdist):
    # paint the chain texture back along the curve, shifted toward the drum by cdist
    Lc=len(X); s=np.arange(Lc,dtype=np.float32)
    u=((s+cdist)%PC).astype(np.float32)
    mx,my=np.meshgrid(np.arange(33,dtype=np.float32),u)
    tex=cv2.remap(ctex,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); al=cv2.remap(calpha,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    px=(X[:,None]+nx[:,None]*TT[None,:]); py=(Y[:,None]+ny[:,None]*TT[None,:])
    acc=np.zeros((H,W,3),np.float32); wa=np.zeros((H,W),np.float32); cnt=np.zeros((H,W),np.float32)
    ix=np.round(px).astype(int).ravel(); iy=np.round(py).astype(int).ravel(); ok=(ix>=0)&(ix<W)&(iy>=0)&(iy<H)
    np.add.at(acc,(iy[ok],ix[ok]),(tex*al[...,None]).reshape(-1,3)[ok]); np.add.at(wa,(iy[ok],ix[ok]),al.ravel()[ok]); np.add.at(cnt,(iy[ok],ix[ok]),1)
    a=np.where(cnt>0,wa/np.maximum(cnt,1),0); col=acc/np.maximum(wa,1e-4)[...,None]
    a=cv2.GaussianBlur(a,(0,0),0.6); col=cv2.GaussianBlur(col,(0,0),0.6)
    return o*(1-a[...,None])+col*a[...,None]
# ---------------- the frame ----------------
PL=R.PL
import arms as ARM
# ---------------- crank: the pin orbits once a stride; the rod slides in its sleeve (measured: 21 px of play) --------
_ax=(R.BARLOW0-R.PIN0)/np.hypot(*(R.BARLOW0-R.PIN0)); _t=((R.xx-R.PIN0[0])*_ax[0]+(R.yy-R.PIN0[1])*_ax[1])/np.hypot(*(R.BARLOW0-R.PIN0))
ROD_TOP=R.BR*np.clip((0.62-_t)/0.06,0,1); ROD_BOT=R.BR*np.clip((_t-0.36)/0.04,0,1)
_bz=R.B[780:880,380:480].reshape(-1,3); BRASS=_bz[(_bz[:,0]>150)&(_bz[:,1]>110)&(_bz[:,2]<95)].mean(0)
def crank_arm(o,P,shade=1.0):
    m=np.zeros(o.shape[:2],np.uint8); cv2.line(m,tuple((CAX*4).astype(int)),tuple((P*4).astype(int)),1,52,cv2.LINE_AA,shift=2)
    cv2.circle(m,tuple((CAX*4).astype(int)),4*13,1,-1,cv2.LINE_AA,shift=2); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),0.8)
    d=np.hypot(R.xx-CAX[0],R.yy-CAX[1]); lit=np.clip(1.15-0.35*(R.yy-(CAX[1]-14))/40,0.6,1.2)
    col=BRASS[None,None,:]*lit[...,None]*shade
    o=o*(1-m[...,None])+col*m[...,None]
    cap=cv2.GaussianBlur((d<6).astype(np.float32),(0,0),0.8)[...,None]; ring=cv2.GaussianBlur(((d>=10)&(d<13)).astype(np.float32),(0,0),0.8)[...,None]
    o=o*(1-ring*0.55)                                           # a dark seam round the axle boss
    return o*(1-cap)+BRASS*1.35*shade*cap
def M_seg(a0,a1,b0,b1):                       # rigid: point a0 -> b0, direction a0->a1 turned to b0->b1
    da=np.arctan2(*(a1-a0)[::-1]); db=np.arctan2(*(b1-b0)[::-1]); t=db-da; c,s_=np.cos(t),np.sin(t)
    Rm=np.array([[c,-s_],[s_,c]]); return np.c_[Rm,b0-Rm@a0]
def rod(o,Mt,p,shade=1.0):
    P=crank_pin(p); L=Mt[:,:2]@R.BARLOW0+Mt[:,2]
    Mb=M_seg(R.BARLOW0,R.PIN0,L,P); Mtop=M_seg(R.PIN0,R.BARLOW0,P,L)
    src=R.B*shade
    for M,m in ((Mb,ROD_BOT),(Mtop,ROD_TOP)):
        a=R.warp(m,M)[...,None]; o=o*(1-a)+R.warp(src,M)*a
    return o
def frame(c):
    c=c%N; gc=g(c); dist=BELT_PER_CYCLE*gc
    o=PL.copy()
    o=rollers(o,dist)
    o=run(o,1508,1588,212,672,bsm,PBOT,-dist)              # the return run goes the other way, between the rollers
    o=run(o,1346,1404,96,738,topstrip,PT,dist)
    pn,pf=phases(c); lf=lift(c)
    An,phn=foot(pn,lf); Af,phf=foot(pf,lf)
    o,Mtf,_=R.draw_leg(o,Af,phf,0.74)
    o,Mtn,_=R.draw_leg(o,An,phn)
    a=R.HEM[...,None]; o=o*(1-a)+PL*a
    o=crank_arm(o,crank_pin(pf),0.74); o=rod(o,Mtf,pf,0.74)
    o=crank_arm(o,crank_pin(pn)); o=rod(o,Mtn,pn)
    o=chain(o,CHAIN_PER_LOOP*gc/6.0)
    th=arm_angle(c); thl=arm_angle(c-1)
    o=ARM.draw(o,th,thl,-th,-thl)
    h,sq=brain_state(c)
    base=o.copy(); m=BRN.reg[...,None]; base=base*(1-m)+BRN.clean*m
    ins=BRN.inside[...,None]; base=base*(1-ins)+BRN.clean*ins
    o=BRN.put(base,h,sq,tilt=-0.15*h)
    return np.clip(o,0,255)
if __name__=='__main__':
    import sys, os
    out=sys.argv[1]; fps=float(sys.argv[2]); os.makedirs(out,exist_ok=True)
    for k in [int(x) for x in sys.argv[3:]]:
        Image.fromarray(frame(k*30.0/fps).astype(np.uint8)).save(f'{out}/f{k:03d}.png')
