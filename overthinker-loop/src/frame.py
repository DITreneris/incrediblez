"""One frame of OVERTHINKER at clock c, at full size (1080x1920)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import look as L, timeline as T
R=T.BR-3
def _hand(j,bx,by):
    rot,(gx,gy)=T.GRIP[j]; return rot,bx+gx*R,by+gy*R
REST={j: L.feet_of('push_2',*_hand(j,*T.S[j])[1:],T.GRIP[j][0]) for j in range(1,5)}     # where he stands braced below each step
def place(c):
    """How the man is drawn at c: (pose, anchor, x, y, tip, in front of the ball) and where his feet are."""
    m=T.man(c); bx,by=T.ball(c)
    if m[0]=='hands':
        _,pose,rot,gx,gy=m; n=(gx*gx+gy*gy)**0.5; x,y=bx+gx/n*R,by+gy/n*R
        return (pose,'hand',x,y,rot,True),L.feet_of(pose,x,y,rot)
    if m[0]=='plant':
        _,pose,j=m; fx,fy=REST[j]; fx+=1.2*np.sin(c*2.6) if pose=='push_1' else 0
        return (pose,'foot',fx,fy,T.GRIP[j][0],True),(fx,fy)
    if m[0]=='behind':
        x,y=bx+8,min(by+128,770); return ('behind','foot',x,y,0.0,True),(x,y)
    if m[0]=='lean':                                        # v4: on his tread, turned so that his palms lie on the ball
        _,poses,foot,k,dx=m; F=T.FEET[k] if isinstance(k,int) else k        # a tread, or a point in the air (a foot being carried up)
        rng=(dx,) if dx is not None else range(0 if k==0 else -40,31,2)
        sol=[(p,L.lean_to(p,foot,F,(bx,by),R,dx=rng)) for p in poses]
        ok=[s for s in sol if abs(s[1][2])<=15 and s[1][3]<6]
        if not ok and dx is not None:                       # the ball is above him after all: push it up from below
            sol+=[(p,L.lean_to(p,foot,F,(bx,by),R,dx=rng)) for p in ('more03','more04') if p not in poses]
            ok=[s for s in sol if abs(s[1][2])<=15 and s[1][3]<6]
        pose,(x,y,rot,miss)=ok[0] if ok else min(sol,key=lambda s:(s[1][3]>6,abs(s[1][2])))
        return (pose,foot,x,y,rot,True),(x,y)
    if m[0]=='foot':
        _,pose,foot,fx,fy,front=m; return (pose,foot,fx,fy,0.0,front),(fx,fy)
    _,pose,mx,my,front=m; return (pose,'foot',mx,my,0.0,front),(mx,my)
# moments at which his footing jumps (a change of pose or of grip): found by sampling, so none is missed
SWITCH=[]                                                    # (v4: the climb is planted by construction, so nothing is carried)
_p=place(92.0)[1] if False else None
for _c in ([] if _p is None else np.arange(92.25,T.TOPPED,0.25)):
    _q=place(_c)[1]
    if np.hypot(_q[0]-_p[0],_q[1]-_p[1])>12: SWITCH.append(float(_c))
    _p=_q
def frame(c,title=True):
    c=c%T.N; img=L.PLATE.copy()
    (pose,anchor,x,y,rot,front),feet=place(c); bx,by=T.ball(c); tr=T.turn(c)
    for ts in SWITCH:                                       # just after a switch his feet are carried over, not jumped
        if ts<=c<ts+4:
            f0=place(ts-0.25)[1]; f1=place(ts)[1]; k=1-T.ease((c-ts)/4.0)
            x+=(f0[0]-f1[0])*k; y+=(f0[1]-f1[1])*k-4*np.sin(np.pi*(c-ts)/4.0)      # with a small lift of the step
    sh=lambda im: L.shoe_shadows(im,L.feet_world(pose,anchor,x,y,rot),[p[1] for p in T.FEET])
    if front: img=L.ball(img,bx,by,tr); img=sh(img); img=L.man(img,pose,x,y,anchor=anchor,rot=rot)
    else: img=sh(img); img=L.man(img,pose,x,y,anchor=anchor,rot=rot); img=L.ball(img,bx,by,tr)
    img=L.dust(img,T.BOT[0]+10,T.BOT[1]+T.BR-6,T.dust(c))
    img=L.shake(img,T.jolt(c))
    img=L.face(img,T.face(c))
    img=L.bead(img,T.bead(c))
    return L.finish(img,title)
