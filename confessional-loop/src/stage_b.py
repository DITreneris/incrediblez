"""FULL DISCLOSURE frames: python3 stage_b.py OUT --from A --to B"""
import sys, os, time, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import look, timeline as T
rig=look.rig; H,W=rig.H,rig.W; yy,xx=rig.yy,rig.xx
TUBES=[np.array([(336,688),(358,702),(372,724),(378,748),(372,772),(363,792),(352,812),(340,832),(327,852),(318,872),(313,896),(312,925),(313,955),(312,975)],np.float32),
       np.array([(588,688),(568,700),(556,718),(552,742),(552,772),(558,805),(570,840),(582,872),(584,900),(579,930),(570,955),(560,978)],np.float32)]
def along(P,s):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=s*d[-1]
    return np.array([np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])])
KID=[((330.,640.),130.),((640.,640.),130.)]
def kidneys(img,k):
    if k<=1e-4: return img
    mx=xx.copy(); my=yy.copy()
    for (c,r) in KID:
        w=np.exp(-(((xx-c[0])**2+(yy-c[1])**2)/(r*r)))
        mx+=k*(xx-c[0])*w; my+=k*(yy-c[1])*w
    return cv2.remap(img,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def drips(img,c):
    lay=np.zeros((H,W),np.float32); hl=np.zeros((H,W),np.float32)
    for s in T.drip_pos(c):
        for P in TUBES:
            p=along(P,s); q=along(P,max(s-0.04,0)); v=p-q; ang=np.degrees(np.arctan2(v[1],v[0])) if np.hypot(*v)>0.1 else 90
            cv2.ellipse(lay,(int(p[0]),int(p[1])),(12,7),ang,0,360,1.0,-1,cv2.LINE_AA)
            cv2.circle(hl,(int(p[0]-2),int(p[1]-3)),2,1.0,-1,cv2.LINE_AA)
    if lay.max()==0: return img
    lay=rig.soft(lay,1.6); hl=rig.soft(hl,0.8)
    img=img*(1+0.9*lay[...,None]*np.array([0.9,0.45,-0.2],np.float32))+lay[...,None]*np.array([60,22,0],np.float32)
    return img+hl[...,None]*np.array([120,100,70],np.float32)
DR=np.random.default_rng(12); DUST=[(DR.uniform(170,930),DR.uniform(70,170),DR.uniform(2.2,5.0),DR.uniform(-0.5,0.5),DR.uniform(0,6.28),DR.uniform(0.5,1.0)) for _ in range(70)]
def dust(img,c):
    a=c%T.N-1
    if not 0<=a<85: return img
    lay=np.zeros((H,W),np.float32)
    for x0,y0,v,dx,ph,s_ in DUST:
        y=y0+v*a+0.02*a*a; x=x0+dx*a+4*np.sin(a*0.2+ph); al=s_*min(a/3.0,1)*max(1-a/85.0,0)
        cv2.circle(lay,(int(x),int(y)),2,float(al),-1,cv2.LINE_AA)
    lay=rig.soft(lay,1.1)
    return img+lay[...,None]*np.array([150,120,80],np.float32)*(0.35+0.65*look.LIGHT[...,None])
BRN=np.random.default_rng(4); PUFF=[(BRN.uniform(-30,30),BRN.uniform(-10,10),BRN.uniform(30,55),BRN.uniform(0.6,1.0)) for _ in range(9)]
def breath(img,c):
    b=T.breath(c)
    if b<=0.01: return img
    a=c%T.N-8; lay=np.zeros((H,W),np.float32)
    for k,(dx,dy,r,s_) in enumerate(PUFF):
        x=560+dx-1.1*a*(0.6+0.1*k); y=330+dy-0.9*a*(0.5+0.08*k)+0.004*a*a; rr=r*(0.5+a/45.0)
        lay+=s_*np.exp(-(((xx-x)/rr)**2+((yy-y)/(rr*0.7))**2))
    lay=np.clip(lay*0.16*b,0,0.4)
    return img*(1-lay[...,None]*0.3)+lay[...,None]*np.array([225,205,175],np.float32)
def master(c):
    img=rig.pose(drops=T.drops(c),lat=T.lat(c),brain=T.brain(c),bdx=T.bdx(c),bdy=T.bdy(c),hand=T.hand(c),rod=T.rod(c),crank=T.crank(c),
                 tap=T.tap(c),blad=T.blad(c),glow=T.glow(c),flow=T.flow(c),t=c/T.N,fill=T.fill(c),slosh=T.slosh(c),rip=T.rip(c),
                 bowl_l=T.bowl(c),flush=T.flush(c),door_k=T.door(c))
    img=kidneys(img,T.kidney(c))
    img=drips(img,c); img=breath(img,c); img=dust(img,c)
    img=np.clip(img*(1+T.light(c)+0.05*max(T.flare(c),0)*look.LIGHT[...,None]),0,255)
    jx,jy=T.jolt(c)
    if jx or jy: img=cv2.warpAffine(img,np.float32([[1,0,jx],[0,1,jy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return img
if __name__=="__main__":
    a=sys.argv[1:]; OUT=a[0]; lo,hi=0,T.N
    if "--from" in a: i=a.index("--from"); lo=int(a[i+1]); hi=int(a[i+3])
    os.makedirs(OUT,exist_ok=True); t0=time.time()
    HALF="--half" in a                                      # 60 fps: frame k is clock time k/2 on the same 225-frame clock
    for k in range(lo,hi):
        c=k/2.0 if HALF else k
        f=look.frame(master(c),c/T.N)
        cv2.imwrite(f"{OUT}/f_{k:03d}.png",cv2.cvtColor(f,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,1])
        if k%15==0: print("frame",k,round(time.time()-t0,1),flush=True)
