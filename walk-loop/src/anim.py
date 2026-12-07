# AUTOPILOT: one clock drives everything. frame(c) for any c in [0,225) (30 fps), fractional allowed.
import numpy as np
import prop as PROP, cv2
from PIL import Image
from paths import data, build
from PIL import Image
import rig as R, brain as BRN
H,W=1920,1080; yy,xx=R.yy,R.xx; B=R.B
from timeline import N, ss, bump, g, XF, XB, YG, D, BELT_PER_CYCLE, BALL, HEEL, rot, foot, lift, phases, arm_angle, CAX, CR, crank_pin, brain_state, prop_angle, PUFFS, PUFF_LIFE, PUFF_REACH, foot_at, belt, brain_dx, TEASE_PUFF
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
import chainloop as CL
IDL=CL.make_idler(B)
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
_out=lambda k:(np.hypot(xx-RC[k][0],yy-RC[k][1])>RR+2)[...,None]
FACES={k:np.where(_out(k),B,np.nan_to_num(v)).astype(np.float32) for k,v in FACES.items()}   # warpPolar leaves memory junk outside the disc
# the right roller carries the drawn sprocket and a stub of the old chain: rebuild its face as rings (each radius its
# median round the turn, stand excluded), and turn the sprocket's own iron, cut out once, on top of it
def ring_face(cx,cy):
    R=int(RR+4); pol=cv2.warpPolar(B,(R,720),(cx,cy),R,cv2.WARP_POLAR_LINEAR)
    st=cv2.warpPolar(stand.astype(np.float32),(R,720),(cx,cy),R,cv2.WARP_POLAR_LINEAR)>0.5
    ch=cv2.warpPolar(cv2.dilate(np.load(build('chain_mask.npy')).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32),(R,720),(cx,cy),R,cv2.WARP_POLAR_LINEAR)>0.3
    out=pol.copy()
    for r in range(R):
        ok=~st[:,r]&~ch[:,r]
        if ok.sum()>20: out[:,r]=np.median(pol[ok,r],0)
    o_=cv2.warpPolar(out,(W,H),(cx,cy),R,cv2.WARP_POLAR_LINEAR|cv2.WARP_INVERSE_MAP); return np.where((np.hypot(xx-cx,yy-cy)>RR+2)[...,None],B,o_)
def _rings_plus_grain(k,grain):
    cx,cy=RC[k]; rf=np.nan_to_num(ring_face(cx,cy)); rr=np.hypot(xx-cx,yy-cy)
    hp=np.clip(grain-cv2.GaussianBlur(grain,(0,0),2.5),-14,14)
    hp=hp*np.clip((rr-26)/6,0,1)[...,None]                      # no grain across the hub
    ang=np.degrees(np.arctan2(yy-cy,xx-cx)); hp=hp*np.clip((np.abs(ang-90)-24)/14,0,1)[...,None]   # nor where the stand was filled in
    return np.clip(np.where((rr>RR+2)[...,None],B,rf+hp),0,255).astype(np.float32)
_LR=cv2.warpAffine(FACES['L'],np.float32([[1,0,RC['R'][0]-RC['L'][0]],[0,1,RC['R'][1]-RC['L'][1]]]),(W,H))
FACES['R']=_rings_plus_grain('R',_LR); FACES['L']=_rings_plus_grain('L',FACES['L'])   # rings: no seam, no stub; fine grain shows the turn
FACES={k:np.nan_to_num(v) for k,v in FACES.items()}
def rollers(o,dist):
    a=np.degrees(dist/REFF)                       # top of the belt moves left: the rollers turn counter-clockwise
    for k,(cx,cy) in RC.items():
        M=cv2.getRotationMatrix2D((cx,cy),a,1.0); r=cv2.warpAffine(FACES[k],M,(W,H),flags=cv2.INTER_LINEAR)
        disc=np.clip((RR-np.hypot(xx-cx,yy-cy))/2,0,1)[...,None]; o=o*(1-disc)+r*disc
    o=o*(1-STAND)+B*STAND
    M=cv2.getRotationMatrix2D((56,56),float(a*REFF/49.0),1.0); M[0,2]+=RC['R'][0]-56; M[1,2]+=RC['R'][1]+(-6)-56   # the sprocket, turning with the chain
    sp=cv2.warpAffine(IDL[0],M,(W,H)); sa=cv2.warpAffine(IDL[1],M,(W,H))[...,None]
    return np.nan_to_num(o*(1-sa)+sp*sa)
CU=np.load(data('chain_unroll.npz')); X,Y,nx,ny,i0,i1=[CU[k] for k in ('X','Y','nx','ny','i0','i1')]; strip=CU['strip']
PC=float(i1-i0); ctex=strip[int(i0):int(i1)].copy(); fz=np.linspace(0,1,20)[:,None,None]; ctex[-20:]=ctex[-20:]*(1-fz)+strip[int(i0)-20:int(i0)]*fz
lumc=ctex.mean(2); wallc=np.median(lumc[:,[0,1,2,-3,-2,-1]],1,keepdims=True)
calpha=np.clip((lumc-wallc-6)/22,0,1); calpha[:,12:21]=np.maximum(calpha[:,12:21],0.55)
import chainloop as CL
_kL=round(CL.LOOP/PC)*PC/CL.LOOP                    # the loop holds a whole number of texture repeats
CHAIN_PER_LOOP=PC*5                              # 1230 px: the sprocket's four turns at r 49
TT=np.arange(-16,17,dtype=np.float32)
def chain(o,cdist,X=X,Y=Y,nx=nx,ny=ny,shade=1.0,hide=None):
    # paint the chain texture back along the curve, shifted toward the drum by cdist
    Lc=len(X); s=np.arange(Lc,dtype=np.float32)*(_kL if hide is not None else 1.0)
    u=((s+cdist)%PC).astype(np.float32)
    mx,my=np.meshgrid(np.arange(33,dtype=np.float32),u)
    tex=cv2.remap(ctex,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); al=cv2.remap(calpha,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    if hide is not None: al=al*hide[:,None]
    px=(X[:,None]+nx[:,None]*TT[None,:]); py=(Y[:,None]+ny[:,None]*TT[None,:])
    acc=np.zeros((H,W,3),np.float32); wa=np.zeros((H,W),np.float32); cnt=np.zeros((H,W),np.float32)
    ix=np.round(px).astype(int).ravel(); iy=np.round(py).astype(int).ravel(); ok=(ix>=0)&(ix<W)&(iy>=0)&(iy<H)
    np.add.at(acc,(iy[ok],ix[ok]),(tex*al[...,None]).reshape(-1,3)[ok]); np.add.at(wa,(iy[ok],ix[ok]),al.ravel()[ok]); np.add.at(cnt,(iy[ok],ix[ok]),1)
    a=np.where(cnt>0,wa/np.maximum(cnt,1),0); col=acc/np.maximum(wa,1e-4)[...,None]
    a=cv2.GaussianBlur(a,(0,0),0.6); col=cv2.GaussianBlur(col,(0,0),0.6)
    return o*(1-a[...,None])+col*shade*a[...,None]
# the return run: the loop comes back off the sprocket's right side and up to the drum, slack, moving the other way
def return_run(c):
    p0=np.array([743.,1535.]); p1=np.array([452.,885.]); n=int(np.hypot(*(p1-p0))); t=np.linspace(0,1,n)[:,None]
    d=(p1-p0)/np.hypot(*(p1-p0)); nrm=np.array([d[1],-d[0]])                       # hangs away from the taut run
    sag=10+5*bump(c)*np.sin(2*np.pi*c/5.0)                                         # it whips when the legs take off
    P=p0+(p1-p0)*t+nrm[None,:]*(sag*np.sin(np.pi*t)**1.2)
    g_=np.gradient(P,axis=0); g_/=np.hypot(g_[:,0],g_[:,1])[:,None]
    return P[:,0].astype(np.float32),P[:,1].astype(np.float32),(-g_[:,1]).astype(np.float32),g_[:,0].astype(np.float32)
# ---------------- the drum's two wheels, seen edge-on: rivets ride round the rims with the axle ----------------
WHEELS=((331,363),(393,425)); WCY,WR=813.0,50.0; NRIV=6
def wheels(o,turns):
    for x0,x1 in WHEELS:
        for i in range(NRIV):
            a=2*np.pi*(turns+i/NRIV); z=np.cos(a)
            if z<=0.12: continue                                                    # on the far side
            y=WCY+WR*np.sin(a); h=max(1.0,3.2*z)
            y0=int(round(y-h)); y1=int(round(y+h))+1
            band=o[y0:y1,x0+3:x1-3]; k=0.55*z
            o[y0:y1,x0+3:x1-3]=band*(1-k)+np.float32([40,26,12])*k
            o[y0-1:y0,x0+3:x1-3]=o[y0-1:y0,x0+3:x1-3]*(1-0.35*z)+np.float32([235,200,130])*0.35*z   # a glint on the rivet's edge
    return o
# ---------------- weight: the body is lowest as a heel lands, highest over the straight leg; twice a stride ----------------
# only he moves, not the niche: his cut-out (data/body_mask.npy) rides the bob, the thighs stretch below the hem, the feet stay
_BM=cv2.GaussianBlur(np.load(data('body_mask.npy')).astype(np.float32),(0,0),3.0)
_BW=np.maximum(_BM,0)*np.clip((1150-R.yy)/150,0,1)
_BW=np.maximum(_BW,np.clip((1150-R.yy)/150,0,1)*(R.yy>1000)*np.clip((R.xx-150)/40,0,1)*np.clip((760-R.xx)/40,0,1))
def body_dy(c): return (3.0+2.0*bump(c))*np.cos(4*np.pi*phases(c)[0])
HIP_Y=930.0
def bob(o,c):
    dy=body_dy(c); th=np.radians(1.0)*bump(c)                          # the legs run off with him: he leans back 1 degree, face calm
    sx=R.xx+th*np.clip(HIP_Y-R.yy,0,None)*_BW
    return cv2.remap(o.astype(np.float32),sx.astype(np.float32),(R.yy-dy*_BW).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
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
# ======== title and maker's plate (one layer, identical on every frame) ======================================
import plate_title_lib as PTL
from PIL import ImageDraw
TITLE_C=(812,545)
def _title_mask():
    ink=Image.new("L",(W,H),0); d=ImageDraw.Draw(ink); f=PTL.font(46,"Black")
    w=sum(d.textlength(ch,font=f)*1.06 for ch in "AUTOPILOT."); PTL.tracked(d,(int(TITLE_C[0]-w/2),TITLE_C[1]),"AUTOPILOT.",f,255,0.06)
    return np.asarray(ink,np.float32)/255
TI=_title_mask(); _ys,_xs=np.where(TI>0.1); TBOX=(_xs.min()-30,_ys.min()-24,_xs.max()+30,_ys.max()+26)
_blk=np.zeros((H,W),np.float32); _blk[TBOX[1]:TBOX[3],TBOX[0]:TBOX[2]]=1; _blk=cv2.GaussianBlur(_blk,(0,0),26)[...,None]
_sh=cv2.GaussianBlur(np.roll(np.roll(TI,3,0),3,1),(0,0),1.3)[...,None]*0.85; _ti=cv2.GaussianBlur(TI,(0,0),0.5)[...,None]
def title(o):                                                          # frames here are RGB
    o=o*(1-_blk*0.42); o=o*(1-_sh)+np.float32([28,18,9])*_sh
    return o*(1-_ti)+np.float32([226,198,140])*_ti
PLATE_BOX=(408,1628,588,1658)
def plate(o): return PTL.maker_plate(o.copy(),box=PLATE_BOX,text="PROMPTANATOMY.APP")   # the plate library works in RGB, as these frames do
def frame(c):
    c=c%N; gc=g(c); dist=belt(c)
    o=PL.copy()
    o=rollers(o,dist)
    o=run(o,1508,1588,212,672,bsm,PBOT,-dist)              # the return run goes the other way, between the rollers
    o=run(o,1346,1404,96,738,topstrip,PT,dist)
    pn,pf=phases(c); lf=lift(c)
    An,phn=foot_at(c,0); Af,phf=foot_at(c,1)
    o,Mtf,_=R.draw_leg(o,Af,phf,0.74)
    o,Mtn,_=R.draw_leg(o,An,phn)
    a=R.HEM[...,None]; o=o*(1-a)+PL*a
    o=crank_arm(o,crank_pin(pf),0.74); o=rod(o,Mtf,pf,0.74)
    o=crank_arm(o,crank_pin(pn)); o=rod(o,Mtn,pn)
    o=wheels(o,gc)
    cd=CHAIN_PER_LOOP*gc/6.0
    o=CL.draw_idler(o,R.B,IDL[0],IDL[1],-cd/(CL.RI))
    _wx,_wy=CL.whip([c-t-PUFF_REACH for t in PUFFS+[TEASE_PUFF]])
    o=chain(o,-cd*_kL,_wx,_wy,CL.NX,CL.NY,hide=CL.HIDE)
    th=arm_angle(c); thl=arm_angle(c-1)
    o=ARM.draw(o,th,thl,-th,-thl)
    for t in PUFFS+[TEASE_PUFF]: o=PROP.hem(o,c-t)
    for t in PUFFS: o=PROP.puff(o,c-t,PUFF_LIFE)
    o=PROP.puff(o,c-TEASE_PUFF,PUFF_LIFE*0.8,0.7)
    o=PROP.draw(o,prop_angle(max(c-0.5,0.0)),prop_angle(min(c+0.5,N-1e-6)))
    o=bob(o,c)
    h,sq=brain_state(c); h=h-body_dy(c)
    base=o.copy(); m=BRN.reg[...,None]; base=base*(1-m)+BRN.clean*m
    ins=BRN.inside[...,None]; base=base*(1-ins)+BRN.clean*ins
    o=BRN.put(base,h,sq,tilt=-0.2*h,dx=brain_dx(c))
    o=plate(o); o=title(o)
    return np.clip(o,0,255)
if __name__=='__main__':
    import sys, os
    out=sys.argv[1]; fps=float(sys.argv[2]); os.makedirs(out,exist_ok=True)
    for k in [int(x) for x in sys.argv[3:]]:
        c=k*30.0/fps; b=bump(c)
        if b>0.05:                                             # the runaway is fast: a third of a frame's shutter either side
            ts=np.linspace(-0.45,0.45,7)*b; w=np.exp(-(ts/(0.3*b))**2); w/=w.sum()
            fr=sum(wi*frame(c+ti) for wi,ti in zip(w,ts))
        else: fr=frame(c)
        Image.fromarray(fr.astype(np.uint8)).save(f'{out}/f{k:03d}.png')
